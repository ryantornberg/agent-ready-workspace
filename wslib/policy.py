"""The merge policy: who may publish and merge a pull request in one repository. M4 slice L6.

The `review_gate` part's manifest entry holds it as "merge_policy", a map from a repository, named as the
outward-write list names it (HOST/OWNER/NAME), to `agent` or `person`:

- `agent`: agents publish with `ws.py ready` and merge with `ws.py merge` once CI passes;
- `person`: an agent opens drafts. `ws.py ready` publishes one only with a passed teach-back mark at its head commit
  (wslib/mark.py, `teach_back`), and only into the default branch (wslib/merge.py, `other_base`). An agent's `ws.py
  merge` is refused, by the `review_gate` hook before the command and by the command itself when it does not run at a
  person's terminal. A person merges.

A repository with no entry, or one whose entry is neither word, reads as `person`, so an instance the kit makes,
which the kit seeds with no entry, starts as `person`. The policy never widens where agents may write: an `agent`
entry counts only for a repository the outward-write list names, and `outward_write` still decides every write.
See docs/decisions/0023-the-merge-policy.md.

    read(found, repository, listed) -> (policy, why): `agent` or `person`, and why, for a repository named
                        HOST/PATH, given the review_gate entry's "merge_policy" and the outward-write list's entries
                        as the `repositories` fact gives them, [{"host", "owner", "name", "path"}]
    place(name) -> {"host", "owner", "name", "path", "url"} of a repository named HOST/PATH, read as
                        wslib/gitrules.py reads a URL, or None

Names are matched by wslib/gitrules.py's `listed`, as `outward_write` matches a destination. This module reads no
file and starts nothing, so the hook imports it at no cost; the commands read the policy at a commit with
wslib/merge.py's `merge_policy`.
"""
from . import gitrules

AGENT = "agent"
PERSON = "person"
POLICIES = (AGENT, PERSON)
DEFAULT = PERSON


def place(name):
    """The repository a name HOST/OWNER/NAME, or a longer HOST/PATH, names, as `gitrules.parse_url` reads it; None
    when it names no owner and name."""
    if not isinstance(name, str) or "/" not in name.strip().strip("/"):
        return None
    found = gitrules.parse_url("https://" + name.strip().strip("/"))
    return found if found.get("owner") and found.get("name") else None


def read(found, repository, listed):
    """(policy, why) for the repository: `agent` only when its entry says `agent`, no other spelling of its name in
    the map says otherwise, and listed, the outward-write list's entries, holds it; `person` otherwise."""
    if repository is None:
        return DEFAULT, "this repository's origin names no repository, so it reads as person"
    if not isinstance(found, dict):
        return DEFAULT, "the review_gate entry's merge_policy is not a map, so every repository reads as person"
    wanted = place(repository)
    entries = [item for item in listed or () if isinstance(item, dict)]
    places = [(name, value, place(name)) for name, value in found.items()]
    mine = [(name, value) for name, value, named in places
            if wanted is not None and named is not None and gitrules.listed(wanted, [named])]
    if not mine:
        return DEFAULT, f"the review_gate entry's merge_policy has no entry for {repository}, so it reads as person"
    name, value = mine[0]
    if any(other != value for _, other in mine):
        return DEFAULT, f"the review_gate entry's merge_policy names {repository} more than once, and its entries " \
                        f"disagree, so it reads as person"
    if value == AGENT and not gitrules.listed(wanted, entries):
        return DEFAULT, f"the review_gate entry's merge_policy names {name} as agent, but the outward-write " \
                        f"list does not name it, and the policy never widens where agents may write, so it " \
                        f"reads as person"
    if value in POLICIES:
        return value, f"the review_gate entry's merge_policy names {name} as {value}"
    return DEFAULT, f"the review_gate entry's merge_policy names {name} as {value!r}, which is neither " \
                    f"agent nor person, so it reads as person"
