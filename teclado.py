"""Leva o mapa do teclado ao XWayland privado do Gamescope e inicia o cliente."""

import os
import re
import subprocess
import sys


def sincronizar(origem):
    destino = os.getenv("DISPLAY", "")
    # Nunca escreva no display da área de trabalho, nem em um host remoto.
    if not os.getenv("GAMESCOPE_WAYLAND_DISPLAY"):
        return
    a, b = (re.fullmatch(r":([0-9]+)(?:\.[0-9]+)?", d) for d in (origem, destino))
    if not a or not b or int(a[1]) == int(b[1]):
        return
    try:
        subprocess.run(["xkbcomp", "-w", "0", origem, destino], check=True, timeout=2)
    except (OSError, subprocess.SubprocessError) as exc:
        print(
            f"Não consegui copiar o mapa do teclado. Usando o padrão do Gamescope. {exc}",
            file=sys.stderr,
        )


if __name__ == "__main__":
    sincronizar(sys.argv[1])
    os.execvp(sys.argv[2], sys.argv[2:])
