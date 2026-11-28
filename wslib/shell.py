"""The shell command-line parser every shell hook shares.

It reads a command line; it never runs a shell. Two layers live here.

**The first layer** is the one `no_stage_all` and `no_admin_merge` were built on, moved here unchanged so
their decisions stay as recorded: `flatten`, `segments`, `git_calls`, `calls` and `options`, with `KEYWORDS`,
`WRAPPERS` and `SHELLS`. It follows separators, new lines, subshells, `sh -c`, `eval` and common wrappers, and
skips heredoc bodies and quoted text.

**The one rule** (M4 slice G2, decision 0022) is the second layer's: `unresolved(command, aliases=None,
hosts=("github.com",), tmpdir=None)` gives why the shell may run the command otherwise than any guard can read it,
or None. The parser marks each word literal or not (`Word.literal`, `Word.why`), and a command is unresolved when a
word that decides what runs, or what it acts on, is not literal; when a line changes what a later word means (an
alias, `hash`, a trap); or when the parser cannot read the line as the shells do. Every shell guard but
`no_stage_all` refuses it. Its lists live here: NEVER_RUN, INTERPRETERS, JUDGED, VAR_SETTERS,
GIT_ARGS_READ_BY_NONE, and for the one reading of a variable (a write's path in the temporary folder, Q119)
SHELL_OWN, BUILTINS and NAME_FREE_BUILTINS.

**The second layer** is `analyze(command, aliases=None, hosts=("github.com",), tmpdir=None)`. It parses the line as a shell
does: quotes, escapes, `$(...)` and backticks (also inside double quotes), heredocs, `( )` subshells, `{ }`
groups, `if`/`while`/`for`/`case`, pipelines and `&&`/`||` chains. It returns one dict per simple command found
anywhere in the line, in the order the shell would start them (a substitution before the command that holds it),
so a guard learns everything it decides on without parsing again:

    program         basename of the program word after wrappers and assignments (".exe" dropped); None for a
                    command that is only redirections. A program word that is a variable is kept as written.
    args            the argument words after the program, quotes removed. A variable or substitution keeps its
                    spelling: "$B", "$(git branch --show-current)", whatever the line set it to (decision 0022).
    dynamic_args    indexes into args of words that are not literal. Message bodies are left out.
    message_args    indexes into args of message bodies: git commit/tag/merge -m -F --message --file, and gh
                    --body --title --body-file (and their kin) on the commands that take a message.
    env             {NAME: value or None}: assignments on the command (X=Y cmd, env X=Y cmd, sudo X=Y cmd) and
                    from an earlier export or assignment in the same shell. None means unset (env -u, unset).
    env_dynamic     the names in env whose value holds a variable or substitution.
    env_cleared     True under env -i.
    wrappers        how the command was reached, outermost first: "sudo", "env", "timeout", "xargs",
                    "find -exec", "sh -c", "eval", "git rebase --exec", "ws.py with-secrets", ... A reading of a
                    program the parser does not read is labelled so: "uv may run", "flock text",
                    "script standard input", "`$X` may be git".
    in_substitution True inside $(...), backticks or <(...).
    in_subshell     True inside ( ) or a substitution.
    unresolved      None, or why no guard can know what runs: a word that decides what runs or what it acts on is
                    not literal, text is piped into a shell, or eval / sh -c / env -S runs text that holds a
                    variable. A line-level reason comes as a call of its own, with program None.
    runtime_args    None, "xargs" or "find -exec": arguments are supplied at run time.
    cwd             the folder the command runs in, relative to the session's folder ("." when unchanged), or
                    None when it cannot be known.
    cwd_unresolved  why cwd is None.
    cd_folders      when cwd is None, the folder each cd or pushd earlier in this shell named, as written, so a
                    guard can tell where a relative write after a cd the parser cannot follow may land; [] when
                    cwd is known.
    writes          [{"path", "dynamic", "via"}]: >, >>, >|, &>, <>, tee, cp (target), mv (source and target),
                    sed -i, dd of=, rm, unlink, rmdir, shred, ln, truncate, install, rsync, touch,
                    git config --file, the operands of git mv, rm, checkout and restore (after any -C folder;
                    a checkout's branch too, since the words cannot tell it from a path), and find -delete, whose
                    path is each folder it starts from ("." when it names none), since the files it removes are
                    known only when it runs. A redirection's or a writer's path that holds a variable is given
                    with its value, and dynamic False, only when decision 0022's one reading of a variable
                    allows it: a path in the session's temporary folder or a mktemp folder (Word.tmp).
    config_writes   [{"key", "value", "op", "via", "guarded"}]: git config written by git -c, git config,
                    GIT_CONFIG_COUNT/KEY_n/VALUE_n or GIT_CONFIG_PARAMETERS. key is None when unknowable.
                    guarded is True for remote.*, url.*, push.*, branch.*.pushRemote, branch.*.merge,
                    remote.pushDefault, include.*, includeIf.*, alias.*, core.worktree and core.sshCommand,
                    and for any key that cannot be known (guarded_key). A persistent `git config` write is also
                    guarded for the keys in PERSISTENT_GUARDED, such as core.hooksPath, and a rename or
                    removal of a section is guarded when the section, or the new name, holds such a key
                    (guarded_section). A rename's write also gives "new_key", the new name, None when it
                    cannot be read.
    config_env      the config-affecting variables set on it: HOME, XDG_CONFIG_HOME, GIT_CONFIG_GLOBAL,
                    GIT_CONFIG_SYSTEM, GIT_CONFIG_NOSYSTEM (HOME too under env -i).
    reads           [{"path", "dynamic", "via"}]: the command's input redirections, < and <>, as writes are given,
                    inside substitutions, eval and a shell's -c text in every flag form too.
    ssh_env         GIT_SSH and GIT_SSH_COMMAND, when set.
    git             None, or the git facts below.
    gh              None, or the gh facts below.

`git` holds:

    subcommand      after global options and alias expansion; None for `git --version`. Kept as written when
                    it is a variable.
    args            the words after the subcommand (after alias expansion).
    builtin         whether the subcommand is one of git's own commands.
    alias           None, or {"name", "expansion", "source": "-c" | "config"}.
    unresolved      None, or why the subcommand is unknown: a variable, a "!" shell alias, an alias that sets
                    the environment, or (only when `aliases` is given) a name that is neither built in nor an
                    alias. With aliases=None such a name is reported with builtin False and nothing more.
    globals         the global option words before the subcommand.
    config          [{"key", "value", "dynamic"}] from -c, --config-env and GIT_CONFIG_* values, in order.
    folder          the folder the call acts on: --git-dir/GIT_DIR if given, else --work-tree/GIT_WORK_TREE,
                    else the working folder after a leading cd/pushd, env -C and every -C (repeated -C
                    compose). None when unresolved.
    folder_unresolved  why folder is None: a variable in one of those, a cd that is not the leading command,
                    a cd inside a subshell, core.worktree (by -c, GIT_CONFIG_* or an earlier git config),
                    GIT_INDEX_FILE or GIT_COMMON_DIR.
    cwd, git_dir, work_tree   the pieces folder is made from (None when not given).
    action          the second word of stash, worktree, remote, config (new syntax), submodule, notes, ...
    discard         canonical names of the forms that drop work: "switch --force", "checkout --force",
                    "read-tree --reset -u", "reset --hard", "reset --keep", "reset --merge", "autostash",
                    "stash drop", "stash pop", "stash clear", "worktree remove", "worktree remove --force",
                    "worktree prune", "clean --force", "whole-tree checkout" and "whole-tree restore" (a pathspec
                    of ".", ":/", "*" or only "." and "..", or --pathspec-from-file; a restore of --staged alone
                    is not one), "stash write" (push, save, store and a plain stash), "rebase" and
                    "cherry-pick".
    pull_rebase     True for a pull that rebases (-r, --rebase, -c pull.rebase).
    tracking        True for -t/--track, -u/--set-upstream(-to), push -u.
    remote          None, or {"action", "name", "url", "push", "dynamic"} for git remote add / set-url / ...
    push            None, or {"remote", "remote_dynamic", "refspecs": [{"text", "src", "dst", "force",
                    "delete", "glob", "dynamic"}], "force", "force_with_lease": [values], "force_if_includes",
                    "mirror", "all", "branches", "delete", "prune", "tags", "follow_tags", "set_upstream",
                    "dry_run", "unknown_options"}.

`gh` holds:

    path            the subcommand path: ["pr", "merge"], ["api"], ["repo", "set-default"].
    args            the words after the path.
    repo            {"text", "host", "owner", "name", "dynamic", "source": "-R" | "--repo" | "GH_REPO"} or None.
    repo_argument   the repository a `gh repo view|edit|delete|...` names as its first operand, parsed alike.
    target_urls     [{"host", "owner", "name"}] for operands that are GitHub URLs.
    host            the host from --hostname, the repository, an api URL or GH_HOST; None means github.com.
    unresolved      None, or why the target is unknown: a host that is not in `hosts`, a host or subcommand
                    that is a variable.
    api             None, or {"endpoint", "path", "dynamic", "graphql", "method", "effective_method",
                    "fields": [{"flag", "key", "value", "raw", "file", "dynamic"}], "input", "headers",
                    "owner", "repo", "placeholders"} for gh api. graphql is True for graphql, /graphql, an
                    absolute URL to it, and each with a query string. "file" is the path a -F key=@path reads.

What it cannot see, the hooks' pages say: a script, an interpreter, a shell alias or function defined elsewhere,
a gh alias, PowerShell.
"""
import os
import posixpath
import re
import shlex

# ---------------------------------------------------------------------------------------------------------------
# The first layer: moved from parts/no_stage_all.py and parts/no_admin_merge.py without a change in behaviour.
# ---------------------------------------------------------------------------------------------------------------

KEYWORDS = {"if", "then", "else", "elif", "do", "while", "until", "!", "{", "}", "fi", "done"}
WRAPPERS = {"sudo", "command", "env", "exec", "time", "nohup", "timeout", "nice", "xargs", "builtin"}
SHELLS = {"sh", "bash", "zsh", "dash", "ksh"}
OPTIONS_WITH_A_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}
# Options that take a value, so the value is not read as a flag or a pathspec: -m"add a test" holds no -a.
SHORT_VALUES = {"commit": "mFCct"}
LONG_VALUES = {"commit": ("--message", "--file", "--reuse-message", "--reedit-message", "--template", "--author",
                          "--date", "--cleanup", "--fixup", "--squash", "--trailer", "--pathspec-from-file"),
               "add": ("--chmod", "--pathspec-from-file")}


def long_option(argument, option):
    """True when argument is --option or an unambiguous-looking abbreviation of it, as git accepts."""
    return len(argument) >= 4 and argument.startswith("--") and option.startswith(argument.split("=")[0])


HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_]\w*)\1")


def flatten(command):
    """Drop heredoc bodies, and turn each new line outside quotes into a command separator."""
    kept, waiting = [], []
    for line in command.replace("\\\n", " ").split("\n"):
        if waiting:
            if line.strip() == waiting[0]:
                waiting.pop(0)
            continue
        waiting = [match.group(2) for match in HEREDOC.finditer(line)]
        kept.append(line)
    out, quote, escaped = [], None, False
    for char in "\n".join(kept):
        if escaped:
            escaped = False
        elif char == "\\" and quote != "'":
            escaped = True
        elif quote:
            if char == quote:
                quote = None
        elif char in "'\"":
            quote = char
        elif char == "\n":
            char = " ; "
        out.append(char)
    return "".join(out)


def segments(command):
    """Yield the word list of each simple command in a command line."""
    for line in [flatten(command)]:
        try:
            lexer = shlex.shlex(line, posix=True, punctuation_chars=True)
            lexer.whitespace_split = True
            tokens = list(lexer)
        except ValueError:
            tokens = line.split()
        words = []
        for token in tokens + [";"]:
            if token and set(token) <= set("&|;()"):
                if words:
                    yield words
                words = []
            else:
                words.append(token)


def _unwrap(words, program):
    """Drop keywords, wrappers, assignments and a wrapper's options in front of a command, as the first layer does."""
    wrapped = False
    while words and (words[0] in KEYWORDS or words[0] in WRAPPERS or re.match(r"^\w+=", words[0])
                     or (len(words) > 1 and words[0].startswith("-")) or re.match(r"^\d+(\.\d+)?[smhd]?$", words[0])):
        wrapped = wrapped or words[0] in WRAPPERS
        words = words[1:]
    # A wrapper's own options may take values (sudo -u me git ...): look past them for the program.
    if wrapped and words and program in words and words[0].rsplit("/", 1)[-1] not in SHELLS:
        words = words[words.index(program):]
    return words


def calls(command, program, depth=0):
    """Yield the arguments of each call of `program` in a shell command line."""
    for words in segments(command):
        words = _unwrap(words, program)
        if not words:
            continue
        name = words[0].rsplit("/", 1)[-1]
        if name == "eval" and depth < 3:
            yield from calls(" ".join(words[1:]), program, depth + 1)
        elif name in SHELLS and depth < 3:
            flags = [i for i, w in enumerate(words) if re.match(r"^-[A-Za-z]*c$", w)]
            if flags and len(words) > flags[0] + 1:
                yield from calls(words[flags[0] + 1], program, depth + 1)
        elif name in (program, program + ".exe"):
            yield words[1:]


def git_calls(command, depth=0):
    """Yield (subcommand, arguments) for each git call in a shell command line."""
    for words in segments(command):
        # git has to be the command, not a word in its arguments: `echo git add -A` stages nothing.
        words = _unwrap(words, "git")
        if not words:
            continue
        program = words[0].rsplit("/", 1)[-1]
        if program == "eval" and depth < 3:
            yield from git_calls(" ".join(words[1:]), depth + 1)
        elif program in SHELLS and depth < 3:
            flags = [i for i, w in enumerate(words) if re.match(r"^-[A-Za-z]*c$", w)]
            if flags and len(words) > flags[0] + 1:
                yield from git_calls(words[flags[0] + 1], depth + 1)
        elif program == "git":
            rest = words[1:]
            while rest and rest[0].startswith("-"):
                rest = rest[2:] if rest[0] in OPTIONS_WITH_A_VALUE else rest[1:]
            if rest:
                yield rest[0], rest[1:]


def options(subcommand, arguments):
    """(short flags, long options, pathspecs) of one git call, with each option's value set aside."""
    takes, long_values = SHORT_VALUES.get(subcommand, ""), LONG_VALUES.get(subcommand, ())
    short, longs, specs, rest = set(), [], [], list(arguments)
    while rest:
        argument = rest.pop(0)
        if argument == "--":
            specs += rest
            break
        if not argument.startswith("-") or argument == "-":
            specs.append(argument)
        elif argument.startswith("--"):
            longs.append(argument)
            if "=" not in argument and any(long_option(argument, option) for option in long_values) and rest:
                rest.pop(0)
        else:
            for position, flag in enumerate(argument[1:]):
                short.add(flag)
                if flag in takes:
                    if position == len(argument) - 2 and rest:   # the value is the next word, not attached
                        rest.pop(0)
                    break
    return short, longs, specs


# ---------------------------------------------------------------------------------------------------------------
# The second layer: a shell parser, and the facts each command carries.
# ---------------------------------------------------------------------------------------------------------------

MAX_DEPTH = 8

GIT_BUILTINS = frozenset("""
add am annotate apply archimport archive backfill bisect blame branch bugreport bundle cat-file check-attr
check-ignore check-mailmap check-ref-format checkout checkout-index cherry cherry-pick citool clean clone column
commit commit-graph commit-tree config count-objects credential credential-cache credential-cache--daemon
credential-store cvsexportcommit cvsimport cvsserver daemon describe diagnose diff diff-files diff-index diff-pairs
diff-tree difftool fast-export fast-import fetch fetch-pack filter-branch fmt-merge-msg for-each-ref for-each-repo
format-patch fsck fsck-objects fsmonitor--daemon gc get-tar-commit-id grep gui gui--askpass hash-object help hook
http-backend http-fetch http-push imap-send index-pack init init-db instaweb interpret-trailers last-modified log
ls-files ls-remote ls-tree mailinfo mailsplit maintenance merge merge-base merge-file merge-index merge-octopus
merge-one-file merge-ours merge-recursive merge-recursive-ours merge-recursive-theirs merge-resolve merge-subtree
merge-tree mergetool mktag mktree multi-pack-index mv name-rev notes p4 pack-objects pack-redundant pack-refs
patch-id pickaxe prune prune-packed pull push quiltimport range-diff read-tree rebase receive-pack reflog refs
remote remote-ext remote-fd remote-ftp remote-ftps remote-http remote-https repack replace replay repo
request-pull rerere reset restore rev-list rev-parse revert rm send-email send-pack sh-i18n--envsubst shell
shortlog show show-branch show-index show-ref sparse-checkout stage stash status stripspace submodule
submodule--helper svn switch symbolic-ref tag unpack-file unpack-objects update-index update-ref
update-server-info upload-archive upload-archive--writer upload-pack var verify-commit verify-pack verify-tag
version web--browse whatchanged worktree write-tree
""".split())

