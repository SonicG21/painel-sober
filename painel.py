#!/usr/bin/python3
"""Painel do Sober para Linux."""

import sys

sys.dont_write_bytecode = True
import shlex

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
from gi.repository import Gdk, Gio, GLib, Gtk, Pango

import cena
import motor as m

V = Gtk.Orientation.VERTICAL
H = Gtk.Orientation.HORIZONTAL
CENTER = Gtk.Align.CENTER


def style(w, classes):
    for name in classes.split():
        w.add_css_class(name)
    return w


def box(vertical=False, spacing=0, classes="", **kwargs):
    return style(Gtk.Box(orientation=V if vertical else H, spacing=spacing, **kwargs), classes)


def margin(w, mx, my):
    w.set_margin_start(mx)
    w.set_margin_end(mx)
    w.set_margin_top(my)
    w.set_margin_bottom(my)
    return w


def label(text, classes="", expand=False, wrap=False):
    w = Gtk.Label(label=text, xalign=0, hexpand=expand, wrap=wrap)
    if wrap:
        w.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
        w.set_max_width_chars(38)
    return style(w, classes)


def image(name, size=16):
    icon = Gtk.Image.new_from_icon_name(name)
    icon.set_pixel_size(size)
    return icon


def button(text, fun, icon=None, classes="", tip=""):
    b = style(Gtk.Button(valign=CENTER), classes)
    item = box(spacing=8, halign=CENTER)
    if icon:
        item.append(image(icon))
    if text:
        item.append(label(text))
    b.set_child(item)
    b.connect("clicked", lambda _b: fun())
    if tip:
        b.set_tooltip_text(tip)
        if not text:
            b.update_property([Gtk.AccessibleProperty.LABEL], [tip])
    return b


def dropdown(values, active, handler, tip=""):
    keys = list(values)
    d = Gtk.DropDown.new_from_strings([values[k] for k in keys])
    d.set_selected(keys.index(active) if active in keys else 0)
    d.set_valign(CENTER)
    d.set_size_request(202, -1)
    if tip:
        d.set_tooltip_text(tip)

    def change(_, pspec):
        if d.get_selected() < len(keys):
            handler(keys[d.get_selected()])

    d.connect("notify::selected", change)
    return d


def row(group, name, control, tip=""):
    line = box(spacing=10, classes="linha")
    lbl = label(name, "nome", True)
    if isinstance(control, Gtk.DropDown) and group.has_css_class("formulario"):
        lbl.set_xalign(1)
    lbl.set_mnemonic_widget(control)
    line.append(lbl)
    line.append(control)
    if tip:
        line.set_tooltip_text(tip)
    group.append(line)
    return line


def switch(active, tip):
    w = Gtk.Switch(active=active, valign=CENTER)
    w.set_tooltip_text(tip)
    w.update_property([Gtk.AccessibleProperty.LABEL], [tip])
    return w


def check(text, active, tip):
    widget = style(
        Gtk.CheckButton(label=text, active=active, valign=CENTER, halign=Gtk.Align.START), "check"
    )
    widget.set_tooltip_text(tip)
    return widget


def titlebar(win, title, main=False):
    bar = style(Gtk.CenterBox(), "topo")
    if main:
        icon = Gtk.Image.new_from_file(str(m.ROOT / "painel-sober.svg"))
        icon.set_pixel_size(21)
        bar.set_start_widget(icon)
        bar.set_end_widget(Gtk.WindowControls(side=Gtk.PackType.END, valign=CENTER))
    else:
        bar.set_end_widget(button("", win.close, "window-close-symbolic", "sutil", "Fechar"))
    bar.set_center_widget(label(title, "titulo"))
    win.set_titlebar(Gtk.WindowHandle(child=bar))


