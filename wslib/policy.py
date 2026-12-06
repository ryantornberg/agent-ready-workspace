"""The merge policy: who may publish and merge a pull request in one repository. M4 slice L6.

The `review_gate` part's manifest entry holds it as "merge_policy", a map from a repository, named as the
outward-write list names it (HOST/OWNER/NAME), to `agent` or `person`:

- `agent`: agents publish with `ws.py ready` and merge with `ws.py merge` once CI passes;
- `person`: an agent opens drafts. `ws.py ready` publishes one only with a passed teach-back mark at its head commit
  (wslib/mark.py, `teach_back`), and an agent's `ws.py merge` is refused, by the `review_gate` hook before the
  command and by the command itself when it does not run at a person's terminal. A person merges.

A repository with no entry, or one whose entry is neither word, reads as `person`, so an instance the kit makes,
which the kit seeds with no entry, starts as `person`. The policy never widens where agents may write: an `agent`
entry counts only for a repository the outward-write list names, and `outward_write` still decides every write.
See docs/decisions/0023-the-merge-policy.md.

    entries(manifest) -> the review_gate entry's "merge_policy", or {} when there is none
    read(entries, repository, listed) -> (policy, why): `agent` or `person`, and why, for a repository named
                        HOST/PATH, where listed holds the outward-write list's entries as the `repositories` fact
                        gives them, [{"host", "owner", "name", "path"}], matched by wslib/gitrules.py's `listed`
    place(name) -> {"host", "owner", "name", "path"} of a repository named HOST/PATH, or None
    name(found) -> HOST/OWNER/NAME of a {"host", "owner", "name"} that wslib/merge.py's `repository` gives
    origin(root) -> HOST/OWNER/NAME of this repository's origin, from its own config file, or None
    at_commit(root, commit) -> (policy, why) for this repository, read from the manifest and the tracked
                        outward-write list that commit holds

`entries`, `read`, `place` and `name` read no file and start nothing, so the hook imports this module at no cost.
"""
import json
import subprocess

from . import gitrules

POLICIES = ("agent", "person")
DEFAULT = "person"
PART = "review_gate"


def entries(manifest):
    """The review_gate entry's "merge_policy" in a manifest, or {} when the entry or the key is missing."""
    for entry in (manifest or {}).get("parts") or ():
        if isinstance(entry, dict) and entry.get("use") == PART:
            found = entry.get("merge_policy")
            return found if found is not None else {}
    return {}


def _key(name):
    """(host, path) of a repository named HOST/PATH, compared as GitHub compares them, without regard to case and
    with a trailing .git dropped; None when it is not HOST/OWNER/NAME or longer."""
    if not isinstance(name, str):
        return None
    parts = [part for part in name.strip().strip("/").split("/") if part]
    if len(parts) < 3:
        return None
    if parts[-1].endswith(".git"):
        parts[-1] = parts[-1][:-4]
    return parts[0].lower(), "/".join(parts[1:]).lower()


def place(name):
    """{"host", "owner", "name", "path"} of a repository named HOST/PATH, as the `repositories` fact gives a list's
    entries, or None when the name is not HOST/OWNER/NAME or longer."""
    key = _key(name)
    if key is None:
        return None
    host, path = key
    owner, _, last = path.rpartition("/")
    return {"host": host, "owner": owner.rsplit("/", 1)[-1], "name": last, "path": path}


def read(found, repository, listed):
    """(policy, why) for the repository: `agent` only when its entry says `agent` and listed, the outward-write
    list's entries, holds it, as `outward_write` matches a destination; `person` otherwise."""
    if repository is None:
        return DEFAULT, "this repository's origin names no repository, so it reads as person"
    if not isinstance(found, dict):
        return DEFAULT, "the review_gate entry's merge_policy is not a map, so every repository reads as person"
    wanted = _key(repository)
    for name, value in found.items():
        if wanted is not None and _key(name) == wanted:
            if value == "agent" and not gitrules.listed(place(repository), [item for item in listed or ()
                                                                        if isinstance(item, dict)]):
                return DEFAULT, f"the review_gate entry's merge_policy names {name} as agent, but the outward-write " \
                                f"list does not name it, and the policy never widens where agents may write, so it " \
                                f"reads as person"
            if value in POLICIES:
                return value, f"the review_gate entry's merge_policy names {name} as {value}"
            return DEFAULT, f"the review_gate entry's merge_policy names {name} as {value!r}, which is neither " \
                            f"agent nor person, so it reads as person"
    return DEFAULT, f"the review_gate entry's merge_policy has no entry for {repository}, so it reads as person"


def name(found):
    return f"{found['host']}/{found['owner']}/{found['name']}"


def origin(root):
    """HOST/OWNER/NAME of the repository's origin, read from its own config file as `ws.py merge` reads it, or None."""
    from . import merge as merges
    try:
        return name(merges.repository(root))
    except merges.MergeError:
        return None


def _json_at(root, commit, path):
    """The JSON object a file holds at commit, or None."""
    from . import merge as merges
    try:
        done = subprocess.run(["git", "-C", str(root), "cat-file", "blob", f"{commit}:{path}"],
                              capture_output=True, env=merges.git_environment(), timeout=30, stdin=subprocess.DEVNULL)
        data = json.loads(done.stdout.decode("utf-8-sig")) if done.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired, ValueError, UnicodeDecodeError):
        data = None
    return data if isinstance(data, dict) else None


def listed_in(data):
    """The names on an outward-write list's {"repositories": [...]}, the text entries alone."""
    found = (data or {}).get("repositories")
    return [item for item in found if isinstance(item, str)] if isinstance(found, list) else []


def at_commit(root, commit):
    """(policy, why) for this repository, from the merge_policy of the manifest at commit and the outward-write list
    that commit tracks, which the manifest's `outward_write` entry names. A manifest that cannot be read gives
    `person`, and so does a list that cannot be read, since it names no repository."""
    manifest = _json_at(root, commit, "workspace.json")
    if manifest is None:
        return DEFAULT, f"the manifest at {str(commit)[:12]} cannot be read, so this repository reads as person"
    name_of_list = next((entry.get("list") for entry in manifest.get("parts") or ()
                         if isinstance(entry, dict) and entry.get("use") == "outward_write"), None)
    listed = [place(item) for item in listed_in(_json_at(root, commit, name_of_list if isinstance(name_of_list, str)
                                                         else "outward-repos.json"))]
    return read(entries(manifest), origin(root), listed)
