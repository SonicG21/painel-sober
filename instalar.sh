#!/usr/bin/env bash
# Instalação por usuário. Não requer privilégios administrativos.
set -eu
cd -- "$(dirname -- "$0")"
dados="${XDG_DATA_HOME:-$HOME/.local/share}"
destino="$dados/painel-sober"
atalho="$dados/applications/local.sober.Painel.desktop"
icone="$dados/icons/hicolor/scalable/apps/local.sober.Painel.svg"
comando="$HOME/.local/bin/painel-sober"

if ! /usr/bin/python3 -c 'import gi, cairo; gi.require_version("Gtk","4.0"); from gi.repository import Gtk'; then
    echo "Instale o Python 3, PyGObject, Pycairo e GTK 4." >&2
    exit 1
fi
for programa in gamescope gamemoderun flatpak xkbcomp; do
    if ! command -v "$programa" >/dev/null; then
        printf 'Aviso. Não encontrei %s. As funções relacionadas podem ficar indisponíveis.\n' "$programa" >&2
    fi
done
if [[ -e "$comando" || -L "$comando" ]]; then
    if [[ ! -L "$comando" || "$(readlink "$comando")" != "$destino/painel.py" ]]; then
        printf 'Já existe outro programa em %s. Instalação cancelada.\n' "$comando" >&2
        exit 1
    fi
fi
install -d "$destino" "$(dirname "$atalho")" "$(dirname "$icone")" "$(dirname "$comando")"
for arquivo in motor.py desempenho.py teste.py cena.py teclado.py previa.jpg painel-sober.svg estilo.css LEIA-ME.md LICENSE; do
    install -m 644 "$arquivo" "$destino/$arquivo"
done
install -m 755 painel.py "$destino/painel.py"
install -m 644 painel-sober.svg "$icone"
ln -sfn "$destino/painel.py" "$comando"
/usr/bin/python3 - "$atalho" "$destino/painel.py" <<'PY'
from pathlib import Path
import sys
exe=sys.argv[2].replace('\\',r'\\\\').replace('"',r'\\"').replace('$',r'\\$').replace('`',r'\\`').replace('%','%%')
desktop = f"""[Desktop Entry]
Version=1.0
Type=Application
Name=Painel do Sober e Mocktail
GenericName=Escala e desempenho do Roblox no Linux
Comment=Configure o Sober e o Mocktail com Gamescope e GameMode
Exec="{exe}"
Icon=local.sober.Painel
Terminal=false
StartupNotify=true
Categories=Game;
Keywords=Sober;Mocktail;Mocktall;Roblox;Gamescope;GameMode;Esticar;Resolução;Tela;Stretched;
"""
Path(sys.argv[1]).write_text(desktop,encoding="utf-8")
PY
if command -v desktop-file-validate >/dev/null; then desktop-file-validate "$atalho"; fi
if command -v update-desktop-database >/dev/null; then update-desktop-database "$dados/applications" || true; fi
if command -v kbuildsycoca6 >/dev/null; then kbuildsycoca6 --noincremental >/dev/null 2>&1 || true; fi
printf 'Instalado. Procure "Painel do Sober e Mocktail" no menu de aplicativos ou execute %s\n' "$comando"
