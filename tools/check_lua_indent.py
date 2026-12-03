#!/usr/bin/env python3
"""Report Lua lines whose leading whitespace contains a space, or with --fix turn it into tabs (the materials indent with tabs).

Usage:
    python tools/check_lua_indent.py [--fix] [PATH ...]    Default paths: solar2d-projects and homework.
"""

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DIRS = ("solar2d-projects", "homework")
LUA_PATTERNS = ("*.lua", ".luacheckrc")

SKIPPED_PARTS = (".scratch",)

# Vendored upstream code keeps its own formatting byte-for-byte.
SKIPPED_SUFFIXES = ("libs/spriteloop.lua", "libs/ponytiled.lua")
SKIPPED_SEGMENTS = ("/com/ponywolf/", "/tools/harness/engine/")

_LONG_OPEN_RE = re.compile(r"\[(=*)\[")
_INDENT_RE = re.compile(r"[ \t]*")
# Body runs to the next ``` line at any indent, so fences nested in list items match too.
_FENCE_RE = re.compile(r"^([ \t]*)```lua[^\n]*\n(.*?)^[ \t]*```", re.MULTILINE | re.DOTALL)


# ------------------------------------------------------------------------------
# Lua lexing

def string_lines(text):
    """Per line of text, True when the line starts inside a string literal."""
    flags = [False]
    i = 0
    n = len(text)

    while i < n:
        char = text[i]

        if char == "\n":
            flags.append(False)
            i += 1

        elif text.startswith("--", i):
            match = _LONG_OPEN_RE.match(text, i + 2)

            if match:
                i = _skip_long(text, match.end(), len(match.group(1)), flags, False)
            else:
                end = text.find("\n", i)
                i = n if end < 0 else end

        elif char == "[":
            match = _LONG_OPEN_RE.match(text, i)

            if match:
                i = _skip_long(text, match.end(), len(match.group(1)), flags, True)
            else:
                i += 1

        elif char in "\"'":
            i = _skip_short(text, i + 1, char, flags)

        else:
            i += 1

    return flags


def _skip_long(text, start, level, flags, is_string):
    close = "]" + "=" * level + "]"
    end = text.find(close, start)
    stop = len(text) if end < 0 else end + len(close)
    flags.extend([is_string] * text.count("\n", start, stop))
    return stop


def _skip_short(text, i, quote, flags):
    n = len(text)

    while i < n:
        char = text[i]

        if char == "\\" and text.startswith("\r\n", i + 1):
            flags.append(True)
            i += 3

        elif char == "\\" and i + 1 < n:
            if text[i + 1] == "\n":
                flags.append(True)
            i += 2

        elif char == quote:
            return i + 1

        elif char == "\n":
            # An unterminated string is a Lua syntax error; let the newline end it.
            return i

        else:
            i += 1

    return i


def _indent_unit(lines, flags):
    """2 spaces per tab when more space-indented lines step in by 2 than by 4 from the line above, else 4."""
    # Steps rather than widths, so a continuation line lined up under a bracket cannot decide the unit.
    steps = {2: 0, 4: 0}
    previous = None

    for line, in_string in zip(lines, flags):
        indent = _INDENT_RE.match(line).group()

        if in_string or not line[len(indent):].strip():
            continue

        if "\t" in indent:
            previous = None
            continue

        step = len(indent) - previous if previous is not None else 0

        if step in steps:
            steps[step] += 1

        previous = len(indent)

    return 2 if steps[2] > steps[4] else 4


def retab(text):
    """Turn space indentation outside string literals into tabs; return the text and the 1-based lines left as they were."""
    lines = text.split("\n")
    flags = string_lines(text)
    unit = _indent_unit(lines, flags)
    left = []

    for index, (line, in_string) in enumerate(zip(lines, flags)):
        indent = _INDENT_RE.match(line).group()

        if in_string or " " not in indent:
            continue

        rest = line[len(indent):]

        if not rest.strip():
            lines[index] = rest
            continue

        columns = sum(unit if char == "\t" else 1 for char in indent)
        tabs, extra = divmod(columns, unit)

        # Spaces that are not whole indent levels align text, and only a person can say what they should become.
        if extra:
            left.append(index + 1)
        else:
            lines[index] = "\t" * tabs + rest

    return "\n".join(lines), left


