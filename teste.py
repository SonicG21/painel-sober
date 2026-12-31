"""Alvo de teste local. Não inicia o Roblox nem se conecta a um servidor."""

import gi

gi.require_version("Gtk", "4.0")
from math import ceil, tau
from time import monotonic

import cairo
from gi.repository import Gdk, GLib, Gtk

from cena import paint


def executar(w, h):
    loop = GLib.MainLoop()
    win = Gtk.Window(title="Painel do Sober e Mocktail • Teste de escala")
    win.set_decorated(False)
    win.set_default_size(w, h)
    area = Gtk.DrawingArea()
    win.set_child(area)
    end = monotonic() + 12

    def draw(widget, c, width, height):
        paint(c, width, height, (w, h), (width, height), "stretch")
        unit = min(width / 760, height / 600)
        c.scale(unit, unit)
        tw, th = width / unit, height / unit

        # Mantém o centro da foto livre. Os cantos mostram eventuais cortes.
        def marcas():
            for x, y, dx, dy in [
                (14, 14, 1, 1),
                (tw - 14, 14, -1, 1),
                (tw - 14, th - 14, -1, -1),
                (14, th - 14, 1, -1),
            ]:
                c.move_to(x + 17 * dx, y)
                c.line_to(x, y)
                c.line_to(x, y + 17 * dy)
            c.new_sub_path()
            c.arc(tw * 0.23, th * 0.5, 66, 0, tau)
            c.stroke()

        c.set_source_rgba(0, 0, 0, 0.25)
        c.set_line_width(4)
        marcas()
        c.set_source_rgba(1, 1, 1, 0.96)
        c.set_line_width(2.5)
        marcas()

        seconds = max(0, ceil(end - monotonic()))
        text = f"{width} × {height}     Esc para sair     {seconds} s"
        c.select_font_face("Noto Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        c.set_font_size(15)
        ext = c.text_extents(text)
        c.rectangle((tw - ext.width) / 2 - 14, th - 54, ext.width + 28, 32)
        c.set_source_rgba(0.06, 0.07, 0.08, 0.77)
        c.fill()
        c.set_source_rgb(1, 1, 1)
        c.move_to((tw - ext.width) / 2, th - 33)
        c.show_text(text)

    def tick():
        if monotonic() >= end:
            loop.quit()
            return False
        area.queue_draw()
        return True

    def key(_, k, *rest):
        if k == Gdk.KEY_Escape:
            loop.quit()
            return True
        return False

    area.set_draw_func(draw)
    keys = Gtk.EventControllerKey()
    keys.connect("key-pressed", key)
    win.add_controller(keys)
    click = Gtk.GestureClick()
    click.connect("pressed", lambda *_: loop.quit())
    win.add_controller(click)
    win.connect("close-request", lambda *_: loop.quit() or True)
    win.fullscreen()
    win.present()
    GLib.timeout_add(250, tick)
    loop.run()
    win.destroy()
