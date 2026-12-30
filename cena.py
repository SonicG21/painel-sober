"""Foto de referência compartilhada pela prévia e pelo teste do Gamescope."""

from functools import lru_cache
from pathlib import Path

import cairo
import gi

gi.require_version("Gdk", "4.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf


@lru_cache(maxsize=1)
def foto():
    path = Path(__file__).resolve().with_name("previa.jpg")
    pixbuf = GdkPixbuf.Pixbuf.new_from_file(str(path))
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, pixbuf.get_width(), pixbuf.get_height())
    ctx = cairo.Context(surf)
    Gdk.cairo_set_source_pixbuf(ctx, pixbuf, 0, 0)
    ctx.paint()
    return surf


def paint(cr, w, h, game, output, mode, original=False):
    """Enquadra a foto no jogo, depois aplica o modo de escala à saída."""
    if w <= 0 or h <= 0:
        return
    src = foto()
    iw, ih = src.get_width(), src.get_height()
    cr.save()
    cr.set_source_rgb(0, 0, 0)
    cr.paint()
    ow = min(w, h * output[0] / output[1])
    oh = ow * output[1] / output[0]
    cr.translate(w / 2, h / 2)
    cr.rectangle(-ow / 2, -oh / 2, ow, oh)
    cr.clip()

    if original:
        k = min(ow / iw, oh / ih)
        cr.scale(k, k)
        cr.rectangle(-iw / 2, -ih / 2, iw, ih)
        cr.clip()
    else:
        gw, gh = game
        sx, sy = ow / gw, oh / gh
        if mode == "fit":
            sx = sy = min(sx, sy)
        elif mode == "fill":
            sx = sy = max(sx, sy)
        cr.scale(sx, sy)
        cr.rectangle(-gw / 2, -gh / 2, gw, gh)
        cr.clip()
        k = max(gw / iw, gh / ih)
        cr.scale(k, k)
    cr.set_source_surface(src, -iw / 2, -ih / 2)
    source = cr.get_source()
    source.set_extend(cairo.EXTEND_PAD)
    source.set_filter(cairo.FILTER_BILINEAR)
    cr.paint()
    cr.restore()