def space_indented_lines(text):
    """1-based numbers of lines indented with a space, outside string literals."""
    hits = []

    for number, (line, in_string) in enumerate(zip(text.split("\n"), string_lines(text)), start=1):
        if not in_string and " " in _INDENT_RE.match(line).group():
            hits.append(number)

    return hits


# ------------------------------------------------------------------------------
# File scanning

def is_skipped(path, target):
    posix = "/" + path.as_posix()

    # Relative so that a target given inside .scratch/ is still scanned.
    if any(part in SKIPPED_PARTS for part in path.relative_to(target).parts):
        return True

    return posix.endswith(SKIPPED_SUFFIXES) or any(segment in posix for segment in SKIPPED_SEGMENTS)


def _read(path):
    # latin-1 maps every byte to one character, so any encoding scans and rewrites byte for byte.
    return path.read_bytes().decode("latin-1")


def _fences(text):
    """Per ```lua fence: the match, its list-item prefix, the line count before its body, and the body without the prefix."""
    for match in _FENCE_RE.finditer(text):
        prefix = match.group(1)
        # A fence inside a list item indents every body line by its own prefix, which is not Lua indentation.
        body = "\n".join(line[len(prefix):] if line.startswith(prefix) else line for line in match.group(2).split("\n"))
        yield match, prefix, text.count("\n", 0, match.start(2)), body


def check_file(path):
    text = _read(path)

    if path.suffix != ".md":
        return space_indented_lines(text)

    hits = []

    for _, _, offset, body in _fences(text):
        hits.extend(number + offset for number in space_indented_lines(body))

    return hits


def fix_file(path):
    """Retab the file in place; return whether it changed and the 1-based lines left space-indented."""
    text = _read(path)

    if path.suffix != ".md":
        fixed, left = retab(text)
    else:
        pieces = []
        left = []
        position = 0

        for match, prefix, offset, body in _fences(text):
            new_body, body_left = retab(body)
            left.extend(number + offset for number in body_left)
            originals = match.group(2).split("\n")
            restored = [prefix + line if original.startswith(prefix) else line for original, line in zip(originals, new_body.split("\n"))]
            pieces += [text[position:match.start(2)], "\n".join(restored)]
            position = match.end(2)

        pieces.append(text[position:])
        fixed = "".join(pieces)

    if fixed != text:
        path.write_bytes(fixed.encode("latin-1"))

    return fixed != text, left


def candidate_files(target):
    if target.is_file():
        return [target.resolve()]

    patterns = LUA_PATTERNS + ("*.md",)
    return sorted(path for pattern in patterns for path in target.resolve().rglob(pattern))


def main(argv):
    fix = "--fix" in argv
    targets = [Path(arg) for arg in argv if arg != "--fix"] or [REPO_ROOT / name for name in DEFAULT_DIRS]
    fixed_files = 0
    left = 0

    for target in targets:
        if not target.exists():
            print(f"missing path: {target}", file=sys.stderr)
            return 2

        for path in candidate_files(target):
            if is_skipped(path, target.resolve()):
                continue

            if fix:
                changed, numbers = fix_file(path)

                if changed:
                    print(f"Fixed {path}")
                    fixed_files += 1
            else:
                numbers = check_file(path)

            for number in numbers:
                print(f"{path}:{number}")
                left += 1

    if fix and fixed_files:
        print(f"Fixed {fixed_files} file(s).")

    if left:
        hint = " align text and need fixing by hand" if fix else ""
        print(f"{left} space-indented Lua line(s){hint}", file=sys.stderr)
        return 1

    if fix and not fixed_files:
        print("Every Lua line is already indented with tabs.")

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
