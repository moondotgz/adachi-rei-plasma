# Adachi Rei for KDE Plasma

Burnt orange and slate for a [MacTahoe](https://github.com/vinceliuice/MacTahoe-kde) dark desktop. The colours were picked from an Adachi Rei wallpaper: orange hair, slate bridge, mauve jacket and the blue glow of a phone.

![Controls, terminal and folders in orange and slate](preview.png)

| Part | How it's made |
|---|---|
| Plasma colour scheme | included |
| Kvantum app style | included |
| Ghostty theme | included |
| Folder icons | recoloured from your installed MacTahoe icons |
| GTK 3 and 4 theme | recoloured from your installed MacTahoe GTK theme |

## Install

You need Plasma 6 and Python 3, plus these for the matching parts:

- [MacTahoe-kde](https://github.com/vinceliuice/MacTahoe-kde) and Kvantum
- [MacTahoe-icon-theme](https://github.com/vinceliuice/MacTahoe-icon-theme) for the folders
- [MacTahoe-gtk-theme](https://github.com/vinceliuice/MacTahoe-gtk-theme) for GTK apps

```sh
./install.sh             # install and switch
./install.sh --glass     # the same, plus glass app icons
./install.sh --no-apply  # only install, then pick it in System Settings
./install.sh --remove    # back to MacTahoe
```

Restart open apps afterwards. For Ghostty, add `theme = Adachi Rei` to its config. After updating MacTahoe, run `./build.py` to recolour the new version.

## Glass app icons

![App icons as tinted glass tiles in the same colours](glass-icons.png)

`./install.sh --glass` looks at the apps you have installed and draws a glass tile for each one:

- known apps get their logo, common tools get a symbol
- everything else, including games, keeps its own icon set into the glass. That happens on your computer, no app artwork is included here
- colours snap to the closest shade in the palette

It needs `rsvg-convert` (librsvg) and Pillow. After installing new apps, run `glass-icons/build.py` again. To change an icon, edit `glass-icons/apps.py`: logos are names from [Simple Icons](https://simpleicons.org), symbols are names from [Phosphor](https://phosphoricons.com), and the matching SVG goes in `logos/` or `symbols/`.

Apps whose launcher points straight at an image file can't be themed.

## Palette

| | Normal | Bright |
|---|---|---|
| Black | `#373f4b` | `#807d93` |
| Red | `#e8554a` | `#ff7f66` |
| Green | `#7fae9e` | `#9dcaba` |
| Yellow | `#e9a15b` | `#f6c083` |
| Blue | `#9faae7` | `#bcc5f7` |
| Magenta | `#c58fa8` | `#e0aac3` |
| Cyan | `#84b4c4` | `#a6d0de` |
| White | `#c9c5d6` | `#f4f1fa` |

Accent `#cf604e`, background `#20232b`, text `#d6d2e0`, cursor `#ee7450`

## Credits and licence

GPL-3.0-or-later. The colour scheme and Kvantum style are modified from vinceliuice's MacTahoe-kde (LGPL-3.0). App logos are from Simple Icons (CC0) and symbols from Phosphor (MIT); the logos are still trademarks of their owners.

Adachi Rei is a character by Missile39. The wallpaper that inspired the colours is illustrated by [katorea](https://x.com/katorea_0139) and is on the [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3342890148); it isn't included here. This is an unofficial fan project.
