"""Hook: refuse an edit tool's write to the review's evidence. M4 slice L3.

A review mark is only as good as the records behind it (decision 0021). Only `ws.py dispatch`, `ws.py review collect`,
`ws.py review mark`, and a person's `ws.py review cap`, `ws.py review accept` and `ws.py teach-back` write the review's
records under docs/records/reviews/, and the agent tool itself writes its session transcripts. So this hook refuses an
edit tool's write to:

- the dispatch records, `docs/records/reviews/dispatches/`, each branch's `cap.json` among them, which only a
  person's `ws.py review cap` raises;
- the completion records, `docs/records/reviews/completions/`, and the store of the review and teach-back marks,
  `docs/records/reviews/marks/`;
- a new file under `docs/records/reviews/findings/`. An existing findings record stays editable, since the author
  writes each row's disposition there; `ws.py review mark` refuses a row that differs, beyond its disposition, from
  what the collector wrote, or one that is missing;
- each agent tool's session transcript file the adapter reads: Claude Code's `~/.claude/projects/*/*.jsonl` and
  Codex's `~/.codex/sessions/**/rollout-*.jsonl`. It names the files, not their folders, so the memory files beside
  them stay writable.

The runner gives `exists`, whether the file is there before the edit. The shell's half is `review_gate`'s. What an
interpreter or a script writes, and a person's hand edit, stay out of reach, as the README's limits say.
"""
import re

from wslib import gitrules

KIND = "hook"
EVENT = "before-edit"
NEEDS = ("exists",)
PAGE = "docs/playbooks/review-orchestrator.md"
STORES = re.compile(r"(?:^|/)docs/records/reviews/(dispatches|completions|marks|findings)(?:/|$)")
TRANSCRIPT = re.compile(r"(?:^|/)\.claude/projects/[^/]+/[^/]+\.jsonl$|(?:^|/)\.codex/sessions/(?:.+/)?rollout-[^/]*"
                        r"\.jsonl$")


def decide(event, config):
    for path in (event.get("path"), event.get("absolute")):
        folded = gitrules.fold(path or "")
        if not folded:
            continue
        if TRANSCRIPT.search(folded):
            return (f"{path} is an agent tool's session transcript, which the review's collector reads to judge a "
                    f"reviewer. Only the agent tool writes it. See {PAGE}")
        found = STORES.search(folded)
        if not found:
            continue
        store = found.group(1)
        if store == "findings" and event.get("exists") is True:
            return None      # a disposition; review mark checks every other cell against the collector's record
        if store == "findings":
            return (f"{path} would be a new findings record. Only `python3 ws.py review collect` writes one, from "
                    f"the reviewers' transcripts; write a disposition in the record it wrote. See {PAGE}")
        what = {"dispatches": "a dispatch record, or a branch's cap.json, which only ws.py dispatch and a person's "
                              "ws.py review cap write",
                "completions": "a completion record, which only ws.py review collect writes, from the reviewers' "
                               "transcripts",
                "marks": "the store of the review and teach-back marks, which only ws.py review mark and a person's "
                         "ws.py review accept and ws.py teach-back write"}[store]
        return f"{path} is {what}. See {PAGE}"
    return None
