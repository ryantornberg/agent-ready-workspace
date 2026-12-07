---
kind: decision
status: accepted
date: 2026-11-18
deciders: the maintainer
last-reviewed: 2026-11-21
---

# 0006: What proven means

**In short:** every playbook and how-to says in its front matter whether it is proven. A proven page has a real run on record and an eval in which it beats the bare model and two lines, and the eval gate holds it there. An unproven page ships, labelled, and names the milestone that is to prove it. Neither mark moves without a record.

## Context

Until M3, every page in `docs/playbooks/` needed an eval case that beat the bare model, and there was one playbook. M3 ports about 60 pages. About 29 of them are procedures an agent follows. Proving those now is not honest: an eval case must come from a real task, this workspace has two milestones of them, and many procedures need machinery from M4 or M8 before they can run at all.

Two easy answers were wrong. Shipping the procedures with no mark tells a reader they carry the same weight as the one that was measured. Holding them back until each is proven keeps out pages people need now.

## Decision

**The mark.** A playbook or how-to carries `proof: proven` or `proof: unproven` in its front matter. A section merged into another page carries its own mark, in a line right under its heading: `Proof: unproven, prove-by M6.` or `Proof: proven, proven-by <list>.`. The label lives in those keys only, not in the purpose line. A tutorial, a reference page, a template or a record carries none.

**Proven.** A page is proven when both hold:

- a real run is on record: a milestone record or a fix record of the procedure used on real work, named in `proven-by` as a repository path;
- an eval passes for it: pooled across its cases, 40 or more runs per arm, the guided arm beats the two-line arm by a one-sided Fisher exact test at p < 0.05, and beats the bare arm in each case.

From then on the `eval_record` check holds it there. Each new recording's guided arm may pass no more than 3 runs fewer, pooled, than the previous record's, nor than the anchor's: the record that passed when the page was marked proven, named in `proven-by` as `<sha>:evals/runs/<case>/record.json`. The anchor is pinned to a commit because each recording overwrites a case's record file. Its commit must stay reachable from main, so this repository merges with merge commits only. An arm that misses its margin may be recorded once more, and the two are judged pooled, at a margin of 6.

**Unproven.** An unproven page names in `prove-by` the milestone whose program runs the procedure on real work. The `proof` check fails it once that milestone's record is signed off. A `prove-by` newly set to a milestone being built fails, since a page cannot be proven by the milestone that writes it. Moving `prove-by` later is refused unless a failed proof attempt is on record for the milestone it moves away from: a record under `evals/runs/` that names the page, that milestone and the verdict "not proven", added while that milestone was in the manifest's `building` list. An old attempt does not license a second move.

**The marks do not move quietly.**

- A page renamed with its proof keys changed is refused.
- Changing an existing anchor needs a line `Anchor: <page> <old> -> <new>` under an approved entry in "Changes after approval" of the plan whose `milestone` is being built. The entry is a `### YYYY-MM-DD` heading followed by an `Approved by: <name>, <date>` line. That approval is self-attested, like plan approval.
- Marking a proven page or section unproven again, or removing its mark, needs a line `Demote: <page>` under such an entry. Without it, one edit would take a page out of the eval gate. Added on 2026-11-18, after a side review of slice A0; see the M3 plan's changes after approval.
- A commit that adds or changes an anchor merges through a pull request, never a straight push to main. The `direct_push` check refuses it.

**The keys are bookkeeping, not guidance.** The eval runner takes them out, in their exact forms only, before a gated arm reads a page, and the eval hash ignores the same text through the same function (`evals/proofkeys.py`). So marking a page proven does not stale the record that proved it. Any other spelling is hashed and read, and `page_kinds` fails it, so a variant cannot hide text from the hash.

**Cutting.** A page whose proof attempt shows the bare model doing as well is cut. Cutting a page that holds facts or a rules table removes its procedure steps only. Its facts and rules stay, as a reference page.

**Plans name their milestone.** A plan carries `milestone: M<n>` in its front matter. Front matter is not a section that template rule 6 freezes, so an approved plan may gain it.

