#!/usr/bin/env python3
"""plasmalint: static checks for KDE Plasma 6 QML against the plasma-polish Floor and Reflex rules.

Reads files only; never changes anything. Standard library only. Run with `python3 -I`.

    python3 -I plasmalint.py <path> [<path> ...] [--json] [--strict]

A path may be a .qml file, a metadata.json, a contents/config/main.xml or a folder (searched
recursively; build/, dist/, .git/ and node_modules/ are skipped).

Levels:
  FLOOR   breaks a hard rule (theme, accessibility, Plasma 6 API, config contract). Exit code 1.
  REFLEX  a habit that usually hurts; keep it only with a reason written next to it.
  NOTE    worth a look; never blocks.

Silence one line with a trailing comment naming the rule and the reason:
    color: "black"   // plasma-polish: allow hard-colour splash has no colour scheme at runtime
A waiver without a reason is itself reported.

SPDX-License-Identifier: GPL-3.0-or-later
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

SKIP_DIRS = {"build", "dist", ".git", "node_modules", "__pycache__", "harness"}
NAMED_COLOURS = {
    "black", "white", "red", "green", "blue", "yellow", "gray", "grey", "orange", "purple",
    "darkgray", "darkgrey", "lightgray", "lightgrey", "silver", "navy", "teal", "maroon",
}
TEXT_TYPES = re.compile(r"(^|\.)(Label|Text|Heading|TextEdit|TextField|TextArea|Title)$")
CONTROL_TYPES = re.compile(r"(^|\.)(CheckBox|Switch|RadioButton|SpinBox|Slider|ComboBox|TextField)$")
ICON_BUTTON_TYPES = re.compile(r"(^|\.)(ToolButton|Button|RoundButton)$")
GEOMETRY_KEYS = re.compile(
    r"^\s*(width|height|implicitWidth|implicitHeight|x|y|"
    r"Layout\.(preferred|minimum|maximum)(Width|Height)|"
    r"(anchors\.)?(margins|leftMargin|rightMargin|topMargin|bottomMargin)|spacing|radius)\s*:\s*(?P<val>\d+(\.\d+)?)\s*(//.*)?$"
)
WAIVER = re.compile(r"//\s*plasma-polish:\s*allow\s+([\w-]+)\s*(.*)$")


class Finding:
    def __init__(self, level: str, path: pathlib.Path, line: int, rule: str, message: str):
        self.level, self.path, self.line, self.rule, self.message = level, path, line, rule, message

    def as_dict(self) -> dict:
        return dict(level=self.level, file=str(self.path), line=self.line, rule=self.rule, message=self.message)

    def __str__(self) -> str:
        return f"{self.level:6} {self.path}:{self.line}  [{self.rule}] {self.message}"


class Block:
    def __init__(self, type_name: str, start: int):
        self.type, self.start, self.lines = type_name, start, []


def strip_strings_and_comments(line: str) -> str:
    """Remove string contents and // comments so braces inside them don't count."""
    out, quote, i = [], None, 0
    while i < len(line):
        c = line[i]
        if quote:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = None
            i += 1
            continue
        if c in "\"'`":
            quote = c
            out.append('""')
            i += 1
            continue
        if line.startswith("//", i):
            break
        out.append(c)
        i += 1
    return "".join(out)


