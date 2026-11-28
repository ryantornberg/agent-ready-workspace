"""Check: each recurring brief is one template file, and a page that prints it prints it word for word.

`python3 ws.py dispatch` sends a fresh session the text of a template file in wslib/templates/, with only its
placeholders filled (wslib/dispatch.py). A playbook still shows the template, so a person can read what a critic is
sent. This check fails a template file that does not parse, a file whose "page:" line names a page or heading that
holds no ```text block, a page whose block differs from its file, and a ```text block under docs/playbooks that
starts with a "Tier:" line, which is a dispatch template, when no file names its heading.

Config: "templates" (default wslib/templates) and "pages" (default docs/playbooks).
"""
from wslib import markdown
from wslib.dispatch_template import DispatchError, Template
from wslib.parts import finding

KIND = "check"
PAGE = "docs/playbooks/review-orchestrator.md#the-template-files"   # the rule's page, which every finding names


def blocks(text):
    """[(anchor of the heading above, line of the fence, text of the block)] for each ```text block."""
    found, anchor, inside, start, lines, seen, fence = [], "", False, 0, [], {}, None
    for number, line in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
        if inside:
            if line.strip() == "```":
                found.append((anchor, start, "\n".join(lines)))
                inside = False
            else:
                lines.append(line)
            continue
        if fence:                      # inside another fenced block, a line that starts with # is not a heading
            if line.strip() == fence:
                fence = None
            continue
        if line.strip() == "```text":
            inside, start, lines = True, number, []
        elif line.strip().startswith(("```", "~~~")):
            fence = line.strip()[:3]
        elif line.startswith("#"):
            title = line.lstrip("#").strip()
            base = markdown.slug(title)
            count = seen.get(base, 0)
            seen[base] = count + 1
            anchor = base if count == 0 else f"{base}-{count}"
    return found


def run(snapshot, config):
    folder = config.get("templates", "wslib/templates")
    pages = config.get("pages", "docs/playbooks").rstrip("/") + "/"
    found, claimed = [], set()
    for path in snapshot.paths(suffixes=(".txt",), under=folder):
        text = snapshot.read(path)
        if text is None:
            found.append(finding(path, 1, f"{snapshot.not_utf8(path)}, so the template was not read"))
            continue
        name = path.rsplit("/", 1)[-1][:-len(".txt")]
        named = next((line[len("page: "):].strip() for line in text.split("\n---\n")[0].splitlines()
                      if line.startswith("page: ")), "")
        if named:
            claimed.add(tuple(named.partition("#")[::2]))    # its page is named, even when the file does not parse
        try:
            template = Template(name, text, where=path)
        except DispatchError as error:
            found.append(finding(path, 1, f"is not a template: {error}"))
            continue
        page = template.header.get("page")
        if not page:
            continue
        file, _, anchor = page.partition("#")
        claimed.add((file, anchor))
        page_text = snapshot.read(file)
        if page_text is None:
            found.append(finding(path, 1, f"names the page {file}, which cannot be read"))
            continue
        printed = [(line, body) for heading, line, body in blocks(page_text) if heading == anchor]
        if not printed:
            found.append(finding(path, 1, f"names {page}, and no ```text block sits under that heading"))
            continue
        for line, body in printed:      # every block under the heading, compared character for character
            if body == template.body:
                continue
            ours, theirs = template.body.split("\n"), body.split("\n")
            at = next((n for n, (a, b) in enumerate(zip(ours, theirs)) if a != b), min(len(ours), len(theirs)))
            found.append(finding(file, line + 1 + at, f"prints the template {path} with a difference at its line "
                                                      f"{at + 1}; a page prints the file word for word"))
    for file in snapshot.pages():
        if not file.startswith(pages):
            continue
        text = snapshot.read(file) or ""
        for heading, line, body in blocks(text):
            if body.startswith("Tier:") and (file, heading) not in claimed:
                found.append(finding(file, line, f"prints a dispatch template under #{heading} that no file in "
                                                 f"{folder} names; put its text in a template file whose page: "
                                                 f"line names this heading"))
    return found
