#!/bin/bash
# Installe la commande « preparer-paquet » (et le menu « Préparer le paquet iPad ») sur l'ordinateur.
set -e
ICI=$(cd "$(dirname "$0")" && pwd)
DEST="$HOME/.local/share/lecteur-microcassettes"
mkdir -p "$DEST" "$HOME/.local/bin" "$HOME/.local/share/applications"
command -v ffmpeg >/dev/null || sudo pacman -S --needed --noconfirm ffmpeg
install -m644 "$ICI/preparer_paquet.py" "$DEST/"
cat > "$HOME/.local/bin/preparer-paquet" <<EOS
#!/bin/sh
exec /usr/bin/python3 "$DEST/preparer_paquet.py" "\$@"
EOS
chmod 755 "$HOME/.local/bin/preparer-paquet"
cat > "$HOME/.local/share/applications/preparer-paquet-ipad.desktop" <<EOS
[Desktop Entry]
Type=Application
Name=Préparer le paquet iPad
Comment=Rassemble les cassettes exportées par Microcassettes dans un .zip pour le Lecteur de microcassettes
Exec=konsole --hold -p tabtitle="Paquet iPad" -e $HOME/.local/bin/preparer-paquet
Icon=media-tape
Terminal=false
Categories=AudioVideo;Audio;
EOS
kbuildsycoca6 >/dev/null 2>&1 || true
echo "Installé : menu « Préparer le paquet iPad » (ou commande preparer-paquet)."