def lint_qml(path: pathlib.Path, findings: list, context: str) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    waivers = {}
    for n, raw in enumerate(lines, 1):
        m = WAIVER.search(raw)
        if m:
            waivers.setdefault(n, set()).add(m.group(1))
            if not m.group(2).strip():
                findings.append(Finding("REFLEX", path, n, "waiver-reason", f"waiver for '{m.group(1)}' gives no reason"))

    def add(level, n, rule, msg):
        if rule in waivers.get(n, ()):  # waived on this line
            return
        findings.append(Finding(level, path, n, rule, msg))

    no_runtime_theme = context in ("sddm", "splash")
    stack: list[Block] = []
    for n, raw in enumerate(lines, 1):
        code = strip_strings_and_comments(raw)
        for blk in stack:
            blk.lines.append((n, raw))

        # imports
        m = re.match(r"^\s*import\s+([\w.]+)(\s+[\d.]+)?", raw)
        if m:
            mod, ver = m.group(1), m.group(2)
            if ".private." in mod or mod.endswith(".private"):
                add("FLOOR", n, "private-api", f"private module {mod}; use public Plasma 6 / Kirigami APIs")
            if mod == "QtQuick.Controls" and ver and ver.strip().startswith("1"):
                add("FLOOR", n, "qt5-import", "QtQuick.Controls 1 is gone in Qt 6")
            if ver and mod.startswith("org.kde.plasma"):
                add("REFLEX", n, "versioned-import", f"versioned import '{mod}{ver}' is Plasma 5 style; drop the version")
            if mod == "org.kde.plasma.core" and ver:
                add("FLOOR", n, "qt5-import", "org.kde.plasma.core with a version is the Plasma 5 API")

        # hard-coded colours
        is_colour_line = re.search(r"(color|Color|colour|background|fill|stroke)\w*\s*:", raw)
        for cm in re.finditer(r"\"(#[0-9A-Fa-f]{3,8})\"|\"([a-zA-Z]+)\"", raw.split("//")[0]):
            hexv, name = cm.group(1), cm.group(2)
            # any "#rrggbb" string is a colour; a bare word only counts on a colour property
            if hexv or (name and name.lower() in NAMED_COLOURS and is_colour_line):
                val = hexv or name
                if no_runtime_theme:
                    add("REFLEX", n, "hard-colour",
                        f"{val}: no colour scheme here, so take it from the project's palette generator, not a hand copy")
                else:
                    add("FLOOR", n, "hard-colour", f"{val}: use a Kirigami.Theme colour role so light and dark both work")
        if re.search(r"Qt\.rgba\(\s*[01](\.0)?\s*,\s*[01](\.0)?\s*,\s*[01](\.0)?\s*,", raw) and not no_runtime_theme:
            add("FLOOR", n, "hard-colour", "Qt.rgba() of black or white: derive from Kirigami.Theme.textColor or backgroundColor")

        # fonts
        if re.search(r"\bfont\.(pointSize|pixelSize)\s*:\s*\d+(\.\d+)?\s*($|//)", raw):
            add("FLOOR", n, "fixed-font",
                "literal font size ignores the user's font settings; use Kirigami.Heading levels, "
                "Kirigami.Theme.smallFont or a multiple of Kirigami.Theme.defaultFont.pointSize")
        if re.search(r"font\.family\s*:\s*\"(?!monospace\")", raw) and not no_runtime_theme:
            add("REFLEX", n, "fixed-family", "hard-coded font family; use Kirigami.Theme fonts (fixedWidthFont for code)")
        if re.search(r"font\.family\s*:\s*\"monospace\"", raw):
            add("NOTE", n, "monospace", "prefer font: Kirigami.Theme.fixedWidthFont (respects the user's fixed-width font)")

        # animation timing
        if re.search(r"\bduration\s*:\s*\d+\s*($|//|;|\})", raw):
            add("REFLEX", n, "fixed-duration",
                "literal duration ignores the animation-speed setting; use Kirigami.Units.shortDuration/longDuration/veryLongDuration")

        # fixed geometry
        gm = GEOMETRY_KEYS.match(code)
        if gm:
            key, val = gm.group(1), float(gm.group("val"))
            if val > 2 and not no_runtime_theme:
                add("REFLEX", n, "fixed-size",
                    f"{key}: {gm.group('val')} px won't scale with fonts, DPI or translations; use Kirigami.Units "
                    "(gridUnit, smallSpacing, largeSpacing, iconSizes.*) or implicit sizes")

        # colour-brightness forks
        if re.search(r"0\.2126\s*\*|0\.299\s*\*", raw):
            add("REFLEX", n, "brightness-fork",
                "light/dark worked out from background brightness; fine for picking artwork, never for colours")

        # untranslated text
        tm = re.match(r"^\s*(text|title|placeholderText|toolTipMainText|toolTipSubText|explanation|label)\s*:\s*\"([^\"]*[A-Za-z][^\"]*)\"", raw)
        if tm:
            add("REFLEX", n, "no-i18n", f"user-visible \"{tm.group(2)[:40]}\" is not wrapped in i18n()/qsTr()")

        # open/close blocks
        om = re.match(r"^\s*(?:[\w.]+\s*:\s*)?([A-Z][\w.]*)\s*\{", code)
        if om:
            stack.append(Block(om.group(1), n))
            stack[-1].lines.append((n, raw))
            opens = code.count("{") - 1
        else:
            opens = code.count("{")
        closes = code.count("}")
        # anonymous braces (functions, JS objects) are tracked so the stack stays aligned
        for _ in range(opens):
            stack.append(Block("", n))
        for _ in range(closes):
            if not stack:
                break
            blk = stack.pop()
            if blk.type:
                check_block(blk, add, no_runtime_theme)


