"""Preferências explícitas do GameMode no perfil Linux, separadas dos clientes."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

from gi.repository import Gio, GLib

import motor as m

INI = m.CONFIG.parent / "gamemode.ini"
BUS = "com.feralinteractive.GameMode"
OBJ = "/com/feralinteractive/GameMode"
KEYS = ("desiredgov", "ioprio", "inhibit_screensaver")
SECTION = re.compile(r"^\s*\[([^]]+)\]\s*(?:[;#].*)?$")
ENTRY = re.compile(
    r"^(\s*)(desiredgov|ioprio|inhibit_screensaver)(\s*=\s*)([^;#\s]+)(\s*(?:[;#].*)?)$"
)


def request(method, pid=None):
    if not shutil.which("gamemoded"):
        return None
    try:
        bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
        params = GLib.Variant("(i)", (pid,)) if pid is not None else None
        result = bus.call_sync(
            BUS,
            OBJ,
            BUS,
            method,
            params,
            GLib.VariantType.new("(i)"),
            Gio.DBusCallFlags.NONE,
            1200,
            None,
        )
        return result.unpack()[0]
    except GLib.Error:
        return None


def status(pid=None):
    return request("QueryStatus", pid or os.getpid())


def probe():
    if not shutil.which("gamemoderun") or not shutil.which("sleep"):
        raise m.PanelError("Para o teste, instale gamemoderun e sleep.")
    return subprocess.Popen(
        ["gamemoderun", "sleep", "2"],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def choices():
    try:
        governors = (
            Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_available_governors")
            .read_text()
            .split()
        )
    except OSError:
        governors = []
    labels = {
        "performance": "Desempenho",
        "powersave": "Economia de energia",
        "schedutil": "Schedutil",
        "ondemand": "Sob demanda",
        "conservative": "Conservadora",
    }
    return {
        "desiredgov": {
            None: "Herdar do sistema",
            **{k: labels[k] for k in governors if k in labels},
        },
        "ioprio": {
            None: "Herdar do sistema",
            "off": "Não alterar",
            "default": "Padrão da CPU",
            **{
                str(n): ("0 (maior)" if n == 0 else "7 (menor)" if n == 7 else str(n))
                for n in range(8)
            },
        },
        "inhibit_screensaver": {None: "Herdar do sistema", "1": "Sim", "0": "Não"},
    }


def read():
    if INI.is_symlink() or (INI.exists() and not INI.is_file()):
        raise m.PanelError(
            "O arquivo gamemode.ini é um link ou arquivo especial. Edite-o manualmente."
        )
    if not INI.exists():
        return None
    return INI.read_bytes()


def parse(data):
    lines = (data or b"").decode("utf-8").splitlines(keepends=True)
    inside = False
    insert = None
    found = {}
    for idx, line in enumerate(lines):
        stripped = line.strip()
        section = SECTION.fullmatch(stripped)
        if section:
            inside = section[1] == "general"
            if inside:
                if insert is not None:
                    raise m.PanelError(
                        "Há mais de uma seção [general]. O painel não vai alterar esse arquivo."
                    )
                insert = idx + 1
        elif stripped.startswith("["):
            raise m.PanelError("Seção inválida no gamemode.ini.")
        elif inside and stripped and not stripped.startswith(("#", ";")):
            match = ENTRY.fullmatch(line.rstrip("\r\n"))
            if match:
                key = match[2]
                if key in found:
                    raise m.PanelError(f"Há mais de um valor de {key} no gamemode.ini.")
                found[key] = (idx, match)
            elif re.match(r"(desiredgov|ioprio|inhibit_screensaver)\b", stripped):
                raise m.PanelError("Formato de opção não reconhecido no gamemode.ini.")
    return lines, insert, found


def values(data):
    found = parse(data)[2]
    return {key: found[key][1][4] if key in found else None for key in KEYS}


def render(data, updates):
    lines, insert, found = parse(data)
    allowed = choices()
    nl = "\r\n" if data and b"\r\n" in data else "\n"
    extra = []
    for key, value in updates.items():
        if key not in allowed or value not in allowed[key]:
            raise m.PanelError("Opção inválida para o GameMode.")
        if key in found:
            idx, match = found[key]
            line = lines[idx]
            if value is None:
                comment = match[5].strip()
                lines[idx] = (match[1] + comment + nl) if comment.startswith((";", "#")) else ""
            else:
                a, b = match.span(4)
                lines[idx] = line[:a] + value + line[b:]
        elif value is not None:
            extra.append(f"{key}={value}{nl}")
    if extra:
        if insert is None:
            joined = "".join(lines)
            if joined and not joined.endswith("\n"):
                lines.append(nl)
            lines.append("[general]" + nl)
            insert = len(lines)
        elif not lines[insert - 1].endswith("\n"):
            lines[insert - 1] += nl
        lines[insert:insert] = extra
    result = "".join(lines).encode()
    if values(result) != {**values(data), **updates}:
        raise m.PanelError("Não consegui validar as preferências do GameMode.")
    return result


def apply(original, changes):
    if not changes:
        return ""
    if status() in (1, 2):
        raise m.PanelError("Feche os jogos que estão usando o GameMode antes de aplicar.")
    modified = render(original, changes)
    if read() != original:
        raise m.PanelError("O gamemode.ini foi modificado. Reabra esta janela para atualizar.")
    if original is not None:
        m.atomic_write(m.STATE / "gamemode.ini.anterior", original)
    m.atomic_write(INI, modified, (INI.stat().st_mode & 0o777) if original is not None else 0o600)
    if request("RefreshConfig") != 0:
        return "Preferências salvas. O serviço não confirmou a atualização. Reabra a sessão se necessário."
    return "Preferências do GameMode aplicadas para todos os jogos deste usuário."