SHELL_PROGRAMS = SHELLS | {"ash", "mksh", "fish"}
CONFIG_ENV = ("HOME", "XDG_CONFIG_HOME", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM")
SSH_ENV = ("GIT_SSH", "GIT_SSH_COMMAND")
FOLDER_BREAKERS = ("GIT_INDEX_FILE", "GIT_COMMON_DIR")
SKIPPED_KEYWORDS = {"!", "{", "}", "then", "else", "elif", "do", "done", "fi", "esac", "if", "while", "until",
                    "coproc", "time"}

# Wrappers that run the rest of their words as a command: (short options that take a value, long ones that do).
WRAPPER_OPTIONS = {
    "sudo": ("uUghpCDrtTR", ("user", "group", "host", "prompt", "close-from", "chdir", "role", "type", "other-user",
                             "command-timeout", "chroot")),
    "doas": ("uC", ()),
    "env": ("uCSP", ("unset", "chdir", "split-string", "block-signal", "default-signal", "ignore-signal")),
    "command": ("", ()),
    "builtin": ("", ()),
    "exec": ("a", ()),
    "time": ("of", ("output", "format")),
    "nohup": ("", ()),
    "timeout": ("sk", ("signal", "kill-after")),
    "nice": ("n", ("adjustment",)),
    "stdbuf": ("ioe", ("input", "output", "error")),
    "ionice": ("cnp", ("class", "classdata", "pid")),
    "setsid": ("", ()),
    "chronic": ("", ()),
    "unbuffer": ("", ()),
    "nocorrect": ("", ()),
    "noglob": ("", ()),
    "caffeinate": ("wt", ()),
    "xargs": ("adEIJLnPRS", ("arg-file", "delimiter", "eof", "replace", "max-lines", "max-args", "max-procs",
                             "max-chars", "process-slot-var")),
}
_ENV_OPTIONS = {"-u": "unset", "--unset": "unset", "-C": "chdir", "--chdir": "chdir", "-S": "split",
                "--split-string": "split"}

# Commands that take a message body, and the options that carry it.
GIT_MESSAGE_OPTIONS = {
    "commit": ("-m", "-F", "--message", "--file"), "tag": ("-m", "-F", "--message", "--file"),
    "merge": ("-m", "-F", "--message", "--file"), "notes": ("-m", "-F", "--message", "--file"),
    "stash": ("-m", "--message"), "commit-tree": ("-m", "-F"),
}
GH_MESSAGE_PATHS = {("pr", "create"), ("pr", "edit"), ("pr", "comment"), ("pr", "review"), ("pr", "merge"),
                    ("pr", "close"), ("issue", "create"), ("issue", "edit"), ("issue", "comment"),
                    ("issue", "close"), ("release", "create"), ("release", "edit"), ("gist", "create"),
                    ("gist", "edit"), ("repo", "create"), ("repo", "edit")}
GH_MESSAGE_OPTIONS = ("-b", "--body", "-t", "--title", "-F", "--body-file", "--subject", "-n", "--notes",
                      "--notes-file", "-c", "--comment")
GH_GROUPS = {"pr", "issue", "repo", "release", "gist", "run", "workflow", "secret", "variable", "label", "project",
             "codespace", "cs", "cache", "ruleset", "rs", "attestation", "at", "auth", "config", "extension", "ext",
             "extensions", "gpg-key", "ssh-key", "org", "search", "alias", "completion", "preview", "agent-task"}
GH_THIRD_LEVEL = {("repo", "deploy-key"), ("repo", "autolink"), ("repo", "gitignore"), ("repo", "license"),
                  ("codespace", "ports"), ("cs", "ports")}
GH_REPO_OPERAND = {"view", "clone", "edit", "delete", "fork", "archive", "unarchive", "set-default", "sync"}
GH_API_VALUES = ("-X", "--method", "-f", "--raw-field", "-F", "--field", "-H", "--header", "--input", "-q", "--jq",
                 "-t", "--template", "--hostname", "--cache", "-p", "--preview")


# -- the one rule: which words are literal (M4 slice G2; decision 0022) ---------------------------------------------

HIDDEN = "\0"            # a quoted, escaped or expanded piece of a word, in the skeleton _read_word builds
# Braces the shell expands: a comma or a range inside, so HEAD@{1}, stash@{0} and find's {} stay literal.
BRACES = re.compile(r"\{[^{}]*(?:,|\.\.)[^{}]*\}")
GLOB = re.compile(r"[*?]|\[[^\]]+\]")
# zsh's extended glob: x# and x## repeat, ^x negates, x~y excludes. A ~ that starts the word, or follows the = or
# : of an assignment, is the home folder, which the guards place themselves.
EXTENDED = re.compile(r"(?<=.)#|\^|(?<=[^=:])~")
EQUALS = re.compile(r"=[\w./-]")           # zsh's =name: the path of the program called name
ASSIGNMENT = re.compile(r"[A-Za-z_]\w*(?:\[[^\]]*\])?\+?=")
ARRAY_HEAD = re.compile(r"[A-Za-z_]\w*(?:\[[^\]]*\])?\+?=")
# The escapes in $'...' that bash and zsh read alike, as the parser reads them; any other is not literal (Q80).
READ_ESCAPES = frozenset("\\'\"?ntr")
# A subscript holding a substitution: bash runs it wherever it reads the text as a name or a number.
SUBSCRIPT_RUN = re.compile(r"\[[^\]]*(?:\$\(|\$\[|`)")
# Words inside (( )) that may make it a command or hold one (Q74).
ARITH_WORDS = re.compile(r"[\w.'\"]\s+['\"A-Za-z_]|\$\(|`")


def _expands(skeleton, assignment):
    """Why the shell may expand a word whose unquoted characters are `skeleton`, or None. The value of an
    assignment is neither globbed nor brace-expanded, in either shell."""
    text = skeleton
    if assignment:
        text = skeleton[:ASSIGNMENT.match(skeleton).end()] if ASSIGNMENT.match(skeleton) else skeleton
    if BRACES.search(text):
        return "it holds braces the shell expands into several words"
    if GLOB.search(text):
        return "it holds a glob, which the shell expands into the names of files"
    if EXTENDED.search(text):
        return "it holds a character zsh's extended glob expands: #, ^ or ~"
    if EQUALS.match(text):
        return "it starts with =, which zsh expands into a program's path"
    return None


class Word:
    """One shell word: its text with quotes removed, whether it is literal, and the command lists of the
    substitutions inside it.

    literal   the one rule (decision 0022): True when bash and zsh would both hand the program exactly `text`.
    dynamic   the same fact the other way round, under the name the guards have always read: True when the word is
              not literal. It holds, outside quotes, a variable or substitution, braces the shell expands, a glob,
              zsh's extended glob or `=name`, a `(` zsh reads as a glob group or qualifier, or an ANSI-C escape
              the two shells read differently. A variable's value is never read into it: see `tmp` below.
    why       what makes it not literal, as a phrase; None when it is literal.
    segs      its pieces, for reading a variable's value: ("t", text), ("v", name, quoted), ("s", source of a
              $(...)) or ("x",) for anything else the shell expands.
    assigns   the names of each ${NAME=...} or ${NAME:=...} it holds, which set a variable; () when none.
    value     the text with the variables the narrow reading allows replaced by their values, or None
              (_Walker._value); only an assignment's value and a write's path use it.
    tmp       the path a write names, when `value` is a path in the session's temporary folder or a `mktemp`
              result (decision 0022's one reading of a variable); None otherwise. The word stays not literal."""
    __slots__ = ("text", "dynamic", "quoted", "subs", "head", "why", "segs", "assigns", "static", "value", "tmp")

    def __init__(self, text="", dynamic=False, quoted=False, subs=None, head="", why=None, segs=None, assigns=(),
                 static=False):
        self.text, self.dynamic, self.quoted, self.subs, self.head = text, dynamic, quoted, subs or [], head
        self.why = why or ("it holds a variable or substitution" if dynamic else None)
        self.segs, self.assigns = segs, assigns
        self.static = static        # not literal whatever any variable holds: a glob, braces, an escape
        self.value = self.tmp = None

    @property
    def literal(self):
        return not self.dynamic

    @property
    def bare(self):
        """Unquoted and literal: the form a keyword such as `if` or `do` has."""
        return not self.quoted and not self.dynamic

    @property
    def assign(self):
        """(name, value) when the word is NAME=value or NAME+=value as the shell reads an assignment."""
        match = re.match(r"^([A-Za-z_]\w*)\+?=", self.head)
        return (match.group(1), self.text[match.end():]) if match else None

    def __repr__(self):
        return f"Word({self.text!r}{', dynamic' if self.dynamic else ''})"


def _literal(text):
    return Word(text, head=text)


class _Parser:
    """A recursive-descent reader of POSIX shell syntax, enough to find every simple command."""

    OPERATORS = (";;&", "&>>", "<<<", "<<-", ";;", ";&", "&&", "||", "|&", "&>", ">>", ">|", ">&", "<<", "<>",
                 "<&", ";", "&", "|", "(", ")", ">", "<")
    REDIRECTIONS = {"&>>", "<<<", "<<-", "&>", ">>", ">|", ">&", "<<", "<>", "<&", ">", "<"}
    FD = re.compile(r"\d+(?=[<>])|\{[A-Za-z_]\w*\}(?=[<>])")

    def __init__(self, text, position=0, depth=0, found=None, functions=None, marks=None):
        self.s, self.i, self.depth = text, position, depth
        # What the line holds that may set a variable whose name no word shows: "arith" for arithmetic, a
        # subscript or ${NAME:offset}, which bash and zsh read as arithmetic that may assign; "assigns" for an
        # expansion that assigns; "locale" for $"...". Shared by every parser one line makes, as `found` is.
        self.marks = set() if marks is None else marks
        self.pending, self.ahead = [], None
        # Why the line cannot be read as the shells read it, wherever in it the parser met it: shared by every
        # parser one line makes, so the walker sees them all (the one rule's line-level reasons).
        self.found = [] if found is None else found
        self.functions = set() if functions is None else functions   # names the line defines as functions
        self.cond = 0                     # inside if, a loop, case, a function body or a coproc

    def _child(self, text, position=0, depth=None):
        return _Parser(text, position, self.depth + 1 if depth is None else depth, self.found, self.functions,
                       self.marks)

    def _note(self, why):
        if why not in self.found:
            self.found.append(why)

    # -- tokens --------------------------------------------------------------------------------------------------
    def peek(self):
        if self.ahead is None:
            self.ahead = self._lex()
        return self.ahead

    def next(self):
        token = self.peek()
        self.ahead = None
        return token

    def _lex(self):
        s, n = self.s, len(self.s)
        while self.i < n:
            c = s[self.i]
            if c in " \t\r":
                self.i += 1
            elif s.startswith("\\\n", self.i):
                self.i += 2
            elif c == "#":
                end = s.find("\n", self.i)
                self.i = n if end < 0 else end
            else:
                break
        if self.i >= n:
            return ("eof",)
        c = s[self.i]
        if c == "\n":
            self.i += 1
            self._read_heredocs()
            return ("nl",)
        if c in "<>=" and s.startswith("(", self.i + 1):
            return ("word", self._read_word())
        if s.startswith("((", self.i):
            start = self.i
            self.i = self._match_parens(self.i)
            self._arithmetic(s[start:self.i])
            return ("arith",)
        fd_match = self.FD.match(s, self.i)
        start = fd_match.end() if fd_match else self.i
        for op in self.OPERATORS:
            if s.startswith(op, start):
                if fd_match is None and op not in self.REDIRECTIONS:
                    self.i = start + len(op)
                    return ("op", op)
                if op in self.REDIRECTIONS:
                    self.i = start + len(op)
                    return self._redirection(op, fd_match.group(0) if fd_match else None)
                break
        return ("word", self._read_word())

    def _redirection(self, op, fd):
        while self.i < len(self.s) and self.s[self.i] in " \t":
            self.i += 1
        record = {"op": op, "fd": fd, "target": None, "body": None, "body_quoted": False, "body_dynamic": False,
                  "body_subs": []}
        if self.i < len(self.s) and self.s[self.i] not in "\n;&|()<>":
            record["target"] = self._read_word()
            if op in ("<<", "<<-"):
                record["body_quoted"] = record["target"].quoted
                self.pending.append((record["target"].text, record))
        return ("redir", record)

    def _read_heredocs(self):
        s, n = self.s, len(self.s)
        while self.pending:
            delimiter, record = self.pending.pop(0)
            lines = []
            while self.i < n:
                end = s.find("\n", self.i)
                line = s[self.i:] if end < 0 else s[self.i:end]
                self.i = n if end < 0 else end + 1
                if line.strip() == delimiter:
                    break
                lines.append(line)
            record["body"] = "\n".join(lines)
            if not record["body_quoted"]:
                _, record["body_dynamic"], record["body_subs"], _ = self._child(record["body"])._read_double(
                    stop=None)

    def _arithmetic(self, text):
        """Note a (( ... )) or $(( ... )) the parser reads as arithmetic but the shells may not: one that holds a
        quote, which the parser may close otherwise than they do, or one that may hold a command, such as
        ((git push) ), which the shells run as two subshells, or $(( $(git push) )), whose command the parser
        never reads (Q74, Q80)."""
        inner = text[3:-2] if text.startswith("$((") else text[2:-2]
        self.marks.add("arith")
        if "'" in inner or '"' in inner:
            self._note(f"`{text}` holds a quote inside arithmetic, which the parser may close otherwise than the "
                       f"shells do, so it may misread the rest of the line")
        elif not text.endswith("))") or ARITH_WORDS.search(inner):
            self._note(f"`{text}` is read as arithmetic, but the shell may run it as a command, or run the "
                       f"commands inside it, which the parser does not read")

    def _match_parens(self, start):
        """The position after the parenthesis that closes the one at start, skipping quoted text."""
        depth, j, s = 0, start, self.s
        while j < len(s):
            c = s[j]
            if c == "\\":
                j += 2
                continue
            if c in "'\"":
                close = s.find(c, j + 1)
                j = len(s) if close < 0 else close + 1
                continue
            if c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    return j + 1
            j += 1
        return len(s)

    # -- words ---------------------------------------------------------------------------------------------------
    def _read_word(self):
        """One word, with what the one rule needs to know of it (see Word). `skeleton` holds what the shell may
        still expand: each unquoted character as written, and HIDDEN for each quoted, escaped or expanded piece."""
        s, n = self.s, len(self.s)
        out, head, dynamic, quoted, subs, in_head = [], [], False, False, [], True
        skeleton, segs, static, assigns = [], [], None, ()

        def piece(kind, *rest):
            if kind == "t" and segs and segs[-1][0] == "t":
                segs[-1] = ("t", segs[-1][1] + rest[0])
            else:
                segs.append((kind,) + rest)

        if s[self.i] in "<>=" and s.startswith("(", self.i + 1):   # <(...), >(...), zsh's =(...)
            prefix = s[self.i]
            text, more = self._substitution(self.i + 1)
            return Word(prefix + "(" + text + ")", True, False, more, why="it is a process substitution",
                        segs=[("x",)], static=True)
        while self.i < n:
            c = s[self.i]
            if c == "(" and out and not s.startswith("()", self.i) and not (
                    in_head and ARRAY_HEAD.fullmatch("".join(head))):
                # zsh reads a `(` right after a word as a glob group, g(i)t, or a glob qualifier that may run
                # code, x(e:'...':); bash reads g@(i)t as an extended glob. The parser would read a subshell.
                end = self._match_parens(self.i)
                group = s[self.i:end]
                out.append(group)
                skeleton.append(group)
                piece("x")
                static = static or "zsh reads its `(` as a glob group or a glob qualifier, which may run code"
                self._note(f"`{''.join(out)}` holds a `(` right after a word, which zsh reads as a glob group or a "
                           f"glob qualifier that may run code, where the parser reads a subshell")
                self.i, in_head = end, False
                continue
            if c in " \t\r\n;&|()<>":
                break
            if c == "\\":
                if s.startswith("\\\n", self.i):
                    self.i += 2
                    continue
                if self.i + 1 < n:
                    out.append(s[self.i + 1])
                    piece("t", s[self.i + 1])
                skeleton.append(HIDDEN)
                quoted, in_head = True, False
                self.i += 2
            elif c == "'":
                end = s.find("'", self.i + 1)
                end = n if end < 0 else end
                out.append(s[self.i + 1:end])
                piece("t", s[self.i + 1:end])
                skeleton.append(HIDDEN)
                quoted, in_head = True, False
                self.i = end + 1
            elif c == '"':
                self.i += 1
                text, d, more, inner = self._read_double(stop='"')
                out.append(text)
                for seg in inner:
                    piece(*seg)
                skeleton.append(HIDDEN)
                dynamic, quoted, in_head = dynamic or d, True, False
                subs += more
                assigns = assigns + tuple(seg[2] for seg in inner if seg[:2] == ("x", "assigns"))
            elif c == "$" and s.startswith("$'", self.i):
                start = self.i
                self.i += 2
                buffer = []
                while self.i < n and s[self.i] != "'":
                    if s[self.i] == "\\" and self.i + 1 < n:
                        escape = s[self.i + 1]
                        if escape in "cCM":
                            self._note(f"`{s[start:self.i + 2]}` holds the escape `\\{escape}`, which takes the "
                                       f"characters after it in ways the shells do not share, so the parser may "
                                       f"misread the rest of the line")
                        if escape not in READ_ESCAPES:
                            static = static or (f"it holds the escape `\\{escape}` in $'...' quoting, which bash "
                                                f"and zsh read differently")
                        buffer.append({"n": "\n", "t": "\t", "r": "\r"}.get(escape, escape))
                        self.i += 2
                    else:
                        buffer.append(s[self.i])
                        self.i += 1
                self.i += 1
                out.append("".join(buffer))
                piece("t", "".join(buffer))
                skeleton.append(HIDDEN)
                quoted, in_head = True, False
            elif c == "$" and s.startswith('$"', self.i):
                self.marks.add("locale")
                self.i += 2
                text, d, more, inner = self._read_double(stop='"')
                out.append(text)
                for seg in inner:
                    piece(*seg)
                skeleton.append(HIDDEN)
                dynamic, quoted, in_head = dynamic or d, True, False
                subs += more
            elif c == "$":
                text, d, more, seg = self._dollar()
                out.append(text)
                if d:
                    piece(*(seg[:2] + (False,) if seg[0] == "v" else seg))
                    skeleton.append(HIDDEN)
                    assigns = assigns + ((seg[2],) if seg[:2] == ("x", "assigns") else ())
                else:
                    piece("t", text)
                    skeleton.append(text)
                dynamic, subs = dynamic or d, subs + more
                in_head = in_head and not d
            elif c == "`":
                text, more = self._backtick()
                out.append(text)
                piece("x")
                skeleton.append(HIDDEN)
                dynamic, in_head, subs = True, False, subs + more
            else:
                out.append(c)
                piece("t", c)
                skeleton.append(c)
                if in_head:
                    head.append(c)
                self.i += 1
        text, head_text = "".join(out), "".join(head)
        if quoted and SUBSCRIPT_RUN.search("".join(seg[1] for seg in segs if seg[0] == "t")):
            # bash reads a[...] in arithmetic, [[ -eq ]], ${a[x]}, declare -i, read, printf -v, unset or test -v,
            # and runs a substitution inside the subscript, from text no quote stopped.
            self._note(f"`{text}` holds a subscript with a substitution in it, which bash runs when it reads the "
                       f"text as an arithmetic or a variable's name")
        static = static or _expands("".join(skeleton), bool(ASSIGNMENT.match(head_text)))
        why = static or ("it holds a variable or substitution" if dynamic else None)
        return Word(text, bool(why), quoted, subs, head_text, why, segs, assigns, bool(static))

    def _read_double(self, stop):
        """Read double-quoted text up to stop (None: the end). Returns (text, dynamic, substitutions, segs), segs
        as Word gives them, each variable marked quoted."""
        s, n = self.s, len(self.s)
        out, dynamic, subs, segs = [], False, [], []

        def piece(seg):
            if seg[0] == "t" and segs and segs[-1][0] == "t":
                segs[-1] = ("t", segs[-1][1] + seg[1])
            else:
                segs.append(seg)

        while self.i < n:
            c = s[self.i]
            if stop and c == stop:
                self.i += 1
                break
            if c == "\\" and self.i + 1 < n:
                following = s[self.i + 1]
                if following == "\n":
                    pass
                elif following in '$`"\\':
                    out.append(following)
                    piece(("t", following))
                else:
                    out.append("\\" + following)
                    piece(("t", "\\" + following))
                self.i += 2
            elif c == "$":
                text, d, more, seg = self._dollar()
                out.append(text)
                piece((seg[0], seg[1], True) if seg[0] == "v" else seg if d else ("t", text))
                dynamic, subs = dynamic or d, subs + more
            elif c == "`":
                text, more = self._backtick()
                out.append(text)
                piece(("x",))
                dynamic, subs = True, subs + more
            else:
                out.append(c)
                piece(("t", c))
                self.i += 1
        return "".join(out), dynamic, subs, segs

    def _dollar(self):
        """One $ expansion. Returns (source, dynamic, substitutions, seg): seg is ("v", NAME) for $NAME or
        ${NAME}, ("s", inner text) for $(...), ("x", "assigns") for ${NAME=...} or ${NAME:=...}, and ("x",) for
        any other."""
        s, n, start = self.s, len(self.s), self.i
        if s.startswith("$((", start):
            self.i = self._match_parens(start + 1)
            self._arithmetic(s[start:self.i])
            return s[start:self.i], True, [], ("x",)
        if s.startswith("$(", start):
            text, subs = self._substitution(start + 1)
            return "$(" + text + ")", True, subs, ("s", text)
        if s.startswith("${", start):
            j, depth, subs = start + 2, 1, []
            while j < n and depth:
                c = s[j]
                if c == "\\":
                    j += 2
                    continue
                if c in "'\"":
                    # bash and zsh close a quote inside ${...} by rules of their own, which differ from each
                    # other's and from this scan's (Q80), so the rest of the line may be read otherwise.
                    self._note(f"`{s[start:j + 1]}...` holds a quote inside ${{...}}, which the parser may close "
                               f"otherwise than the shells do, so it may misread the rest of the line")
                    close = s.find(c, j + 1)
                    j = n if close < 0 else close + 1
                    continue
                if s.startswith("$(", j) and not s.startswith("$((", j):
                    saved = self.i
                    _, more = self._substitution(j + 1)
                    subs += more
                    j, self.i = self.i, saved
                    continue
                if s.startswith("${", j):
                    depth, j = depth + 1, j + 2
                    continue
                if c == "}":
                    depth -= 1
                j += 1
            self.i = j
            source = s[start:j]
            if re.search(r"\[|:(?![-=?+])", source[2:]):
                self.marks.add("arith")
            if "=" in source:
                self.marks.add("assigns")
            if re.match(r"\$\{\([^)]*e", source):
                self._note(f"`{source}` holds zsh's (e) flag, which runs the value's substitutions as commands")
            name = re.fullmatch(r"\$\{([A-Za-z_]\w*)\}", source)
            if name:
                return source, True, subs, ("v", name.group(1))
            match = re.match(r"\$\{([A-Za-z_]\w*):?=", source)
            if match:
                return source, True, subs, ("x", "assigns", match.group(1))
            return source, True, subs, ("x",)
        flags = re.compile(r"[=+~^]+[A-Za-z_]\w*").match(s, start + 1)
        if flags:
            # zsh reads $=NAME, $+NAME, $~NAME and $^NAME as expansions of NAME (split, set or not, glob, rc-expand);
            # bash reads the $ as text. Either way the word is not literal.
            self.i = flags.end()
            return s[start:self.i], True, [], ("x",)
        match = re.compile(r"[A-Za-z_]\w*|[0-9]|[@*#?$!\-]").match(s, start + 1)
        if match:
            self.i = match.end()
            if s.startswith("[", self.i):
                self.marks.add("arith")          # zsh's $NAME[...] subscript
            name = match.group(0)
            return s[start:self.i], True, [], ("v", name) if re.fullmatch(r"[A-Za-z_]\w*|\$", name) else ("x",)
        if s.startswith("[", start + 1):
            self.marks.add("arith")              # $[...], arithmetic
        self.i += 1
        return "$", False, [], ("t", "$")

    def _substitution(self, open_paren):
        """Parse the command list inside the parentheses that open at open_paren. Returns (source, [list])."""
        inner = self._child(self.s, open_paren + 1)
        commands = inner.parse_list(stops={")"})
        if inner.peek() == ("op", ")"):
            inner.next()
            end = inner.i
            self.i = end
            return self.s[open_paren + 1:end - 1], [commands]
        self.i = len(self.s)
        return self.s[open_paren + 1:], [commands]

    def _backtick(self):
        s, n = self.s, len(self.s)
        j, inner = self.i + 1, []
        while j < n and s[j] != "`":
            if s[j] == "\\" and j + 1 < n and s[j + 1] in "`\\$":
                inner.append(s[j + 1])
                j += 2
            else:
                inner.append(s[j])
                j += 1
        source = s[self.i:j + 1]
        self.i = j + 1
        return source, [self._child("".join(inner)).parse_list()]

    # -- grammar -------------------------------------------------------------------------------------------------
    def parse_list(self, stops=(), stop_words=()):
        items = []
        while True:
            token = self.peek()
            if token[0] == "eof" or (token[0] == "op" and token[1] in stops):
                break
            if token[0] == "nl":
                self.next()
                continue
            if token[0] == "op" and token[1] not in ("(",):
                self.next()                       # a stray operator: skip it
                continue
            if token[0] == "word" and token[1].bare and token[1].text in stop_words:
                break
            chain = self.parse_and_or(stop_words)
            separator = None
            token = self.peek()
            if token[0] == "op" and token[1] in (";", "&"):
                separator = token[1]
                self.next()
            elif token[0] == "nl":
                separator = "\n"
                self.next()
            items.append((chain, separator))
        return items

    def parse_and_or(self, stop_words=()):
        pipelines, ops = [self.parse_pipeline(stop_words)], []
        while self.peek()[0] == "op" and self.peek()[1] in ("&&", "||"):
            ops.append(self.next()[1])
            self._skip_newlines()
            pipelines.append(self.parse_pipeline(stop_words))
        return pipelines, ops

    def parse_pipeline(self, stop_words=()):
        commands = [self.parse_command(stop_words)]
        while self.peek()[0] == "op" and self.peek()[1] in ("|", "|&"):
            self.next()
            self._skip_newlines()
            commands.append(self.parse_command(stop_words))
        return commands

    def _skip_newlines(self):
        while self.peek()[0] == "nl":
            self.next()

    def _redirections(self):
        records = []
        while self.peek()[0] == "redir":
            records.append(self.next()[1])
        return records

    def parse_command(self, stop_words=()):
        token = self.peek()
        if token == ("op", "("):
            self.next()
            body = self.parse_list(stops={")"})
            if self.peek() == ("op", ")"):
                self.next()
            return ("subshell", body, self._redirections())
        if token[0] == "arith":
            self.next()
            return _node(self.cond > 0, "simple", [], self._redirections())
        words, records = [], []
        while True:
            token = self.peek()
            if token[0] == "word":
                word = token[1]
                if not words and word.bare and word.text in stop_words:
                    break
                if not words and word.bare and word.text == "{":
                    self.next()                                  # { ...; }: a group, run in this shell
                    body = self.parse_list(stop_words={"}"})
                    if self.peek()[0] == "word" and self.peek()[1].bare and self.peek()[1].text == "}":
                        self.next()
                    return _node(self.cond > 0, "brace", body, self._redirections())
                if not words and word.bare and word.text == "coproc":
                    self.next()                                  # coproc runs its command in the background
                    self.cond += 1
                    try:
                        return self.parse_command(stop_words)
                    finally:
                        self.cond -= 1
                if not words and word.bare and word.text in SKIPPED_KEYWORDS:
                    self.next()
                    self._keyword(word.text)
                    if word.text == "time" and self.peek()[0] == "word" and self.peek()[1].text == "-p":
                        self.next()
                    continue
                if not words and word.bare and word.text == "function":
                    self.next()
                    fname = self.next()[1].text if self.peek()[0] == "word" else ""
                    self.functions.add(fname)
                    if self.peek() == ("op", "("):
                        self.next()
                        if self.peek() == ("op", ")"):
                            self.next()
                    self._skip_newlines()
                    return self._function_body(stop_words, fname)
                if not words and word.bare and word.text in ("for", "select"):
                    self.cond += 1                       # its done ends it
                    return _node(True, "keyword", self._words_until({"do"}), [])
                if not words and word.bare and word.text == "case":
                    return self._case()
                if not words and word.bare and word.text == "[[":
                    return _node(self.cond > 0, "keyword", self._words_until({"]]"}, redirections_are_words=True),
                                 [])
                self.next()
                words.append(word)
                if word.assign and word.assign[1] == "" and not word.quoted and self.peek() == ("op", "("):
                    self.next()                                  # NAME=( ... ): an array
                    while self.peek()[0] in ("word", "nl"):
                        token = self.next()
                        if token[0] == "word":
                            word.subs += token[1].subs
                            word.dynamic = word.dynamic or token[1].dynamic
                    if self.peek() == ("op", ")"):
                        self.next()
                elif len(words) == 1 and self.peek() == ("op", "("):
                    self.next()                                  # name() { ...; }: a function definition
                    if self.peek() == ("op", ")"):
                        self.next()
                    self.functions.add(word.text)
                    self._skip_newlines()
                    return self._function_body(stop_words, word.text)
            elif token[0] == "redir":
                records.append(self.next()[1])
            else:
                break
        return _node(self.cond > 0, "simple", words, records)

    def _keyword(self, text):
        """Keep count of the compound commands the line is inside, which the walk does not see: the parser flattens
        if, while, until and a loop's do ... done into the list around them."""
        if text in ("if", "while", "until"):
            self.cond += 1
        elif text in ("fi", "done"):
            self.cond = max(0, self.cond - 1)

    def _function_body(self, stop_words, name):
        """A function's body runs only when it is called, so every command in it is conditional."""
        self.cond += 1
        try:
            return _node(True, "function", name, self.parse_command(stop_words))
        finally:
            self.cond -= 1

    def _words_until(self, ends, redirections_are_words=False):
        words = [self.next()[1]]
        while True:
            token = self.peek()
            if token[0] == "word":
                self.next()
                words.append(token[1])
                if token[1].bare and token[1].text in ends:
                    break
            elif token[0] == "redir" and redirections_are_words:
                record = self.next()[1]
                if record["target"] is not None:
                    words.append(record["target"])
            else:
                break
        return words

    def _case(self):
        self.cond += 1
        try:
            return self._case_body()
        finally:
            self.cond -= 1

    def _case_body(self):
        words = [self.next()[1]]
        while self.peek()[0] == "word":
            word = self.next()[1]
            words.append(word)
            if word.bare and word.text == "in":
                break
        bodies = []
        while True:
            self._skip_newlines()
            token = self.peek()
            if token[0] == "eof":
                break
            if token[0] == "word" and token[1].bare and token[1].text == "esac":
                self.next()
                break
            if token == ("op", "("):
                self.next()
            while True:
                token = self.peek()
                if token[0] == "word":
                    words.append(self.next()[1])
                elif token == ("op", "|"):
                    self.next()
                elif token == ("op", ")"):
                    self.next()
                    break
                else:
                    break
            if self.peek()[0] == "eof":
                break
            bodies.append(self.parse_list(stops={";;", ";&", ";;&"}, stop_words={"esac"}))
            if self.peek()[0] == "op" and self.peek()[1] in (";;", ";&", ";;&"):
                self.next()
        return ("group", bodies, words, self._redirections())


class _Node(tuple):
    """A parsed command, as a tuple: ("simple", words, records), ("subshell", ...), ("keyword", ...) or ("group",
    ...). `conditional` is True for a command inside if, while, until, a loop, case or a function body."""
    conditional = False


def _node(conditional, *items):
    node = _Node(items)
    node.conditional = conditional
    return node


def parse(command):
    """The command list of a command line, as the parser reads it."""
    return _Parser(command or "").parse_list()


# -- folders -----------------------------------------------------------------------------------------------------

def _absolute(path):
    return path.startswith(("/", "~")) or bool(re.match(r"^[A-Za-z]:[\\/]", path))


def _compose(base, path):
    """The folder path names when the shell stands in base. None when base is not known."""
    if _absolute(path):
        return posixpath.normpath(path)
    if base is None:
        return None
    return posixpath.normpath(posixpath.join(base, path)) if path else base


class _Context:
    """What the shell knows at one point of the line: its folder, its exported variables, whether it is a subshell."""

    def __init__(self, cwd=".", cwd_reason=None, env=None, subshell=False, in_sub=False, depth=0,
                 worktree_reason=None, cd_folders=(), values=None, poisoned=(), speculative=False):
        self.cwd, self.cwd_reason, self.env = cwd, cwd_reason, dict(env or {})
        self.subshell, self.in_sub, self.depth = subshell, in_sub, depth
        self.worktree_reason = worktree_reason
        self.cd_folders = list(cd_folders)      # every cd or pushd folder this shell has seen, as written
        # The variables whose value the line is known to set, and those it may set otherwise (the one rule's
        # "a variable the line sets is read with its value"). touched and cleared say what this shell changed,
        # so a pipeline's or a background job's copy can be folded back into the shell that started it.
        self.values, self.poisoned = dict(values or {}), set(poisoned)
        self.touched, self.cleared = set(), False
        self.speculative = speculative
        self.reading = False                     # inside a reading of a program the parser does not read
        self.ifs = False
        self.all_poisoned, self.forced = False, 0  # every name unknown; inside eval, every assignment so
        self.fds = {}                            # input redirections a group, subshell or exec gives this shell
        self.written = set()                     # paths the line writes, so running one is a program it made           # in text read only because it may be a command

    def copy(self, **changes):
        clone = _Context(self.cwd, self.cwd_reason, self.env, self.subshell, self.in_sub, self.depth,
                         self.worktree_reason, self.cd_folders, self.values, self.poisoned, self.speculative)
        clone.ifs, clone.fds, clone.written = self.ifs, dict(self.fds), self.written
        clone.all_poisoned, clone.forced, clone.reading = self.all_poisoned, self.forced, self.reading
        for key, value in changes.items():
            setattr(clone, key, value)
        return clone

    def unknown_folder(self, reason):
        if self.cwd is not None:
            self.cwd, self.cwd_reason = None, reason

    def known(self, name):
        if name == "$":
            return "1"                           # $$, the shell's process id: digits, which name no guarded file
        return None if self.all_poisoned or name in self.poisoned else self.values.get(name)

    def assign(self, name, value, conditional):
        """An assignment. One that may not run, or whose value is not literal, leaves the name unknown; one that
        may not run leaves it unknown for the rest of the line (the one rule)."""
        self.touched.add(name)
        if name == "IFS":
            self.ifs = True                     # bash then splits an unquoted value at other characters
        conditional = conditional or self.forced > 0
        if conditional:
            self.poisoned.add(name)
        if conditional or value is None:
            self.values.pop(name, None)
        else:
            self.values[name] = value

    def clear(self):
        """A command that can set any variable ran: no variable is literal from here on."""
        self.values.clear()
        self.all_poisoned = self.cleared = True

    def absorb(self, child):
        """Fold in a pipeline's or a background job's copy: whatever it set may or may not reach this shell."""
        for name in child.touched:
            self.assign(name, None, True)
        self.ifs = self.ifs or child.ifs
        if child.cleared:
            self.clear()


# -- options -----------------------------------------------------------------------------------------------------

def _expand_long(name, known):
    """The long option a possibly abbreviated name stands for, as git's option parser reads it: the name itself
    when nothing matches, None when the abbreviation is ambiguous."""
    if name in known:
        return name
    matches = [option for option in known if option.startswith(name)]
    return matches[0] if len(matches) == 1 else (name if not matches else None)


def _scan(words, short_values="", long_values=(), long_flags=(), long_optional=()):
    """Split arguments into options and operands.

    Returns (opts, operands): opts is [(name, value)] where value is None or (text, dynamic, index); operands is
    [(index, word)]. When long_flags is given, the option list is complete and a long option may be abbreviated,
    as git's option parser allows; an ambiguous one is named with a trailing "?"."""
    known = tuple(long_values) + tuple(long_flags) + tuple(long_optional)
    abbreviations = bool(long_flags)
    opts, operands, i, n = [], [], 0, len(words)
    while i < n:
        word, text = words[i], words[i].text
        if text == "--":
            operands += [(j, words[j]) for j in range(i + 1, n)]
            break
        if not text.startswith("-") or text == "-":
            operands.append((i, word))
            i += 1
            continue
        if text.startswith("--"):
            name, equals, value = text[2:].partition("=")
            full = _expand_long(name, known) if abbreviations else name
            if full is None:
                opts.append(("--" + name + "?", (value, word.dynamic, i) if equals else None))
            elif full in long_values and not equals and i + 1 < n:
                opts.append(("--" + full, (words[i + 1].text, words[i + 1].dynamic, i + 1)))
                i += 1
            else:
                opts.append(("--" + full, (value, word.dynamic, i) if equals else None))
            i += 1
            continue
        j = 1
        while j < len(text):
            flag = text[j]
            if flag in short_values:
                if j + 1 < len(text):
                    opts.append(("-" + flag, (text[j + 1:], word.dynamic, i)))
                elif i + 1 < n:
                    opts.append(("-" + flag, (words[i + 1].text, words[i + 1].dynamic, i + 1)))
                    i += 1
                else:
                    opts.append(("-" + flag, None))
                break
            opts.append(("-" + flag, None))
            j += 1
        i += 1
    return opts, operands


def _names(opts):
    return [name for name, _ in opts]


def _truthy(value):
    if value is None:
        return True
    return value.strip().lower() in ("true", "yes", "on", "1") or (value.strip().isdigit() and int(value) != 0)


def _config_key(key):
    """A config key as git compares it: section and variable in lower case, the subsection as written."""
    parts = key.split(".")
    if len(parts) < 2:
        return key.lower()
    return ".".join([parts[0].lower()] + parts[1:-1] + [parts[-1].lower()])


def guarded_key(key):
    """True for a config key whose write the guards refuse: it changes where a push goes, what a command runs or
    which folder git works on. A key that cannot be known counts."""
    if key is None:
        return True
    parts = _config_key(key).split(".")
    section, variable = parts[0], parts[-1] if len(parts) > 1 else ""
    if section in ("remote", "url", "push", "include", "includeif", "alias"):
        return True
    if section == "branch" and variable in ("pushremote", "merge"):
        return True
    return section == "core" and variable in ("worktree", "sshcommand")


# Keys only a persistent `git config` write is refused for, beyond guarded_key's: core.hooksPath points git at
# another hooks folder, which turns off every commit and push check (M3 slice C5d, the maintainer's answer to Q16),
# and submodule.recurse makes every later push send each submodule to its own remote, which the outward-write guard
# does not work out (M3 slice C5e). A -c value lasts one call, as --no-verify does, so a -c write of one is not
# guarded; the guard it concerns judges it.
PERSISTENT_GUARDED = {"core.hookspath", "submodule.recurse"}


def guarded_persistent_key(key):
    """True for a key whose persistent `git config` write the guards refuse: guarded_key's, and PERSISTENT_GUARDED.
    A key that cannot be known counts."""
    if key is None:
        return True
    return guarded_key(key) or (len(key.split(".")) == 2 and key.lower() in PERSISTENT_GUARDED)


def guarded_section(name):
    """True when a config section of that name holds a key a persistent write may not set, or may: removing it
    unsets those keys, and renaming another section to it sets them. `core` holds core.hooksPath. A name that
    cannot be known counts."""
    if name is None:
        return True
    return guarded_key(name + ".x") or guarded_key(name) or name.lower() in {
        key.split(".")[0] for key in PERSISTENT_GUARDED}


def _env_config(env):
    """[(key or None, value, via)] that GIT_CONFIG_COUNT/KEY_n/VALUE_n or GIT_CONFIG_PARAMETERS set."""
    found = []
    count = env.get("GIT_CONFIG_COUNT")
    if count is not None:
        text, dynamic = count
        if dynamic or not text.strip().isdigit():
            found.append((None, None, "GIT_CONFIG_COUNT"))
        else:
            for k in range(int(text)):
                key, value = env.get(f"GIT_CONFIG_KEY_{k}"), env.get(f"GIT_CONFIG_VALUE_{k}")
                if key is None or key[1]:
                    found.append((None, value[0] if value else None, "GIT_CONFIG_COUNT"))
                else:
                    found.append((key[0], value[0] if value else None, "GIT_CONFIG_COUNT"))
    parameters = env.get("GIT_CONFIG_PARAMETERS")
    if parameters is not None:
        text, dynamic = parameters
        try:
            pieces = [] if dynamic else shlex.split(text)
        except ValueError:
            pieces, dynamic = [], True
        if dynamic:
            found.append((None, None, "GIT_CONFIG_PARAMETERS"))
        for piece in pieces:
            key, _, value = piece.partition("=")
            found.append((key, value, "GIT_CONFIG_PARAMETERS"))
    return found


# -- git ---------------------------------------------------------------------------------------------------------

GIT_GLOBAL_VALUES = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env", "--attr-source",
                     "--super-prefix", "--list-cmds"}