class Panel(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(
            application=app, title="Painel do Sober", default_width=836, default_height=438
        )
        self.add_css_class("painel")
        self.set_icon_name(m.APPID)
        self.s, notice = m.Settings.load()
        self.process = None
        self.busy = False
        self.updating = False
        self.toast_id = None
        self.gm_known = True
        try:
            self.found = m.installations()
        except m.PanelError as exc:
            self.found = {}
            notice = str(exc)
        if self.found and self.s.installation not in self.found:
            self.s.installation = next(iter(self.found))
        try:
            self.gm = m.native_gamemode()
        except m.PanelError as exc:
            self.gm = False
            self.gm_known = False
            notice = str(exc)
        self.screen, self.hz = self.display_info()
        titlebar(self, "Painel do Sober", True)
        self.root = box(True)
        self.set_child(self.root)
        self.info = label("", "barra", wrap=True)
        self.info.set_max_width_chars(94)
        self.info.set_visible(False)
        self.root.append(self.info)

        scroll = Gtk.ScrolledWindow(vexpand=True, hexpand=True)
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_min_content_height(285)
        self.root.append(scroll)
        self.body = margin(box(spacing=25), 19, 16)
        scroll.set_child(self.body)
        self.preview_column = box(True, hexpand=True)
        self.settings_column = box(True)
        self.settings_column.set_size_request(345, -1)
        self.body.append(self.settings_column)
        self.body.append(self.preview_column)
        self.make_preview()
        self.make_scope()
        self.make_footer()
        self.refresh()
        self.connect("map", lambda *_: GLib.idle_add(self.on_monitor))
        self.connect("notify::is-active", self.on_focus)
        if notice:
            self.message(notice)
        elif not self.found:
            self.message("Não encontrei o Sober no Flatpak. Você ainda pode testar a escala.")

    def display_info(self):
        display = Gdk.Display.get_default()
        monitors = display.get_monitors()
        mon = display.get_monitor_at_surface(self.get_surface()) if self.get_surface() else None
        if not mon and monitors.get_n_items():
            mon = monitors.get_item(0)
        if not mon:
            return (1920, 1080), 60
        geo = mon.get_geometry()
        scale = mon.get_scale() if hasattr(mon, "get_scale") else mon.get_scale_factor()
        return (round(geo.width * scale), round(geo.height * scale)), round(
            mon.get_refresh_rate() / 1000
        ) or 60

    def on_monitor(self, *_):
        screen, hz = self.display_info()
        if (screen, hz) != (self.screen, self.hz):
            self.screen, self.hz = screen, hz
            self.make_scope()
            self.refresh()
        return False

    def on_focus(self, *_):
        if not self.is_active() and self.original:
            self.show_original(False)
        if self.is_active() and not self.busy:
            self.on_monitor()
            try:
                self.gm = m.native_gamemode()
                self.gm_known = True
            except m.PanelError:
                self.gm_known = False
            self.updating = True
            self.gm_switch.set_active(self.gm)
            self.updating = False
            self.refresh()

    def make_preview(self):
        column = self.preview_column
        head = box(spacing=10)
        head.set_size_request(-1, 24)
        head.append(label("Prévia", "subtitulo", True))
        self.ratio = label("", "proporcao")
        head.append(self.ratio)
        column.append(head)
        self.frame = Gtk.AspectFrame(
            ratio=16 / 9, obey_child=False, xalign=0.5, yalign=0.5, vexpand=True
        )
        self.frame.set_margin_top(9)
        self.frame.set_margin_bottom(12)
        self.preview = Gtk.DrawingArea(content_width=336, content_height=202)
        self.preview.set_draw_func(self.paint_preview)
        self.original = False
        self.preview.set_tooltip_text("Segure o botão esquerdo para ver a foto original.")
        self.preview.set_cursor_from_name("zoom-in")
        press = Gtk.GestureClick()
        press.set_button(1)
        press.connect("pressed", lambda *_: self.show_original(True))
        press.connect("released", lambda *_: self.show_original(False))
        press.connect("cancel", lambda *_: self.show_original(False))
        press.connect("unpaired-release", lambda *_: self.show_original(False))
        self.preview.add_controller(press)
        self.frame.set_child(self.preview)
        column.append(self.frame)
        self.scale_box = box(spacing=16, halign=CENTER)
        self.scale_box.set_size_request(-1, 26)
        self.buttons = {}
        modes = {
            "stretch": ("Esticar", "Preenche a tela alterando a proporção."),
            "fit": ("Manter proporção", "Mostra a imagem inteira, com barras se necessário."),
            "fill": ("Cortar", "Preenche a tela cortando as bordas."),
        }
        for mode, (name, tip) in modes.items():
            b = check(name, False, tip)
            if self.buttons:
                b.set_group(next(iter(self.buttons.values())))
            b.set_active(self.s.scale == mode)
            b.connect(
                "toggled",
                lambda btn, k=mode: self.set_value("scale", k) if btn.get_active() else None,
            )
            self.scale_box.append(b)
            self.buttons[mode] = b
        column.append(self.scale_box)

    def show_original(self, active):
        self.original = active
        self.preview.set_cursor_from_name("zoom-out" if active else "zoom-in")
        self.refresh()

    def paint_preview(self, area, cr, w, h):
        output = self.s.output or self.screen
        game = self.s.game
        mode = self.s.scale
        if not self.s.scope:
            output = game = self.screen
            mode = "fit"
        cena.paint(cr, w, h, game, output, mode, self.original)

    def make_scope(self):
        column = self.settings_column
        while column.get_first_child():
            column.remove(column.get_first_child())
        self.scope_switch = check(
            "Gamescope", self.s.scope, "Controla a resolução e a escala do jogo."
        )
        self.scope_switch.add_css_class("subtitulo")
        self.scope_switch.set_size_request(-1, 24)
        self.scope_switch.connect(
            "notify::active", lambda b, _: self.set_value("scope", b.get_active())
        )
        column.append(self.scope_switch)
        card = box(True, spacing=13, classes="formulario", valign=CENTER, vexpand=True)
        card.set_margin_top(9)
        card.set_margin_bottom(12)
        column.append(card)
        self.scope_card = card
        self.game_dd = self.resolutions("game", m.GAME_SIZES)
        self.out_dd = self.resolutions("output", m.OUTPUT_SIZES)
        row(
            card,
            "Resolução do jogo",
            self.game_dd,
            tip="Resolução que o Sober recebe do Gamescope.",
        )
        row(card, "Saída", self.out_dd, tip="A opção automática usa o tamanho da tela atual.")
        row(
            card,
            "Exibição",
            dropdown(m.WINDOWS, self.s.window, lambda k: self.set_value("window", k)),
        )
        row(
            card,
            "Filtro de escala",
            dropdown(m.FILTERS, self.s.filter, lambda k: self.set_value("filter", k)),
            tip="Linear suaviza a imagem. Vizinho mais próximo preserva os pixels.",
        )
        rates = {k: (f"{k} Hz" if k else f"Automática ({self.hz} Hz)") for k in m.RATES}
        row(
            card,
            "Frequência",
            dropdown(rates, self.s.refresh, lambda k: self.set_value("refresh", k)),
            tip="Frequência da tela virtual do Gamescope. O FPS real pode ser menor.",
        )
        gm = box(spacing=7)
        gm.set_size_request(-1, 26)
        self.gm_switch = check(
            "GameMode",
            self.gm,
            "Altera também o GameMode nas preferências do Sober, inclusive fora do painel.",
        )
        self.gm_switch.add_css_class("subtitulo")
        self.gm_switch.connect("notify::active", self.change_gm)
        gm.append(self.gm_switch)
        self.gm_info = style(image("dialog-information-symbolic", 15), "detalhe")
        gm.append(self.gm_info)
        column.append(gm)

    def resolutions(self, key, sizes):
        cur = getattr(self.s, key)
        vals = {}
        if key == "output":
            vals[None] = f"Auto ({m.dimensions(self.screen)})"
        choices = list(sizes)
        if self.screen not in choices and key == "game":
            choices.append(self.screen)
        if cur and cur not in choices:
            choices.insert(0, cur)
        for size in choices:
            vals[size] = m.dimensions(size) + (
                "  (" + m.aspect(size) + ")" if key == "game" else ""
            )
        vals["custom"] = "Personalizada…"

        def select(size):
            if size == "custom":
                old = list(vals).index(getattr(self.s, key))
                d.set_selected(old)
                GLib.idle_add(self.custom_size, key)
            else:
                self.set_value(key, size)

        d = dropdown(vals, cur, select)
        return d

    def make_footer(self):
        foot = box(spacing=8, classes="rodape")
        foot.append(button("Opções…", self.options, "configure-symbolic", tip="Mais opções"))
        foot.append(
            button(
                "Comando…",
                self.command_view,
                "utilities-terminal-symbolic",
                tip="Ver ou copiar o comando de execução",
            )
        )
        self.status = label("", "detalhe", True)
        self.status.set_xalign(0.5)
        self.status.set_ellipsize(Pango.EllipsizeMode.END)
        foot.append(self.status)
        self.test_btn = button(
            "Testar tela",
            lambda: self.launch(True),
            "view-fullscreen-symbolic",
            "acao",
            "Abre um teste de 12 segundos. Pressione Esc ou clique para sair.",
        )
        self.launch_btn = button(
            "Iniciar Sober",
            lambda: self.launch(False),
            "media-playback-start-symbolic",
            "acao primario",
        )
        foot.append(self.test_btn)
        foot.append(self.launch_btn)
        self.root.append(foot)

    def refresh(self):
        s = self.s
        out = (s.output or self.screen) if s.scope else self.screen
        a, b = m.aspect(s.game), m.aspect(out)
        self.ratio.set_text(
            "Foto original" if self.original else (f"{a}  →  {b}" if s.scope else b)
        )
        self.frame.set_ratio(out[0] / out[1])
        self.frame.set_tooltip_text(
            f"{m.dimensions(s.game)} → {m.dimensions(out)}"
            if s.scope
            else "Resolução da área de trabalho"
        )
        self.preview.queue_draw()
        for widget in (self.scope_card, self.scale_box):
            widget.set_sensitive(s.scope)
            if s.scope:
                widget.remove_css_class("inativo")
            else:
                widget.add_css_class("inativo")
        tip = self.frame.get_tooltip_text()
        if s.scope and s.scale == "stretch":
            factor = out[0] * s.game[1] / (out[1] * s.game[0])
            diff = round(100 * (max(factor, 1 / factor) - 1))
            if diff:
                side = "larga" if factor > 1 else "alta"
                tip += f"\nA imagem fica {diff}% mais {side}."
            else:
                tip += "\nAs duas resoluções têm a mesma proporção."
        self.ratio.set_tooltip_text(tip)
        self.gm_info.set_tooltip_text(
            "Ativa o GameMode para o Sober e, se estiver em uso, para o Gamescope. "
            "A opção também vale ao iniciar o Sober fora do painel."
            if self.gm_known
            else "Preferência do Sober indisponível."
        )
        self.gm_switch.set_sensitive(self.gm_known and not self.busy)
        self.test_btn.set_sensitive(s.scope and not self.busy)
        self.launch_btn.set_sensitive(bool(self.found) and not self.busy)
        if self.busy:
            self.status.set_text(
                "Testando a tela…  Esc para sair" if self.testing else "Sober em execução"
            )
        elif s.installation in self.found:
            self.status.set_text(
                f"Sober {self.found[s.installation]}  ({m.INSTALLS[s.installation].lower()})"
            )
        else:
            self.status.set_text("Sober não encontrado")
        self.status.set_tooltip_text(f"Flatpak do {m.INSTALLS[s.installation].lower()}")

    def persist(self):
        try:
            self.s.save()
        except (OSError, ValueError) as exc:
            self.message(f"Não foi possível salvar os ajustes. {exc}")

    def set_value(self, name, val):
        if self.updating or getattr(self.s, name) == val:
            return
        setattr(self.s, name, val)
        self.persist()
        self.refresh()

    def change_gm(self, widget, pspec):
        if self.updating or self.gm == widget.get_active():
            return
        try:
            if m.is_running():
                raise m.PanelError("Feche o Sober para mudar a preferência do GameMode.")
            m.save_native_gamemode(widget.get_active())
            self.gm = widget.get_active()
            self.message("GameMode atualizado também nas preferências do Sober.", 4200)
        except m.PanelError as exc:
            self.updating = True
            widget.set_active(self.gm)
            self.updating = False
            self.message(str(exc))
        self.refresh()

    def message(self, text, ms=9000):
        if self.toast_id:
            GLib.source_remove(self.toast_id)
        self.info.set_text(text)
        self.info.set_visible(True)

        def clear():
            self.info.set_visible(False)
            self.toast_id = None
            return False

        self.toast_id = GLib.timeout_add(ms, clear)

    def dialog(self, title, width):
        win = style(
            Gtk.Window(
                title=title, transient_for=self, modal=True, resizable=False, default_width=width
            ),
            "painel",
        )
        titlebar(win, title)
        key = Gtk.EventControllerKey()

        def esc(_, k, *args):
            if k == Gdk.KEY_Escape:
                win.close()
                return True
            return False

        key.connect("key-pressed", esc)
        win.add_controller(key)
        body = margin(box(True, spacing=16), 16, 16)
        win.set_child(body)
        return win, body

    def custom_size(self, name):
        title = "Resolução do jogo" if name == "game" else "Resolução de saída"
        win, area = self.dialog(title, 396)
        current = getattr(self.s, name) or self.screen
        group = box(True, spacing=10, classes="grupo")
        area.append(group)
        controls = []
        for i, desc in enumerate(("Largura (px)", "Altura (px)")):
            ctrl = Gtk.SpinButton.new_with_range((320, 240)[i], 8192, 1)
            ctrl.set_value(current[i])
            ctrl.set_numeric(True)
            ctrl.set_width_chars(5)
            ctrl.set_valign(CENTER)
            controls.append(ctrl)
            row(group, desc, ctrl)
        bottom = box(spacing=10)
        aspect = label("", "proporcao", True)

        def update(*args):
            aspect.set_text(m.aspect(tuple(c.get_value_as_int() for c in controls)))

        for c in controls:
            c.connect("value-changed", update)
        update()

        def apply():
            for c in controls:
                c.update()
            size = tuple(c.get_value_as_int() for c in controls)
            self.set_value(name, size)
            self.make_scope()
            self.refresh()
            win.close()

        bottom.append(aspect)
        bottom.append(button("Cancelar", win.close))
        ok = button("Aplicar", apply, classes="primario")
        bottom.append(ok)
        win.set_default_widget(ok)
        area.append(bottom)
        win.present()
        return False

    def options(self):
        win, area = self.dialog("Opções", 458)
        group = box(True, spacing=10, classes="grupo")
        area.append(group)
        available = {k: v for k, v in m.INSTALLS.items() if k in self.found}
        inst = dropdown(
            available or m.INSTALLS,
            self.s.installation,
            lambda k: self.set_value("installation", k),
        )
        inst.set_sensitive(len(available) > 1)
        row(group, "Instalação do Sober", inst)
        rates = {k: (f"{k} FPS" if k else "Sem limite extra") for k in m.BACKGROUND}
        idle = dropdown(rates, self.s.inactive, lambda k: self.set_value("inactive", k))
        row(
            group,
            "FPS em segundo plano",
            idle,
            tip="Reduz a taxa do Gamescope ao trocar de janela.",
        ).set_sensitive(self.s.scope)
        grab = switch(self.s.grab, "Forçar captura relativa do mouse durante a sessão")
        grab.connect("notify::active", lambda b, _: self.set_value("grab", b.get_active()))
        row(group, "Forçar captura do mouse", grab).set_sensitive(self.s.scope)
        keyboard = switch(
            self.s.keyboard,
            "Copiar o mapa de teclas e os acentos para o XWayland do Gamescope ao iniciar.",
        )
        keyboard.connect("notify::active", lambda b, _: self.set_value("keyboard", b.get_active()))
        row(group, "Usar o teclado da área de trabalho", keyboard).set_sensitive(self.s.scope)
        area.append(
            label(
                "Os ajustes são salvos automaticamente. O GameMode também vale para o atalho original do Sober.",
                "detalhe",
                wrap=True,
            )
        )
        line = box(spacing=12)

        def reset():
            self.s = m.Settings(installation=self.s.installation)
            self.updating = True
            self.buttons[self.s.scale].set_active(True)
            self.updating = False
            self.make_scope()
            self.persist()
            self.refresh()
            win.close()

        line.append(
            button(
                "Redefinir tela",
                reset,
                "edit-undo-symbolic",
                tip="Voltar a 1152 × 864, saída automática e Esticar.",
            )
        )
        line.append(box(hexpand=True))
        line.append(button("Pronto", win.close, classes="primario"))
        area.append(line)
        win.present()

    def command_view(self):
        self.on_monitor()
        win, area = self.dialog("Comando de inicialização", 545)
        cmd = shlex.join(m.build_command(self.s, self.screen, self.hz, self.gm))
        code = label(cmd, "codigo", wrap=True)
        code.set_max_width_chars(56)
        code.set_selectable(True)
        area.append(code)
        note = "O GameMode do Sober está " + ("ativado." if self.gm else "desativado.")
        if not self.gm_known:
            note = "Não consegui ler o GameMode interno do Sober."
        area.append(
            label(
                note
                + " O comando usa a instalação selecionada e só aplica a escala nesta execução.",
                "detalhe",
                wrap=True,
            )
        )
        line = box(spacing=12)

        def copy():
            self.get_clipboard().set(cmd)
            copybtn.set_child(label("Copiado"))

        line.append(button("Último registro", self.open_log, "text-x-generic-symbolic"))
        line.get_first_child().set_sensitive(m.LOG.is_file())
        line.append(box(hexpand=True))
        copybtn = button("Copiar comando", copy, "edit-copy-symbolic", "primario")
        line.append(copybtn)
        area.append(line)
        win.present()

    def open_log(self):
        if m.LOG.exists():
            try:
                Gio.AppInfo.launch_default_for_uri(m.LOG.as_uri(), None)
            except GLib.Error:
                self.message(f"Registro em {m.LOG}")

    def launch(self, test):
        if self.busy:
            return
        self.on_monitor()
        try:
            m.preflight(self.s, self.gm, test)
            args = m.build_command(self.s, self.screen, self.hz, self.gm, test)
            self.process = m.start(args)
        except (OSError, ValueError, m.PanelError) as exc:
            self.message(str(exc))
            return
        self.busy = True
        self.testing = test
        self.refresh()
        GLib.timeout_add(450, self.poll)

    def poll(self):
        code = self.process.poll()
        if code is None:
            return True
        self.busy = False
        self.process = None
        self.refresh()
        if code:
            task = "O teste" if self.testing else "O Sober"
            self.message(
                f"{task} terminou com erro ({code}). Veja o último registro em “Comando”.", 15000
            )
        return False


class Application(Gtk.Application):
    def __init__(self):
        super().__init__(application_id=m.APPID, flags=Gio.ApplicationFlags.DEFAULT_FLAGS)
        self.panel = None

    def do_activate(self):
        if self.panel is None:
            settings = Gtk.Settings.get_default()
            if settings.find_property("gtk-interface-color-scheme"):
                settings.set_property("gtk-interface-color-scheme", Gtk.InterfaceColorScheme.DARK)
            else:
                settings.set_property("gtk-application-prefer-dark-theme", True)
            css = Gtk.CssProvider()
            css.load_from_path(str(m.ROOT / "estilo.css"))
            Gtk.StyleContext.add_provider_for_display(
                Gdk.Display.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
            )
            self.panel = Panel(self)
        self.panel.present()


if __name__ == "__main__":
    if sys.argv[1:2] == ["--teste"]:
        import teste

        teste.executar(int(sys.argv[2]), int(sys.argv[3]))
    else:
        sys.exit(Application().run(sys.argv))
