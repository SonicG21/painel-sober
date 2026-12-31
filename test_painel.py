"""Testes locais. Não abrem jogos nem alteram a configuração da conta Linux."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import desempenho as d
import motor as m


class PerfilTemporario(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        paths = {
            "PREFS": "painel.json",
            "MOCK_PREFS": "mocktail.json",
            "MOCK_CONFIG": "config.yaml",
            "STATE": "state",
            "LOG": "state/ultima-execucao.log",
            "LAST": "ultimo-cliente",
        }
        for module, field, name in [(m, k, v) for k, v in paths.items()] + [
            (d, "INI", "gamemode.ini")
        ]:
            replacement = patch.object(module, field, self.root / name)
            replacement.start()
            self.addCleanup(replacement.stop)


class Perfis(PerfilTemporario):
    def test_captura_de_camera_independente_por_cliente(self):
        self.assertTrue(m.Settings.load("mocktail")[0].grab)
        sober = m.Settings.defaults("sober")
        sober.save()
        mock, _ = m.Settings.load("mocktail")
        self.assertFalse(sober.grab)
        self.assertIn("--force-grab-cursor", m.build_command(mock, (1600, 900), 75, False))
        self.assertNotIn("--force-grab-cursor", m.build_command(sober, (1600, 900), 75, False))
        mock.grab = False
        mock.save()
        self.assertFalse(m.Settings.load("mocktail")[0].grab)
        self.assertTrue(m.Settings.defaults("mocktail").grab)

    def test_preserva_formato_antigo_e_separa_os_perfis(self):
        original = b'{"game":[800,600],"refresh":75,"inactive":10,"scale":"stretch"}'
        m.PREFS.write_bytes(original)
        sober, notice = m.Settings.load()
        self.assertFalse(notice)
        mock, notice = m.Settings.load("mocktail")
        self.assertFalse(notice)
        self.assertEqual((mock.game, mock.refresh, mock.inactive), ((800, 600), 75, 10))
        mock.game = (1080, 1080)
        mock.overlay = True
        mock.mock_gm = False
        mock.save()
        self.assertEqual(m.PREFS.read_bytes(), original)
        self.assertEqual(m.Settings.load()[0], sober)
        self.assertEqual(m.Settings.load("mocktail")[0], mock)
        self.assertNotEqual(mock.logfile, sober.logfile)

    def test_detecta_as_duas_instalacoes_e_o_ultimo_cliente(self):
        listing = f"{m.APP}\tsystem\t1.8\n{m.MOCKTAIL}\tuser\t1.0\n{m.APP}\tuser\t1.9\n"
        with patch.object(m, "flatpak_query", return_value=listing):
            found = m.installed_clients()
        self.assertEqual(list(found["sober"]), ["user", "system"])
        self.assertEqual(found["mocktail"], {"user": "1.0"})
        m.LAST.write_text("mocktail\n")
        self.assertEqual(m.last_client(found), "mocktail")
        self.assertEqual(m.last_client({"sober": found["sober"]}), "sober")
        m.LAST.write_bytes(b"\xff")
        self.assertEqual(m.last_client({"mocktail": found["mocktail"]}), "mocktail")

    def test_sessao_encerrada_nao_bloqueia_reabertura(self):
        procs = f"{m.APP}\t999999999\t999999998\n{m.MOCKTAIL}\t{os.getpid()}\t0\n"
        with patch.object(m, "flatpak_query", return_value=procs):
            self.assertFalse(m.is_running("sober"))
            self.assertTrue(m.is_running("mocktail"))

    def test_preferencia_sober_preserva_outros_campos_e_copia(self):
        path = self.root / "sober.json"
        original = b'// teste\n{ "enable_gamemode": true, "campo": 4 }\n'
        path.write_bytes(original)
        m.save_native_gamemode(False, path)
        self.assertFalse(m.native_gamemode(path))
        self.assertEqual(path.read_bytes(), original.replace(b"true", b"false"))
        self.assertEqual((m.STATE / "config-sober.anterior.json").read_bytes(), original)

    def test_herdar_do_mocktail_nao_substitui_o_yaml(self):
        yaml = b"performance:\n  gamemode: 'off' # preferencia\n"
        m.MOCK_CONFIG.write_bytes(yaml)
        s = m.Settings(client="mocktail")
        self.assertFalse(m.game_mode(s))
        args = m.build_command(s, (1600, 900), 75, False)
        self.assertNotIn("MOCKTAIL_GAMEMODE", " ".join(args))
        s.mock_gm = True
        self.assertTrue(m.game_mode(s))
        self.assertIn("--env=MOCKTAIL_GAMEMODE=on", m.build_command(s, (1600, 900), 75, True))
        self.assertEqual(m.MOCK_CONFIG.read_bytes(), yaml)


class Comando(unittest.TestCase):
    def test_escala_e_opcoes_para_os_dois_clientes(self):
        for client, app in m.APPS.items():
            with self.subTest(client=client):
                s = m.Settings(
                    client=client,
                    game=(800, 600),
                    fps=60,
                    inactive=10,
                    filter="sgsr",
                    sharpness=4,
                    grab_keys=True,
                    hide_cursor=1000,
                    sensitivity=85,
                    overlay=True,
                )
                args = m.build_command(s, (1600, 900), 75, True)
                self.assertEqual(args[:2], ["gamemoderun", "gamescope"])
                self.assertEqual(args[-1], app)
                for opt, expected in {
                    "-w": "800",
                    "-h": "600",
                    "-W": "1600",
                    "-H": "900",
                    "-r": "75",
                    "-S": "stretch",
                    "-F": "sgsr",
                    "-o": "10",
                    "--sharpness": "4",
                    "--framerate-limit": "60",
                    "-s": "0.85",
                    "-C": "1000",
                }.items():
                    self.assertEqual(args[args.index(opt) + 1], expected)
                for flag in ("-g", "--mangoapp", "--socket=x11", "--nosocket=wayland"):
                    self.assertIn(flag, args)
                if client == "mocktail":
                    for flag in (
                        "WIN_WIDTH=800",
                        "WIN_HEIGHT=600",
                        "FRAME_RATE_LIMIT=60",
                        "HEADLESS=0",
                    ):
                        self.assertIn("--env=MOCKTAIL_" + flag, args)
                else:
                    self.assertNotIn("MOCKTAIL", " ".join(args))

    def test_game_mode_do_jogo_sem_wrapper(self):
        s = m.Settings(client="mocktail", gm_scope=False, mock_gm=True)
        args = m.build_command(s, (1600, 900), 75, True)
        self.assertEqual(args[0], "gamescope")
        self.assertNotIn("gamemoderun", args)
        self.assertIn("--env=MOCKTAIL_GAMEMODE=on", args)
        self.assertNotIn("--sharpness", args)

    def test_execucao_sem_gamescope(self):
        s = m.Settings(client="mocktail", scope=False, mock_gm=False, overlay=True, fps=80)
        args = m.build_command(s, (1600, 900), 75, False)
        self.assertEqual(
            args, ["flatpak", "run", "--user", "--env=MOCKTAIL_GAMEMODE=off", m.MOCKTAIL]
        )
        with self.assertRaises(m.PanelError):
            m.build_command(s, (1600, 900), 75, False, test=True)

    def test_teste_de_escala_nao_abre_cliente(self):
        s = m.Settings(client="mocktail", game=(1080, 1080))
        args = m.build_command(s, (1600, 900), 75, False, test=True)
        self.assertNotIn("flatpak", args)
        self.assertEqual(args[-3:], ["--teste", "1080", "1080"])

    def test_filtro_e_sobreposicao_indisponiveis(self):
        with (
            patch.object(m.shutil, "which", return_value="/bin/programa"),
            patch.object(m, "gamescope_options", return_value="--filter linear, nearest"),
        ):
            self.assertNotIn("sgsr", m.supported_filters())
            for s in (m.Settings(filter="sgsr"), m.Settings(overlay=True)):
                with self.assertRaises(m.PanelError):
                    m.preflight(s, False, test=True)

    def test_recusa_valores_invalidos(self):
        for field, value in (
            ("game", (0, 0)),
            ("fps", -1),
            ("sensitivity", False),
            ("hide_cursor", 3),
            ("sharpness", 21),
            ("client", "inexistente"),
            ("grab_keys", "sim"),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                m.build_command(m.Settings(**{field: value}), (1600, 900), 75, False)


class GameMode(PerfilTemporario):
    def test_preserva_secoes_comentarios_e_finais_de_linha(self):
        original = b"[general]\r\n  ioprio = 4 ; disco\r\n[custom]\r\nstart=echo ok\r\n"
        result = d.render(original, {"ioprio": "2", "inhibit_screensaver": "1"})
        self.assertEqual(
            result,
            b"[general]\r\ninhibit_screensaver=1\r\n  ioprio = 2 ; disco\r\n[custom]\r\nstart=echo ok\r\n",
        )
        self.assertIsNone(d.values(d.render(result, {"ioprio": None}))["ioprio"])

    def test_bloqueia_duplicatas_e_campos_desconhecidos(self):
        for data in (
            b"[general]\nioprio=2\nioprio=0",
            b"[general]\n[general]\n",
            b"[general]\nioprio=2 extra",
        ):
            with self.assertRaises(m.PanelError):
                d.values(data)
        with self.assertRaises(m.PanelError):
            d.render(None, {"outro": "2"})

    @patch.object(d, "request", return_value=0)
    def test_grava_com_copia_e_detecta_edicao_externa(self, request):
        self.assertEqual(d.apply(None, {}), "")
        self.assertFalse(d.INI.exists())
        d.apply(None, {"ioprio": "4"})
        old = d.read()
        self.assertEqual(old, b"[general]\nioprio=4\n")
        d.apply(old, {"ioprio": "off"})
        self.assertEqual((m.STATE / "gamemode.ini.anterior").read_bytes(), old)
        request.assert_called_with("RefreshConfig")
        with self.assertRaises(m.PanelError):
            d.apply(old, {"ioprio": "0"})
        self.assertEqual(d.values(d.read())["ioprio"], "off")

    @patch.object(d, "status", return_value=1)
    def test_bloqueia_gravacao_durante_jogo(self, status):
        with self.assertRaises(m.PanelError):
            d.apply(None, {"ioprio": "2"})
        self.assertFalse(d.INI.exists())


if __name__ == "__main__":
    unittest.main()
