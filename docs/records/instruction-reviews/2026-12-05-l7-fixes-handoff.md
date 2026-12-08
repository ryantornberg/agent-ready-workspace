---
kind: record
last-reviewed: 2026-12-05
covers: docs/playbooks/handoff.md
reviewed-at: c15dcce, with the uncommitted change of the M4 slice L7 author
---

# Instruction review: docs/playbooks/handoff.md

This records the instruction review of M4 slice L7's fix round to the handoff playbook, for its author and whoever works down it.

**In short:** 2 findings, 1 blocking: 1 step, 1 enforcement.

## Scope

In scope: the uncommitted diff against c15dcce to this page, as `.dispatch/change.diff` holds it. It changes two bullets of "A kept note". The first now says keep mode needs the private deny list on the author's machine: when `python3 ws.py check` warns there is none, write an archive note instead and say why. The second now says to write the home folder as `~`, never with the user's name, and to leave out a path whose name says something private. The rest of the page was read for lines the change makes stale: "Writing the note", "Two modes", "Resuming" and "Rules".

Read beside it: `AGENTS.md`, `INDEX.md`, `docs/procedure-endings.md` as linked from "A kept note", and `parts/deny_list.py`.

This session had no shell, so it ran nothing. Each verified mark rests on reading the files named.

## Findings

| # | Class | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | step | "A kept note", the bullet "It is a record page", against "Writing the note", steps 3 and 4 | Blocking. The new rule turns on whether `python3 ws.py check` warns that there is no private deny list. No step says when to run that check. Step 3 picks keep mode and the path under `docs/records/handoffs/`, and step 4 writes the note and "then commit it as that section says". The third bullet commits it "before step 5 marks it" and pushes it. The deny-list warning is a warning, not a failure (`level="warning"` in `parts/deny_list.py`), so a commit and push on a machine with no list go ahead. The first place an agent may see the warning is the commit check's output, after the note is committed. By then an unscanned note may already be on its way to the remote, which the rule exists to prevent. Going back to archive mode also means undoing step 3's choice, and no step says to. Verified, read: `parts/deny_list.py`, both "no private deny list" findings and their level; steps 3 and 4. That an agent sees the warning only at the commit is inferred; nothing was run. Put the test in step 3: before choosing keep mode, run `python3 ws.py check`, and on that warning write an archive note instead. | fixed: step 3 runs `python3 ws.py check` before it picks keep mode's path, and falls back to archive mode, saying why, when the check warns that there is no private deny list; "A kept note" points to step 3. |
| 2 | enforcement | "Rules", against "A kept note" | Not blocking. The change adds two rules: on the deny list's warning, write an archive note instead; and write the home folder as `~`, never with the user's name, leaving out a path whose name says something private. The page's rules table has no row for either. The nearest row, "A kept note flags each path on the author's machine, and is committed with the work it covers", covers neither the fallback nor the `~` rule. Verified, read: "Rules". Add a row for each, tagged `prose` unless a case shows it. | fixed: two rows, the deny-list fallback and the `~` rule, both `prose`. |

## Checked with no finding

- contradiction: the fallback sends a note the person asked to keep to archive mode, which "Two modes" names as the default. The bullet says to give the reason in the reply, so it does not override the person silently. The `~` rule agrees with step 3's default folder, `~/handoffs/`. The warning's text, "no private deny list", matches what `parts/deny_list.py` prints. Verified, read.
- trigger: the purpose sentence, the **In short** line and INDEX.md's two rows for this page are unchanged. The **In short** line's "in keep mode, as a tracked copy committed with the work" still holds, since keep mode is unchanged where the list exists. Verified, read.
- placement: both rules sit in the section that holds the differences of a kept note, which is where step 4 sends the writer. Neither restates a rule procedure endings owns. Verified, read.
- eval-case: the page is marked `proof: unproven` with `prove-by: M6`. Verified, read: its front matter.
