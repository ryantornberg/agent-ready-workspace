"""Check: every playbook and how-to has a row on the lifecycle map, and no row there links an archived page.

The lifecycle map, docs/lifecycle-map.md by default, is how a reader judges which stages of delivery the workspace
guides. A procedure missing from it reads as a stage with no page; a row that links a retired page sends the reader
to guidance nobody keeps. So:

- each page under docs/ whose front matter names the kind playbook or how-to, a lane page included, is linked from a
  table row of the map. A link to a section of the page counts. A link outside a table, or in a fenced block, does
  not, and nor does a reference-style link, whose target sits on its definition's line, outside the row. A page
  under archive/ is retired; it sits outside docs/, so it is not judged and needs no row;
- no table row of the map links a path under archive/, where retired pages go (decision 0015), whether the file is
  there or not.

A tombstone left at a retired page's old path is a reference page, so a row that still links it passes: the check
reads the path, not what the page says. A map that is missing or cannot be read fails.

Config: "map" (default docs/lifecycle-map.md).
"""
import re

from wslib import markdown
from wslib.parts import finding

KIND = "check"
PAGE = "docs/lifecycle-map.md"   # the rule's page, which every finding names
MAP = "docs/lifecycle-map.md"
PROCEDURES = ("playbook", "how-to")
ARCHIVE = "archive/"
KIND_LINE = re.compile(r"^kind\s*:\s*(.*?)\s*$")


def kind_of(text):
    """The front matter's kind, quotes taken off; None when it names none."""
    for row in markdown.split_front_matter(text or "")[0]:
        match = KIND_LINE.match(row)
        if match:
            value = match.group(1)
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
                value = value[1:-1]
            return value
    return None


def rows(text):
    """{line number} of each table row: a prose line that starts with a pipe, outside front matter and fences."""
    return {number for number, line in markdown.prose_lines(text) if line.lstrip().startswith("|")}


def run(snapshot, config):
    path = config.get("map", MAP)
    procedures = {}
    for page in snapshot.pages():
        if page.startswith("docs/") and page != path:
            kind = kind_of(snapshot.read(page))
            if kind in PROCEDURES:
                procedures[page] = kind
    if not snapshot.is_file(path):
        count = len(procedures)
        return [finding(path, 1, f"the lifecycle map, {path}, is missing, so {count} "
                                 f"{'playbook or how-to has' if count == 1 else 'playbooks and how-tos have'} no row; "
                                 f"write it, with a row for each stage that links its pages")]
    text = snapshot.read(path)
    if text is None:
        return [finding(path, 1, f"{snapshot.not_utf8(path)}, so its rows were not read; save it as UTF-8")]
    found, linked, table = [], set(), rows(text)
    for number, target, _ in markdown.links(text):
        if target is None or number not in table:
            continue
        place = markdown.resolve(path, target)
        if not place or not place[0]:
            continue
        linked.add(place[0])
        if place[0].startswith(ARCHIVE):
            found.append(finding(path, number, f"this row links {place[0]}, an archived page; link the page that "
                                               f"replaced it, or take the link out"))
    for page in sorted(set(procedures) - linked):
        found.append(finding(path, 1, f"{page} is a {procedures[page]} with no row on the lifecycle map; link it in "
                                      f"the row of the stage or topic it serves"))
    return found