def check_block(blk: Block, add, no_runtime_theme: bool) -> None:
    body = "\n".join(r for _, r in blk.lines)
    # Only this block's own properties: drop text of nested typed blocks for property checks
    own = own_properties(blk)

    if TEXT_TYPES.search(blk.type):
        om = re.search(r"(^|[;{])\s*opacity\s*:\s*(?P<o>0?\.\d+)\s*($|;|\}|//)", own, re.M)
        if om and float(om.group("o")) < 0.7:
            line = line_of(blk, r"(^|[;{])\s*opacity\s*:")
            add("FLOOR", line, "faded-text",
                f"text at opacity {om.group('o')} drops below 4.5:1 on common schemes; use 0.7 or more, "
                "or Kirigami.Theme.disabledTextColor only for things that are truly disabled")

    if CONTROL_TYPES.search(blk.type) and not re.search(r"(^|[;{])\s*(text|Accessible\.name|placeholderText)\s*:", own, re.M):
        if not re.search(r"Kirigami\.FormData\.label", own):
            toggle = re.search(r"(CheckBox|Switch|RadioButton)$", blk.type)
            add("FLOOR" if toggle else "REFLEX", blk.start, "no-name",
                f"{blk.type} has no text and no Accessible.name; screen readers announce nothing"
                + ("" if toggle else " (a FormLayout label on its parent row doesn't name it)"))

    if ICON_BUTTON_TYPES.search(blk.type) and re.search(r"IconOnly", own):
        if not re.search(r"(^|[;{])\s*text\s*:", own, re.M):
            add("FLOOR", blk.start, "no-name", "icon-only button without text: give it text (used for the name and tooltip)")
        elif not re.search(r"ToolTip", own):
            add("REFLEX", blk.start, "no-tooltip", "icon-only button without a tooltip; sighted users can't tell what it does")

    if re.search(r"(^|\.)MouseArea$", blk.type) and re.search(r"on(Clicked|Pressed|DoubleClicked)\s*:", own):
        if not re.search(r"Accessible\.(name|role)", body) and not re.search(r"compactRepresentation", body):
            add("REFLEX", blk.start, "mousearea-control",
                "MouseArea used as a control: no keyboard focus and no accessible name; prefer a real button, "
                "or add activeFocusOnTab, Keys handlers and Accessible.role/name")

    if re.search(r"(^|\.)(MultiEffect|FastBlur|GaussianBlur)$", blk.type):
        add("NOTE", blk.start, "blur", "blur costs GPU on every frame; check the source isn't a flat colour (blurring it changes nothing)")


def own_properties(blk: Block) -> str:
    """Lines of the block at its own nesting depth (children's bodies removed)."""
    depth, out = 0, []
    for i, (_, raw) in enumerate(blk.lines):
        code = strip_strings_and_comments(raw)
        if depth == 1 or i == 0:  # the opening line carries properties on one-line blocks
            out.append(raw)
        depth += code.count("{") - code.count("}")
    return "\n".join(out)


