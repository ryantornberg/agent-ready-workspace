"""What a gh call does to a pull request, read from the shared parser's report of it. M4 slice L3.

The `review_gate` part and the engine's `review` fact (wslib/mark.py) read a call the same way through this module,
which imports only `re` and `json` and starts nothing.

    pull_request(gh) -> {"kind": "create" | "ready" | "merge" | None, "draft": bool, "head": name or None,
                         "base": name or None, "unread": why or None}

`gh` is the parser's "gh" entry for one call. "create" is `gh pr create` or a `gh api` POST to
repos/OWNER/REPO/pulls; "ready" is `gh pr ready`; "merge" is `gh pr merge` or a `gh api` call to a pull request's
merge endpoint, whatever its method. "unread" says why a body could not be read, such as `--input FILE`.
"""
import json
import re

# gh pr create's options that take the next word as their value; a value is never read as a flag.
CREATE_VALUES = {"-a", "--assignee", "-B", "--base", "-b", "--body", "-F", "--body-file", "-H", "--head", "-l",
                 "--label", "-m", "--milestone", "-p", "--project", "-r", "--reviewer", "-t", "--title", "-T",
                 "--template", "--recover", "-R", "--repo"}
SHORT_VALUES = set("aBbFHlmprtTR")
PULLS = re.compile(r"^/?repos/[^/]+/[^/]+/pulls/?$")
MERGE = re.compile(r"^/?repos/[^/]+/[^/]+/pulls/[^/]+/merge/?$")


def key(call):
    """The key a call's `review` fact is filed under: its folder and its words, as the parser gives them."""
    return json.dumps([call.get("cwd"), call.get("program"), call.get("args")])


def _true(value):
    return value.strip().lower() in ("", "true", "1", "t")


def _create(args):
    found = {"kind": "create", "draft": False, "head": None, "base": None, "unread": None}
    skip = None
    for index, word in enumerate(args):
        if skip is not None:
            if skip in ("-H", "--head"):
                found["head"] = word
            elif skip in ("-B", "--base"):
                found["base"] = word
            skip = None
            continue
        if word == "--":
            break
        name, equals, value = word.partition("=")
        if name == "--draft":
            found["draft"] = _true(value) if equals else True
        elif name in ("--head", "--base") and equals:
            found[name[2:]] = value
        elif word in CREATE_VALUES:
            skip = word
        elif re.fullmatch(r"-[A-Za-z]+", word):
            for at, letter in enumerate(word[1:]):
                if letter == "d":
                    found["draft"] = True
                if letter in SHORT_VALUES:
                    rest = word[at + 2:]
                    if rest:
                        if letter == "H":
                            found["head"] = rest
                        elif letter == "B":
                            found["base"] = rest
                    else:
                        skip = f"-{letter}"
                    break
    return found


def _api(api):
    path = (api or {}).get("path") or ""
    method = ((api or {}).get("effective_method") or "GET").upper()
    if MERGE.match(path):
        return {"kind": "merge", "draft": False, "head": None, "base": None, "unread": None}
    if not PULLS.match(path) or method != "POST":
        return None
    found = {"kind": "create", "draft": False, "head": None, "base": None, "unread": None}
    if api.get("input") is not None:
        found["unread"] = "its body comes from --input, which the guard does not read"
    for field in api.get("fields") or []:
        name = field.get("key")
        if field.get("dynamic") or field.get("file"):
            found["unread"] = found["unread"] or f"its field {name} is not literal"
            continue
        if name == "draft":
            found["draft"] = str(field.get("value")).strip().lower() == "true"
        elif name in ("head", "base"):
            found[name] = field.get("value")
    return found


def pull_request(gh):
    """What the call does to a pull request, or None when it does nothing this module reads."""
    path = tuple((gh or {}).get("path") or ())
    if path[:2] == ("pr", "create"):
        return _create(list(gh.get("args") or []))
    if path[:2] == ("pr", "ready"):
        return {"kind": "ready", "draft": False, "head": None, "base": None, "unread": None}
    if path[:2] == ("pr", "merge"):
        return {"kind": "merge", "draft": False, "head": None, "base": None, "unread": None}
    if path[:1] == ("api",) and gh.get("api") and not gh["api"].get("graphql"):
        return _api(gh["api"])
    return None