GIT_ENV_CHANGING = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env", "--bare",
                    "--exec-path", "--super-prefix"}
PUSH_FLAGS = ("all", "branches", "mirror", "tags", "follow-tags", "no-follow-tags", "delete", "prune", "dry-run",
              "no-force", "no-mirror", "no-all", "no-tags", "no-dry-run", "no-set-upstream", "no-prune",
              "porcelain", "force", "set-upstream", "no-verify", "verify", "quiet", "verbose", "atomic",
              "no-atomic", "thin", "no-thin", "progress", "no-progress", "force-if-includes",
              "no-force-if-includes", "no-force-with-lease", "ipv4", "ipv6", "no-signed", "no-recurse-submodules",
              "no-push-option")
SUBCOMMAND_SHORT_VALUES = {
    "push": "o", "commit": "mFCct", "tag": "mFu", "merge": "mFsX", "switch": "cC", "checkout": "bB",
    "rebase": "xsX", "pull": "sX", "stash": "m", "branch": "u", "notes": "mFcC", "clean": "e", "worktree": "b",
    "remote": "tm", "config": "f", "cherry-pick": "mX", "commit-tree": "mFp", "restore": "s",
}
SUBCOMMAND_LONG_VALUES = {
    "push": ("repo", "receive-pack", "exec", "push-option", "recurse-submodules"),
    "commit": ("message", "file", "reuse-message", "reedit-message", "template", "author", "date", "cleanup",
               "fixup", "squash", "trailer", "pathspec-from-file"),
    "tag": ("message", "file", "local-user", "cleanup", "sort", "format", "contains", "no-contains", "merged",
            "no-merged", "points-at"),
    "merge": ("message", "file", "strategy", "strategy-option", "into-name", "cleanup"),
    "rebase": ("exec", "strategy", "strategy-option", "onto", "rebase-merges", "whitespace", "empty"),
    "pull": ("strategy", "strategy-option", "depth", "deepen", "shallow-since", "shallow-exclude", "upload-pack"),
    "stash": ("message", "pathspec-from-file"),
    "switch": ("create", "force-create", "orphan", "conflict"),
    "checkout": ("orphan", "conflict", "pathspec-from-file"),
    "restore": ("source", "conflict", "pathspec-from-file"),
    "branch": ("set-upstream-to", "format", "sort", "contains", "no-contains", "merged", "no-merged", "points-at"),
    "worktree": ("reason",),
    "config": ("file", "blob", "type", "default", "comment", "value", "url"),
    "notes": ("message", "file", "reuse-message", "reedit-message", "ref"),
}


