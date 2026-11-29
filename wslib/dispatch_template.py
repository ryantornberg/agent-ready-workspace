"""The dispatch template: a template file's header and text, its typed placeholders, and how it is filled.

A template file in wslib/templates/ holds header lines, a line ---, then the text a fresh session is sent. The header
names the lowest tier it runs at, whether it counts against a pull request's cap of review sessions, the page that
prints it, the lines a closed reply holds, what the session may write and what it is carried, and each placeholder's
type. This module reads text only, and starts nothing: `ws.py dispatch` (wslib/dispatch.py) fills a template with
it, and the dispatch_templates check parses each file with it, so the two read a file alike.
"""
import re

TEMPLATES = "wslib/templates"
TIERS = ("mechanical", "worker", "driver")      # lowest first
PLACEHOLDER = re.compile(r"<([a-z][a-z ]*[a-z])>")
HEADER = re.compile(r"^(about|tier|cap|page|closes|close|writes|carries|diff|input ([a-z][a-z ]*[a-z])|owes ([^:]+)): (.+)$")
TYPES = ("commit", "path", "paths", "record path", "record paths", "date", "rows", "text file", "choice")
AUTOMATIC = ("tier",)


class DispatchError(RuntimeError):
    pass


class Input:
    """One placeholder's type: "commit", "path or none", "choice fix | other", and so on."""

    def __init__(self, name, spec):
        self.name, self.spec = name, spec.strip()
        self.literal = None
        kind = self.spec
        if kind.startswith("choice "):
            self.kind, self.choices = "choice", [c.strip() for c in kind[len("choice "):].split(" | ")]
            return
        self.choices = ()
        if " or " in kind:
            kind, self.literal = (part.strip() for part in kind.split(" or ", 1))
        if kind not in TYPES:
            raise DispatchError(f'input "{name}" has the type "{self.spec}"; the types are {", ".join(TYPES)}')
        self.kind = kind


class Template:
    def __init__(self, name, text, where=None):
        self.name = name
        where = where or f"{TEMPLATES}/{name}.txt"
        text = text.replace("\r\n", "\n")
        head, cut, body = text.partition("\n---\n")
        if not cut:
            raise DispatchError(f"{where}: no line --- between the header and the text")
        self.body = body.rstrip("\n")
        self.header, self.inputs, self.owes = {}, {}, {}
        for number, line in enumerate(head.split("\n"), 1):
            if not line.strip():
                continue
            match = HEADER.match(line)
            if not match:
                raise DispatchError(f"{where}:{number}: not a header line: {line}")
            if match.group(2):
                self.inputs[match.group(2)] = Input(match.group(2), match.group(4))
            elif match.group(3):
                self.owes[match.group(3).strip()] = [p.strip() for p in match.group(4).split(" | ") if p.strip()]
            else:
                self.header[match.group(1)] = match.group(4).strip()
        self.tier = self.header.get("tier")
        if self.tier not in TIERS:
            raise DispatchError(f"{where}: its tier line names no tier; the tiers are {', '.join(TIERS)}")
        if self.header.get("cap") not in ("yes", "no"):
            raise DispatchError(f"{where}: its cap line says whether it counts against the cap: yes or no")
        if "closes" not in self.header:
            raise DispatchError(f"{where}: its closes line names the text a closed reply holds")
        first = self.body.split("\n", 1)[0]
        if first not in ("Tier: <tier>", f"Tier: {self.tier}"):
            raise DispatchError(f'{where}: the text\'s first line is "Tier: <tier>" or "Tier: {self.tier}", not "{first}"')
        used = set(PLACEHOLDER.findall(self.body))
        for key in ("closes", "writes", "carries"):
            for name in PLACEHOLDER.findall(self.header.get(key, "")):
                if name not in self.inputs and name not in AUTOMATIC:
                    raise DispatchError(f"{where}: its {key} line names <{name}>, which no input declares")
        for name in sorted(used - set(self.inputs) - set(AUTOMATIC)):
            raise DispatchError(f"{where}: the text uses <{name}>, which no input declares")
        for name in sorted(set(self.inputs) - used):
            raise DispatchError(f"{where}: input \"{name}\" is declared and never used")
        for key in ("writes", "carries"):
            for name in PLACEHOLDER.findall(self.header.get(key, "")):
                if self.inputs[name].kind not in ("record path", "record paths", "path", "paths"):
                    raise DispatchError(f"{where}: its {key} line names <{name}>, which is not a path")

    @property
    def counts(self):
        return self.header["cap"] == "yes"

    @property
    def fixed_tier(self):
        return not self.body.startswith("Tier: <tier>")

    def fill(self, values):
        """The text with each placeholder replaced by its value. Nothing else changes."""
        missing = sorted(set(PLACEHOLDER.findall(self.body)) - set(values))
        if missing:
            raise DispatchError(f"no value for <{missing[0]}>")
        return PLACEHOLDER.sub(lambda m: values[m.group(1)], self.body)

    def fill_line(self, key, values):
        return PLACEHOLDER.sub(lambda m: values[m.group(1)], self.header.get(key, ""))

    def closing(self, values):
        """The texts a closed reply holds, each on a line of its own: the closes line's, split at " | ", and what the
        template owes for an input's value, such as the architecture dimension's two closing lines."""
        texts = [t.strip() for t in self.fill_line("closes", values).split(" | ") if t.strip()]
        texts += self.owes.get(values.get("dimension"), [])
        return texts

    def closed(self, reply, values):
        """True when the reply holds every closing text, each on one of its last non-empty lines, as many lines as
        there are texts: a reply missing a line its dimension owes is not closed, and neither is a line quoted
        earlier in the reply. A template whose header says "close: anywhere", such as the red team's, whose reply
        opens with its record's path, has its texts looked for on every line."""
        if not isinstance(reply, str):
            return False
        texts = self.closing(values)
        lines = [line for line in reply.splitlines() if line.strip()]
        if self.header.get("close") != "anywhere":
            lines = lines[-len(texts):] if texts else []
        return all(any(text in line for line in lines) for text in texts)

    def pattern(self):
        pieces, seen, at = [], set(), 0
        for match in PLACEHOLDER.finditer(self.body):
            pieces.append(re.escape(self.body[at:match.start()]))
            group = "p_" + match.group(1).replace(" ", "_")
            pieces.append(f"(?P={group})" if group in seen else f"(?P<{group}>.*?)")
            seen.add(group)
            at = match.end()
        pieces.append(re.escape(self.body[at:]))
        return re.compile("".join(pieces), re.S)

    def matches(self, prompt):
        """The placeholders' values when the prompt is this template filled, else None: a prompt that differs
        anywhere outside a placeholder does not match."""
        found = self.pattern().fullmatch(prompt)
        if not found:
            return None
        return {key[2:].replace("_", " "): value for key, value in found.groupdict().items()}
