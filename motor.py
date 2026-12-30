"""Configuração e comandos. Nenhum valor da interface é executado por um shell."""

from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import asdict, dataclass, fields
from pathlib import Path

APP = "org.vinegarhq.Sober"
APPID = "local.sober.Painel"
ROOT = Path(__file__).resolve().parent
HOME = Path.home()
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config") / "painel-sober"
STATE = Path(os.environ.get("XDG_STATE_HOME") or HOME / ".local/state") / "painel-sober"
PREFS = CONFIG / "painel.json"
SOBER_CONFIG = HOME / ".var/app" / APP / "config/sober/config.json"
LOG = STATE / "ultima-execucao.log"
GAME_SIZES = (
    (800, 600),
    (960, 720),
    (1024, 768),
    (1152, 864),
    (1280, 960),
    (1440, 1080),
    (1280, 1024),
    (1280, 720),
    (1366, 768),
    (1600, 900),
    (1920, 1080),
    (2560, 1440),
)
OUTPUT_SIZES = (
    (1280, 720),
    (1366, 768),
    (1600, 900),
    (1920, 1080),
    (1920, 1200),
    (2560, 1440),
    (3440, 1440),
    (3840, 2160),
)
FILTERS = {
    "linear": "Linear",
    "nearest": "Vizinho mais próximo",
    "fsr": "AMD FSR",
    "nis": "NVIDIA NIS",
}
SCALES = {"stretch": "Esticar", "fit": "Manter", "fill": "Cortar"}
WINDOWS = {"full": "Tela cheia", "borderless": "Sem bordas", "normal": "Janela"}
RATES = (0, 30, 45, 60, 75, 90, 100, 120, 144, 165, 180, 200, 240, 360)
BACKGROUND = (0, 10, 15, 20, 30, 45, 60)
INSTALLS = {"user": "Usuário", "system": "Sistema"}


class PanelError(Exception):
    pass


def atomic_write(path, data, mode=0o600):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix="." + path.name + ".", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as file:
            os.fchmod(fd, mode)
            file.write(data)
            file.flush()
            os.fsync(fd)
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


def dimensions(size):
    return f"{size[0]} × {size[1]}"


def aspect(size):
    w, h = size
    d = math.gcd(w, h)
    return f"{w // d}:{h // d}" if w // d <= 50 else f"{w / h:.2f}∶1".replace(".", ",")


def valid_size(size):
    return (
        type(size) in (tuple, list)
        and len(size) == 2
        and all(type(n) is int for n in size)
        and 320 <= size[0] <= 8192
        and 240 <= size[1] <= 8192
    )


@dataclass
class Settings:
    scope: bool = True
    game: tuple[int, int] = (1152, 864)
    output: tuple[int, int] | None = None
    scale: str = "stretch"
    window: str = "full"
    filter: str = "linear"
    refresh: int = 0
    inactive: int = 0
    grab: bool = False
    keyboard: bool = True
    installation: str = "user"

    def validate(self):
        if (
            not valid_size(self.game)
            or (self.output is not None and not valid_size(self.output))
            or self.scale not in SCALES
            or self.window not in WINDOWS
            or self.filter not in FILTERS
            or self.installation not in INSTALLS
            or type(self.refresh) is not int
            or self.refresh not in RATES
            or type(self.inactive) is not int
            or self.inactive not in BACKGROUND
            or type(self.scope) is not bool
            or type(self.grab) is not bool
            or type(self.keyboard) is not bool
        ):
            raise ValueError("Há uma opção inválida no perfil do painel.")

    def save(self):
        self.validate()
        atomic_write(PREFS, (json.dumps(asdict(self), indent=2) + "\n").encode())

    @classmethod
    def load(cls):
        if not PREFS.exists():
            return cls(), ""
        try:
            opts = json.loads(PREFS.read_text())
            if type(opts) is not dict:
                raise ValueError("O perfil não é um objeto.")
            vals = {f.name: opts[f.name] for f in fields(cls) if f.name in opts}
            obj = cls(**vals)
            obj.validate()
            obj.game = tuple(obj.game)
            if obj.output:
                obj.output = tuple(obj.output)
            return obj, ""
        except (TypeError, ValueError, KeyError, OSError, AttributeError):
            return cls(), "Não foi possível ler os ajustes. Usando os valores iniciais."