# A pathspec that names the whole tree: a checkout or restore of it overwrites every changed file.
WHOLE_TREE = {".", "./", ":/", ":/.", ":/*", ":(top)", ":(top).", "*", "**"}
# The stash actions that write a stash entry, and so take the working tree's changes away: a plain `git stash` is
# a push.
STASH_WRITES = {"push", "save", "store"}


def _whole_tree(text):
    """True for a pathspec of the whole tree: one in WHOLE_TREE, or a path of only "." and ".." segments."""
    if text in WHOLE_TREE:
        return True
    parts = [part for part in text.split("/") if part]
    return bool(parts) and all(part in (".", "..") for part in parts)


def _git(args, env, cwd, cwd_reason, ctx, aliases):
    """The git facts of one call. Returns (facts, config writes, file writes, nested [(text, cwd_reason, via)],
    message indexes)."""
    facts = {"subcommand": None, "args": [], "builtin": False, "alias": None, "unresolved": None, "globals": [],
             "config": [], "folder": None, "folder_unresolved": None, "cwd": cwd, "git_dir": None,
             "work_tree": None, "action": None, "discard": [], "pull_rebase": False, "tracking": False,
             "remote": None, "push": None}
    config_writes, file_writes, nested, messages = [], [], [], []
    folder, folder_reason = cwd, cwd_reason
    git_dir = work_tree = None
    prefix, prefix_dynamic = "", False         # the -C folders as written, for the paths a git call writes
    i = 0
    while i < len(args):
        text = args[i].text
        if not text.startswith("-") or text == "-":
            break
        name, equals, value = text.partition("=")
        if name in GIT_GLOBAL_VALUES and not equals and name not in ("--super-prefix", "--list-cmds"):
            if i + 1 >= len(args):
                facts["globals"].append(text)
                i += 1
                break
            value_word = args[i + 1]
            facts["globals"] += [text, value_word.text]
            value, dynamic = value_word.text, value_word.dynamic
            i += 2
        else:
            facts["globals"].append(text)
            dynamic = args[i].dynamic
            i += 1
            if not equals:
                if name == "--bare":
                    git_dir = folder
                continue
        if name == "-C":
            if dynamic:
                prefix_dynamic = True
            elif value:
                prefix = value if _absolute(value) or not prefix else posixpath.join(prefix, value)
            if dynamic:
                folder, folder_reason = None, "-C names a variable or substitution"
            elif value and folder is not None:
                folder = _compose(folder, value)
            elif value and _absolute(value):
                folder, folder_reason = _compose(None, value), None
        elif name == "-c":
            key, has_value, config_value = value.partition("=")
            facts["config"].append({"key": None if dynamic and "$" in key else key,
                                    "value": config_value if has_value else None, "dynamic": dynamic, "via": "-c"})
        elif name == "--config-env":
            key, _, variable = value.partition("=")
            facts["config"].append({"key": key, "value": "$" + variable, "dynamic": True, "via": "--config-env"})
        elif name == "--git-dir":
            git_dir = ("$", value) if dynamic else value
        elif name == "--work-tree":
            work_tree = ("$", value) if dynamic else value
    for key, value, via in _env_config(env):
        facts["config"].append({"key": key, "value": value, "dynamic": key is None, "via": via})
    for entry in facts["config"]:
        if entry["via"] != "-c" and entry["via"] != "--config-env":
            continue
        config_writes.append({"key": entry["key"], "value": entry["value"], "op": "set", "via": "git " + entry["via"],
                              "guarded": guarded_key(entry["key"]) or (entry["key"] is None)})

    # The environment's say on the repository, then the options', which win.
    if git_dir is None and "GIT_DIR" in env and env["GIT_DIR"] is not None:
        git_dir = ("$", env["GIT_DIR"][0]) if env["GIT_DIR"][1] else env["GIT_DIR"][0]
    if work_tree is None and "GIT_WORK_TREE" in env and env["GIT_WORK_TREE"] is not None:
        work_tree = ("$", env["GIT_WORK_TREE"][0]) if env["GIT_WORK_TREE"][1] else env["GIT_WORK_TREE"][0]

    def place(path, what):
        nonlocal folder_reason
        if path is None:
            return None
        if isinstance(path, tuple):
            folder_reason = folder_reason or f"{what} names a variable or substitution"
            return path[1]
        placed = _compose(folder, path)
        if placed is None:
            folder_reason = folder_reason or cwd_reason
        return placed

    facts["cwd"] = folder
    facts["git_dir"], facts["work_tree"] = place(git_dir, "--git-dir or GIT_DIR"), place(work_tree,
                                                                                         "--work-tree or GIT_WORK_TREE")
    if isinstance(git_dir, tuple) or isinstance(work_tree, tuple):
        target = None
    else:
        target = facts["git_dir"] or facts["work_tree"] or folder
    breakers = [name for name in FOLDER_BREAKERS if name in env and env[name] is not None]
    if any(e["key"] and _config_key(e["key"]) == "core.worktree" for e in facts["config"]):
        target, folder_reason = None, "core.worktree is set on the command"
    elif breakers:
        target, folder_reason = None, f"{breakers[0]} is set"
    elif ctx.worktree_reason:
        target, folder_reason = None, ctx.worktree_reason
    if target is None and folder_reason is None:
        folder_reason = cwd_reason or "the folder cannot be known"
    facts["folder"], facts["folder_unresolved"] = target, (None if target is not None else folder_reason)

    if i >= len(args):
        return facts, config_writes, file_writes, nested, messages
    sub_word, rest, offset = args[i], list(args[i + 1:]), i + 1
    expansion_length = 0
    if sub_word.dynamic:
        facts["subcommand"], facts["args"] = sub_word.text, [w.text for w in rest]
        facts["unresolved"] = "the git subcommand is a variable or substitution"
        return facts, config_writes, file_writes, nested, messages
    subcommand, seen = sub_word.text, set()
    while subcommand not in GIT_BUILTINS:
        alias_value, source = None, None
        for entry in facts["config"]:
            if entry["key"] and _config_key(entry["key"]) == "alias." + subcommand.lower():
                alias_value, source = (entry["value"] or "", entry["dynamic"]), "-c"
        if alias_value is None and aliases is not None:
            for name, value in aliases.items():
                if name.lower() == subcommand.lower():
                    alias_value, source = (value, False), "config"
        if alias_value is None:
            if aliases is not None:
                facts["unresolved"] = f"git {subcommand} is neither a built-in command nor an alias"
            break
        if subcommand in seen or len(seen) > 16:
            facts["unresolved"] = f"the alias {subcommand} expands to itself"
            break
        seen.add(subcommand)
        value, dynamic = alias_value
        facts["alias"] = facts["alias"] or {"name": subcommand, "expansion": value, "source": source}
        if dynamic:
            facts["unresolved"] = f"the alias {subcommand} is a variable or substitution"
            break
        if value.startswith("!"):
            facts["unresolved"] = f"the alias {subcommand} runs a shell command"
            break
        try:
            expanded = shlex.split(value)
        except ValueError:
            facts["unresolved"] = f"the alias {subcommand} cannot be read"
            break
        while expanded and expanded[0].startswith("-"):
            if expanded[0].split("=")[0] in GIT_ENV_CHANGING:
                facts["unresolved"] = f"the alias {subcommand} changes git's environment"
                break
            expanded = expanded[1:]
        if facts["unresolved"] or not expanded:
            facts["unresolved"] = facts["unresolved"] or f"the alias {subcommand} is empty"
            break
        subcommand = expanded[0]
        rest = [_literal(w) for w in expanded[1:]] + rest
        expansion_length += len(expanded) - 1
    facts["subcommand"], facts["builtin"] = subcommand, subcommand in GIT_BUILTINS
    facts["args"] = [w.text for w in rest]
    if facts["unresolved"]:
        return facts, config_writes, file_writes, nested, messages

    def original(index):
        """The index in the command's args of the word at index in rest; None for words an alias supplied."""
        return None if index < expansion_length else offset + index - expansion_length

    def config(key):
        value = None
        for entry in facts["config"]:
            if entry["key"] and _config_key(entry["key"]) == key:
                value = entry["value"]
        return value

    opts, operands = _scan(rest, SUBCOMMAND_SHORT_VALUES.get(subcommand, ""),
                           SUBCOMMAND_LONG_VALUES.get(subcommand, ()),
                           PUSH_FLAGS if subcommand == "push" else (),
                           ("force-with-lease", "signed") if subcommand == "push" else ())
    names = _names(opts)
    message_options = GIT_MESSAGE_OPTIONS.get(subcommand, ())
    for name, value in opts:
        if name in message_options and value is not None and original(value[2]) is not None:
            messages.append(original(value[2]))
    first = operands[0][1].text if operands else None

    if subcommand in ("stash", "worktree", "remote", "submodule", "notes", "reflog", "bisect", "sparse-checkout",
                      "maintenance", "bundle", "commit-graph", "multi-pack-index", "hook", "refs", "repo"):
        facts["action"] = first or ("push" if subcommand == "stash" else None)
    if subcommand == "config" and first in ("set", "unset", "get", "list", "edit", "rename-section",
                                            "remove-section"):
        facts["action"] = first

    discard = facts["discard"]
    if subcommand == "switch" and ({"-f", "--force", "--discard-changes"} & set(names)):
        discard.append("switch --force")
    if subcommand == "checkout" and ({"-f", "--force"} & set(names)):
        discard.append("checkout --force")
    if subcommand == "read-tree" and "--reset" in names and "-u" in names:
        discard.append("read-tree --reset -u")
    if subcommand == "reset":
        for mode in ("hard", "keep", "merge"):
            if "--" + mode in names:
                discard.append("reset --" + mode)
    if subcommand == "clean" and ({"-f", "--force"} & set(names)):
        discard.append("clean --force")
    if subcommand == "stash" and facts["action"] in ("drop", "pop", "clear"):
        discard.append("stash " + facts["action"])
    if subcommand == "worktree" and facts["action"] == "remove":
        discard.append("worktree remove --force" if {"-f", "--force"} & set(names) else "worktree remove")
    if subcommand == "worktree" and facts["action"] == "prune":
        discard.append("worktree prune")
    if subcommand in ("checkout", "restore"):
        whole = any(_whole_tree(word.text) for _, word in operands) or any(
            name.startswith("--pathspec-from") for name in names)
        staged_only = {"-S", "--staged"} & set(names) and not {"-W", "--worktree"} & set(names)
        if whole and not (subcommand == "restore" and staged_only):
            discard.append("whole-tree " + subcommand)
    if subcommand == "stash" and facts["action"] in STASH_WRITES:
        discard.append("stash write")
    if subcommand in ("rebase", "cherry-pick"):
        discard.append(subcommand)
    if subcommand == "pull":
        rebase = None
        if config("pull.rebase") is not None:
            rebase = config("pull.rebase").lower() not in ("false", "no", "off", "0")
        for name, value in opts:
            if name in ("-r", "--rebase"):
                rebase = value is None or value[0].lower() not in ("false", "no", "off", "0")
            elif name == "--no-rebase":
                rebase = False
        facts["pull_rebase"] = bool(rebase)
    if subcommand in ("rebase", "pull", "merge"):
        autostash = None
        key = "rebase.autostash" if subcommand == "rebase" or facts["pull_rebase"] else "merge.autostash"
        if config(key) is not None:
            autostash = _truthy(config(key))
        for name in names:
            if name == "--autostash":
                autostash = True
            elif name == "--no-autostash":
                autostash = False
        if autostash:
            discard.append("autostash")
    if subcommand in ("switch", "checkout", "branch") and (
            {"-t", "--track", "-u", "--set-upstream-to", "--set-upstream"} & set(names)):
        facts["tracking"] = True

    if subcommand in ("mv", "rm", "checkout", "restore"):
        # Each operand may be a path git rewrites or removes. A checkout's first operand may be a branch instead;
        # it is reported too, since the words alone cannot tell them apart.
        for _, word in operands:
            path = word.text if not prefix or _absolute(word.text) else posixpath.join(prefix, word.text)
            file_writes.append({"path": path, "dynamic": word.dynamic or prefix_dynamic, "via": "git " + subcommand})

    if subcommand == "rebase":
        for name, value in opts:
            if name in ("-x", "--exec") and value is not None:
                nested.append((value[0], value[1], "the top of the working tree", "git rebase --exec"))
    if subcommand == "submodule" and facts["action"] == "foreach" and len(operands) > 1:
        script = " ".join(word.text for _, word in operands[1:])
        nested.append((script, any(word.dynamic for _, word in operands[1:]), "each submodule's folder",
                       "git submodule foreach"))
    if subcommand == "bisect" and facts["action"] == "run" and len(operands) > 1:
        nested.append((" ".join(shlex.quote(word.text) for _, word in operands[1:]),
                       any(word.dynamic for _, word in operands[1:]), None, "git bisect run"))

    if subcommand == "config":
        config_writes += _git_config(opts, operands, facts["action"], file_writes)
        if any(w["key"] and _config_key(w["key"]).startswith("core.worktree") for w in config_writes
               if w["via"] == "git config"):
            ctx.worktree_reason = "core.worktree was set earlier in the line"
    if subcommand == "remote" and facts["action"]:
        facts["remote"] = _git_remote(facts["action"], opts, operands)
    if subcommand == "push":
        facts["push"] = _git_push(opts, operands)
        facts["tracking"] = facts["push"]["set_upstream"]
    return facts, config_writes, file_writes, nested, messages


def _git_config(opts, operands, action, file_writes):
    names = _names(opts)
    values = [(word.text, word.dynamic) for _, word in operands]
    if action:
        values = values[1:]
    scope = None
    for name, value in opts:
        if name in ("--global", "--system", "--local", "--worktree"):
            scope = name
        elif name in ("-f", "--file") and value is not None:
            scope = "--file " + value[0]
            file_writes.append({"path": value[0], "dynamic": value[1], "via": "git config --file"})
        elif name == "--blob" and value is not None:
            scope = "--blob " + value[0]
    op = None
    if action in ("set", "unset", "rename-section", "remove-section", "edit"):
        op = action
    elif {"--unset", "--unset-all"} & set(names):
        op = "unset"
    elif {"--rename-section", "--remove-section"} & set(names):
        op = "rename-section" if "--rename-section" in names else "remove-section"
    elif {"--add", "--replace-all"} & set(names):
        op = "set"
    elif {"-e", "--edit"} & set(names):
        op = "edit"
    elif action is None and not ({"--get", "--get-all", "--get-regexp", "--get-urlmatch", "--get-color",
                                  "--get-colorbool", "-l", "--list"} & set(names)) and len(values) >= 2:
        op = "set"
    if op is None:
        if scope and scope.startswith("--file") and file_writes:
            file_writes.pop()                 # a read of that file writes nothing
        return []
    if op == "edit" or not values:
        return [{"key": None, "value": None, "op": op, "via": "git config", "guarded": True, "scope": scope}]
    key, dynamic = values[0]
    value = values[1][0] if len(values) > 1 and op == "set" else None
    write = {"key": None if dynamic else key, "value": value, "op": op, "via": "git config", "scope": scope}
    if op == "rename-section":
        new = values[1] if len(values) > 1 else None
        write["new_key"] = None if new is None or new[1] else new[0]
        write["guarded"] = dynamic or guarded_section(key) or guarded_section(write["new_key"])
    elif op == "remove-section":
        write["guarded"] = dynamic or guarded_section(key)
    else:
        write["guarded"] = dynamic or guarded_persistent_key(key)
    return [write]


def _git_remote(action, opts, operands):
    words = [word for _, word in operands][1:]
    remote = {"action": action, "name": words[0].text if words else None, "url": None,
              "push": "--push" in _names(opts), "dynamic": any(word.dynamic for word in words[:2])}
    if action in ("add", "set-url") and len(words) > 1:
        remote["url"] = words[1].text
    return remote


def _git_push(opts, operands):
    push = {"remote": None, "remote_dynamic": False, "refspecs": [], "force": False, "force_with_lease": [],
            "force_if_includes": False, "mirror": False, "all": False, "branches": False, "delete": False,
            "prune": False, "tags": False, "follow_tags": False, "set_upstream": False, "dry_run": False,
            "unknown_options": []}
    known = set(PUSH_FLAGS) | set(SUBCOMMAND_LONG_VALUES["push"]) | {"force-with-lease", "signed"}
    for name, value in opts:
        field = name[5:].replace("-", "_") if name.startswith("--no-") else None
        if name.endswith("?") or (name.startswith("--") and name[2:] not in known):
            push["unknown_options"].append(name.rstrip("?"))
        if field in ("force", "mirror", "all", "branches", "delete", "prune", "tags", "follow_tags",
                     "set_upstream", "dry_run", "force_if_includes"):
            push[field] = False
        elif name in ("-f", "--force"):
            push["force"] = True
        elif name == "--force-with-lease":
            push["force_with_lease"].append(value[0] if value else "")
        elif name == "--no-force-with-lease":
            push["force_with_lease"] = []
        elif name == "--force-if-includes":
            push["force_if_includes"] = True
        elif name in ("-d", "--delete"):
            push["delete"] = True
        elif name in ("-u", "--set-upstream"):
            push["set_upstream"] = True
        elif name in ("-n", "--dry-run"):
            push["dry_run"] = True
        elif name == "--repo" and value is not None and push["remote"] is None:
            push["remote"], push["remote_dynamic"] = value[0], value[1]
        elif name.lstrip("-").replace("-", "_") in ("mirror", "all", "branches", "prune", "tags", "follow_tags"):
            push[name.lstrip("-").replace("-", "_")] = True
    words = [word for _, word in operands]
    if words:
        push["remote"], push["remote_dynamic"] = words[0].text, words[0].dynamic
        words = words[1:]
    k = 0
    while k < len(words):
        word = words[k]
        text, dynamic = word.text, word.dynamic
        if text == "tag" and k + 1 < len(words):
            k += 1
            text, dynamic = "refs/tags/" + words[k].text, words[k].dynamic
        force = text.startswith("+")
        body = text[1:] if force else text
        src, colon, dst = body.partition(":")
        push["refspecs"].append({"text": text, "src": src, "dst": dst if colon else None, "force": force,
                                 "delete": bool(colon) and src == "", "glob": "*" in body, "dynamic": dynamic})
        k += 1
    return push


# -- gh ----------------------------------------------------------------------------------------------------------

