---
kind: decision
status: accepted
date: 2026-11-28
deciders: the maintainer, through M4's approved plan
last-reviewed: 2026-11-28
---

# 0022: The shell guards refuse a command whose deciding word is not literal

**In short:** the shell parser marks each word literal or not, and every shell guard but `no_stage_all` refuses a command when a word that decides what runs, or what it acts on, is not literal; `no_discard` and `push_lease` refuse it only while another live session holds the lease, as they judge everything. That one rule, in `wslib/shell.py`, replaces the refusals M3 added to each guard's own file. A program the parser does not read is read as one that may run its words. The README's Limits name what the rule does not reach.

## Context

The shell guards judge a command line by the words the parser reads. The shell runs the words it expands, and the two can differ: `{git,} push --force origin main` runs git, `g(i)t` is git to zsh, and `flock /tmp/l -c '...'` runs its quoted text. M3 closed each such route as it was found, with a refusal in each guard's own file, and kept the block twice, once for the hook a grader loads alone ([decision 0004](0004-the-hook-contract.md), its amendments of 2026-11-24 and 2026-11-25). Its last re-checks still found lines that got past every guard, and the maintainer sent them to M4 with one instruction: fail closed on any word the parser cannot resolve to a literal, as one rule and not a fix per route. The routes are rows F11 to F19, F28, F30, F31, F33 and F34 of the table "Force-push routes, numbered" in M4's hand-off plan, which stays in this workspace's own plans folder.

## Decision

**Which words are literal.** A word is literal when bash and zsh would both hand the program exactly the text the parser reports. It is not literal when it holds, outside quotes, a variable or a substitution, braces the shell expands (a comma or a range inside, so `HEAD@{1}` and `stash@{0}` stay literal), a glob, zsh's extended glob (`#`, `^`, or `~` inside a word), zsh's `=name`, or a `(` right after a word, which zsh reads as a glob group or a glob qualifier. It is not literal when it holds an ANSI-C escape other than the seven both shells read alike: `\\`, `\'`, `\"`, `\?`, `\n`, `\t` and `\r`. The parser reports it as `Word.literal`, with `Word.why`; `dynamic`, the name the guards already read, now means not literal.

**Which words decide.** A command is unresolved when one of these is not literal. Every shell guard but `no_stage_all` refuses an unresolved command; `no_discard` and `push_lease` do so only while another live session holds the lease, the one condition under which they judge any command, and `git_folder_shell` refuses it at all times.

- the program word, and the words of a wrapper, a runner or a shell before its program;
- for git, the subcommand and its global options, and every argument except a message body and the arguments of a subcommand no guard reads, such as `log`, `diff`, `status`, `add` or `commit`;
- for gh, every argument except a message body and a `--jq` or `--template` value;
- a write's path and an input redirection's path;
- a command nested deeper than the parser unwraps.

A line is unresolved too when it changes what a later word means: an alias, a global alias, a named folder (`hash -d`), a command-hash entry (`hash NAME=PATH`) or a trap, whose text is also read as a command. So is a line the parser cannot read as the shells do: a quote inside `${...}` or `((`, a `((` that may hold a command, an escape such as `\c` that takes the characters after it, or a `(` right after a word anywhere in the line.

**What the parser reads that it did not.** These follow from the rule.