def flatpak_query(*args):
    try:
        res = subprocess.run(
            ["flatpak", *args],
            text=True,
            capture_output=True,
            check=False,
            timeout=4,
            env={**os.environ, "LC_ALL": "C"},
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise PanelError("Não foi possível consultar o Flatpak.") from exc
    if res.returncode:
        raise PanelError(res.stderr.strip() or "O Flatpak não respondeu.")
    return res.stdout


def installations():
    found = {}
    for line in flatpak_query(
        "list", "--app", "--columns=application,installation,version"
    ).splitlines():
        if "\t" not in line:
            continue
        app, where, *version = line.split("\t")
        if app == APP and where in INSTALLS:
            found[where] = version[0] if version else ""
    return {k: found[k] for k in INSTALLS if k in found}


def is_running():
    return APP in flatpak_query("ps", "--columns=application").splitlines()


# O Sober inclui comentários antes do JSON. Para manter as demais opções e a
# formatação byte a byte, só substituímos o booleano da chave de primeiro nível.
def _sober_data(path):
    data = path.read_bytes()
    raw = data.decode("utf-8")
    header = re.match(r"(?:\s*//[^\n]*\n)*\s*", raw).end()
    body = raw[header:]
    obj = json.loads(body)
    if not isinstance(obj, dict) or type(obj.get("enable_gamemode", True)) is not bool:
        raise ValueError("Valor inesperado")
    return data, header, body, obj


def native_gamemode(path=SOBER_CONFIG):
    if not path.exists():
        return True
    try:
        return _sober_data(path)[3].get("enable_gamemode", True)
    except (ValueError, OSError) as exc:
        raise PanelError(
            "Não consegui ler o GameMode do Sober. Verifique as preferências do Sober."
        ) from exc


def save_native_gamemode(on, path=SOBER_CONFIG):
    if not path.is_file() or path.is_symlink():
        raise PanelError("Abra o Sober e salve as preferências dele antes de mudar o GameMode.")
    try:
        data, header, body, obj = _sober_data(path)
        if obj.get("enable_gamemode", True) == on:
            return
        val = json.dumps(on)
        if "enable_gamemode" in obj:
            match = list(re.finditer(r'("enable_gamemode"\s*:\s*)(true|false)(?=\s*[,}])', body))
            if len(match) != 1:
                raise ValueError("Chave ambígua")
            a, b = match[0].span(2)
            new_body = body[:a] + val + body[b:]
        else:
            new_body = '{\n    "enable_gamemode": ' + val + ("," if obj else "") + body[1:]
        if json.loads(new_body) != {**obj, "enable_gamemode": on}:
            raise ValueError("Falha na validação")
        changed = (data.decode("utf-8")[:header] + new_body).encode("utf-8")
        if path.read_bytes() != data:
            raise PanelError("O arquivo do Sober mudou. Tente de novo.")
        atomic_write(STATE / "config-sober.anterior.json", data)
        atomic_write(path, changed, path.stat().st_mode & 0o777)
    except (OSError, ValueError) as exc:
        raise PanelError(
            "Não alterei o arquivo do Sober. Verifique a configuração e as permissões."
        ) from exc


def build_command(settings, screen, hz, gm, test=False):
    """Cria uma lista de argumentos para Popen. O teste usa o mesmo Gamescope."""
    s = settings
    s.validate()
    if not valid_size(screen) or type(hz) is not int or not 1 <= hz <= 1000:
        raise ValueError("Não consegui determinar a resolução ou a taxa da tela.")
    if test and not s.scope:
        raise PanelError("Ative o Gamescope para testar a escala.")
    args = []
    if s.scope:
        output = s.output or screen
        if gm:
            args += ["gamemoderun"]
        args += [
            "gamescope",
            "-w",
            str(s.game[0]),
            "-h",
            str(s.game[1]),
            "-W",
            str(output[0]),
            "-H",
            str(output[1]),
            "-S",
            s.scale,
            "-F",
            s.filter,
            "-r",
            str(s.refresh or hz),
            "--force-windows-fullscreen",
        ]
        if s.window == "full":
            args += ["-f"]
        elif s.window == "borderless":
            args += ["-b"]
        if s.inactive:
            args += ["-o", str(min(s.inactive, s.refresh or hz))]
        if s.grab:
            args += ["--force-grab-cursor"]
        args.append("--")
        if gm:
            # gamemoderun atua no Gamescope. Deixar seu LD_PRELOAD chegar ao
            # bwrap gera pedidos de GameMode inválidos durante a criação do sandbox.
            args += ["env"]
            if os.getenv("LD_PRELOAD"):
                args += ["LD_PRELOAD=" + os.environ["LD_PRELOAD"]]
            else:
                args += ["-u", "LD_PRELOAD"]
        display = os.getenv("DISPLAY", "")
        if (
            s.keyboard
            and re.fullmatch(r":[0-9]+(?:\.[0-9]+)?", display)
            and shutil.which("xkbcomp")
        ):
            args += ["/usr/bin/python3", str(ROOT / "teclado.py"), display]
    if test:
        return args + [
            "env",
            "GDK_BACKEND=x11",
            "/usr/bin/python3",
            str(ROOT / "painel.py"),
            "--teste",
            *map(str, s.game),
        ]
    args += ["flatpak", "run", "--" + s.installation]
    if s.scope:
        # O Sober não deve conectar diretamente ao Wayland da área de trabalho.
        args += [
            "--socket=x11",
            "--nosocket=wayland",
            "--env=SDL_VIDEO_DRIVER=x11",
            "--env=SDL_VIDEODRIVER=x11",
        ]
    return args + [APP]


def preflight(s, gm, test=False):
    required = (["gamescope"] if s.scope else []) + (["gamemoderun"] if gm and s.scope else [])
    if not test:
        required += ["flatpak"]
    missing = [name for name in required if not shutil.which(name)]
    if missing:
        raise PanelError(
            "Não encontrei " + ", ".join(missing) + ". Instale o componente ou desative essa opção."
        )
    if not test:
        if s.installation not in installations():
            raise PanelError("Não encontrei essa instalação do Sober. Confira as opções do painel.")
        if is_running():
            raise PanelError(
                "O Sober já está aberto. Feche-o antes de iniciar com os novos ajustes."
            )


def start(args):
    STATE.mkdir(parents=True, exist_ok=True)
    with os.fdopen(
        os.open(LOG, os.O_CREAT | os.O_TRUNC | os.O_WRONLY | os.O_NOFOLLOW, 0o600), "wb"
    ) as log:
        return subprocess.Popen(
            args,
            stdout=log,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            start_new_session=True,
        )
