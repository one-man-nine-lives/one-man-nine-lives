# One Man Nine Lives

A KDE Plasma 6 suite made by one man and his cat, Casper. Every piece is named half for the human and half for the cat. Everything follows your light or dark theme.

## Install
**Everything at once** (latest release, one download, installs for your user only):
```bash
curl -LO https://github.com/one-man-nine-lives/one-man-nine-lives/releases/latest/download/one-man-nine-lives.tar.gz
tar xf one-man-nine-lives.tar.gz && cd one-man-nine-lives-*/
./install.sh --apply dark --auto     # or --apply light; --auto follows the system light/dark switch
```
`install.sh` prints the extra `sudo` commands for the two system-wide parts: Doorstep (login screen) and Window Perch (window decoration, built from source). Undo everything with `./uninstall.sh`, which restores your previous theme.

**Single parts:** each component is on the [KDE Store](https://store.kde.org/) on its own, so you can get it from System Settings → *Get New…*, or download its archive from the [latest release](https://github.com/one-man-nine-lives/one-man-nine-lives/releases/latest).

**From source:** `git clone https://github.com/one-man-nine-lives/one-man-nine-lives && cd one-man-nine-lives && ./install.sh`

The story behind the suite: <https://one-man-nine-lives.github.io>

## The suite
| Component | Name | Human side | Cat side | Folder | KDE Store category | Status |
|---|---|---|---|---|---|---|
| Global theme | **One Man Nine Lives** | one man | nine lives | [`look-and-feel/one-man-nine-lives`](look-and-feel/one-man-nine-lives) | Plasma 6 Global Themes | ✅ ready (Light + Dark) |
| Lock screen | **Catnap** | a quick nap at the desk | the 16th nap of the day | [`look-and-feel/one-man-nine-lives/catnap`](look-and-feel/one-man-nine-lives/catnap) | Plasma 6 Wallpapers | ✅ ready (lock-screen wallpaper for the Breeze lock screen) |
| Splash screen | **Morning Stretch** | waking up | the first big stretch | [`splash/morning-stretch`](splash/morning-stretch) | Plasma 6 Splashscreens | ✅ ready |
| System watch | **Whiskers** | the beard you forgot to trim | senses trouble before it lands | [`whiskers`](whiskers) | Plasma 6 Widgets + CLI | ✅ ready |
| Colour schemes | **Tabby & Tweed** (Light + Dark) | a tweed jacket | a tabby coat | [`color-scheme/tabby-and-tweed`](color-scheme/tabby-and-tweed) | Plasma 6 Color Schemes | ✅ ready |
| Icons | **Thumbs & Paws** | thumbs | paws | [`icons/thumbs-and-paws`](icons/thumbs-and-paws) | Full Icon Themes | ✅ ready (70 icons, 260 solid system icons + aliases, light and dark; Breeze fills the rest) |
| Login screen (SDDM) | **Doorstep** | coming home | waiting at the door | [`sddm/doorstep`](sddm/doorstep) | Plasma 6 SDDM Login Themes | ✅ ready (door scene, Casper on the doormat) |
| Plasma style + Konsole | **Night Shift** | late-night work | a nocturnal hunter | [`plasma-style/night-shift`](plasma-style/night-shift) | Plasma 6 Themes | ✅ ready (Breeze in Tabby & Tweed colours) |
| Window decoration | **Window Perch** | windows on the screen | the favourite windowsill | [`window-decoration/window-perch`](window-decoration/window-perch) | Plasma 6 Window Decorations | ✅ ready |
| Cursors | **Laser Pointer** | the hand holding it | the cat chasing it | [`cursors/laser-pointer`](cursors/laser-pointer) | Cursors | ✅ ready (SVG cursors; Xcursor needs `xcursorgen` to build) |
| Wallpapers | **Sunbeam** (day + night) | morning light | the warm spot on the floor | [`wallpapers/sunbeam`](wallpapers/sunbeam) | Wallpapers 16:9 / 16:10 | ✅ ready |
| Window title widget | **Name Tag** | a name badge | a collar tag | [`widgets/name-tag`](widgets/name-tag) | Plasma 6 Widgets | ✅ ready |
| Break reminder | **Lap Time** | your lap time | the cat claiming your lap | [`widgets/lap-time`](widgets/lap-time) | Plasma 6 Widgets | ✅ ready |
| Sound theme | **Purr & Ping** | a ping | a purr | [`sounds/purr-and-ping`](sounds/purr-and-ping) | Sound themes | 🚧 recording Casper |

Each component is published on its own in its KDE Store category. The global theme then ties them together and switches between light and dark with the system.

## Using each part
Nothing needs sudo except Doorstep (the login screen), which is installed system-wide.

| Part | Try it | Remove it |
|---|---|---|
| **Everything at once** | `./install.sh --apply dark --auto` (colours, icons, splash, global themes, plasma style, widgets, konsole, window perch) | `./uninstall.sh` (removes all manifest-tracked files, restores previous settings) |
| Morning Stretch | `kpackagetool6 -t Plasma/LookAndFeel -i splash/morning-stretch`, then System Settings → Splash Screen. Preview with `ksplashqml --test --window ./splash/morning-stretch` | `kpackagetool6 -t Plasma/LookAndFeel -r com.github.techonerd.morningstretch` |
| Whiskers | `./whiskers/install.sh`, then add the widget to a panel | `./whiskers/uninstall.sh` |
| Tabby & Tweed | `cp color-scheme/tabby-and-tweed/*.colors ~/.local/share/color-schemes/ && plasma-apply-colorscheme TabbyAndTweedDark` (or `TabbyAndTweedLight`) | `plasma-apply-colorscheme BreezeLight` and delete the two files |
| Thumbs & Paws | `./install.sh icons`, then System Settings → Icons (Thumbs & Paws or Thumbs & Paws Dark) | `rm -r ~/.local/share/icons/thumbs-and-paws*` |

Details are in each folder's README.

## Repository layout
```
look-and-feel/one-man-nine-lives/   global themes Light + Dark + Catnap         ready
splash/morning-stretch/             splash screen                                ready
whiskers/                           system watch: CLI, plugins, live watch, widget  ready
color-scheme/tabby-and-tweed/       light + dark colour schemes + generator      ready
icons/thumbs-and-paws/              icon theme + generator                       started
sddm/doorstep/                      login screen                                 ready
plasma-style/night-shift/           Plasma style + Konsole colours               ready
window-decoration/window-perch/     window decoration (C++ plugin)               ready
cursors/laser-pointer/              cursor theme                                 ready
wallpapers/sunbeam/                 day/night wallpapers                         ready
widgets/name-tag/                   window title widget                          ready
widgets/lap-time/                   break reminder widget + idle helper          ready
sounds/purr-and-ping/               sound theme                                  recording
build.sh                            builds every finished component into dist/
AGENTS.md                           rules for AI agents and contributors
tasks/                              one brief per remaining component, for AI agents
```

## Build release archives
```bash
./build.sh      # dist/: one archive per finished component, ready for the KDE Store or GitHub releases
```

## Rules for every component
- Plasma 6 format only: `metadata.json`, Qt 6 / QML imports, no private Plasma modules.
- Configuration pages declare a `cfg_<key>` and a `cfg_<key>Default` for every key in `main.xml`.
- **Follow the system light/dark theme:** use Kirigami/Plasma theme colours and themed icons, `ColorScheme-Text` for monochrome art, and ship light and dark variants wherever a component can't follow automatically (cursors, wallpapers, global theme).
- Colours come from the Tabby & Tweed palette (`color-scheme/tabby-and-tweed/tools/generate.py`).
- Original work only. Generated artwork is produced by the `tools/` scripts in each folder.
- Ids follow `com.github.techonerd.<name>`; every component stays at 0.1.0 until the whole suite is finished and tested, then all become 1.0.0 together.

## License
All code and artwork are original work by techonerd (Window Perch is a fork of KDE's Breeze decoration, see its README).
- **Code:** GPL-3.0-or-later (`LICENSE`).
- **Artwork** (Casper, icons, cursors, wallpapers, animations, previews): CC BY-SA 4.0 (`LICENSE-ART`).

Reusing or modifying any part? Credit "One Man Nine Lives by techonerd" with a link to this repo, say what you changed and keep the same licences. Every package ships `NOTICE` with these terms.