def line_of(blk: Block, pattern: str) -> int:
    for n, raw in blk.lines:
        if re.search(pattern, raw):
            return n
    return blk.start


def lint_metadata(path: pathlib.Path, findings: list) -> None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as e:
        findings.append(Finding("FLOOR", path, 1, "metadata", f"metadata.json doesn't parse: {e}"))
        return
    structure = data.get("KPackageStructure", "")
    if structure == "Plasma/Applet":
        api = str(data.get("X-Plasma-API-Minimum-Version", ""))
        if not api.startswith("6"):
            findings.append(Finding("FLOOR", path, 1, "plasma6",
                                    'Plasma/Applet needs "X-Plasma-API-Minimum-Version": "6.0" or Plasma 6 won\'t load it'))
    plugin = data.get("KPlugin", {})
    for key in ("Id", "Name", "Description", "Version"):
        if not plugin.get(key):
            findings.append(Finding("REFLEX", path, 1, "metadata", f"KPlugin.{key} is empty"))
    if structure == "Plasma/Applet" and not plugin.get("Icon"):
        findings.append(Finding("NOTE", path, 1, "metadata", "KPlugin.Icon is empty; the widget explorer shows a generic icon"))


def lint_config(main_xml: pathlib.Path, findings: list) -> None:
    try:
        root = ET.parse(main_xml).getroot()
    except ET.ParseError as e:
        findings.append(Finding("FLOOR", main_xml, 1, "config", f"main.xml doesn't parse: {e}"))
        return
    keys = [e.get("name") for e in root.iter() if e.tag.endswith("entry") and e.get("name")]
    ui = main_xml.parent.parent / "ui"
    pages = [p for p in ui.glob("config*.qml")] if ui.is_dir() else []
    if not pages:
        return
    text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in pages)
    for k in keys:
        for name in (f"cfg_{k}", f"cfg_{k}Default"):
            if not re.search(rf"property\s+(alias|[\w.]+)\s+{re.escape(name)}\b", text):
                findings.append(Finding("FLOOR", main_xml, 1, "config-contract",
                                        f"key '{k}' has no '{name}' property on any config page "
                                        "(Plasma 6 logs errors and Defaults/Apply misbehave)"))


def context_of(path: pathlib.Path) -> str:
    parts = {p.lower() for p in path.parts}
    if any("sddm" in p for p in parts) or path.name == "Main.qml" and (path.parent / "theme.conf").exists():
        return "sddm"
    if "splash" in parts or path.name == "Splash.qml":
        return "splash"
    return "plasma"


def walk(paths: list[str]):
    for p in map(pathlib.Path, paths):
        if p.is_file():
            yield p
            continue
        for f in sorted(p.rglob("*")):
            if f.is_file() and not (set(f.relative_to(p).parts[:-1]) & SKIP_DIRS):
                yield f


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    as_json, strict = "--json" in argv, "--strict" in argv
    if not args or "--help" in argv or "-h" in argv:
        print(__doc__.strip())
        return 0 if args or "--help" in argv else 2
    findings: list[Finding] = []
    seen = 0
    for f in walk(args):
        if f.suffix == ".qml":
            seen += 1
            lint_qml(f, findings, context_of(f))
        elif f.name == "metadata.json" and (f.parent / "contents").is_dir():
            seen += 1
            lint_metadata(f, findings)
        elif f.name == "main.xml" and f.parent.name == "config":
            seen += 1
            lint_config(f, findings)
    order = {"FLOOR": 0, "REFLEX": 1, "NOTE": 2}
    findings.sort(key=lambda x: (order[x.level], str(x.path), x.line))
    if as_json:
        print(json.dumps([f.as_dict() for f in findings], indent=2))
    else:
        for f in findings:
            print(f)
        counts = {k: sum(1 for f in findings if f.level == k) for k in order}
        print(f"\n{seen} files: {counts['FLOOR']} floor, {counts['REFLEX']} reflex, {counts['NOTE']} notes")
    fail = any(f.level == "FLOOR" for f in findings) or (strict and any(f.level == "REFLEX" for f in findings))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