def _gh_repository(text, dynamic, source):
    """A gh repository argument: [HOST/]OWNER/REPO or a URL."""
    repo = {"text": text, "host": None, "owner": None, "name": None, "dynamic": dynamic, "source": source}
    if dynamic:
        return repo
    match = re.match(r"^(?:https?://|git@|ssh://(?:git@)?)([^/:]+)[/:]([^/]+)/([^/]+?)(?:\.git)?/?$", text)
    if match:
        repo["host"], repo["owner"], repo["name"] = match.groups()
        return repo
    parts = text.split("/")
    if len(parts) == 2:
        repo["owner"], repo["name"] = parts
    elif len(parts) == 3:
        repo["host"], repo["owner"], repo["name"] = parts
    return repo


def _gh_url(text):
    match = re.match(r"^https?://([^/]+)/([^/]+)/([^/?#]+)", text)
    if not match or match.group(1).startswith("api."):
        return None
    return {"host": match.group(1), "owner": match.group(2), "name": match.group(3).removesuffix(".git")}


def _gh_api(words):
    api = {"endpoint": None, "path": None, "dynamic": False, "graphql": False, "method": None,
           "effective_method": "GET", "fields": [], "input": None, "headers": [], "owner": None, "repo": None,
           "placeholders": [], "host": None}
    i = 0
    while i < len(words):
        word, text = words[i], words[i].text
        name, equals, attached = text.partition("=")
        if text.startswith("-") and len(text) > 2 and not text.startswith("--") and text[:2] in GH_API_VALUES:
            name, value, dynamic, i = text[:2], text[2:], word.dynamic, i + 1
        elif name in GH_API_VALUES and text.startswith("--") and equals:
            value, dynamic, i = attached, word.dynamic, i + 1
        elif text in GH_API_VALUES:
            if i + 1 < len(words):
                value, dynamic = words[i + 1].text, words[i + 1].dynamic
            else:
                value, dynamic = None, False
            name, i = text, i + 2
        else:
            if not text.startswith("-") and api["endpoint"] is None:
                api["endpoint"], api["dynamic"] = text, word.dynamic
            i += 1
            continue
        if value is None:
            continue
        if name in ("-X", "--method"):
            api["method"] = value.upper()
        elif name in ("-f", "--raw-field", "-F", "--field"):
            key, _, field_value = value.partition("=")
            raw = name in ("-f", "--raw-field")
            api["fields"].append({"flag": name, "key": key, "value": field_value, "raw": raw, "dynamic": dynamic,
                                  "file": field_value[1:] if not raw and field_value.startswith("@") else None})
        elif name == "--input":
            api["input"] = value
        elif name in ("-H", "--header"):
            api["headers"].append(value)
        elif name == "--hostname":
            api["host"] = value
    api["effective_method"] = api["method"] or ("POST" if api["fields"] or api["input"] else "GET")
    endpoint = api["endpoint"]
    if endpoint is None:
        return api
    path = endpoint
    match = re.match(r"^https?://([^/?#]+)(.*)$", endpoint)
    if match:
        host, path = match.group(1), match.group(2) or "/"
        if host == "api.github.com":
            host = "github.com"
        else:
            path = re.sub(r"^/api(/v3)?(?=/|$)", "", path)
        api["host"] = api["host"] or host
    path = re.split(r"[?#]", path, 1)[0].strip("/")
    api["path"] = path
    api["graphql"] = path == "graphql"
    match = re.match(r"^repos/([^/]+)/([^/]+)", path)
    if match:
        api["owner"], api["repo"] = match.groups()
        api["placeholders"] = [p for p in ("owner", "repo") if api[p] == "{" + p + "}"]
    api["placeholders"] += [p for p in re.findall(r"\{(\w+)\}", path) if p not in api["placeholders"]]
    return api


def _gh(args, env, hosts):
    facts = {"path": [], "args": [], "repo": None, "repo_argument": None, "target_urls": [], "host": None,
             "unresolved": None, "api": None}
    messages, path_end, i = [], None, 0
    words = list(args)
    for k, word in enumerate(words):
        text = word.text
        if text == "--":
            break
        value_word, source = None, None
        if text in ("-R", "--repo") and k + 1 < len(words):
            value_word, source = words[k + 1], text
        elif text.startswith("--repo="):
            value_word, source = Word(text[7:], word.dynamic), "--repo"
        elif text.startswith("-R") and len(text) > 2:
            value_word, source = Word(text[2:], word.dynamic), "-R"
        if value_word is not None:
            facts["repo"] = _gh_repository(value_word.text, value_word.dynamic, source)
    if facts["repo"] is None and env.get("GH_REPO") is not None:
        facts["repo"] = _gh_repository(env["GH_REPO"][0], env["GH_REPO"][1], "GH_REPO")
    # The subcommand path: the first operands, past the options that take a value.
    while i < len(words):
        text = words[i].text
        if text in ("-R", "--repo", "--hostname"):
            i += 2
            continue
        if text.startswith("-"):
            i += 1
            continue
        if words[i].dynamic:
            facts["unresolved"] = "the gh subcommand is a variable or substitution"
        facts["path"].append(text)
        i += 1
        depth = len(facts["path"])
        if depth == 1 and text not in GH_GROUPS:
            break
        if depth == 2 and tuple(facts["path"]) not in GH_THIRD_LEVEL:
            break
        if depth == 3:
            break
    path_end = i
    rest = words[path_end:]
    facts["args"] = [w.text for w in rest]
    path = tuple(facts["path"][:2])
    if path and path[0] == "api":
        facts["api"] = _gh_api(rest)
    elif path in GH_MESSAGE_PATHS:
        for k, word in enumerate(rest):
            name, equals, _ = word.text.partition("=")
            if name in GH_MESSAGE_OPTIONS:
                if equals:
                    messages.append(path_end + k)
                elif k + 1 < len(rest):
                    messages.append(path_end + k + 1)
            elif len(word.text) > 2 and word.text[:2] in ("-b", "-t", "-F", "-n", "-c") and \
                    not word.text.startswith("--"):
                messages.append(path_end + k)
    operands = [w for k, w in enumerate(rest) if not w.text.startswith("-")
                and (path_end + k) not in messages and not (k and rest[k - 1].text in ("-R", "--repo"))]
    if path[:1] == ("repo",) and len(path) > 1 and path[1] in GH_REPO_OPERAND and operands:
        facts["repo_argument"] = _gh_repository(operands[0].text, operands[0].dynamic, "operand")
    for word in operands:
        url = None if word.dynamic else _gh_url(word.text)
        if url:
            facts["target_urls"].append(url)
    # The host: --hostname, then the repository's, then an api URL's, then GH_HOST.
    host = None
    for k, word in enumerate(words):
        if word.text == "--hostname" and k + 1 < len(words):
            host = (words[k + 1].text, words[k + 1].dynamic)
        elif word.text.startswith("--hostname="):
            host = (word.text.split("=", 1)[1], word.dynamic)
    if host is None and facts["repo"] and facts["repo"]["host"]:
        host = (facts["repo"]["host"], False)
    if host is None and facts["api"] and facts["api"]["host"]:
        host = (facts["api"]["host"], facts["api"]["dynamic"])
    if host is None and env.get("GH_HOST") is not None:
        host = env["GH_HOST"]
    if host is not None:
        facts["host"] = host[0]
        if host[1]:
            facts["unresolved"] = facts["unresolved"] or "the gh host is a variable or substitution"
        elif host[0].lower() not in {h.lower() for h in hosts}:
            facts["unresolved"] = facts["unresolved"] or f"the host {host[0]} is not a known host"
    if facts["repo"] and facts["repo"]["dynamic"] is False and facts["repo"]["host"] and \
            facts["repo"]["host"].lower() not in {h.lower() for h in hosts}:
        facts["unresolved"] = facts["unresolved"] or f"the host {facts['repo']['host']} is not a known host"
    return facts, messages


# -- writes ------------------------------------------------------------------------------------------------------

WRITE_OPTIONS = {   # program: (short options that take a value, long ones that do)
    "cp": ("tS", ("target-directory", "suffix")), "mv": ("tS", ("target-directory", "suffix")),
    "rm": ("", ()), "ln": ("tS", ("target-directory", "suffix")), "truncate": ("sr", ("size", "reference")),
    "install": ("mogtSC", ("mode", "owner", "group", "target-directory", "suffix")),
    "rsync": ("eTBfM", ("rsh", "filter", "exclude", "include", "exclude-from", "include-from", "files-from",
                        "temp-dir", "block-size", "port", "password-file", "log-file", "partial-dir", "backup-dir",
                        "compare-dest", "copy-dest", "link-dest", "chmod", "chown", "timeout", "max-size",
                        "min-size", "remote-option", "suffix", "out-format", "info", "debug", "usermap",
                        "groupmap", "rsync-path")),
    "tee": ("", ()), "touch": ("rdt", ("reference", "date")),
    "unlink": ("", ()), "rmdir": ("", ()), "shred": ("ns", ("iterations", "size", "random-source")),
}


def _program_writes(program, args):
    writes = []

    def add(word, via):
        writes.append({"path": word.tmp or word.text, "dynamic": word.dynamic and not word.tmp, "via": via})

    if program == "dd":
        for word in args:
            if word.text.startswith("of="):
                writes.append({"path": (word.tmp or word.text)[3:], "dynamic": word.dynamic and not word.tmp,
                               "via": "dd of="})
        return writes
    if program == "sed":
        return _sed_writes(args)
    if program not in WRITE_OPTIONS:
        return writes
    short_values, long_values = WRITE_OPTIONS[program]
    opts, operands = _scan(args, short_values, long_values)
    words = [word for _, word in operands]
    target = next((value for name, value in opts if name in ("-t", "--target-directory") and value), None)
    if program in ("rm", "tee", "truncate", "touch", "unlink", "rmdir", "shred"):
        for word in words:
            add(word, program)
    elif program in ("cp", "mv", "install", "rsync"):
        if program == "install" and ("-d" in _names(opts) or "--directory" in _names(opts)):
            for word in words:
                add(word, "install -d")
            return writes
        sources = words if target else words[:-1]
        if target:
            writes.append({"path": target[0], "dynamic": target[1], "via": program})
        elif len(words) >= 2:
            add(words[-1], program)
        if program == "mv" or (program == "rsync" and "--remove-source-files" in _names(opts)):
            for word in sources:
                add(word, program + " source")
    elif program == "ln":
        if target:
            for word in words:
                writes.append({"path": posixpath.join(target[0], posixpath.basename(word.text)),
                               "dynamic": target[1] or word.dynamic, "via": "ln"})
        elif len(words) == 1:
            writes.append({"path": posixpath.basename(words[0].text.rstrip("/")), "dynamic": words[0].dynamic,
                           "via": "ln"})
        elif words:
            add(words[-1], "ln")
    return writes


def _sed_writes(args):
    in_place, script_given, operands, i = False, False, [], 0
    while i < len(args):
        text = args[i].text
        if text == "--":
            operands += args[i + 1:]
            break
        if text.startswith("--"):
            name, equals, _ = text.partition("=")
            if name in ("--in-place",) or (name.startswith("--in") and "--in-place".startswith(name)):
                in_place = True
            elif name in ("--expression", "--file"):
                script_given = True
                i += 0 if equals else 1
            i += 1
            continue
        if text.startswith("-") and text != "-":
            j = 1
            while j < len(text):
                flag = text[j]
                if flag == "i":
                    in_place = True
                    if j + 1 == len(text) and i + 1 < len(args) and (
                            args[i + 1].text == "" or re.match(r"^\.\w+$", args[i + 1].text)):
                        i += 1                     # BSD sed: -i '' or -i .bak
                    break
                if flag in "efl":
                    script_given = script_given or flag in "ef"
                    if j + 1 == len(text):
                        i += 1
                    break
                j += 1
            i += 1
            continue
        operands.append(args[i])
        i += 1
    if not in_place:
        return []
    files = operands if script_given else operands[1:]
    return [{"path": word.text, "dynamic": word.dynamic, "via": "sed -i"} for word in files]


def _find_deletes(args):
    """A find that deletes what it finds writes under each folder it starts from: "." when it names none. The files
    it removes are known only when it runs, so a guard judges the folder, not a file."""
    if not any(word.bare and word.text == "-delete" for word in args):
        return []
    i = 0
    while i < len(args) and args[i].text in ("-H", "-L", "-P", "-E", "-X", "-d", "-s", "-x"):
        i += 1
    starts = []
    while i < len(args) and not (args[i].bare and (args[i].text.startswith("-") or args[i].text in ("(", "!", ","))):
        starts.append(args[i])
        i += 1
    if not starts:
        return [{"path": ".", "dynamic": False, "via": "find -delete"}]
    return [{"path": word.text, "dynamic": word.dynamic, "via": "find -delete"} for word in starts]


def _redirect_reads(records):
    """The files a command reads by < or <>, as writes are given."""
    return [{"path": record["target"].text, "dynamic": record["target"].dynamic, "via": record["op"]}
            for record in records if record["op"] in ("<", "<>") and record["target"] is not None]


def _redirect_writes(records):
    writes = []
    for record in records:
        target = record["target"]
        if target is None or record["op"] in ("<", "<<", "<<-", "<<<", "<&"):
            continue
        if record["op"] == ">&" and (re.fullmatch(r"\d+-?|-", target.text) and not target.dynamic):
            continue
        writes.append({"path": target.tmp or target.text, "dynamic": target.dynamic and not target.tmp,
                       "via": record["op"]})
    return writes


# -- the one rule's lists (M4 slice G2; decision 0022) -------------------------------------------------------------

# Programs that never run their arguments, or the text on their standard input, as a command. Their words are not
# read for a program a guard judges, so `grep -rn 'git push -f origin main' docs` and `echo git push` pass. A
# program missing from this list is judged as one that may run its words (Q79 kept no list until M4). `sort` is not
# here: --compress-program runs a program; nor are rg, ag and ack (--pre, --pager) or jobs (-x). G4's list of
# programs that only read is a subset of this one.
NEVER_RUN = frozenset("""
echo printf cat ls grep egrep fgrep zgrep head tail wc cut uniq nl paste comm fold fmt rev tac column
od hexdump xxd strings md5 md5sum shasum sha1sum sha256sum base64 seq yes true false : test [ pwd date sleep
basename dirname realpath readlink stat file du df which type whereis cd pushd popd mkdir rmdir rm cp mv ln touch
chmod chown tee diff cmp truncate unset export local declare typeset readonly read getopts shift exit return wait
umask ulimit set unalias
""".split())
# Programs whose quoted arguments are code in another language, or a pattern: they are not parsed as a shell line.
# What that code then runs is the interpreter limit the README states.
INTERPRETERS = frozenset("""
python python3 python2 py node nodejs deno bun perl ruby php lua awk gawk mawk nawk jq yq sed gsed
""".split())
# The programs the guards judge by name, run text, or dump the environment: a literal word naming one, after a
# program the parser does not read, is read as that program's command.
JUDGED = frozenset({"git", "gh", "env", "printenv", "pwsh", "powershell", "sh", "bash", "zsh", "dash", "ksh", "ash",
                    "mksh", "fish", "csh", "tcsh", "yash", "posh", "busybox", "nu", "xonsh", "elvish", "rc", "es",
                    "osh"}) | frozenset(WRAPPER_OPTIONS)
# Commands that can set any variable: after one, no value the line set is known (the one rule).
VAR_SETTERS = frozenset({"read", "mapfile", "readarray", "declare", "typeset", "local", "export", "unset",
                         "getopts", "eval", "let", "readonly", "source", ".", "vared", "zparseopts", "integer",
                         "float", "private", "zstyle"})
SETS_WITH_V = frozenset({"printf", "print", "wait"})        # each sets a variable with -v (or -p)
SHELL_SOURCES = frozenset({"source", "."})
# The programs the parser reads itself; past MAX_DEPTH it unwraps none of them but git and gh.
READ = frozenset({"git", "gh", "find", "eval", "watch"}) | SHELL_PROGRAMS | frozenset(WRAPPER_OPTIONS) | SHELL_SOURCES
CASELESS = READ | NEVER_RUN | INTERPRETERS | JUDGED | VAR_SETTERS | {"alias", "hash", "trap", "with-secrets"}
# git subcommands whose arguments no guard reads: only their global options and subcommand decide what runs.
GIT_ARGS_READ_BY_NONE = frozenset("""
log show diff status blame annotate grep ls-files ls-tree rev-parse rev-list describe shortlog cat-file show-ref
for-each-ref name-rev merge-base diff-tree diff-index diff-files whatchanged add commit version help var check-ignore
check-attr check-mailmap check-ref-format count-objects range-diff cherry show-branch fsck verify-commit verify-tag
""".split())
GH_COMMANDS = GH_GROUPS | {"api", "browse", "status", "help", "version"}
GH_TEXT_VALUES = ("-q", "--jq", "-t", "--template")     # gh's jq and template values: text, not a target
# Options whose value is a message body, for a program the parser does not read: never read as a command.
MESSAGE_FLAGS = ("-m", "--message", "--body", "--title", "--description", "--notes", "--comment", "--subject")
STARTERS = ("ws.py", "launch.sh", "start.py")   # ws.py and its launchers: `with-secrets` starts the program after --
SCRIPT_ON_STDIN = re.compile(r"-|/dev/stdin|/dev/fd/\d+|/proc/self/fd/\d+")
SCRIPT_FD = re.compile(r"/dev/fd/(\d+)|/proc/self/fd/(\d+)")
# Variables a shell runs text from, or reads a function from: setting one runs a command no reading shows.
RUNS_TEXT_ENV = frozenset({"BASH_ENV", "ENV", "PS0", "PS1", "PS2", "PS3", "PS4", "PROMPT_COMMAND", "ZDOTDIR"})
# Special builtins, which keep an assignment written in front of them in POSIX mode.
SPECIAL_BUILTINS = frozenset({":", ".", "source", "break", "continue", "eval", "exec", "exit", "export", "readonly",
                              "return", "set", "shift", "times", "trap", "unset"})
NAMES_ONLY_SETTERS = ("export", "declare", "typeset", "readonly", "local", "integer", "float", "private")
# A word a runner fills from its input: fd's and parallel's {}, {/}, {.}, {#} and the like.
PLACEHOLDER = re.compile(r"\{[^{}\s,]*\}")
PYTHONS = frozenset({"python", "python3", "python2", "py"})


def _key(text):
    """A program word's name as the shell finds it, for matching: its last part, without .exe, in lower case, since
    macOS and Windows find a program whatever its case."""
    name = text.replace("\\", "/").rsplit("/", 1)[-1]
    return (name[:-4] if name.lower().endswith(".exe") else name).lower()


def _pattern(word):
    """A regular expression for every text the word may become: a variable or substitution may be anything, and a
    glob or braces stand for what they match."""
    out = []
    for seg in word.segs or [("t", word.text)]:
        if seg[0] != "t":
            out.append(".*")
            continue
        text, i = seg[1], 0
        while i < len(text):
            c = text[i]
            if c == "*":
                out.append(".*")
            elif c == "?":
                out.append(".")
            elif c == "[" and "]" in text[i + 2:]:
                end = text.index("]", i + 2)
                out.append("[" + re.sub(r"\[:\w+:\]", "a-z", text[i + 1:end]).replace("\\", "\\\\").lstrip("!^")
                           + "]" if text[i + 1:i + 2] not in "!^" else "[^" + text[i + 2:end] + "]")
                i = end
            elif c in "{}," and BRACES.search(text):
                out.append({"{": "(?:", "}": ")", ",": "|"}[c])
            else:
                out.append(re.escape(c))
            i += 1
    return "".join(out)


def may_name(word, names=JUDGED):
    """True when a word that is not literal may become one of these programs' names, or a path to one."""
    try:
        rx = re.compile(_pattern(word), re.IGNORECASE | re.DOTALL)
    except re.error:
        return True
    prefix = re.split(r"[*?\[{$`]", word.text, 1)[0]
    return any(rx.fullmatch(candidate) for name in names
               for candidate in (name, "/" + name, prefix + "/" + name, prefix + name))


def _runs_text_env(name):
    """True for a variable a shell runs text from, or a function definition bash imports (BASH_FUNC_*)."""
    return name in RUNS_TEXT_ENV or name.startswith("BASH_FUNC_")


