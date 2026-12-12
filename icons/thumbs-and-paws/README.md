# Thumbs & Paws

*Thumbs for the human, paws for the cat.* The icon theme of the One Man Nine Lives suite: every icon is a normal, instantly recognisable icon. Casper only shows up where a real cat would: peeking out of a folder, waiting at the door (Home), sitting in front of the screen (Desktop), in the photo (Pictures, images), in the empty bin and head first in the full one, asleep on the warm hard disk, napping in a drawer, sitting in the open box, the shopping bag (Discover) and the envelope (Mail), tilting his head (Help), arching his back (Warning) and guarding the lock (Password). Other folders show what is inside (a record, a clapperboard, a parcel, his toys and treats) or just a plain symbol, and have no cat. Coloured folders (`folder-red`, `folder-blue`…) stay Breeze. Standard symbols stay standard (the terminal is a plain `>_`; Settings is a gear he is pawing at).

![preview](preview.png)

- **Two themes:** `thumbs-and-paws` for light colour schemes (Casper outlined) and `thumbs-and-paws-dark` for dark ones (no outline, as in Doorstep and Catnap). The global themes pick the matching one. Anything not drawn here comes from Breeze (light) or Breeze Dark. Plasma looks for shorter names inside a theme before it asks the parent theme, so without help `audio-volume-change` would land on our `audio-x-generic` and `folder-blue` on our plain folder; the generator copies Breeze's own icon for every such name (394 of them) into `breeze/`, unchanged and credited in `NOTICE`.
- **Sizes:** `scalable/` from 32 px up; `22/` and `16/` are drawn on the pixel grid. Casper is left out of them so the icon stays clear (only his legs stick out of the full bin).
- **Solid system icons:** 260 one-colour drawings for the panel, its pop-ups, the power menu, the dock and Dolphin's sidebar (Wi-Fi, Bluetooth, sound, battery, notifications, power, trash, folders and more), in `system/`. Filled shapes with the details cut out; the unused part of a level is faded, off is a slash, other states are a small corner badge. They use the `ColorScheme` classes, so Plasma recolours them. Where Breeze has a large colour version of a device (printer, mouse, headphones…), that one stays from 32 px up.
- **Original artwork:** drawn in code by `tools/generate.py` from the Tabby & Tweed palette; Casper's head is the same drawing as Doorstep's (`sddm/doorstep/tools/casper_parts.py`).

## Icons (0.1.0)
- **places:** `folder` (inode-directory, folder-open, stock_folder); `folder-home` (user-home); `folder-documents` (folder-text, folder-txt, folder-log); `folder-downloads` (folder-download); `folder-pictures` (folder-images, folder-image, folder-picture); `folder-music` (folder-sound); `folder-videos` (folder-video); `folder-desktop` (user-desktop); `folder-favorites` (folder-bookmark); `folder-git`; `folder-development` (folder-code, folder-java); `folder-network` (folder-remote); `folder-cloud` (folder-dropbox, folder-gdrive, folder-onedrive, folder-owncloud); `folder-templates`; `folder-public` (folder-publicshare, folder-image-people); `folder-locked` (folder-lock, folder-encrypted); `folder-temp` (folder-recent); `folder-games` (folder-godot); `folder-mail`; `folder-book` (folder-library, folder-comic); `folder-android`; `folder-script`; `folder-print`; `folder-root`; `folder-important` (folder-crash); `folder-activities`; `folder-build`; `folder-calculate`; `folder-chart`; `folder-database`; `folder-tar` (folder-deb, folder-rpm, folder-appimage, folder-flatpak, folder-snap, folder-docker); `folder-design` (folder-drawing, folder-paint, folder-blender); `folder-extension`; `folder-html` (folder_html); `folder-language`; `folder-notes`; `folder-podcast`; `folder-presentation`; `folder-sign`; `folder-table`; `folder-trash`; `folder-unlocked` (folder-decrypted); `folder-windows` (folder-mac); `network-server`; `network-workgroup`; `user-trash`; `user-trash-full`
- **apps:** `utilities-terminal` (org.kde.konsole); `system-file-manager` (org.kde.dolphin); `preferences-system` (org.kde.systemsettings, systemsettings); `internet-web-browser` (webbrowser); `internet-mail` (mail-client, kmail, org.kde.kmail2); `accessories-calculator` (kcalc, org.kde.kcalc); `office-calendar` (korganizer, org.kde.korganizer); `plasmadiscover` (muondiscover, org.kde.discover); `spectacle` (ksnapshot, org.kde.spectacle, accessories-screenshot-tool); `system-help` (help-browser, org.kde.khelpcenter)
- **devices:** `drive-harddisk` (drive-harddisk-root); `drive-removable-media` (drive-removable-media-usb, media-removable)
- **actions:** `system-search` (edit-find)
- **status:** `dialog-warning`; `dialog-error`; `dialog-password`
- **mimetypes:** `text-x-generic` (text-plain, text-x-readme); `image-x-generic` (image-png, image-jpeg, image-svg+xml, image-webp, image-gif); `audio-x-generic` (audio-mpeg, audio-x-wav, audio-flac, audio-ogg); `video-x-generic` (video-mp4, video-x-matroska, video-webm); `application-pdf`; `text-x-script` (application-x-shellscript, text-x-python, text-x-csrc, text-x-c++src, application-javascript, text-x-java, application-json, text-html); `package-x-generic` (application-x-archive, application-zip, application-x-compressed-tar, application-x-tar, application-x-7z-compressed, application-x-xz-compressed-tar)
- **system:** 663 names for the solid system icons; the list is in `tools/system_icons.py`

Names in brackets are aliases (symlinks), so apps asking for those names get the same icon.

## Install / try
`./install.sh icons` from the repo root copies both themes to `~/.local/share/icons/`; pick **Thumbs & Paws** or **Thumbs & Paws Dark** in System Settings → Colors & Themes → Icons. Undo: `./uninstall.sh`, or delete `~/.local/share/icons/thumbs-and-paws*`.

## Add or change icons
1. Add a drawing function and an entry in `ICONS` in `tools/generate.py` (64 px drawing, small-size drawing, aliases). Folder emblems are 16-unit glyphs in `GLYPHS`.
   Solid system icons are in `tools/system_icons.py`; they need `python3-skia-pathops` and `python3-fonttools`.
2. `python3 -I tools/generate.py && python3 -I tools/preview.py`
3. Check `preview.png`: both themes, every size. With the cat covered the icon must still read; nothing may blur at 16 px.

Use [freedesktop icon names](https://specifications.freedesktop.org/icon-naming-spec/latest/) so apps pick the icons up.

## Licence and credit
© 2026 techonerd, part of [One Man Nine Lives](https://github.com/one-man-nine-lives/one-man-nine-lives).
Code: GPL-3.0-or-later (`LICENSE`). Artwork: CC BY-SA 4.0 (`LICENSE-ART`). If you reuse or modify it, credit "One Man Nine Lives by techonerd" with a link to the repo, say what you changed, and keep the same licences (see `NOTICE`).