Amended 2026-11-21, M3 slice B1, after its instruction review; no rule changes, and each sentence states what the `proof` check already reads. The `milestone` key is optional, and M1's and M2's plans have none; the anchor and demotion lines count only in a plan whose `milestone` is being built. A failed proof attempt is the record that `python3 evals/run.py <case> --baseline --attempt M<n>` writes to `evals/runs/<case>/baseline/record.json` (since M4's slice H0b, `evals/runs/<case>/baseline/M<n>/record.json`), holding `page`, `milestone` and the verdict `not proven`. For a marked section, the `<page>` in an `Anchor:` or `Demote:` line is the page's path, then `#`, then the heading in lower case, with every character but letters, digits, underscores, hyphens and spaces dropped and each space turned into a hyphen, such as `docs/playbooks/fix-a-bug.md#the-gates`.

Amended 2026-11-23, M3 slice B5: the reason behind cutting. A procedure was once written, and kept, for a task the model without it already passed, because nobody had run the model alone first. That is why M3's proof attempts start with a baseline of the bare model, and why its slice B7 says when that baseline alone cuts a page. No rule here changes.

Amended 2026-11-28, M4 slice G0: a milestone leaves `building` when it is signed off. M3's sign-off left M3 in the list, and every rule above that reads `building` then still treated M3 as being built. So the `proof` check fails a `building` entry whose record in `docs/milestones/` has `status: signed off`. The sign-off commit removes the milestone from the list. Anchor and demotion lines now count only in a plan whose `status` is `approved` or `done`: an abandoned plan, such as the decision queue's, may name the milestone being built.

Amended 2026-11-28, M4 slice H0a, on the maintainer's answers to Q88 and Q102: a record holds two hashes. The eval hash covers what an agent is given and the harness that runs it. A second hash, the grader hash, covers the grading files: `grade.py`, each hook a grader runs, and every module those hooks import. A change to a hook a grader runs, or to a module it imports, needs no new run when re-grading every stored transcript changes no grade; `python3 evals/grade.py --recorded --stamp` then writes the new grader hash. A change to `grade.py` itself is not stamped onto runs graded before it, since the `grade.py` that changed would judge its own change: its cases are recorded again. That holds until a CI step runs the base commit's `grade.py`, which only the maintainer can add. A grade that differs still needs the case recorded again, and every new recording needs the stamp before its commit, since `run.py` writes no grader hash until M4's slice H0b adds it. The records current at H0a's base moved to the two hashes with no new run, and a test shows that no file an agent is given changed. A proven page still holds only while its record is current and passes; see [the gate](../../evals/README.md#the-gate). Until H0b rewrites the contract's eval rule, read that rule as covering what an agent is given: the exception for a graded hook and its imports is this amendment's.

Amended 2026-12-07, M4 slice H0b, on the maintainer's decision of 2026-11-26 that one arm is re-recorded alone, and his answers to Q6 and Q108, all in M4's plan:

- **The eval hash splits.** One hash covers what the arms share: the case, its hidden test, the scaffold and the harness. Each arm has its own, over the files it is given; the playbook is in the guided arm's. When only one arm's files change, that arm alone is recorded again, and the other arms' runs stand, as long as their milestone is still being built. When a shared file changes, every arm is.
- **Arms are compared only like with like.** Every run names its model and the agent tool's version, and every arm the milestone it was recorded in. Every arm is recorded again when the runs' models differ, when the model is not the one the manifest's `eval_record` entry names, or when the arms' milestones differ. A tool version that differs between arms is a warning.
- **`run.py` writes the grader hash** into each record, so the sentence above that every new recording needs the stamp no longer holds.
- **A baseline has two arms,** bare and two-line, and a path named by its milestone, `evals/runs/<case>/baseline/M<n>/record.json`. The `proof` check reads the milestone being built at the commit that added a record. With one path per case, a later milestone's baseline would have overwritten the older one and kept its date. Every run now belongs to a batch, so the command in the amendment of 2026-11-21 also takes `--batch` and `--count`, as [the eval page](../../evals/README.md#a-batch) says.
- **The marks stay where they belong.** `eval_record` gates a page marked proven anywhere under `docs/`, not only in `docs/playbooks/`. `proof` fails a proof key in the front matter of a page whose kind carries none.
- **The contract's eval rule now says both halves:** a change the eval covers reaches main only with its eval run, and a change to grading files alone only with a re-grade that changes no grade. `grade.py` itself stays the exception above, and the rule names it. H0a's last sentence, on how to read the rule until then, no longer holds.

## What it gave up

- **A reader must look at the mark.** An unproven page reads like any other. The README's table lists every page's state, and the check holds the table to the pages.
- **The gate on proven pages got stricter, and costlier.** Each proven playbook must now beat two lines on its own cases, not pooled with others, and keep near its past.
- **The approvals are self-attested.** The check reads an `Approved by` line; it cannot tell who wrote it.

## Rejected

- **Gating every procedure on an eval now.** Cases would come from guesses, not real work, and the gate would measure the guesses.
- **A label in the purpose line.** It would be guidance an agent reads, inside the hash, so marking a page proven would stale its own record.
- **Comparing with the previous record only.** Slips of 3 could add up: 45, 42, 39 would each pass. The anchor stops that.

## Rules

| Rule | Enforced by |
|---|---|
| Every playbook and how-to carries `proof`, and an unproven one names `prove-by`. | `page_kinds#a playbook without proof fails`, `proof#an unproven page with no prove-by fails` |
| An unproven page fails once its `prove-by` milestone is signed off. | `proof#an unproven page whose prove-by milestone is signed off fails` |
| A milestone leaves `building` in the commit that signs its record off. | `proof#a building entry whose milestone record is signed off fails` |
| Anchor and demotion lines count only in an approved or done plan whose milestone is being built. | `proof#an approved anchor change in an abandoned plan whose milestone is being built fails`, `proof#an approved anchor change in a plan whose milestone is not being built fails`, `proof#an approved anchor change in a done plan whose milestone is still being built passes` |
| `prove-by` moves later only with a failed attempt on record for the milestone it leaves. | `proof#prove-by moved later with no failed attempt fails` |
| A proven page names a real-run record and passes its eval, held to its previous record and its anchor. | `proof#a proven page whose evidence is only eval records fails`, `eval_record#4 runs below the anchor fails, though the previous record is matched` |
| An anchor changes, and a proven page is demoted, only with an approved change entry. | `proof#an anchor changed without an approved change fails`, `proof#a proven page marked unproven again fails without an approved change` |
| A change to a graded hook or its imports alone passes only once a re-grade that changes no grade stamps the record; a change to `grade.py` itself is not stamped onto runs graded before it; a record with no grader hash fails. | `eval_record#after the stamp, an edit to a module the graded hook imports passes, with runs the base holds unchanged`, `eval_record#an edit to grade.py is not stamped onto runs the base holds unchanged`, `eval_record#a record with no grader hash fails` |
| When only what one arm is given changes, that arm alone is recorded again; a shared file, the model or differing milestones ask for every arm. | `eval_record#once the guided arm alone is recorded again on the same model, an edited playbook passes beside the other arms' old runs`, `eval_record#when a shared file and one arm's file both changed, every arm is asked for`, `eval_record#arms that ran on different models fail`, `eval_record#when the guided arm alone was recorded again in a later milestone, every arm is asked for` |
| A page or section marked proven anywhere under `docs/` needs a passing case. | `eval_record#a page marked proven outside the playbooks folder needs a case too`, `eval_record#so does a section marked proven there` |
| Only a playbook or a how-to carries a proof key in its front matter. | `proof#a proof key on a page whose kind carries none fails` |
| A commit that changes an anchor reaches main through a pull request. | `direct_push#a doc commit that changes a proof anchor fails` |
| The README's table matches the pages. | `proof#a README row that disagrees with the page fails` |