def _filled(word, why):
    """A word a runner fills from its input at run time, so it is not literal."""
    return Word(word.text, True, word.quoted, word.subs, word.head, why, [("x",)], word.assigns, True)


def _input_fd(record):
    """The file descriptor an input redirection feeds, or None for an output one."""
    if record["op"] not in ("<", "<<", "<<-", "<<<", "<>", "<&"):
        return None
    fd = record.get("fd")
    return int(fd) if fd and fd.isdigit() else (0 if not fd else None)


def _resolvable_tmp(environ_tmp):
    tmp = (environ_tmp or "/tmp").rstrip("/") or "/"
    return tmp


# -- the one reading of a variable (decision 0022, Q119) -------------------------------------------------------------

# The variables bash and zsh set or read themselves, compared in upper case so zsh's tied lower-case arrays (path,
# cdpath, match, reply) count too. A value the line gives one may not hold, so the walk never reads it. TMPDIR is
# the one the hook reads itself.
SHELL_OWN = frozenset("""
_ ARGC ARGV ARGV0 AUTO_RESUME BAUD CDPATH CHILD_MAX COLUMNS COMPREPLY COPROC CORRECT_IGNORE CORRECT_IGNORE_FILE
CPUTYPE DIRSTACK DIRSTACKSIZE EGID EMACS ENV ERRNO ERRNOS EUID EXECIGNORE FCEDIT FIGNORE FPATH GID GLOBIGNORE
GLOBSORT GROUPS HOME HOST HOSTFILE HOSTNAME HOSTTYPE IFS IGNOREEOF INPUTRC INSIDE_EMACS KEYBOARD_HACK KEYMAPS
KEYTIMEOUT LANG LANGINFO LINENO LINES LISTMAX LOGNAME MACHTYPE MAIL MAILCHECK MAILPATH MANPATH MAPFILE MATCH MBEGIN
MEND MODULE_PATH MODULES NAMEDDIRS NULLCMD OLDPWD OPTARG OPTERR OPTIND OPTIONS OSTYPE PARAMETERS PATCHARS PATH
PIPESTATUS POSIXLY_CORRECT POSTEDIT PPID PROMPT PROMPT2 PROMPT3 PROMPT4 PROMPT_COMMAND PROMPT_DIRTRIM PS0 PS1 PS2 PS3
PS4 PSVAR PWD RANDOM READNULLCMD REPLY REPORTMEMORY REPORTTIME RESWORDS RPROMPT RPROMPT2 RPS1 RPS2 SAVEHIST SECONDS
SHELL SHELLOPTS SHLVL SIGNALS SPROMPT SRANDOM STATUS STTY SYSPARAMS TERM TERMCAP TERMINFO TERMINFO_DIRS TIMEFMT
TIMEFORMAT TMOUT TMPDIR TMPPREFIX TMPSUFFIX TRY_BLOCK_ERROR TRY_BLOCK_INTERRUPT TTY TTYIDLE UID USERDIRS USERGROUPS
USERNAME VENDOR WATCH WATCHFMT WIDGETS WORDCHARS ZBEEP ZDOTDIR ALIASES GALIASES SALIASES BUILTINS COMMANDS
FUNCTIONS HISTORY HISTORYWORDS JOBDIRS JOBSTATES JOBTEXTS
""".split())
SHELL_OWN_PREFIXES = ("BASH", "COMP_", "READLINE_", "HIST", "ZSH", "ZLE", "LC_", "EPOCH", "FUNC", "DIS_", "ZFTP_",
                      "ZPTY", "ZCURSES", "TCP_")
# What may follow $NAME or ${NAME} so that both shells read exactly NAME's value there: not zsh's [subscript] or
# :modifier, nor a character a longer expansion would take.
AFTER_NAME = frozenset(" \t\r\n/\"';&|)<>")


def _named_only_as_expansion(line, name, assignments):
    """Whether the line names `name` only in $NAME or ${NAME}, followed by a character in AFTER_NAME, and in at
    most `assignments` plain NAME= at the start of a word. Any other spelling, such as `read NAME`, `-vNAME`,
    `R=NAME`, `${NAME::=x}`, `$NAME:t` or `$=NAME`, may set it or read it otherwise."""
    seen = 0
    for match in re.finditer(re.escape(name) + r"(?!\w)", line):
        before, at = line[:match.start()], match.end()
        after = line[at:at + 1]
        if before and (before[-1].isalnum() or before[-1] == "_"):
            if re.search(r"(?:^|[^\w-])-+[A-Za-z0-9]*$", before):
                return False                     # an option that takes the name joined to it, such as -vNAME
            continue                             # part of a longer name
        if re.search(r"(?:^|[\s'\"=])-+$", before):
            continue                             # an option word such as mktemp's -d: no name starts with -
        if before.endswith("${"):
            follow = line[at + 1:at + 2]
            if after != "}" or before[:-2].endswith(("$", "\\")) or (follow and follow not in AFTER_NAME):
                return False
            continue
        if before.endswith("$"):
            if before[:-1].endswith(("$", "\\")) or (after and after not in AFTER_NAME):
                return False
            continue
        if after == "=" and (not before or before[-1] in " \t\r\n;&|({"):
            seen += 1
            if seen > assignments:
                return False
            continue
        return False
    return True


# The builtins of bash and zsh, its modules' included: only a builtin, run in the shell itself, can set a variable,
# so only a builtin's word can be a variable's name. zsh/files's mkdir, rm and the like set none, and a line that
# loads a module is read as computing a word.
BUILTINS = frozenset("""
- : . [ alias autoload bg bind bindkey break builtin bye caller cap cd chdir clone command compadd comparguments
compcall compctl compdescribe compfiles compgen complete compgroups compquote compset comptags comptry compvalues
continue declare dirs disable disown echo echotc echoti emulate enable eval exec exit export false fc fg float
functions getcap getln getopts hash help history integer jobs kill let limit local log logout mapfile nameref
noglob nocorrect pcre_compile pcre_match pcre_study popd print printf private pushd pushln pwd r read readarray
readonly rehash repeat return sched set setcap setopt shift shopt source strftime suspend syserror sysopen sysread sysseek
syswrite test times trap true ttyctl type typeset ulimit umask unalias unfunction unhash unlimit unset unsetopt vared
wait whence where which zcompile zcurses zdelattr zformat zftp zgdbmpath zgetattr zle zlistattr zmodload zparseopts
zprof zpty zregexparse zselect zsetattr zsocket zstat zstyle zsystem ztcp ztie zuntie
""".split())
# Builtins that take no variable's name from any word, and read none as arithmetic, which may assign: a computed word
# given to one names no variable. zsh reads the words of return, shift, break, continue and exit as arithmetic, so
# they are not here. printf and print are, when their first word is a literal format that converts only text.
NAME_FREE_BUILTINS = frozenset("""
: [ test echo cd chdir pushd popd pwd kill true false type whence where which times jobs bg fg disown suspend
""".split())
TEXT_FORMAT = re.compile(r"(?:[^%]|%%|%[-+ #0]*[0-9]*(?:\.[0-9]*)?[sbqQ])*")


def _changes_folders(line):
    """Why a line changes the folder a later cd enters, which no reading of its words shows, as a list."""
    found = []
    if re.search(r"(?i)(?<!\w)cdpath(?!\w)", line):
        found.append("it names CDPATH, which changes the folder a later cd enters, and no reading of the words "
                     "shows which")
    flat = line.lower().replace("_", "")
    if "cdablevars" in flat or "autocd" in flat:
        found.append("it names cdable_vars or auto_cd, which make cd read a variable's value or run a folder's name "
                     "as a cd, and no reading of the words shows which")
    return found


# -- walking -----------------------------------------------------------------------------------------------------

