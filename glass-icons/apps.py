"""Which artwork each app gets. Keys are the Icon= names from the .desktop files."""
# simpleicons.org logos
LOGOS = dict(p.split("=") for p in """Alacritty=alacritty jetbrains-studio=androidstudio anki=anki chrome-blgdilankhbcpipclgpdndahbehalgkh-Default=applemusic
blender=blender calibre-gui=calibreweb chatgpt=openai chromium=googlechrome jetbrains-clion=clion CMakeSetup=cmake davinci-resolve=davinciresolve
io.element.Element=element emacs=gnuemacs EpicGamesLauncher=epicgames filezilla=filezilla firefox=firefoxbrowser github-desktop=github gimp=gimp
jetbrains-idea=intellijidea jetbrains-toolbox=jetbrains kdenlive=kdenlive krita=krita libreoffice-startcenter=libreoffice libreoffice-base=libreofficebase
libreoffice-calc=libreofficecalc libreoffice-draw=libreofficedraw libreoffice-impress=libreofficeimpress libreoffice-math=libreofficemath
libreoffice-writer=libreofficewriter net.lutris.Lutris=lutris modrinth-app=modrinth mpv=mpv mullvad-vpn=mullvad mscore=musescore nvim=neovim
com.obsproject.Studio=obsstudio obsidian=obsidian onlyoffice-desktopeditors=onlyoffice java11-openjdk=openjdk java21-openjdk=openjdk java27-openjdk=openjdk
appimagekit_413b8e736e0d5e7ff850c5dad138a39a_osu=osu osu-trainer=osu net.davidotek.pupgui2=proton
qbittorrent=qbittorrent assistant=qt QtProject-qtcreator=qt qdbusviewer=qt linguist=qt designer=qt com.libretro.RetroArch=retroarch jetbrains-rider=rider
jetbrains-rustrover=rust spotify-launcher=spotify com.stremio.Stremio=stremio syncthingtray=syncthing teamspeak-client=teamspeak org.telegram.desktop=telegram
unityhub=unity unityhub-unity-editor=unity gvim=vim vlc=vlcmediaplayer vmware-workstation=vmware steam_icon_438100=vrchat vscodium=vscodium
org.wireshark.Wireshark=wireshark zed=zedindustries org.vinegarhq.Sober=roblox com.bitwig.BitwigStudio=bitwig virt-manager=qemu
helix=helix fluxer=fluxer helium-browser=heliumbrowser localsend=localsend""".split())
# phosphoricons.com symbols
SYMBOLS = dict(p.split("=") for p in """preferences-system-network=network ark=file-archive btop=pulse btrfs-assistant=tree-structure cachy-update-blue=arrows-clockwise
org.cachyos.hello=hand-waving org.cachyos.KernelManager=cpu cachyos-pi=package cool-retro-term=terminal-window org.coolercontrol.CoolerControl=fan corectrl=gauge
io.github.thetumultuousunicornofdarkness.cpu-x=cpu gay.pancake.lsfg-vk-ui=frame-corners plasmadiscover=storefront droidcam=webcam dev.duxlabs.calendar=calendar-dots
calibre-ebook-edit=pencil-line calibre-viewer=book-open ibus-typing-booster=smiley-wink preferences-desktop-emoticons=smiley filelight=chart-donut
org.flameshot.Flameshot=fire com.github.tchx84.Flatseal=seal-check org.fontforge.FontForge=text-aa org.gnome.font-viewer=text-t foot=footprints
freedownloadmanager=download-simple input-mouse=mouse io.github.xiaoyifang.goldendict_ng=book-bookmark gparted=hard-drives partitionmanager=hard-drive
gpu-screen-recorder=record gsmartcontrol=heartbeat gwenview=image hwloc=tree-structure haruna=play org.pipewire.Helvum=plugs-connected org.rncbc.qpwgraph=graph
hwinfo=info input-remapper=game-controller ibus-setup=translate fcitx=translate accessories-calculator=calculator kate=note-pencil kwrite=notepad kdeconnect=device-mobile
k3b=disc kdiskmark=speedometer input-keyboard=keyboard kitty=cat kmail=envelope kontact-import-wizard=tray-arrow-down utilities-terminal=terminal
konversation=chats ktnef=paperclip kvantum=palette kwalletmanager=wallet io.github.ilya_zlobintsev.LACT=graphics-card cups=printer printer=printer
org.gnome.Meld=git-diff kmenuedit=list micro=pencil-simple milkytracker=piano-keys nvtop=graphics-card occt=thermometer org.openrgb.OpenRGB=lightbulb
com.github.PintaProject.Pinta=paint-brush org.freedesktop.Piper=mouse-simple kontact=address-book qalculate-qt=math-operations org.speedcrunch.SpeedCrunch=equals
QDiskInfo=hard-drive qv4l2=webcam qvidcap=video-camera preferences-desktop-theme=paint-roller org.cachyos.scx-manager=sliders sieveeditor=funnel soundux=speaker-high
spectacle=camera net.mkiol.SpeechNote=microphone dev.lizardbyte.app.Sunshine=sun utilities-system-monitor=pulse vmware-netcfg=network
org.pulseaudio.pavucontrol=sliders-horizontal vkcube=cube vkcubepp=cube wine=wine winetricks=wine org.gnome.Epiphany=globe hypnotix=television
com.usebottles.bottles=beer-bottle preferences-system-windows-script-test=squares-four org.nicotine_plus.Nicotine=share-network pinentry=key""".split())
# Helpers that are hidden from the menu but still show a window.
EXTRA = {"pinentry"}
# Left alone: the trash, and an icon Plasma also uses as a small line symbol.
SKIP = {"user-trash", "computer-apple-ipad-symbolic", ""}
