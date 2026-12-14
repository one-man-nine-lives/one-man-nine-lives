#!/usr/bin/env python3
"""Generate the One Man Nine Lives global themes (Light + Dark) for KDE Plasma 6.

Writes light/ and dark/ Plasma/LookAndFeel packages (metadata.json, contents/defaults, previews)
with the Tabby & Tweed colours, so the pair always matches. Previews need ImageMagick (magick).
Run: python3 -I tools/generate.py      SPDX-License-Identifier: GPL-3.0-or-later
"""
import json
import shutil
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
SUITE = HERE.parent.parent
sys.path.insert(0, str(HERE / "tools"))

VERSION = "0.1.0"

# The parts a theme needs, by KDE Store id: Plasma's package installer fetches them before the theme.
# It takes the first file of each listing, so that file has to hold both the light and dark variant.
STORE = "kns://{}.knsrc/api.kde-look.org/{}"
DEPENDENCIES = [STORE.format(*d) for d in (
    ("colorschemes", 2384141),         # Tabby & Tweed
    ("icons", 2384185),                # Thumbs & Paws
    ("plasma-themes", 2384229),        # Night Shift
    ("icons", 2384187),                # Laser Pointer: both cursors; the cursor route would nest them
    ("window-decorations", 2384143),   # Window Perch
    ("ksplash", 2005164),              # Morning Stretch
)]

VARIANTS = {
    "light": dict(name="One Man Nine Lives Light", scheme="TabbyAndTweedLight", deco="window-perch-light", cursors="laser-pointer", icons="thumbs-and-paws",
                  desc="One Man Nine Lives, light: Tabby & Tweed Light colours, Thumbs & Paws icons, Night Shift style, Window Perch decoration and the Morning Stretch splash."),
    "dark": dict(name="One Man Nine Lives Dark", scheme="TabbyAndTweedDark", deco="window-perch-dark", cursors="laser-pointer-dark", icons="thumbs-and-paws-dark",
                 desc="One Man Nine Lives, dark: Tabby & Tweed Dark colours, Thumbs & Paws icons, Night Shift style, Window Perch decoration and the Morning Stretch splash."),
}

# Suite parts: Tabby & Tweed colours, Thumbs & Paws icons, Night Shift Plasma style, Morning Stretch splash.
# Window Perch decoration: the Aurorae edition, so a Get New install has it too. Laser Pointer cursors (dark cursor in Light, light cursor in Dark). Still Breeze: application style.
# The login screen (SDDM) is system-wide and can't be set by a global theme.
# No [Wallpaper] and no layouts: applying the theme never replaces your wallpaper or touches your panels.
DEFAULTS = """[kdeglobals][KDE]
widgetStyle=Breeze

[kdeglobals][General]
ColorScheme={scheme}

[kdeglobals][Icons]
Theme={icons}

[plasmarc][Theme]
name=night-shift

[kcminputrc][Mouse]
cursorTheme={cursors}

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae
theme=__aurorae__svg__{deco}

[ksplashrc][KSplash]
Theme=com.github.techonerd.morningstretch
"""


def metadata(key: str, v: dict) -> dict:
    return {
        "KPackageStructure": "Plasma/LookAndFeel",
        "KPlugin": {
            "Authors": [{"Email": "techonerd1.0@gmail.com", "Name": "techonerd"}],
            "Category": "",
            "Description": v["desc"],
            "Id": f"com.github.techonerd.onemanninelives.{key}",
            "License": "GPL-3.0-or-later AND CC-BY-SA-4.0",
            "Copyright": "Copyright (C) 2026 techonerd, One Man Nine Lives",
            "Name": v["name"],
            "Version": VERSION,
            "Website": "https://github.com/one-man-nine-lives/one-man-nine-lives",
        },
        "Keywords": "Desktop;Workspace;Appearance;Look and Feel;Cat;Tabby;One Man Nine Lives;",
        "X-KPackage-Dependencies": DEPENDENCIES,
        "X-Plasma-APIVersion": "2",
    }


def main() -> int:
    # Catnap: the lock-screen wallpaper package
    import generate_lockscreen_art
    generate_lockscreen_art.main()

    for key, v in VARIANTS.items():
        pkg = HERE / key
        (pkg / "contents" / "previews").mkdir(parents=True, exist_ok=True)
        (pkg / "metadata.json").write_text(json.dumps(metadata(key, v), indent=4, ensure_ascii=False) + "\n")
        (pkg / "contents" / "defaults").write_text(DEFAULTS.format(scheme=v["scheme"], deco=v["deco"], cursors=v["cursors"], icons=v["icons"]))
        # ship the colour scheme inside the package, like Breeze does, so applying the theme (by hand
        # or by Plasma's automatic light/dark switch) always sets Tabby & Tweed colours
        shutil.copyfile(SUITE / "color-scheme" / "tabby-and-tweed" / f"{v['scheme']}.colors", pkg / "contents" / "colors")
        prev = pkg / "contents" / "previews"
        shot = HERE / "preview" / f"desktop-{key}.jpg"   # a real desktop with the theme applied
        shutil.copyfile(shot, prev / "fullscreenpreview.jpg")
        subprocess.run(["magick", str(shot), "-resize", "600x337!", "-strip", "-define", "png:color-type=2", "-depth", "8",
                        str(prev / "preview.png")], check=True)
        shutil.copyfile(SUITE / "splash" / "morning-stretch" / "contents" / "previews" / "splash.png", prev / "splash.png")
        print(f"wrote {pkg.relative_to(SUITE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