class _Walker:
    def __init__(self, aliases, hosts, found=None, functions=None):
        self.aliases, self.hosts, self.out = aliases, tuple(hosts), []
        self.found = [] if found is None else found        # the parser's line-level reasons, and the walk's
        self.functions = set() if functions is None else functions
        self.function_clears = {}                # each function the walk has read: whether its body clears values
        # The one reading of a variable (decision 0022, Q119): the whole line, the texts the walk parsed, whether a
        # reading was used, whether to read as though the line computes a word, whether it names HOME, the
        # temporary folder the hook reads, and the paths the line's mktemp calls make.
        self.line, self.texts, self.used, self.computes, self.home_named = "", [], False, False, False
        self.seen_compute = False                # a builtin got a computed word: it may name any variable
        self.marks = set()                       # _Parser.marks, for every text the walk parsed
        self.names_ok, self.tmp, self.made = {}, None, set()

    def parser(self, text, depth):
        self.texts.append(text)
        return _Parser(text, 0, depth, self.found, self.functions, self.marks)

    def note(self, why):
        if why not in self.found:
            self.found.append(why)

    def walk_list(self, items, ctx, via, line_start):
        for index, (chain, separator) in enumerate(items):
            if separator == "&":                 # a background job: what it sets may not reach this shell
                scope = ctx.copy()
                self.walk_chain(chain, scope, via, line_start and index == 0)
                ctx.absorb(scope)
            else:
                self.walk_chain(chain, ctx, via, line_start and index == 0)

    def walk_chain(self, chain, ctx, via, first_of_line):
        pipelines, ops = chain
        scoped = False
        for k, pipeline in enumerate(pipelines):
            conditional = k > 0                  # after && or ||: an assignment there makes its name not literal
            if scoped and ops[k - 1] != "&&":
                ctx.unknown_folder("a cd earlier in the line may not have run")
            target = self._cd_target(pipeline)
            if target is not False:
                self.walk_command(pipeline[0], ctx, via, piped_in=False, conditional=conditional)
                if target is not None:
                    ctx.cd_folders.append(target.text)
                leading = (k == 0 and not ctx.subshell and (first_of_line or (ops and ops[0] == "&&")))
                if not leading:
                    ctx.cwd, ctx.cwd_reason = None, ("a cd inside a subshell" if ctx.subshell else
                                                     "a cd or pushd that is not the leading command")
                elif target is None:
                    ctx.cwd, ctx.cwd_reason = None, "cd to a folder that cannot be known"
                elif target.dynamic:
                    ctx.cwd, ctx.cwd_reason = None, "cd to a variable or substitution"
                else:
                    ctx.cwd = _compose(ctx.cwd, target.text)
                    if ctx.cwd is None:
                        ctx.cwd_reason = ctx.cwd_reason or "the folder cannot be known"
                    scoped = not first_of_line
                continue
            if len(pipeline) == 1:
                self.walk_command(pipeline[0], ctx, via, piped_in=False, conditional=conditional)
                continue
            for j, command in enumerate(pipeline):
                # Each runs in a subshell in bash; zsh runs the last in this shell. Either way what it sets may
                # or may not reach this shell.
                scope = ctx.copy()
                self.walk_command(command, scope, via, piped_in=j > 0, conditional=True,
                                  stdin=self._known_output(pipeline[j - 1], ctx) if j > 0 else None)
                ctx.absorb(scope)
        if scoped:
            ctx.unknown_folder("a cd earlier in the line may not have run")

    def _known_output(self, command, ctx):
        """The text a command prints, when the line holds it: echo or printf of literal words."""
        if command[0] != "simple":
            return None
        words = [self._resolve(word, ctx) for word in command[1]]
        while words and words[0].assign:
            words = words[1:]
        if not words or not all(word.literal for word in words) or _key(words[0].text) not in ("echo", "printf"):
            return None
        args = [word.text for word in words[1:]]
        if _key(words[0].text) == "printf":
            return "\n".join(arg.replace("\\n", "\n") for arg in args)
        return " ".join(arg for arg in args if not re.fullmatch(r"-[neE]+", arg)).replace("\\n", "\n")

    @staticmethod
    def _cd_target(pipeline):
        """False when the pipeline is not a lone cd, pushd or popd; else its folder word, or None if unknowable."""
        if len(pipeline) != 1 or pipeline[0][0] != "simple":
            return False
        words = [w for w in pipeline[0][1]]
        while words and words[0].assign:
            words = words[1:]
        if words and words[0].bare and words[0].text in ("builtin", "command"):
            words = words[1:]
        if not words or not words[0].bare or words[0].text not in ("cd", "pushd", "popd", "chdir"):
            return False
        if words[0].text == "popd":
            return None
        operands = [w for w in words[1:] if not (w.bare and re.fullmatch(r"-[LPe@]+|--", w.text))]
        if not operands:
            return None if words[0].text == "pushd" else _literal("~")
        word = operands[0]
        if word.bare and (word.text == "-" or re.fullmatch(r"[+-]\d+", word.text)):
            return None
        return word

    def walk_subs(self, words, ctx, via):
        for word in words:
            for commands in word.subs:
                self.walk_list(commands, ctx.copy(subshell=True, in_sub=True), via, False)

    def walk_records(self, records, ctx, via):
        for record in records:
            if record["target"] is not None:
                self.walk_subs([record["target"]], ctx, via)
            for commands in record["body_subs"]:
                self.walk_list(commands, ctx.copy(subshell=True, in_sub=True), via, False)

    def walk_command(self, command, ctx, via, piped_in, conditional=False, stdin=None):
        kind = command[0]
        conditional = conditional or getattr(command, "conditional", False)
        if kind == "subshell":
            inner = ctx.copy(subshell=True)
            inner.fds.update(self._fds(command[2]))
            self.walk_list(command[1], inner, via, False)
            self._redirect_only(command[2], ctx, via)
        elif kind == "function":
            # Its body is read where it is defined, as commands that may run, so a name it sets is unknown from
            # here on. A call then forgets every value only when the body ran a command that can set any variable.
            cleared, ctx.cleared = ctx.cleared, False
            self.walk_command(command[2], ctx, via, piped_in=False, conditional=True)
            self.function_clears[command[1]] = ctx.cleared
            ctx.cleared = cleared or ctx.cleared
        elif kind == "brace":                    # { ...; } runs in this shell, its redirections around it
            saved = dict(ctx.fds)
            ctx.fds.update(self._fds(command[2]))
            self.walk_list(command[1], ctx, via, False)
            ctx.fds = saved
            self._redirect_only(command[2], ctx, via)
        elif kind == "keyword":
            self.walk_subs(command[1], ctx, via)
            words = command[1]
            if words and words[0].bare and words[0].text == "[[" and not ctx.reading and any(
                    w.dynamic or w.text in ("-eq", "-ne", "-lt", "-le", "-gt", "-ge") for w in words):
                self.seen_compute = True         # [[ a -eq b ]] reads a and b as arithmetic, which may assign
            if words and words[0].bare and words[0].text in ("for", "select") and len(words) > 1:
                ctx.assign(words[1].text, None, True)          # the loop sets its name
                for word in words:
                    for name in word.assigns:
                        ctx.assign(name, None, True)
        elif kind == "group":
            self.walk_subs(command[2], ctx, via)
            for body in command[1]:
                self.walk_list(body, ctx, via, False)
            self._redirect_only(command[3], ctx, via)
        else:
            self.simple(command[1], command[2], ctx, via, piped_in, conditional, stdin)

    @staticmethod
    def _fds(records):
        """{fd: record} for the input redirections among records, the last for each fd winning."""
        found = {}
        for record in records:
            fd = _input_fd(record)
            if fd is not None:
                found[fd] = record
        return found

    def _remember(self, entry, ctx):
        for write in entry["writes"]:
            if not write.get("dynamic") and write["path"]:
                ctx.written.add(_compose(entry.get("cwd") or ".", write["path"]) or write["path"])

    def _redirect_only(self, records, ctx, via):
        self.walk_records(records, ctx, via)
        records = self._resolve_records(records, ctx)
        writes, reads = _redirect_writes(records), _redirect_reads(records)
        if writes or reads:
            entry = self._dict(None, [], {}, ctx, via, writes=writes, reads=reads)
            self.out.append(entry)
            self._judge_paths(entry)

    # -- the one reading of a variable (decision 0022, Q119) ---------------------------------------------------------
    def readable(self, name):
        """Whether the walk may read the value of the variable `name`: the line names it nowhere but in one plain
        assignment and in $NAME or ${NAME}, it is not one of the shells' own, and the line computes no word that
        may name it. $$ is the shell's process id, digits, which name no guarded file."""
        if name == "$":
            return True
        if self.computes or (name.upper() in SHELL_OWN and name != "TMPDIR") or name.upper().startswith(
                SHELL_OWN_PREFIXES):
            return False
        if name not in self.names_ok:
            self.names_ok[name] = _named_only_as_expansion(self.line, name, 1)
        return self.names_ok[name]

    def _tilde(self, word):
        """A word whose unquoted head holds a ~ the shell expands from HOME, when the line may set HOME."""
        return (self.computes or self.home_named) and bool(re.search(r"(?:^|[=:])~", word.head or ""))

    def _value(self, word, ctx):
        """The word's text with each variable `readable` allows replaced by its value, or None when a piece is
        anything else. An unquoted value that bash would split or glob gives None: zsh does neither."""
        if word is None:
            return None
        if not word.dynamic:
            if re.search(r"(?:^|[=:])~", word.head or ""):
                self.used = True
                if self._tilde(word):
                    return None
            return word.text
        if word.static or not word.segs:
            return None
        parts = []
        for seg in word.segs:
            if seg[0] == "t":
                parts.append(seg[1])
                continue
            if seg[0] != "v":
                return None
            self.used = True
            value = ctx.known(seg[1]) if self.readable(seg[1]) else None
            if value is None or (not seg[2] and (value == "" or ctx.ifs or re.search(r"[\s*?\[]", value))):
                return None
            parts.append(value)
        return "".join(parts)

    def _in_temp(self, path):
        """Whether a path is in the session's temporary folder, which the hook reads, or in a folder a `mktemp` in
        the line made, with no `..` in it. A word such as dd's of=PATH is judged by its PATH."""
        match = re.match(r"[\w-]+=", path)
        for candidate in [path] + ([path[match.end():]] if match else []):
            if ".." in candidate.split("/"):
                continue
            for root in [self.tmp] + sorted(self.made):
                root = (root or "").rstrip("/")
                if root and (candidate == root or candidate.startswith(root + "/")):
                    return True
        return False

    def _resolve(self, word, ctx):
        """The word as the guards judge it. A variable's value is never read into a word: the word stays not
        literal, and only its `value` (for an assignment) and its `tmp` (for a write's path) carry the reading. A
        ~ the line may change the meaning of is not literal."""
        if word is None:
            return word
        if not word.dynamic:
            if re.search(r"(?:^|[=:])~", word.head or ""):
                self.used = True
            if self._tilde(word):
                clone = Word(word.text, True, word.quoted, word.subs, word.head,
                             "it holds ~, the home folder, and the line may set HOME", word.segs, word.assigns, True)
                return clone
            return word
        if word.static or not word.segs:
            return word
        text = self._value(word, ctx)
        if text is None:
            return word
        clone = Word(word.text, True, word.quoted, word.subs, word.head, word.why, word.segs, word.assigns)
        clone.value = text
        clone.tmp = text if self._in_temp(text) else None
        return clone

    def _resolve_records(self, records, ctx):
        return [dict(record, target=self._resolve(record["target"], ctx))
                if record["target"] is not None and record["op"] not in ("<<", "<<-") else record
                for record in records]

    def _mktemp(self, word, ctx):
        """The value of NAME=$(mktemp ...): a literal path in the folder mktemp makes it in, when that folder is
        known. With no template, or with -t, that is the temporary folder; a template with a folder names it; -p
        DIR or --tmpdir=DIR names DIR. Else None."""
        segs = word.segs or []
        name = word.assign[0] if word.assign else None
        if name is None or word.static or len(segs) != 2 or segs[0] != ("t", name + "=") or segs[1][0] != "s":
            return None
        lists = word.subs[0] if len(word.subs) == 1 else []
        if len(lists) != 1 or len(lists[0][0][0]) != 1 or len(lists[0][0][0][0]) != 1:
            return None
        command = lists[0][0][0][0][0]
        if command[0] != "simple" or command[2]:
            return None
        texts = [self._value(w, ctx) for w in command[1]]
        if not texts or None in texts or _key(texts[0]) != "mktemp":
            return None
        folder, template, i = None, None, 1
        tmp = ctx.known("TMPDIR") if self.readable("TMPDIR") else None
        while i < len(texts):
            text = texts[i]
            if text in ("-p", "--tmpdir") and i + 1 < len(texts):
                folder, i = texts[i + 1], i + 2
                continue
            if text.startswith("--tmpdir="):
                folder = text.split("=", 1)[1]
            elif text == "-t":
                folder = folder or tmp
            elif re.fullmatch(r"-[dqu]+|--(directory|quiet|dry-run)", text):
                pass
            elif text.startswith("-") or template is not None:
                return None
            else:
                template = text
            i += 1
        if template is not None and "/" in template:
            folder = posixpath.dirname(template)
        elif template is None or folder is None:
            folder = folder or (tmp if template is None else ".")
        if folder is None or not _absolute(folder) or folder.startswith("~"):
            return None
        made = f"{folder.rstrip('/') or '/'}/mktemp-{name}"
        self.made.add(made)
        return made

    def simple(self, words, records, ctx, via, piped_in, conditional=False, stdin=None):
        self.walk_subs(words, ctx, via)
        self.walk_records(records, ctx, via)
        assigns = [name for word in words for name in word.assigns]
        resolved = [self._resolve(word, ctx) for word in words]
        records = self._resolve_records(records, ctx)
        own, i = {}, 0
        while i < len(resolved) and resolved[i].assign:
            name, value = resolved[i].assign
            own[name] = (value, resolved[i].dynamic)
            i += 1
        writes, reads = _redirect_writes(records), _redirect_reads(records)
        bad = next((name for name in own if _runs_text_env(name)), None)
        if bad is not None:
            entry = self._dict(None, [], own, ctx, via, writes=writes, reads=reads,
                               unresolved=f"it sets {bad}, from which a shell runs text no reading shows")
            self.out.append(entry)
            return
        if i == len(resolved):
            for original, word in zip(words, resolved):
                name, value = word.assign
                if word.dynamic:
                    value = (word.value[word.value.index("=") + 1:] if word.value is not None and "=" in word.value
                             else self._mktemp(original, ctx))
                if re.match(r"[A-Za-z_]\w*\+=", word.head or ""):
                    ctx.assign(name, None, True)     # NAME+= is no plain assignment
                    continue
                # zsh drops an assignment whose redirection fails, so one with a redirection may not hold.
                ctx.assign(name, value, conditional or bool(records))
            ctx.env.update(own)               # NAME=value alone: it stays for the rest of this shell
            if writes or reads:
                entry = self._dict(None, [], own, ctx, via, writes=writes, reads=reads)
                self.out.append(entry)
                self._judge_paths(entry)
            for name in assigns:
                ctx.assign(name, None, True)
            return
        if own and _key(resolved[i].text) in SPECIAL_BUILTINS:
            for name in own:                     # POSIX mode keeps an assignment in front of a special builtin
                ctx.assign(name, None, True)
        self.cond_now = conditional
        self.dispatch(resolved[i:], own, writes, records, ctx, via, piped_in, None, ctx.cwd, ctx.cwd_reason, False,
                      stdin)
        for name in assigns:                     # ${NAME:=...} sets NAME
            ctx.assign(name, None, True)

    def _dict(self, program, args, own, ctx, via, writes=(), cwd=None, cwd_reason=None, cleared=False,
              unresolved=None, runtime=None, use_ctx_cwd=True, reads=()):
        env = {} if cleared else {k: v for k, v in ctx.env.items()}
        env.update(own)
        return {
            "program": program, "args": [w.text for w in args],
            "dynamic_args": [k for k, w in enumerate(args) if w.dynamic],
            "message_args": [],
            "env": {k: (v[0] if v is not None else None) for k, v in env.items()},
            "env_dynamic": sorted(k for k, v in env.items() if v is not None and v[1]),
            "env_cleared": cleared,
            "wrappers": list(via), "in_substitution": ctx.in_sub, "in_subshell": ctx.subshell,
            "unresolved": unresolved, "runtime_args": runtime,
            "cwd": ctx.cwd if use_ctx_cwd else cwd, "cwd_unresolved": ctx.cwd_reason if use_ctx_cwd else cwd_reason,
            "cd_folders": list(ctx.cd_folders) if (ctx.cwd if use_ctx_cwd else cwd) is None else [],
            "writes": list(writes), "reads": list(reads), "config_writes": [],
            "config_env": sorted({k for k in CONFIG_ENV if k in env} | ({"HOME"} if cleared else set())),
            "ssh_env": sorted(k for k in SSH_ENV if env.get(k) is not None),
            "git": None, "gh": None,
        }

    # -- deciding words --------------------------------------------------------------------------------------------
    @staticmethod
    def _judge_paths(entry):
        """A write's or a read's path decides what a command acts on: one that is not literal is unresolved."""
        if entry["unresolved"]:
            return
        for kind, items in (("writes to", entry["writes"]), ("reads", entry["reads"])):
            for item in items:
                if item.get("dynamic") and not item["path"].startswith(("<(", ">(", "=(")):
                    entry["unresolved"] = (f"it {kind} `{item['path']}`, which is not literal, so no guard can tell "
                                           f"which file it is")
                    return

    @staticmethod
    def _judge_args(entry, args):
        """For git and gh, the subcommand and each argument a guard reads decide what runs: one that is not literal
        makes the call unresolved. Message bodies, and the arguments of git's read-only subcommands, do not."""
        if entry["unresolved"] or not (entry["git"] or entry["gh"]):
            return
        skip = set(entry["message_args"])
        if entry["git"]:
            facts = entry["git"]
            if facts["subcommand"] in GIT_ARGS_READ_BY_NONE and not facts["alias"]:
                skip |= set(range(len(facts["globals"]) + 1, len(args)))
        else:
            for k, word in enumerate(args):
                name = word.text.split("=")[0]
                if name in GH_TEXT_VALUES:
                    skip.add(k if "=" in word.text else k + 1)
        for k, word in enumerate(args):
            if word.dynamic and k not in skip:
                hint = "; quote it, or write the value itself"
                if entry["git"] and entry["git"]["subcommand"] == "push":
                    hint = "; to push the current branch, write it as `git push -u origin HEAD`"
                entry["unresolved"] = (f"its word `{word.text}` decides what {entry['program']} does, and is not "
                                       f"literal: {word.why}{hint}")
                return

    # -- one command -----------------------------------------------------------------------------------------------
    def dispatch(self, words, own, writes, records, ctx, via, piped_in, runtime, cwd, cwd_reason, cleared,
                 stdin=None):
        first = words[0]
        args = words[1:]
        if not ctx.reading and self._may_take_a_name(first, args):
            self.seen_compute = True             # a reading runs in another program, which sets none of ours
        env = {} if cleared else dict(ctx.env)
        env.update(own)
        reads = _redirect_reads(records)

        def emit(program, unresolved=None, **extra):
            entry = self._dict(program, args, own, ctx, via, writes, cwd, cwd_reason, cleared, unresolved, runtime,
                               use_ctx_cwd=False, reads=reads)
            entry["env"] = {k: (v[0] if v is not None else None) for k, v in env.items()}
            entry["env_dynamic"] = sorted(k for k, v in env.items() if v is not None and v[1])
            entry["config_env"] = sorted({k for k in CONFIG_ENV if k in env} | ({"HOME"} if cleared else set()))
            entry["ssh_env"] = sorted(k for k in SSH_ENV if env.get(k) is not None)
            for key, value, via_name in _env_config(env):
                entry["config_writes"].append({"key": key, "value": value, "op": "set", "via": via_name,
                                               "guarded": guarded_key(key)})
            entry.update(extra)
            self.out.append(entry)
            self._judge_paths(entry)
            return entry

        if first.dynamic:
            if ctx.speculative and not may_name(first):
                # Text read only because it may be a command: a program word that cannot become a judged
                # program's name refuses nothing by itself; the words after it are judged as git's and gh's.
                entry = emit(first.text)
                self._may_be_judged([first] + args, -1, own, ctx, via, cwd, cwd_reason, cleared)
                return entry
            return emit(first.text, f"the program word `{first.text}` is not literal: {first.why}")
        name = first.text.rsplit("/", 1)[-1]
        if name.lower().endswith(".exe"):
            name = name[:-4]
        if name.lower() in CASELESS:
            name = name.lower()
        deep = ctx.depth >= MAX_DEPTH
        if deep and name in READ - {"git", "gh"}:
            return emit(name, f"the line nests shells, eval or sh -c text {MAX_DEPTH} deep, and the parser does not "
                              f"read `{first.text}` there")
        if name in self.functions and self.function_clears.get(name, True):
            ctx.clear()                          # a function whose body may set any variable
        bad = next((n for n in own if _runs_text_env(n)), None)
        if bad is not None:
            return emit(name, f"it sets {bad}, from which a shell runs text no reading shows")
        if "/" in first.text and (_compose(cwd or ".", first.text) or first.text) in ctx.written:
            return emit(name, f"it runs `{first.text}`, a file the line itself wrote, whose program no reading shows")

        line = self._changes_words(name, args, ctx, via, cwd, cwd_reason, own, writes)
        if line:
            return emit(name, line)
        child = self._with_secrets(words) if name not in WRAPPER_OPTIONS or deep else None   # wrappers first
        if child is not None:
            names, inner = child
            bad = next((word for word in names + inner[:1] if word.dynamic), None)
            if bad is not None:
                return emit(name, f"`ws.py with-secrets` is given `{bad.text}`, which is not literal: {bad.why}")
            # The program it starts gets each NAME from the secrets file, a value no guard sees.
            secret_env = dict(own)
            secret_env.update({word.text: ("", True) for word in names})
            self.dispatch(inner, secret_env, [], [], ctx.copy(depth=ctx.depth + 1), via + ["ws.py with-secrets"],
                          False, runtime, cwd, cwd_reason, cleared)
            secrets_child = True
        else:
            secrets_child = False

        if name == "exec" and not args:
            ctx.fds.update(self._fds(records))   # exec 3<<< '...': the shell keeps the redirection
        if name in WRAPPER_OPTIONS and not deep:
            unwrapped = self._unwrap(name, args)
            bad = next((word for word in args if word.dynamic), None) if unwrapped is None else None
            if bad is not None and name != "command":       # command -v $p looks a name up and runs nothing
                return emit(name, f"`{bad.text}` is one of {name}'s own words and is not literal ({bad.why}), so no "
                                  f"guard can tell which program runs")
            if unwrapped is not None:
                inner, extra, unset, clear, chdir, split = unwrapped
                own_words = args[:len(args) - len(inner)]
                bad = next((word for word in own_words if word.dynamic and not (word.assign and name in (
                    "env", "sudo") and ASSIGNMENT.match(word.head or ""))), None)
                if bad is not None:
                    return emit(name, f"`{bad.text}` is one of {name}'s own words and is not literal ({bad.why}), "
                                      f"so no guard can tell which program runs")
                own2 = dict(own)
                own2.update(extra)
                for variable in unset:
                    own2[variable] = None
                if chdir is not None:
                    cwd, cwd_reason = ((None, "env -C names a variable or substitution") if chdir[1]
                                       else (_compose(cwd, chdir[0]), cwd_reason))
                if split is not None:
                    text = split[0] + " " + " ".join(shlex.quote(w.text) for w in inner)
                    return self._run_text(text, split[1] or any(w.dynamic for w in inner), name + " -S", words,
                                          own, writes, ctx, via, cwd, cwd_reason, reads)
                if name == "sudo" and inner and self._sudo_shell(own_words):
                    # sudo -s and -i join the words into a line their shell runs, as eval does.
                    return self._run_text(" ".join(w.text for w in inner), any(w.dynamic for w in inner),
                                          "sudo -s", words, own, writes, ctx, via, cwd, cwd_reason, reads)
                bad = next((n for n in extra if _runs_text_env(n)), None)
                if bad is not None:
                    return emit(name, f"it sets {bad}, from which a shell runs text no reading shows")
                if name == "xargs" and inner:
                    marks = self._replace_strings(own_words)
                    inner = [_filled(w, "xargs puts its input there") if any(m in w.text for m in marks) else w
                             for w in inner]
                if inner:
                    if clear:
                        own2 = dict(extra)
                    return self.dispatch(inner, own2, writes, records, ctx, via + [name], piped_in,
                                         "xargs" if name == "xargs" else runtime, cwd, cwd_reason, cleared or clear,
                                         stdin)
                own, cleared = own2, cleared or clear
                env = {} if cleared else dict(ctx.env)
                env.update(own)
        if name == "jobs" and not deep and any(w.text == "-x" for w in args):
            k = next(k for k, w in enumerate(args) if w.text == "-x")
            if k + 1 < len(args):                # jobs -x runs its words, with job ids replaced
                return self.dispatch(args[k + 1:], own, writes, records, ctx, via + ["jobs -x"], piped_in, runtime,
                                     cwd, cwd_reason, cleared, stdin)
        if name == "eval" and not deep:
            dynamic = any(w.dynamic for w in args)
            text = " ".join(w.text for w in args)
            ctx.forced += 1                      # an assignment eval runs is no plain one
            try:
                self._run_text(text, dynamic, "eval", words, own, writes, ctx, via, cwd, cwd_reason, reads)
            finally:
                ctx.forced -= 1
            if dynamic:
                ctx.clear()
            return None
        if name == "watch" and not deep:
            return self._watch(words, own, writes, records, ctx, via, runtime, cwd, cwd_reason, cleared, reads, emit)
        if (name in SHELL_PROGRAMS or name in SHELL_SOURCES) and not deep:
            entry = self._shell(name, args, own, writes, records, ctx, via, piped_in, emit, cwd, cwd_reason, stdin)
            if name in SHELL_SOURCES:
                ctx.clear()
            return entry
        if name in VAR_SETTERS or (name in SETS_WITH_V and any(
                re.fullmatch(r"-\w*[vp]\w*", w.text) for w in args if w.bare)):
            # A setter that names a variable makes it not literal from here on, whatever it held (the plan's
            # rule); one whose name the line cannot read makes every variable so. export only with a value.
            if name in SETS_WITH_V:            # printf -v NAME, print -v NAME, wait -p NAME
                at = next(k for k, w in enumerate(args) if w.bare and re.fullmatch(r"-\w*[vp]\w*", w.text))
                target = args[at + 1] if at + 1 < len(args) else None
                if target is None or target.dynamic:
                    ctx.clear()
                elif re.match(r"[A-Za-z_]\w*", target.text):
                    ctx.assign(re.match(r"[A-Za-z_]\w*", target.text).group(0), None, True)
                args = []
            for k, word in enumerate(args):
                if name in ("read", "mapfile", "readarray") and k and args[k - 1].bare and re.fullmatch(
                        r"-[dptnNuiOsCc]", args[k - 1].text):
                    continue                     # an option's value, such as read -d $'\0'
                head = word.assign[0] if word.assign else (word.text.split("=")[0] if "=" in word.text else None)
                if head and _runs_text_env(head):
                    return emit(name, f"it sets {head}, from which a shell runs text no reading shows")
                if word.assign and name in NAMES_ONLY_SETTERS and not ctx.in_sub:
                    ctx.env[word.assign[0]] = (word.assign[1], word.dynamic)
                if word.dynamic and not word.assign:
                    ctx.clear()
                    continue
                named = re.match(r"[A-Za-z_]\w*", head or word.text)
                if named and (name != "export" or head):
                    ctx.assign(named.group(0), None, True)
        if name == "unset":
            for word in args:
                if not word.text.startswith("-"):
                    ctx.env[word.text] = None
        if name == "find" and not deep:
            entry = emit("find")
            entry["writes"] = list(writes) + _find_deletes(args)
            self._judge_paths(entry)
            self._find(args, own, writes, ctx, via, cwd, cwd_reason, cleared)
            return entry

        entry = emit(name)
        entry["writes"] = list(writes) + _program_writes(name, args)
        self._judge_paths(entry)
        if name == "git":
            facts, config_writes, file_writes, nested, messages = _git(args, env, cwd, cwd_reason, ctx,
                                                                       self.aliases)
            entry["git"] = facts
            entry["config_writes"] = config_writes + [w for w in entry["config_writes"]]
            entry["writes"] += file_writes
            entry["message_args"] = messages
            for text, dynamic, folder_note, label in nested:
                inner_ctx = ctx.copy(depth=ctx.depth + 1)
                if folder_note:
                    inner_ctx.cwd, inner_ctx.cwd_reason = None, f"it runs in {folder_note}"
                else:
                    inner_ctx.cwd, inner_ctx.cwd_reason = cwd, cwd_reason
                inner_ctx.env = dict(env)
                self._nested(text, dynamic, label, inner_ctx, via)
        elif name == "gh":
            facts, messages = _gh(args, env, self.hosts)
            entry["gh"] = facts
            entry["message_args"] = messages
        entry["dynamic_args"] = [k for k in entry["dynamic_args"] if k not in entry["message_args"]]
        self._judge_paths(entry)
        self._judge_args(entry, args)
        self._remember(entry, ctx)
        if name not in READ and name not in NEVER_RUN and name not in self.functions and not secrets_child:
            self._readings(name, args, own, records, ctx, via, cwd, cwd_reason, cleared, piped_in, stdin)
        return entry

    def _may_take_a_name(self, first, args):
        """Whether this command may set a variable whose name a computed word spells: its program word is not
        literal, or it is a builtin, not one of NAME_FREE_BUILTINS, given a word that is not literal or a subscript.
        A function the line defines is read where it is defined, its body's builtins with them."""
        if first.dynamic:
            return True
        name = first.text.rsplit("/", 1)[-1]
        if name not in BUILTINS:
            return False
        if name in ("let", "integer", "float", "repeat") or (name in ("declare", "typeset", "local", "export",
                                                                       "readonly") and any(
                re.fullmatch(r"[-+]\w*[iEF]\w*", word.text) for word in args)):
            return True                          # arithmetic, which may assign
        if name in NAME_FREE_BUILTINS or (name in ("printf", "print") and args and args[0].literal
                                          and not args[0].text.startswith("-")
                                          and TEXT_FORMAT.fullmatch(args[0].text)):
            return False                         # zsh reads a number's argument, %d or %*s, as arithmetic
        # A computed word, or a subscript, which bash reads as arithmetic in a name such as unset 'a[$i]'.
        return any(word.dynamic or re.search(r"\[(?![0-9@*]*\])", word.text) for word in args)

    # -- lines that change what a word means (rows F30, F31) ---------------------------------------------------
    def _changes_words(self, name, args, ctx, via, cwd, cwd_reason, own, writes):
        """Why a command changes what a literal word later runs or names, or None: an alias, a global alias, a
        named folder (hash -d), a command-hash entry (hash NAME=PATH) or a trap. A trap's text is also read."""
        operands = [w for w in args if not (w.bare and w.text.startswith("-"))]
        if name == "alias" and any("=" in w.text for w in operands):
            return ("it defines an alias, which changes what a word later in the line runs, and no reading of the "
                    "words shows that")
        if name == "hash" and (any("=" in w.text for w in operands) or any(
                w.bare and re.fullmatch(r"-\w*d\w*", w.text) for w in args)):
            return ("it sets a named folder or a command-hash entry, which changes what a word later in the line "
                    "names or runs")
        if name == "trap":
            words = [w for w in args if not (w.bare and w.text in ("--", "-p", "-l"))]
            if len(words) >= 2 and words[0].text not in ("-", ""):
                self._run_text(words[0].text, words[0].dynamic, "trap", [_literal("trap")] + args, own, writes, ctx,
                               via, cwd, cwd_reason)
                return ("it sets a trap, whose text runs later, when a signal or the shell's exit comes, which no "
                        "reading of the line's order shows")
        return None

    # -- ws.py with-secrets (Q53) ----------------------------------------------------------------------------------
    @staticmethod
    def _replace_strings(own_words):
        """The strings xargs replaces with its input: -I, -J, -i, --replace."""
        marks, k = set(), 0
        while k < len(own_words):
            text = own_words[k].text
            if text in ("-I", "-J") and k + 1 < len(own_words):
                marks.add(own_words[k + 1].text)
                k += 1
            elif text.startswith(("-I", "-J")) and len(text) > 2:
                marks.add(text[2:])
            elif text.startswith("-i") or text.startswith("--replace"):
                marks.add(text.split("=", 1)[1] if "=" in text else (text[2:] if text.startswith("-i") and
                                                                      len(text) > 2 else "{}"))
            k += 1
        return {m for m in marks if m}

    @staticmethod
    def _with_secrets(words):
        """(NAME words, program words) when the command is `ws.py with-secrets NAME ... -- PROGRAM`: ws.py or its
        launcher is the program, or the script a Python or a shell runs; else None."""
        key, at = _key(words[0].text), None
        if key in STARTERS:
            at = 0
        elif key in PYTHONS or key in SHELL_PROGRAMS:
            k = 1
            while k < len(words) and words[k].text.startswith("-"):
                if words[k].text in ("-c", "-m") or (key in SHELL_PROGRAMS and "c" in words[k].text[1:]):
                    return None              # code or a module, not a script
                k += 2 if key in PYTHONS and words[k].text in ("-X", "-W") else 1
            if k < len(words) and not words[k].dynamic and _key(words[k].text) in STARTERS:
                at = k
        if at is None:
            return None
        rest = words[at + 1:]
        if rest and not rest[0].dynamic and _key(rest[0].text) in STARTERS:
            rest = rest[1:]                      # the launcher's ws.py
        start = next((k for k, word in enumerate(rest) if word.text == "with-secrets"), None)
        if start is None:
            return None
        rest = rest[start + 1:]
        end = next((k for k, word in enumerate(rest) if word.text == "--"), None)
        if end is None or end + 1 >= len(rest):
            return None
        return rest[:end], rest[end + 1:]

    @staticmethod
    def _sudo_shell(own_words):
        for word in own_words:
            text = word.text
            if text in ("--shell", "--login"):
                return True
            if text.startswith("-") and not text.startswith("--"):
                for flag in text[1:]:
                    if flag in "si":
                        return True
                    if flag in WRAPPER_OPTIONS["sudo"][0]:
                        break
        return False

    def _watch(self, words, own, writes, records, ctx, via, runtime, cwd, cwd_reason, cleared, reads, emit):
        """watch's own options end at its first operand (row F19). With -x it runs its words; else it joins them
        into a line `sh -c` runs."""
        args, i, exec_mode = words[1:], 0, False
        while i < len(args):
            text = args[i].text
            if args[i].dynamic:
                return emit("watch", f"`{text}` is one of watch's own words and is not literal ({args[i].why})")
            if text == "--":
                i += 1
                break
            if not text.startswith("-") or text == "-":
                break
            if text.startswith("--"):
                option = text.split("=")[0]
                exec_mode = exec_mode or option == "--exec"
                if option in ("--interval", "--equexit") and "=" not in text:
                    i += 1
            else:
                for position, flag in enumerate(text[1:]):
                    exec_mode = exec_mode or flag == "x"
                    if flag in "nq":
                        if position == len(text) - 2:
                            i += 1
                        break
            i += 1
        rest = args[i:]
        if not rest:
            return emit("watch")
        if exec_mode:
            return self.dispatch(rest, own, writes, records, ctx, via + ["watch -x"], False, runtime, cwd,
                                 cwd_reason, cleared)
        return self._run_text(" ".join(w.text for w in rest), any(w.dynamic for w in rest), "watch", words, own,
                              writes, ctx, via, cwd, cwd_reason, reads)

    # -- readings of a program the parser does not read ---------------------------------------------------------
    def _readings(self, name, args, own, records, ctx, via, cwd, cwd_reason, cleared, piped_in, stdin):
        """A program the parser does not read may run its words. Each reading is judged as a command of its own,
        and the line is refused when any is (the one rule's readings)."""
        args = [_filled(w, f"{name} may put its input there") if not w.dynamic and PLACEHOLDER.search(w.text)
                else w for w in args]
        messages = set()
        for k, word in enumerate(args):
            option = word.text.split("=")[0]
            if option in MESSAGE_FLAGS and not word.dynamic:
                messages.add(k if "=" in word.text else k + 1)
        fed = piped_in or stdin is not None or any(
            record["op"] in ("<", "<<", "<<-", "<<<", "<&", "<>") for record in records)
        inner = ctx.copy(depth=ctx.depth + 1, reading=True)
        # A literal word naming a program a guard judges is read as that program's command (row F28). When the
        # program is fed standard input, it may add that input to the command's words (row F34).
        for k, word in enumerate(args):
            if k in messages or word.dynamic or _key(word.text) not in JUDGED:
                continue
            before = len(self.out)
            self.dispatch(args[k:], dict(own), [], [], inner.copy(), via + [f"{name} may run"], False, None, cwd,
                          cwd_reason, cleared)
            if fed:
                for entry in self.out[before:]:
                    entry["unresolved"] = entry["unresolved"] or (
                        f"{name} is fed standard input, which it may add to the words of the `{word.text}` it runs")
        # A word that is not literal may become git or gh: the words after it are judged as theirs.
        self._may_be_judged(args, None, own, inner, via, cwd, cwd_reason, cleared, messages)
        if name in INTERPRETERS:
            return
        # Text that may be a command is judged as one: each quoted or non-literal argument, and known text on its
        # standard input.
        for k, word in enumerate(args):
            if k in messages or not (word.quoted or any(seg[0] == "v" for seg in word.segs or ())):
                continue
            self._speculate(word.text, f"{name} text", inner, via, cwd, cwd_reason)
            option = re.match(r"-{1,2}[\w-]+=", word.text)
            if option and word.text.split("=")[0] not in MESSAGE_FLAGS:   # --pager='...' as --pager '...'
                self._speculate(word.text[option.end():], f"{name} text", inner, via, cwd, cwd_reason)
        if stdin is not None:
            self._speculate(stdin, f"{name} standard input", inner, via, cwd, cwd_reason)
        for record in records:
            if record["op"] in ("<<", "<<-") and record["body"] is not None and not record["body_dynamic"]:
                self._speculate(record["body"], f"{name} standard input", inner, via, cwd, cwd_reason)
            elif record["op"] == "<<<" and record["target"] is not None:
                self._speculate(record["target"].text, f"{name} standard input", inner, via, cwd, cwd_reason)

    def _may_be_judged(self, args, only, own, ctx, via, cwd, cwd_reason, cleared, messages=()):
        """For each word that is not literal (or only the word at `only`), judge the words after it as git's and as
        gh's. A reading with no words after it runs nothing; a gh reading whose next word is literal and no gh
        command of gh's own is gh's error, not a command."""
        for k, word in enumerate(args):
            if (only is not None and k != only + 1) or (only is None and (not word.dynamic or k in messages)):
                continue
            if not may_name(word, ("git", "gh")):
                continue
            rest = args[k + 1:]
            if not rest:
                continue
            for judged in ("git", "gh"):
                nxt = rest[0]
                if judged == "gh" and nxt.literal and not nxt.text.startswith("-") and nxt.text not in GH_COMMANDS:
                    continue
                self.dispatch([_literal(judged)] + rest, dict(own), [], [], ctx.copy(),
                              via + [f"`{word.text}` may be {judged}"], False, None, cwd, cwd_reason, cleared)

    def _speculate(self, text, label, ctx, via, cwd, cwd_reason):
        inner = ctx.copy(depth=ctx.depth + 1, cwd=cwd, cwd_reason=cwd_reason, speculative=True, subshell=False)
        self.walk_list(self.parser(text, inner.depth).parse_list(), inner, via + [label], True)

    def _nested(self, text, dynamic, label, ctx, via):
        before = len(self.out)
        self.walk_list(self.parser(text, ctx.depth).parse_list(), ctx.copy(subshell=False), via + [label], True)
        if dynamic:
            for entry in self.out[before:]:
                entry["unresolved"] = entry["unresolved"] or f"{label} runs text that holds a variable or substitution"

    def _run_text(self, text, dynamic, label, words, own, writes, ctx, via, cwd, cwd_reason, reads=()):
        """eval, sh -c, env -S, watch, sudo -s, a trap: the text is a command line of its own."""
        inner = ctx.copy(depth=ctx.depth + 1, cwd=cwd, cwd_reason=cwd_reason)
        inner.env = dict(ctx.env)
        inner.env.update(own)
        if label == "eval":
            inner = ctx                       # eval runs in this shell: its cd and exports stay
            inner.depth += 1
        before = len(self.out)
        self.walk_list(self.parser(text, inner.depth).parse_list(), inner if label == "eval" else
                       inner.copy(subshell=False), via + [label], label != "eval")
        if label == "eval":
            inner.depth -= 1
        if dynamic:
            reason = f"{label} runs text that holds a variable or substitution, or another word that is not literal"
            for entry in self.out[before:]:
                entry["unresolved"] = entry["unresolved"] or reason
            if len(self.out) == before:
                entry = self._dict(_key(words[0].text), words[1:], own, ctx, via, writes, cwd,
                                   cwd_reason, unresolved=reason, use_ctx_cwd=False)
                self.out.append(entry)
        if writes or reads:
            entry = self._dict(None, [], own, ctx, via, writes=writes, cwd=cwd, cwd_reason=cwd_reason,
                               use_ctx_cwd=False, reads=reads)
            self.out.append(entry)
            self._judge_paths(entry)
        return None

    def _shell(self, name, args, own, writes, records, ctx, via, piped_in, emit, cwd, cwd_reason, stdin=None):
        """A shell, or `source` and `.`, which run a script in this shell. Its own words decide what runs; its
        script operand of standard input or a process substitution is read as the text it holds (row F33)."""
        i, has_c, reads_stdin = 0, False, False
        while i < len(args) and name not in SHELL_SOURCES:
            text = args[i].text
            if args[i].dynamic and not text.startswith(("<(", "=(")):   # it may be an option or the script
                return emit(name, f"`{text}` is one of {name}'s own words and is not literal ({args[i].why}), so no "
                                  f"guard can tell what it runs")
            if text in ("--", "-"):
                i += 1 if text == "--" else 0
                break
            if text in ("-o", "+o", "-O", "+O", "--rcfile", "--init-file"):
                i += 2
                continue
            if text.startswith("--"):
                i += 1
                continue
            if re.fullmatch(r"[-+][A-Za-z]+", text):
                has_c = has_c or (text[0] == "-" and "c" in text)
                reads_stdin = reads_stdin or (text[0] == "-" and "s" in text)
                i += 1
                continue
            break
        if name in SHELL_SOURCES and args and args[0].text == "--":
            i = 1
        reads = _redirect_reads(records)
        if has_c:
            if i < len(args):
                return self._run_text(args[i].text, args[i].dynamic, name + " -c", [_literal(name)] + args, own,
                                      writes, ctx, via, cwd, cwd_reason, reads)
            return emit(name)
        script = args[i] if i < len(args) and not reads_stdin else None
        fd = 0
        if script is not None:
            if script.text.startswith(("<(", "=(")) and script.subs:
                return self._script_text(self._substituted_text(script, ctx), name, script.text[:2] + "...)", args,
                                         own, writes, ctx, via, cwd, cwd_reason, reads, emit)
            if script.dynamic:
                return emit(name, f"{name}'s script `{script.text}` is not literal: {script.why}")
            if not SCRIPT_ON_STDIN.fullmatch(script.text):
                return emit(name)              # a script: out of reach, and said so
            match = SCRIPT_FD.fullmatch(script.text)
            fd = int(match.group(1) or match.group(2)) if match else 0
        # The script comes from file descriptor fd: the line's last redirection of it on this command, else one a
        # group, a subshell or an earlier exec gave this shell (row F33).
        record = self._fds(records).get(fd) or ctx.fds.get(fd)
        if record is None:
            if fd != 0:
                return emit(name, f"{name} reads its script from file descriptor {fd}, which no guard can read")
            if piped_in:                       # text piped into a shell stays unresolved, known or not
                return emit(name, "text is piped into a shell")
            return emit(name)
        if record["op"] in ("<<", "<<-") and record["body"] is not None:
            return self._run_text(record["body"], record["body_dynamic"], name + " <<", [_literal(name)] + args,
                                  own, writes, ctx, via, cwd, cwd_reason, reads)
        if record["op"] == "<<<" and record["target"] is not None:
            return self._run_text(record["target"].text, record["target"].dynamic, name + " <<<",
                                  [_literal(name)] + args, own, writes, ctx, via, cwd, cwd_reason, reads)
        target = record.get("target")
        if record["op"] in ("<", "<>") and target is not None and target.text.startswith(("<(", "=(")):
            return self._script_text(self._substituted_text(target, ctx), name, "< " + target.text[:2] + "...)",
                                     args, own, writes, ctx, via, cwd, cwd_reason, reads, emit)
        if record["op"] in ("<", "<>") and target is not None and not target.dynamic:
            return emit(name)                  # a script read from a file
        return emit(name, f"{name} reads its script from file descriptor {fd}, which no guard can read")

    def _script_text(self, text, name, label, args, own, writes, ctx, via, cwd, cwd_reason, reads, emit):
        if text is None:
            return emit(name, f"{name} runs a script that is another command's output, which no guard reads")
        return self._run_text(text, False, f"{name} {label}", [_literal(name)] + args, own, writes, ctx, via, cwd,
                              cwd_reason, reads)

    def _substituted_text(self, word, ctx):
        """The text a process substitution prints, when it is one echo or printf of literal words."""
        lists = word.subs[0] if word.subs else []
        if len(lists) != 1 or len(lists[0][0][0]) != 1 or len(lists[0][0][0][0]) != 1:
            return None
        return self._known_output(lists[0][0][0][0][0], ctx)

    def _find(self, args, own, writes, ctx, via, cwd, cwd_reason, cleared):
        i = 0
        while i < len(args):
            if args[i].bare and args[i].text in ("-exec", "-execdir", "-ok", "-okdir"):
                label = "find " + args[i].text
                j, segment = i + 1, []
                while j < len(args):
                    text = args[j].text
                    if text == ";" or (text == "+" and segment and segment[-1].text.endswith("{}")):
                        break
                    segment.append(args[j])
                    j += 1
                if segment:
                    supplied = any("{}" in w.text for w in segment)
                    segment = [_filled(w, "find puts each file there") if "{}" in w.text else w for w in segment]
                    inner_cwd, inner_reason = cwd, cwd_reason
                    if args[i].text in ("-execdir", "-okdir"):
                        inner_cwd, inner_reason = None, "find -execdir runs in each file's folder"
                    self.dispatch(segment, own, [], [], ctx.copy(depth=ctx.depth + 1), via + [label], False,
                                  "find -exec" if supplied else None, inner_cwd, inner_reason, cleared)
                i = j + 1
            else:
                i += 1

    @staticmethod
    def _unwrap(name, args):
        """(command words, env added, names unset, env cleared, chdir, split text) or None when the wrapper runs
        nothing: `command -v git`, or a bare `env` that prints the environment is a command of its own."""
        short_values, long_values = WRAPPER_OPTIONS[name]
        extra, unset, clear, chdir, split, i = {}, [], False, None, None, 0
        while i < len(args):
            word, text = args[i], args[i].text
            if text == "--":
                i += 1
                break
            if name in ("env", "sudo") and word.assign:
                extra[word.assign[0]] = (word.assign[1], word.dynamic)
                i += 1
                continue
            if name == "env" and "=" in text and not text.startswith("-"):
                extra[text.split("=", 1)[0]] = (text.split("=", 1)[1], word.dynamic)   # env takes any NAME=
                i += 1
                continue
            if name == "env" and text == "-":
                clear, i = True, i + 1
                continue
            if not text.startswith("-") or text == "-":
                break
            if name == "nice" and re.fullmatch(r"-\d+", text):
                i += 1
                continue
            if name == "command" and re.fullmatch(r"-[pvV]*[vV][pvV]*", text):
                return None
            if text.startswith("--"):
                option, equals, value = text[2:].partition("=")
                if option in long_values and not equals and i + 1 < len(args):
                    value_word = args[i + 1]
                    value, dynamic = value_word.text, value_word.dynamic
                    i += 1
                else:
                    dynamic = word.dynamic
                kind = _ENV_OPTIONS.get("--" + option) if name == "env" else None
                if name == "env" and option == "ignore-environment":
                    clear = True
                if kind == "unset":
                    unset.append(value)
                elif kind == "chdir":
                    chdir = (value, dynamic)
                elif kind == "split":
                    split = (value, dynamic)
                i += 1
                continue
            j = 1
            while j < len(text):
                flag = text[j]
                if name == "env" and flag == "i":
                    clear = True
                if flag in short_values:
                    if j + 1 < len(text):
                        value, dynamic = text[j + 1:], word.dynamic
                    elif i + 1 < len(args):
                        value, dynamic = args[i + 1].text, args[i + 1].dynamic
                        i += 1
                    else:
                        value, dynamic = "", False
                    kind = _ENV_OPTIONS.get("-" + flag) if name == "env" else None
                    if kind == "unset":
                        unset.append(value)
                    elif kind == "chdir":
                        chdir = (value, dynamic)
                    elif kind == "split":
                        split = (value, dynamic)
                    break
                j += 1
            i += 1
        if name == "timeout" and i < len(args):
            i += 1                              # the duration
        inner = args[i:]
        if not inner and split is None:
            return None
        return inner, extra, unset, clear, chdir, split