- **A variable the line sets is read with its value**, when every assignment to it before the word runs unconditionally in the same shell, and no command between that assignment and the word can set variables: `read`, `printf -v`, `mapfile`, `declare`, `typeset`, `local`, `export`, `unset`, `getopts`, `eval`, `let`, `source`, a `for` loop over the name, `${NAME:=...}` or a function. An assignment inside `if`, `case`, a loop, a function body, a pipeline, a background job, or after `&&` or `||`, leaves the name unknown for the rest of the line. An unquoted value that bash would split or glob, or any unquoted value once the line sets `IFS`, is not literal, since zsh does neither.
- **The session's temporary folder is known.** `$TMPDIR` is read with the hook's own value, or `/tmp`, and `NAME=$(mktemp ...)` with the folder `mktemp` makes it in, so `D="$TMPDIR/old" && git show HEAD:x.py > "$D/x.py"` names a literal path, which the guards judge as any path.
- **A program the parser does not read may run its words.** A literal word naming a program a guard judges is read as that program's command, so `uv run git push -f origin main` is judged as the push (row F28). A word that may become `git` or `gh` makes the words after it judged as theirs, so `arch $(command -v git) push -f origin main` is (F14). A quoted argument, or an unquoted variable, which zsh does not split, is read as a command line, as `sh -c` text is (F13, F16); a message body is not. In such text, a program word that is not literal refuses the line only when it may expand to a judged program's name, so `curl -s 'https://example.com/v1/jobs?content=true'` passes. Text the line itself pipes or redirects into such a program, an `echo` or `printf` of literal words, a heredoc or a here-string, is read as a command line too. When such a program is fed standard input and one of its words names a judged program, the reading is unresolved, since it may add that input to the words (F34).
- **Lists live in the parser's file.** Programs that never run their words or their input, such as `echo`, `printf`, `grep`, `cat` and `ls`, are not read so (`NEVER_RUN`). Interpreters, such as `python3`, `node`, `awk`, `jq` and `sed`, have their quoted arguments left unread, since those are code in another language (`INTERPRETERS`); what that code runs is the interpreter limit.
- **Program names are matched whatever their case**, the shells, `env` and `printenv` included, since macOS and Windows find a program whatever its case (F15).
- **A runner's own options end at its first operand**, so `watch git push -f origin main` keeps its `-f` (F19); `watch -x` runs its words. `sudo -s` and `-i` join their words into a line, as `eval` does (F17).
- **A shell's or `source`'s script read from standard input**, `/dev/stdin`, `/dev/fd/N` or `-`, is read as the text the line gives it, and a process substitution as its script, `<(...)` or zsh's `=(...)`, as the text its `echo` prints; any other is unresolved (F33).
- **`ws.py with-secrets NAME ... -- PROGRAM` is read as a wrapper** (Q53), so each guard judges PROGRAM, with each NAME set to a value no guard sees.

**The interface.** `shell.unresolved(command)` gives the first reason a line is unresolved, or None. `shell.analyze` puts the same reason on the call it concerns, and adds one call per line-level reason, so a guard that refuses every unresolved call refuses them all. Slices G3, G4 and L3 call these; they change the lists only in `wslib/shell.py`. `no_stage_all` does not take the rule: it only reminds, and it grades the stored eval runs, so it reads the parser's first layer, which this decision leaves as it was.

## What it gave up

- **Some harmless lines are refused.** A revision with `~` or `^` in a deciding word, such as `git reset --soft HEAD~1`, is not literal: quote it. A variable the line does not set in a deciding word, such as `git push origin "$B"` or `echo x > "$OUT"`, is refused: write the value. A quoted argument of a program the parser does not read that may name a judged program is refused, such as `claude -p "..." --allowed-tools "Bash(git diff:*)"`: put the setting in a file. A `trap` is refused. The measure before the merge found no stored eval command that the rule newly refuses, and ten it no longer refuses; the README names each way round.
- **A program not on the parser's lists is read as one that may run its words.** That reads more lines than it must, and the lists need upkeep as agents use new tools.
- **Text the line does not hold is not judged.** A download piped into a program the parser does not read, a script, an interpreter's code and a program's own configuration stay out of reach, as the README's Limits say.

## Options rejected

- **A fix per route, in each guard's file.** M3 did that, and each round of review found more routes; it also kept one block twice.
- **Refusing every line that names a judged program after one the parser does not read.** That was M3's rule. It refused `which git` and `grep -n git notes.txt`, and missed `arch $(command -v git)`. Reading the line as that program's command refuses only a refused command.
- **Every word deciding.** It would refuse `ls *.md` and `git log HEAD~3`, whose words choose nothing a guard judges.
- **Reading every variable as unknown.** It would refuse the temporary-folder idiom agents use to run a file's old version beside the new one, `D="$TMPDIR/old" && mkdir -p "$D" && git show HEAD:src/x.py > "$D/x.py"`, which M4's plan names as one that must pass.