def analyze(command, aliases=None, hosts=("github.com",), tmpdir=None):
    """One dict per simple command in a shell command line. See the module's docstring for the fields.

    aliases: git's configured aliases {name: expansion}, read by the caller; None when not known.
    hosts: the gh hosts that count as known; any other is unresolved.
    tmpdir: the session's temporary folder, which `$TMPDIR` names; by default the hook's own TMPDIR, or /tmp."""
    tmp = _resolvable_tmp(os.environ.get("TMPDIR") if tmpdir is None else tmpdir)

    def walk(computes):
        walker = _Walker(aliases, hosts)
        walker.line, walker.tmp, walker.computes = command or "", tmp, computes
        walker.home_named = not _named_only_as_expansion(command or "", "HOME", 0)
        try:
            walker.walk_list(walker.parser(command or "", 0).parse_list(), _Context(values={"TMPDIR": tmp}), [],
                             True)
        except RecursionError:
            walker.out = [walker._dict(None, [], {}, _Context(), [],
                                       unresolved="the command line nests too deeply to read")]
        return walker

    # The walk reads a value as though the line computed no word that may name a variable; when it read one and
    # the line does compute such a word (a builtin given a computed word, anywhere in the texts the walk parsed, a
    # _Parser mark, or zmodload, which may add builtins), it walks again reading none.
    walker = walk(False)
    if walker.used and (walker.seen_compute or walker.marks or "zmodload" in (command or "")):
        walker = walk(True)
    for why in _changes_folders(command or ""):
        walker.note(why)
    for why in walker.found:
        walker.out.append(walker._dict(None, [], {}, _Context(), [], unresolved=why))
    return walker.out


def unresolved(command, aliases=None, hosts=("github.com",), tmpdir=None):
    """The one rule, for every shell guard (decision 0022): why the shell may run the command otherwise than any
    guard can read it, or None. It is unresolved when a word that decides what runs, or what it acts on, is not
    literal; when a line changes what a later word means; or when the parser cannot read the line as the shells
    do. Each such call is also in analyze()'s output with its "unresolved" reason, so a guard that judges every
    call refuses it there too."""
    for call in analyze(command, aliases, hosts, tmpdir):
        if call["unresolved"]:
            return call["unresolved"]
    return None
