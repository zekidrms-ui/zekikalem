# -*- coding: utf-8 -*-
"""
ZEKİ KALEM  -  Pydroid 3 (Kivy) uygulaması

İki çalışma şekli:
  1) TAHTA MODU  : Uygulamanın kendi tahtasında çizim (eski sürüm gibi).
  2) HER YERDE   : "Her yerde" düğmesi. Diğer uygulamaların (WhatsApp, Word,
                   PDF okuyucu...) ÜZERİNDE yüzen bir kalem açar.
                   - "Dokun" : dokunuşlar alttaki uygulamaya geçer (gezinme).
                   - Kalem/Silgi/Şekil : ekrana yazarsınız.

"zeki Kalem" yazısına (kısa) dokununca o an çizdikleriniz PNG olarak
galeriye kaydedilir (Galeri > ZekiKalem). Yazıyı basılı tutup sürüklerseniz
araç çubuğu taşınır.

Gerekli izin (Her yerde modu için): Ayarlar > Uygulamalar > Pydroid 3 >
"Diğer uygulamaların üzerinde göster" açık olmalı.
"""
import json
import os
import copy
import time
import threading
import traceback
from math import hypot, radians, cos, sin, atan2, pi
from kivy.app import App
from kivy.clock import Clock, mainthread
from kivy.core.window import Window
from kivy.utils import platform
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.stencilview import StencilView
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.slider import Slider
from kivy.uix.widget import Widget
from kivy.graphics import (Color, Line, Rectangle, RoundedRectangle, Quad,
                           Ellipse, InstructionGroup)
from kivy.metrics import dp

APP_NAME = "Zeki Kalem"
VERSION = "26.27.01"
AUTHOR = "Zeki Durmuş"
PSCALE = (0.85, 1.0, 1.2)   # Her yerde panel boyutu çarpanları

ORANGE = (0.91, 0.31, 0.05, 1)
LIGHT = (0.95, 0.95, 0.95, 1)
ON = (0.76, 0.87, 1, 1)
DARK = (0.1, 0.1, 0.1, 1)
RED = (0.8, 0.1, 0.1, 1)

PALETTE = [
    (0.85, 0.10, 0.10),  # kırmızı
    (0.10, 0.30, 0.85),  # mavi
    (0.10, 0.55, 0.20),  # yeşil
    (1.00, 0.55, 0.00),  # turuncu
    (0.00, 0.00, 0.00),  # siyah
    (1.00, 1.00, 1.00),  # beyaz
    (0.60, 0.20, 0.80),  # mor
    (1.00, 0.90, 0.10),  # sarı
]
SIZE_RANGE = {          # kaydırıcı sınırları (dp)
    "pen":    (1, 14),
    "chisel": (2, 16),
    "hl":     (3, 30),
    "er":     (8, 90),
}
DEFAULTS = {
    "pen":    {"size": 3,  "color": PALETTE[4]},
    "chisel": {"size": 5,  "color": PALETTE[1], "angle": 45},
    "hl":     {"size": 8,  "color": PALETTE[7]},
    "er":     {"size": 28},
    "board":  {"color": (1, 1, 1)},
    # "Her yerde" paneli: psize 0/1/2 = küçük/orta/büyük, alpha = saydamlık,
    # shot = ekran görüntüsü: "app" (alt uygulamayla) | "white" (beyaz zemin)
    "overlay": {"psize": 1, "alpha": 1.0, "shot": "app"},
}
BOARD_COLORS = [("Beyaz", (1, 1, 1), (0, 0, 0, 1)),
                ("Siyah", (0.05, 0.05, 0.05), (1, 1, 1, 1)),
                ("Yeşil", (0.08, 0.30, 0.20), (1, 1, 1, 1))]
PEN_NAMES = {"pen": "Kalem", "chisel": "Dolma", "hl": "Fosforlu"}
SHAPES = [("line", "Çizgi"), ("arrow", "Ok"), ("rect", "Dikdörtgen"),
          ("oval", "Daire")]


# --------------------------------------------------------------------------
#  SİMGELER: yazı tipine bağlı değil, çizgilerle çizilir (boş kare çıkmaz).
#  Koordinatlar 0..1 aralığında, y aşağı doğru.
#  L: açık çizgi   P: kapalı çokgen   O: elips (x, y, genişlik, yükseklik)
# --------------------------------------------------------------------------
def _arc(cx, cy, r, a0, a1, n=16):
    out = []
    for i in range(n + 1):
        a = radians(a0 + (a1 - a0) * i / float(n))
        out.append((cx + r * cos(a), cy + r * sin(a)))
    return out


def _gear_pts():
    pts = []
    for i in range(8):
        c = i * 45.0
        for da, r in ((-15, 0.33), (-8, 0.45), (8, 0.45), (15, 0.33)):
            a = radians(c + da)
            pts.append((0.5 + r * cos(a), 0.5 + r * sin(a)))
    return pts


ICONS = {
    "hand": [("P", [(0.28, 0.10), (0.28, 0.82), (0.45, 0.66), (0.58, 0.92),
                    (0.70, 0.86), (0.57, 0.61), (0.80, 0.59)])],
    "pen": [("P", [(0.14, 0.86), (0.22, 0.60), (0.68, 0.14), (0.86, 0.32),
                   (0.40, 0.78)]),
            ("L", [(0.22, 0.60), (0.40, 0.78)]),
            ("L", [(0.56, 0.26), (0.74, 0.44)])],
    "eraser": [("P", [(0.18, 0.66), (0.61, 0.23), (0.82, 0.44), (0.39, 0.87)]),
               ("L", [(0.34, 0.50), (0.55, 0.71)]),
               ("L", [(0.50, 0.92), (0.90, 0.92)])],
    "shape": [("P", [(0.10, 0.40), (0.56, 0.40), (0.56, 0.86), (0.10, 0.86)]),
              ("O", (0.44, 0.12, 0.44, 0.44))],
    "s_line": [("L", [(0.16, 0.84), (0.84, 0.16)])],
    "s_arrow": [("L", [(0.16, 0.84), (0.84, 0.16)]),
                ("L", [(0.48, 0.16), (0.84, 0.16), (0.84, 0.52)])],
    "s_rect": [("P", [(0.14, 0.26), (0.86, 0.26), (0.86, 0.74), (0.14, 0.74)])],
    "s_oval": [("O", (0.12, 0.24, 0.76, 0.52))],
    "undo": [("L", _arc(0.50, 0.58, 0.30, 30, -180)),
             ("L", [(0.06, 0.46), (0.20, 0.64), (0.36, 0.46)])],
    "trash": [("L", [(0.16, 0.26), (0.84, 0.26)]),
              ("L", [(0.38, 0.26), (0.38, 0.14), (0.62, 0.14), (0.62, 0.26)]),
              ("P", [(0.24, 0.26), (0.30, 0.88), (0.70, 0.88), (0.76, 0.26)]),
              ("L", [(0.42, 0.40), (0.43, 0.74)]),
              ("L", [(0.58, 0.40), (0.57, 0.74)])],
    "globe": [("O", (0.12, 0.12, 0.76, 0.76)),
              ("O", (0.34, 0.12, 0.32, 0.76)),
              ("L", [(0.12, 0.50), (0.88, 0.50)]),
              ("L", [(0.20, 0.30), (0.80, 0.30)]),
              ("L", [(0.20, 0.70), (0.80, 0.70)])],
    "gear": [("P", _gear_pts()), ("O", (0.36, 0.36, 0.28, 0.28))],
    "camera": [("P", [(0.10, 0.32), (0.34, 0.32), (0.40, 0.20), (0.60, 0.20),
                      (0.66, 0.32), (0.90, 0.32), (0.90, 0.80), (0.10, 0.80)]),
               ("O", (0.34, 0.42, 0.32, 0.32))],
    "minus": [("L", [(0.22, 0.50), (0.78, 0.50)])],
    "plus": [("L", [(0.22, 0.50), (0.78, 0.50)]),
             ("L", [(0.50, 0.22), (0.50, 0.78)])],
    "close": [("L", [(0.24, 0.24), (0.76, 0.76)]),
              ("L", [(0.76, 0.24), (0.24, 0.76)])],
}


def draw_icon(name, x, y, w, h, col, lw):
    """Kivy tuvaline simge çizer (Color/Line içe aktarılmış olmalı)."""
    s = min(w, h)
    ox, oy = x + (w - s) / 2.0, y + (h - s) / 2.0
    Color(*col)
    for kind, d in ICONS[name]:
        if kind == "O":
            ex, ey, ew, eh = d
            Line(ellipse=(ox + ex * s, oy + (1 - ey - eh) * s, ew * s, eh * s),
                 width=lw)
        else:
            pts = []
            for px, py in d:
                pts += [ox + px * s, oy + (1 - py) * s]
            Line(points=pts, width=lw, cap="round", joint="round",
                 close=(kind == "P"))



def mkbtn(text, bg=LIGHT, size=12, fg=DARK, **kw):
    return Button(text=text, font_size=dp(size), background_normal="",
                  background_down="", background_color=bg, color=fg, **kw)


def mklabel(text, **kw):
    return Label(text=text, color=DARK, font_size=dp(12), **kw)


def flash(root, text, secs=3.0):
    """Ekranın altında kısa süre görünen bilgi mesajı (Kivy)."""
    try:
        w = min(root.width - dp(30), dp(340))
        lbl = Label(text=text, size_hint=(None, None), halign="center",
                    valign="middle", color=(1, 1, 1, 1), font_size=dp(13),
                    text_size=(w, None))
        lbl.texture_update()
        lbl.size = (w + dp(20), lbl.texture_size[1] + dp(16))
        with lbl.canvas.before:
            Color(0, 0, 0, 0.85)
            bgr = RoundedRectangle(pos=lbl.pos, size=lbl.size, radius=[dp(8)])
        lbl.bind(pos=lambda *a: setattr(bgr, "pos", lbl.pos),
                 size=lambda *a: setattr(bgr, "size", lbl.size))
        lbl.center_x = root.center_x
        lbl.y = dp(48)
        root.add_widget(lbl)
        Clock.schedule_once(lambda dt: root.remove_widget(lbl), secs)
    except Exception:
        traceback.print_exc()


# --------------------------------------------------------------------------
#  ANDROID YARDIMCILARI (pyjnius)  -  Pydroid 3'te Kivy ile birlikte gelir
# --------------------------------------------------------------------------
HAVE_JNIUS = False
if platform == "android":
    try:
        from jnius import autoclass, cast, PythonJavaClass, java_method
        HAVE_JNIUS = True
    except Exception:
        traceback.print_exc()

_KEEP = set()  # Java dinleyicileri çöp toplayıcıdan korumak için


def argb(r, g, b, a=1.0):
    """0-1 aralığındaki renkten Java'nın işaretli int rengine."""
    v = ((int(round(a * 255)) << 24) | (int(round(r * 255)) << 16)
         | (int(round(g * 255)) << 8) | int(round(b * 255)))
    return v - (1 << 32) if v >= (1 << 31) else v


def argb4(r, g, b, a=1.0):
    """setARGB için (a, r, g, b) tamsayıları. Paint.setColor hem int hem
    long (ColorLong) alır; pyjnius negatif int'i long sanıp rengi bozuyordu."""
    return (int(round(a * 255)), int(round(r * 255)),
            int(round(g * 255)), int(round(b * 255)))


ORANGE_I = argb(0.91, 0.31, 0.05)
LIGHT_I = argb(0.95, 0.95, 0.95)
ON_I = argb(0.76, 0.87, 1.0)
DARK_I = argb(0.1, 0.1, 0.1)
GRAY_I = argb(0.6, 0.6, 0.6)
BLUE_I = argb(0.2, 0.45, 1.0)
WHITE_I = argb(1, 1, 1)
PINK_I = argb(1, 0.9, 0.9)
RED_I = argb(0.8, 0.1, 0.1)
EDGE_I = argb(0.82, 0.82, 0.82)
GRAYT_I = argb(0.4, 0.4, 0.4)

if HAVE_JNIUS:
    J = autoclass

    class _Run(PythonJavaClass):
        __javainterfaces__ = ["java/lang/Runnable"]
        __javacontext__ = "app"

        def __init__(self, fn):
            super().__init__()
            self.fn = fn

        @java_method("()I")
        def hashCode(self):
            return id(self) & 0x7FFFFFFF

        @java_method("(Ljava/lang/Object;)Z")
        def equals(self, other):
            try:
                return bool(other is not None and
                            other.hashCode() == id(self) & 0x7FFFFFFF)
            except Exception:
                return False

        @java_method("()Ljava/lang/String;")
        def toString(self):
            return "ZekiKalem"

        @java_method("()V")
        def run(self):
            try:
                self.fn()
            except Exception:
                traceback.print_exc()
            finally:
                _KEEP.discard(self)

    class _Click(PythonJavaClass):
        __javainterfaces__ = ["android/view/View$OnClickListener"]
        __javacontext__ = "app"

        def __init__(self, fn):
            super().__init__()
            self.fn = fn

        @java_method("()I")
        def hashCode(self):
            return id(self) & 0x7FFFFFFF

        @java_method("(Ljava/lang/Object;)Z")
        def equals(self, other):
            try:
                return bool(other is not None and
                            other.hashCode() == id(self) & 0x7FFFFFFF)
            except Exception:
                return False

        @java_method("()Ljava/lang/String;")
        def toString(self):
            return "ZekiKalem"

        @java_method("(Landroid/view/View;)V")
        def onClick(self, v):
            try:
                self.fn()
            except Exception:
                traceback.print_exc()

    class _Touch(PythonJavaClass):
        __javainterfaces__ = ["android/view/View$OnTouchListener"]
        __javacontext__ = "app"

        def __init__(self, fn):
            super().__init__()
            self.fn = fn

        @java_method("()I")
        def hashCode(self):
            return id(self) & 0x7FFFFFFF

        @java_method("(Ljava/lang/Object;)Z")
        def equals(self, other):
            try:
                return bool(other is not None and
                            other.hashCode() == id(self) & 0x7FFFFFFF)
            except Exception:
                return False

        @java_method("()Ljava/lang/String;")
        def toString(self):
            return "ZekiKalem"

        @java_method("(Landroid/view/View;Landroid/view/MotionEvent;)Z")
        def onTouch(self, v, e):
            try:
                return bool(self.fn(e))
            except Exception:
                traceback.print_exc()
                return False

    class _Seek(PythonJavaClass):
        __javainterfaces__ = ["android/widget/SeekBar$OnSeekBarChangeListener"]
        __javacontext__ = "app"

        def __init__(self, change, done=None):
            super().__init__()
            self.change = change
            self.done = done

        @java_method("()I")
        def hashCode(self):
            return id(self) & 0x7FFFFFFF

        @java_method("(Ljava/lang/Object;)Z")
        def equals(self, other):
            try:
                return bool(other is not None and
                            other.hashCode() == id(self) & 0x7FFFFFFF)
            except Exception:
                return False

        @java_method("()Ljava/lang/String;")
        def toString(self):
            return "ZekiKalem"

        @java_method("(Landroid/widget/SeekBar;IZ)V")
        def onProgressChanged(self, sb, p, user):
            try:
                if user:
                    self.change(int(p))
            except Exception:
                traceback.print_exc()

        @java_method("(Landroid/widget/SeekBar;)V")
        def onStartTrackingTouch(self, sb):
            pass

        @java_method("(Landroid/widget/SeekBar;)V")
        def onStopTrackingTouch(self, sb):
            try:
                if self.done:
                    self.done()
            except Exception:
                traceback.print_exc()


def get_activity():
    for n in ("org.kivy.android.PythonActivity",
              "org.renpy.android.PythonActivity"):
        try:
            act = autoclass(n).mActivity
            if act is not None:
                return act
        except Exception:
            pass
    try:
        from android import mActivity
        return mActivity
    except Exception:
        pass
    raise RuntimeError("Android etkinliği bulunamadı")


def cs(text):
    """Python metnini Java CharSequence'e çevirir (setText/makeText için)."""
    return cast("java.lang.CharSequence", J("java.lang.String")(text))


def settext(view, text):
    try:
        view.setText(cs(text))
    except Exception:
        view.setText(text)


def ui(fn):
    """fn'yi Android arayüz iş parçacığında çalıştırır."""
    r = _Run(fn)
    _KEEP.add(r)
    get_activity().runOnUiThread(r)


def toast(text):
    if not HAVE_JNIUS:
        return

    def f():
        T = J("android.widget.Toast")
        T.makeText(get_activity(), cs(text), 1).show()
    try:
        ui(f)
    except Exception:
        traceback.print_exc()


def save_bitmap(bmp, name):
    """Bitmap'i galeriye (Pictures/ZekiKalem) PNG olarak kaydeder.
    Nereye kaydedildiğini anlatan kısa bir metin döndürür."""
    act = get_activity()
    PNG = J("android.graphics.Bitmap$CompressFormat").PNG
    sdk = J("android.os.Build$VERSION").SDK_INT
    if sdk >= 29:  # Android 10+: izin gerektirmeyen MediaStore yolu
        try:
            CV = J("android.content.ContentValues")
            MS = J("android.provider.MediaStore$Images$Media")
            v = CV()
            v.put("_display_name", name)
            v.put("mime_type", "image/png")
            v.put("relative_path", "Pictures/ZekiKalem")
            res = act.getContentResolver()
            uri = res.insert(MS.EXTERNAL_CONTENT_URI, v)
            out = res.openOutputStream(uri)
            bmp.compress(PNG, 100, out)
            out.flush()
            out.close()
            return "Galeri > ZekiKalem"
        except Exception:
            traceback.print_exc()
    try:  # eski Android veya MediaStore olmadı: dosya olarak
        Env = J("android.os.Environment")
        base = Env.getExternalStoragePublicDirectory(
            Env.DIRECTORY_PICTURES).getAbsolutePath()
        d = os.path.join(base, "ZekiKalem")
        os.makedirs(d, exist_ok=True)
        fp = os.path.join(d, name)
        out = J("java.io.FileOutputStream")(fp)
        bmp.compress(PNG, 100, out)
        out.flush()
        out.close()
        try:
            J("android.media.MediaScannerConnection").scanFile(
                act, [fp], None, None)
        except Exception:
            pass
        return fp
    except Exception:
        traceback.print_exc()
    d = act.getExternalFilesDir(None).getAbsolutePath()  # son çare
    fp = os.path.join(d, name)
    out = J("java.io.FileOutputStream")(fp)
    bmp.compress(PNG, 100, out)
    out.flush()
    out.close()
    return fp


def publish_png(path, name):
    """Kivy'nin yazdığı PNG dosyasını galeriye taşır (Android'de)."""
    if HAVE_JNIUS:
        try:
            bmp = J("android.graphics.BitmapFactory").decodeFile(path)
            return save_bitmap(bmp, name)
        except Exception:
            traceback.print_exc()
    return path


def grab_class():
    """Ekran yakalama yardımcısı (Java). Yoksa (ör. Pydroid) None döner."""
    if not HAVE_JNIUS:
        return None
    try:
        return autoclass("com.ornek.zekikalem.ScreenGrab")
    except Exception:
        return None


class Board(StencilView):  # çizim tahta dışına taşmaz
    def __init__(self, settings, **kw):
        super().__init__(**kw)
        self.settings = settings
        self.tool = "pen"
        self.shape = "line"
        self.bg = tuple(settings["board"]["color"])
        self.groups = []
        self.erasers = []
        self.pts = []
        self.sm = None
        self.grp = None
        self.line = None
        self.cur = None
        self.last_pt = None
        self.start = (0, 0)
        self.nx = self.ny = 0
        with self.canvas.before:
            self.bg_color = Color(*self.bg)
            self.bg_rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._upd, size=self._upd)

    def _upd(self, *a):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size

    def set_bg(self, col):
        self.bg = tuple(col)
        self.bg_color.rgb = self.bg
        for c in self.erasers:  # silgi izleri tahta rengine uysun
            c.rgb = self.bg

    def on_touch_down(self, touch):
        if (self.tool == "hand" or self.cur is not None
                or not self.collide_point(*touch.pos)):
            return False
        key = "pen" if self.tool == "shape" else self.tool
        cfg = self.settings[key]
        w = dp(cfg["size"])
        self.grp = InstructionGroup()
        self.line = None
        start = [touch.x, touch.y, touch.x + 0.01, touch.y]

        if self.tool == "pen":
            self.grp.add(Color(*cfg["color"], 1))
            self.line = Line(points=start, width=w, cap="round", joint="round")
            self.grp.add(self.line)
        elif self.tool == "hl":
            self.grp.add(Color(*cfg["color"], 0.35))
            self.line = Line(points=start, width=w, cap="none", joint="bevel")
            self.grp.add(self.line)
        elif self.tool == "er":
            c = Color(*self.bg, 1)
            self.erasers.append(c)
            self.grp.add(c)
            self.line = Line(points=start, width=w, cap="round", joint="round")
            self.grp.add(self.line)
        elif self.tool == "chisel":
            self.grp.add(Color(*cfg["color"], 1))
            a = radians(cfg["angle"])
            self.nx, self.ny = w * cos(a), w * sin(a)
        elif self.tool == "shape":
            self.start = (touch.x, touch.y)

        self.canvas.add(self.grp)
        self.groups.append(self.grp)
        self.cur = touch
        self.sm = (touch.x, touch.y)
        self.last_pt = self.sm
        self.pts = [self.sm, self.sm]
        return True

    def on_touch_move(self, touch):
        if touch is not self.cur:
            return False
        if self.tool == "shape":
            self._draw_shape(touch.x, touch.y)
            return True
        a = 0.5  # yumuşatma: küçük = daha yumuşak
        sx = self.sm[0] + (touch.x - self.sm[0]) * a
        sy = self.sm[1] + (touch.y - self.sm[1]) * a
        last = self.pts[-1]
        if hypot(sx - last[0], sy - last[1]) < dp(2):
            return True
        self.sm = (sx, sy)
        self._add(self.sm)
        return True

    def on_touch_up(self, touch):
        if touch is not self.cur:
            return False
        if self.tool == "shape":
            self._draw_shape(touch.x, touch.y)
        else:
            self._add(self.sm)
            self._add(self.sm)
        self.cur = None
        self.line = None
        self.grp = None
        return True

    def _draw_shape(self, x, y):
        cfg = self.settings["pen"]
        g = self.grp
        g.clear()
        g.add(Color(*cfg["color"], 1))
        x0, y0 = self.start
        w = dp(cfg["size"])
        k = self.shape
        bx, by = min(x0, x), min(y0, y)
        bw, bh = max(abs(x - x0), 1), max(abs(y - y0), 1)
        if k == "line":
            g.add(Line(points=[x0, y0, x, y], width=w, cap="round"))
        elif k == "arrow":
            g.add(Line(points=[x0, y0, x, y], width=w, cap="round"))
            ang = atan2(y - y0, x - x0)
            hl = dp(14) + w * 2
            a1, a2 = ang + pi - 0.5, ang + pi + 0.5
            g.add(Line(points=[x + hl * cos(a1), y + hl * sin(a1), x, y,
                               x + hl * cos(a2), y + hl * sin(a2)],
                       width=w, cap="round", joint="round"))
        elif k == "rect":
            g.add(Line(rectangle=(bx, by, bw, bh), width=w, joint="miter"))
        elif k == "oval":
            g.add(Line(ellipse=(bx, by, bw, bh), width=w))

    def _chisel_seg(self, p1, p2):
        nx, ny = self.nx, self.ny
        self.grp.add(Quad(points=[p1[0] - nx, p1[1] - ny, p1[0] + nx, p1[1] + ny,
                                  p2[0] + nx, p2[1] + ny, p2[0] - nx, p2[1] - ny]))

    def _add(self, p):
        self.pts.append(p)
        if len(self.pts) < 4:
            return
        p0, p1, p2, p3 = self.pts[-4:]
        out = []
        for i in range(1, 9):
            t = i / 8
            t2, t3 = t * t, t * t * t
            x = 0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
        if self.tool == "chisel":
            for q in out:
                self._chisel_seg(self.last_pt, q)
                self.last_pt = q
        else:
            flat = []
            for q in out:
                flat += [q[0], q[1]]
            self.line.points = self.line.points + flat

    def undo(self):
        if self.groups:
            self.canvas.remove(self.groups.pop())

    def clear(self):
        while self.groups:
            self.undo()
        self.erasers = []


class ColorCell(Button):
    def __init__(self, col, **kw):
        super().__init__(background_normal="", background_down="",
                         background_color=(*col, 1), **kw)
        self.col = col
        self.selected = False
        self.bind(pos=self._draw, size=self._draw)

    def set_selected(self, v):
        self.selected = v
        self._draw()

    def _draw(self, *a):
        self.canvas.after.clear()
        with self.canvas.after:
            if self.selected:
                Color(0.2, 0.45, 1, 1)
                Line(rectangle=(self.x + dp(2), self.y + dp(2),
                                self.width - dp(4), self.height - dp(4)),
                     width=dp(2))
            else:
                Color(0.6, 0.6, 0.6, 1)
                Line(rectangle=(self.x, self.y, self.width, self.height),
                     width=1)


class DragLabel(Label):
    """Başlık: tutup sürükleyince araç çubuğunu taşır,
    kısa dokununca ekran görüntüsü (PNG) alır."""

    def __init__(self, panel, **kw):
        super().__init__(**kw)
        self.panel = panel
        self.moved = 0

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            touch.grab(self)
            self.moved = 0
            return True
        return False

    def on_touch_move(self, touch):
        if touch.grab_current is self:
            self.moved += abs(touch.dx) + abs(touch.dy)
            self.panel.x += touch.dx
            self.panel.y += touch.dy
            self.panel.clamp()
            return True
        return False

    def on_touch_up(self, touch):
        if touch.grab_current is self:
            touch.ungrab(self)
            if self.moved < dp(8):
                self.panel.screenshot()
            return True
        return False


ICON_FG = (0.22, 0.24, 0.30, 1)
ICON_ON = (0.10, 0.35, 0.85, 1)
EDGE = (0.82, 0.82, 0.82, 1)
PRESS = (0.84, 0.87, 0.95, 1)
GRAY_T = (0.4, 0.4, 0.4, 1)


class IconBtn(Widget):
    """Çizgi simgeli küçük düğme (yazı tipine bağlı değildir)."""

    def __init__(self, icon, on_press, fg=None, bg=None, **kw):
        super().__init__(**kw)
        self.icon = icon
        self.cb = on_press
        self.fg = fg
        self.bg = bg or LIGHT
        self.on = False
        self.dot = None
        self.down = False
        self.bind(pos=self._draw, size=self._draw)

    def set_state(self, on, dot=None):
        self.on = on
        self.dot = dot
        self._draw()

    def _draw(self, *a):
        self.canvas.clear()
        x, y, w, h = self.x, self.y, self.width, self.height
        with self.canvas:
            Color(*(PRESS if self.down else (ON if self.on else self.bg)))
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(8)])
            Color(*(ICON_ON if self.on else EDGE))
            Line(rounded_rectangle=(x, y, w, h, dp(8)), width=dp(1))
            pad = min(w, h) * 0.2
            col = self.fg or (ICON_ON if self.on else ICON_FG)
            draw_icon(self.icon, x + pad, y + pad, w - 2 * pad, h - 2 * pad,
                      col, dp(1.6))
            if self.dot is not None:
                Color(*self.dot, 1)
                RoundedRectangle(pos=(x + w * 0.30, y + dp(3)),
                                 size=(w * 0.40, dp(3)), radius=[dp(1.5)])

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            touch.grab(self)
            self.down = True
            self._draw()
            return True
        return False

    def on_touch_up(self, touch):
        if touch.grab_current is self:
            touch.ungrab(self)
            self.down = False
            self._draw()
            if self.collide_point(*touch.pos) and self.cb:
                self.cb()
            return True
        return False


class ColorDot(Widget):
    def __init__(self, col, on_pick, **kw):
        super().__init__(**kw)
        self.col = tuple(col)
        self.on_pick = on_pick
        self.selected = False
        self.bind(pos=self._draw, size=self._draw)

    def set_selected(self, v):
        self.selected = v
        self._draw()

    def _draw(self, *a):
        self.canvas.clear()
        d = min(self.width, self.height)
        cx, cy = self.center_x, self.center_y
        inner = d - (dp(5) if self.selected else dp(2))
        with self.canvas:
            Color(*((0.2, 0.45, 1, 1) if self.selected else (0.6, 0.6, 0.6, 1)))
            Ellipse(pos=(cx - d / 2, cy - d / 2), size=(d, d))
            Color(*self.col, 1)
            Ellipse(pos=(cx - inner / 2, cy - inner / 2), size=(inner, inner))

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self.on_pick(self.col)
            return True
        return False


class SizePreview(Widget):
    """Kalınlık / silgi boyutunun canlı önizlemesi."""

    def __init__(self, key, settings, **kw):
        super().__init__(**kw)
        self.key = key
        self.settings = settings
        self.bind(pos=self.redraw, size=self.redraw)

    def redraw(self, *a):
        self.canvas.clear()
        cfg = self.settings[self.key]
        w = dp(cfg["size"])
        cx, cy = self.center_x, self.center_y
        L = self.width * 0.32
        with self.canvas:
            Color(0.93, 0.93, 0.93, 1)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(6)])
            if self.key == "er":
                d = min(w, self.height - dp(4))
                Color(1, 1, 1, 1)
                Ellipse(pos=(cx - d / 2, cy - d / 2), size=(d, d))
                Color(0.55, 0.55, 0.55, 1)
                Line(ellipse=(cx - d / 2, cy - d / 2, d, d), width=1)
            elif self.key == "chisel":
                a = radians(cfg["angle"])
                nx, ny = w * cos(a), w * sin(a)
                x1, x2 = cx - L, cx + L
                Color(*cfg["color"], 1)
                Quad(points=[x1 - nx, cy - ny, x1 + nx, cy + ny,
                             x2 + nx, cy + ny, x2 - nx, cy - ny])
            elif self.key == "hl":
                Color(*cfg["color"], 0.35)
                Line(points=[cx - L, cy, cx + L, cy], width=w, cap="none")
            else:
                Color(*cfg["color"], 1)
                Line(points=[cx - L, cy, cx + L, cy], width=w, cap="round")


class MiniPanel(BoxLayout):
    """Aracın yanında açılan küçük balon panel (tek satırlık kontroller)."""

    def __init__(self, tb, **kw):
        super().__init__(orientation="vertical", size_hint=(None, None),
                         padding=dp(6), spacing=dp(4), **kw)
        self.tb = tb
        self.width = dp(200)
        self.mode = None
        self.key = None
        self.color_dots = []
        self.size_lbl = None
        self.angle_lbl = None
        self.preview = None
        with self.canvas.before:
            Color(*ORANGE)
            self.bg1 = RoundedRectangle(radius=[dp(10)])
            Color(1, 1, 1, 1)
            self.bg2 = RoundedRectangle(radius=[dp(8.5)])
        self.bind(pos=self._bg, size=self._bg)

    def _bg(self, *a):
        self.bg1.pos = self.pos
        self.bg1.size = self.size
        self.bg2.pos = (self.x + dp(1.5), self.y + dp(1.5))
        self.bg2.size = (self.width - dp(3), self.height - dp(3))

    def on_touch_down(self, touch):
        if super().on_touch_down(touch):
            return True
        return self.collide_point(*touch.pos)

    def hide(self):
        self.mode = None
        if self.parent is not None:
            self.parent.remove_widget(self)

    def place(self, *a):
        p = self.parent
        if p is None:
            return
        tb = self.tb
        x = tb.right + dp(6)
        if x + self.width > p.width:
            x = tb.x - self.width - dp(6)
        self.x = max(0, x)
        y = tb.top - self.height
        self.y = max(0, min(p.height - self.height, y))

    @staticmethod
    def _small(text):
        lbl = Label(text=text, font_size=dp(10), color=GRAY_T,
                    halign="left", valign="middle")
        lbl.bind(size=lambda l, s: setattr(l, "text_size", s))
        return lbl

    def show(self, mode):
        self.mode = mode
        self.clear_widgets()
        self.color_dots = []
        self.size_lbl = None
        self.angle_lbl = None
        self.preview = None
        self.key = None
        tb = self.tb
        st = tb.settings
        items = []

        if mode == "pen":
            tab = tb.pen_tab
            self.key = tab
            tabs = BoxLayout(spacing=dp(3))
            for k, text in (("pen", "Keçeli"), ("chisel", "Dolma"),
                            ("hl", "Fosforlu")):
                b = mkbtn(text, ON if k == tab else LIGHT, size=11)
                b.bind(on_release=lambda x, kk=k: tb.set_tab(kk))
                tabs.add_widget(b)
            items.append((tabs, dp(28)))
            row = BoxLayout(spacing=dp(3))
            cur = tuple(st[tab]["color"])
            for col in PALETTE:
                d = ColorDot(col, self.pick_color)
                d.set_selected(tuple(col) == cur)
                self.color_dots.append(d)
                row.add_widget(d)
            items.append((row, dp(22)))
        elif mode == "er":
            self.key = "er"

        if self.key:
            lo, hi = SIZE_RANGE[self.key]
            cur = st[self.key]["size"]
            row = BoxLayout(spacing=dp(4))
            self.size_lbl = Label(text=str(cur), color=DARK, font_size=dp(12),
                                  size_hint_x=None, width=dp(24))
            sl = Slider(min=lo, max=hi, value=cur, step=1, value_track=True,
                        value_track_color=[0.2, 0.6, 1, 1],
                        cursor_size=(dp(20), dp(20)))
            self.preview = SizePreview(self.key, st, size_hint_x=None,
                                       width=dp(44))
            sl.bind(value=self.size_changed)
            row.add_widget(self.size_lbl)
            row.add_widget(sl)
            row.add_widget(self.preview)
            items.append((row, dp(34)))
            if self.key == "chisel":
                ang = st["chisel"]["angle"]
                arow = BoxLayout(spacing=dp(4))
                self.angle_lbl = mklabel("Açı: %d°" % ang, size_hint_x=None,
                                         width=dp(62))
                asl = Slider(min=0, max=180, value=ang, step=1,
                             value_track=True,
                             value_track_color=[0.2, 0.6, 1, 1],
                             cursor_size=(dp(20), dp(20)))
                asl.bind(value=self.angle_changed)
                arow.add_widget(self.angle_lbl)
                arow.add_widget(asl)
                items.append((arow, dp(30)))

        elif mode == "shape":
            row = BoxLayout(spacing=dp(4))
            for k, ic in (("line", "s_line"), ("arrow", "s_arrow"),
                          ("rect", "s_rect"), ("oval", "s_oval")):
                b = IconBtn(ic, lambda kk=k: self.pick_shape(kk))
                b.set_state(tb.board.shape == k)
                row.add_widget(b)
            items.append((row, dp(38)))
            items.append((self._small("Renk ve kalınlık: Keçeli kalem"),
                          dp(14)))

        elif mode == "settings":
            items.append((self._small("Tahta rengi"), dp(14)))
            chips = BoxLayout(spacing=dp(3))
            cur = tuple(st["board"]["color"])
            for name, col, fg in BOARD_COLORS:
                cell = ColorCell(col, text=name, color=fg, font_size=dp(11))
                cell.set_selected(tuple(col) == cur)
                cell.bind(on_release=lambda x, c=col: self.pick_board(c))
                chips.add_widget(cell)
            items.append((chips, dp(30)))
            items.append((self._small("Hakkında"), dp(14)))
            about = Label(text="Zeki Durmuş\nver. %s" % VERSION, color=DARK,
                          font_size=dp(11), halign="center", valign="middle")
            items.append((about, dp(32)))

        total = dp(12) + sum(h for _, h in items) + dp(4) * (len(items) - 1)
        for w, h in items:
            w.size_hint_y = None
            w.height = h
            self.add_widget(w)
        self.height = total
        if self.parent is None:
            tb.root_layout.add_widget(self)
        self.place()

    def _save_soon(self):
        Clock.unschedule(self._save)
        Clock.schedule_once(self._save, 0.4)

    def _save(self, dt):
        self.tb.save_cb()

    def size_changed(self, sl, v):
        v = int(round(v))
        self.tb.settings[self.key]["size"] = v
        if self.size_lbl is not None:
            self.size_lbl.text = str(v)
        if self.preview is not None:
            self.preview.redraw()
        self._save_soon()

    def angle_changed(self, sl, v):
        v = int(round(v))
        self.tb.settings["chisel"]["angle"] = v
        self.angle_lbl.text = "Açı: %d°" % v
        if self.preview is not None:
            self.preview.redraw()
        self._save_soon()

    def pick_color(self, col):
        tb = self.tb
        tb.settings[tb.pen_tab]["color"] = tuple(col)
        for c in self.color_dots:
            c.set_selected(tuple(c.col) == tuple(col))
        if self.preview is not None:
            self.preview.redraw()
        tb.refresh()
        tb.save_cb()

    def pick_shape(self, k):
        self.tb.board.shape = k
        self.show("shape")

    def pick_board(self, col):
        tb = self.tb
        tb.settings["board"]["color"] = tuple(col)
        tb.board.set_bg(col)
        tb.save_cb()
        self.show("settings")


# --------------------------------------------------------------------------
#  HER YERDE MODU: diğer uygulamaların üstünde yüzen kalem
#  - Ekran boyunda şeffaf bir "çizim penceresi" + küçük bir "araç çubuğu"
#    penceresi açılır (Android'in TYPE_APPLICATION_OVERLAY penceresi).
#  - "Dokun" modunda çizim penceresi dokunuşları alttaki uygulamaya geçirir.
# --------------------------------------------------------------------------
class Overlay:
    def __init__(self, settings, save_cb):
        self.settings = settings
        self.save_cb = save_cb
        self.active = False
        self.error = ""
        self.stage = ""
        self.fb = 0
        self.tool = "hand"      # hand | pen | chisel | hl | er | shape
        self.mode = "hand"      # araç çubuğunda seçili düğme
        self.pen_tab = "pen"
        self.shape = "line"
        self.opt_mode = None
        self.strokes = []
        self.cur = None
        self.snap = None
        self.btns = {}
        self.keep = []
        self._drag = None
        self._moved = False
        self.wm = None
        self.canvas_view = None
        self.tb_view = None
        self._err_shown = ""
        self._seen = False
        self._dr = None
        self._shooting = False
        self.f = 1.0
        self.opt_view = None
        self.opt_lp = None
        self.opt_box = None
        self.tb_lp = None
        self._tb_pos = (0, 0)
        self._icache = {}
        self._oh = 0
        self._sz_lbl = self._sz_prev = self._ang_lbl = self._al_lbl = None
        self.btns_min = "minus"

    # ---- küçük yardımcılar ------------------------------------------------
    def dp(self, v):
        return int(v * self.den + 0.5)

    def sd(self, v):
        """Panel boyutu ayarına göre ölçeklenen dp."""
        return int(v * self.den * self.f + 0.5)

    def _onclick(self, view, fn):
        l = _Click(fn)
        self.keep.append(l)
        view.setOnClickListener(l)

    def _touch(self, fn):
        l = _Touch(fn)
        self.keep.append(l)
        return l

    def _lp(self, w, h, weight=None, m=0):
        try:
            C = J("android.widget.LinearLayout$LayoutParams")
            p = C(w, h) if weight is None else C(w, h, float(weight))
            if m:
                mm = self.dp(m)
                p.setMargins(mm, mm, mm, mm)
            return p
        except Exception:
            traceback.print_exc()
            return None

    def _av(self, parent, child, lp=None):
        """addView; düzen parametresi başarısızsa parametresiz dener."""
        try:
            if lp is None:
                parent.addView(child)
            else:
                parent.addView(child, lp)
        except Exception:
            traceback.print_exc()
            self.fb += 1
            if self.fb > 4:
                raise
            parent.addView(child)

    def _bg(self, view, fill, stroke=None, r=6, sw=1, oval=False):
        g = J("android.graphics.drawable.GradientDrawable")()
        if oval:
            g.setShape(1)
        g.setColor(fill)
        g.setCornerRadius(float(self.dp(r)))
        if stroke is not None:
            g.setStroke(max(1, self.dp(sw)), stroke)
        view.setBackground(g)

    def _btn(self, text, fn, bg=LIGHT_I, fg=DARK_I, size=10):
        b = J("android.widget.Button")(self.act)
        settext(b, text)
        b.setAllCaps(False)
        b.setTextSize(float(size * self.f))
        b.setTextColor(fg)
        b.setPadding(0, 0, 0, 0)
        b.setMinHeight(0)
        b.setMinimumHeight(0)
        b.setMinWidth(0)
        b.setMinimumWidth(0)
        self._bg(b, bg, EDGE_I, 8)
        self._onclick(b, fn)
        return b

    def _label(self, text, size=10, left=False):
        t = J("android.widget.TextView")(self.act)
        settext(t, text)
        t.setTextSize(float(size))
        t.setTextColor(GRAYT_I if left else DARK_I)
        t.setGravity(19 if left else 17)
        return t

    def _row(self, views, h=30):
        row = J("android.widget.LinearLayout")(self.act)
        row.setOrientation(0)
        for v in views:
            self._av(row, v, self._lp(0, self.sd(h), 1.0, 2))
        return row

    def _dotc(self, col, sel, fn):
        v = J("android.view.View")(self.act)
        self._bg(v, argb(*col), BLUE_I if sel else GRAY_I, 12,
                 2.5 if sel else 1, oval=True)
        self._onclick(v, fn)
        return v

    # ---- ikonlar (kodla çizilir; yazı tipine bağlı değil) --------------------
    def _icon_bmp(self, name, col, dot=None, px=96):
        key = (name, tuple(col), tuple(dot) if dot else None)
        b = self._icache.get(key)
        if b is not None:
            return b
        bmp = J("android.graphics.Bitmap").createBitmap(px, px,
                                                         self.Cfg.ARGB_8888)
        c = J("android.graphics.Canvas")(bmp)
        p = self.Paint()
        p.setAntiAlias(True)
        # yeni Zeki Kalem barıyla aynı simgeler
        yeni = {"hand": "➤", "pen": "✏️", "eraser": "🧽", "shape": "⬛",
                "undo": "↶", "trash": "🗑️", "camera": "💾", "gear": "⚙️",
                "close": "✖", "minus": "▴", "plus": "✏️"}.get(name)
        if yeni:
            p.setARGB(*argb4(*col))
            p.setTextSize(float(px * 0.78))
            p.setTextAlign(J("android.graphics.Paint$Align").CENTER)
            y = px / 2.0 - (p.ascent() + p.descent()) / 2.0
            c.drawText(yeni, float(px / 2.0), float(y), p)
        p.setStyle(self.Style.STROKE)
        p.setStrokeWidth(float(px * 0.085))
        p.setStrokeCap(self.Cap.ROUND)
        p.setStrokeJoin(self.Join.ROUND)
        p.setARGB(*argb4(*col))
        s, off = px * 0.84, px * 0.08

        def X(v):
            return float(off + v * s)

        for kind, d in ([] if yeni else ICONS[name]):
            if kind == "O":
                ex, ey, ew, eh = d
                c.drawOval(X(ex), X(ey), X(ex + ew), X(ey + eh), p)
            else:
                path = self.Path()
                for i, (x, y) in enumerate(d):
                    if i == 0:
                        path.moveTo(X(x), X(y))
                    else:
                        path.lineTo(X(x), X(y))
                if kind == "P":
                    path.close()
                c.drawPath(path, p)
        if dot is not None:
            q = self.Paint()
            q.setAntiAlias(True)
            q.setStyle(self.Style.FILL)
            q.setARGB(*argb4(*dot))
            c.drawRect(float(px * 0.30), float(px * 0.90),
                       float(px * 0.70), float(px * 0.98), q)
        self._icache[key] = bmp
        return bmp

    def _style_ibtn(self, v, name, on=False, bg=None, fg=None, dot=None):
        if fg is None:
            fg = (0.10, 0.35, 0.85) if on else (0.22, 0.24, 0.30)
        if bg is None:
            bg = ON_I if on else WHITE_I
        self._bg(v, bg, BLUE_I if on else EDGE_I, 8, 1)
        v.setImageBitmap(self._icon_bmp(name, fg, dot))

    def _ibtn(self, name, fn, on=False, bg=None, fg=None, pad=8):
        v = J("android.widget.ImageView")(self.act)
        v.setScaleType(J("android.widget.ImageView$ScaleType").FIT_CENTER)
        q = self.sd(pad)
        v.setPadding(q, q, q, q)
        self._style_ibtn(v, name, on, bg, fg)
        self._onclick(v, fn)
        return v

    def _prev_bmp(self, key):
        """Kalınlık / silgi boyutu önizlemesi."""
        pw, ph = self.sd(44), self.sd(32)
        bmp = J("android.graphics.Bitmap").createBitmap(pw, ph,
                                                         self.Cfg.ARGB_8888)
        c = J("android.graphics.Canvas")(bmp)
        P = self.Paint()
        P.setAntiAlias(True)
        P.setStyle(self.Style.FILL)
        P.setARGB(255, 238, 238, 238)
        c.drawRoundRect(0.0, 0.0, float(pw), float(ph), float(self.dp(6)),
                        float(self.dp(6)), P)
        cfg = self.settings[key]
        w = float(self.dp(cfg["size"]))
        cx, cy, L = pw / 2.0, ph / 2.0, pw * 0.32
        if key == "er":
            r = min(w / 2.0, ph / 2.0 - 2)
            P.setARGB(255, 255, 255, 255)
            c.drawCircle(float(cx), float(cy), float(r), P)
            P.setStyle(self.Style.STROKE)
            P.setStrokeWidth(float(max(1, self.dp(1))))
            P.setARGB(255, 140, 140, 140)
            c.drawCircle(float(cx), float(cy), float(r), P)
        elif key == "chisel":
            a = radians(cfg["angle"])
            nx, ny = w * cos(a), w * sin(a)
            x1, x2 = cx - L, cx + L
            P.setARGB(*argb4(*cfg["color"]))
            path = self.Path()
            path.moveTo(float(x1 - nx), float(cy - ny))
            path.lineTo(float(x1 + nx), float(cy + ny))
            path.lineTo(float(x2 + nx), float(cy + ny))
            path.lineTo(float(x2 - nx), float(cy - ny))
            path.close()
            c.drawPath(path, P)
        else:
            P.setStyle(self.Style.STROKE)
            P.setStrokeWidth(w)
            if key == "hl":
                P.setStrokeCap(self.Cap.BUTT)
                P.setARGB(*argb4(*cfg["color"], a=0.35))
            else:
                P.setStrokeCap(self.Cap.ROUND)
                P.setARGB(*argb4(*cfg["color"]))
            c.drawLine(float(cx - L), float(cy), float(cx + L), float(cy), P)
        return bmp

    def _seek(self, vmax, val, on_change, on_done=None):
        sb = J("android.widget.SeekBar")(self.act)
        sb.setMax(int(vmax))
        sb.setProgress(int(max(0, min(vmax, val))))
        l = _Seek(on_change, on_done)
        self.keep.append(l)
        sb.setOnSeekBarChangeListener(l)
        return sb

    # ---- başlat / durdur --------------------------------------------------
    def start(self):
        """'izin' | 'zaten' | 'ok' döndürür."""
        act = get_activity()
        sdk = J("android.os.Build$VERSION").SDK_INT
        S = J("android.provider.Settings")
        if sdk >= 23 and not S.canDrawOverlays(act):
            Uri = J("android.net.Uri")
            Intent = J("android.content.Intent")
            uri = Uri.parse("package:" + act.getPackageName())
            act.startActivity(Intent(S.ACTION_MANAGE_OVERLAY_PERMISSION, uri))
            return "izin"
        if self.active:
            return "zaten"
        self.error = ""
        ui(self._build)
        return "ok"

    def stop(self):
        try:
            SG = grab_class()
            if SG is not None:
                SG.stopService(get_activity())
        except Exception:
            traceback.print_exc()

        def f():
            self._remove_views()
            self.active = False
            toast("Zeki Kalem katmanı kapatıldı")
        try:
            ui(f)
        except Exception:
            traceback.print_exc()

    def _remove_views(self):
        for name in ("opt_view", "tb_view", "canvas_view"):
            v = getattr(self, name, None)
            if v is not None:
                try:
                    self.wm.removeView(v)
                except Exception:
                    pass
                setattr(self, name, None)
        try:
            if getattr(self, "ink", None) is not None:
                self.ink.recycle()
        except Exception:
            pass
        self.ink = None
        self.keep = []

    def _build(self):
        try:
            self._build_inner()
            self.active = True
        except Exception as e:
            traceback.print_exc()
            where = ""
            try:
                fr = [f for f in traceback.extract_tb(e.__traceback__)
                      if os.path.basename(f.filename) in
                      ("main.py", "zekikalem.py")]
                if fr:
                    where = " %s:%d" % (fr[-1].name, fr[-1].lineno)
            except Exception:
                pass
            self.error = "[%s |%s] %s" % (self.stage, where, str(e)[:300])
            self._remove_views()
            toast("Katman açılamadı [%s]" % self.stage)

    def _build_inner(self):
        self.stage = 'ekran bilgisi'
        A = self.act = get_activity()
        sdk = J("android.os.Build$VERSION").SDK_INT
        self.wm = cast("android.view.WindowManager",
                       A.getSystemService("window"))
        dm = J("android.util.DisplayMetrics")()
        self.wm.getDefaultDisplay().getRealMetrics(dm)
        self.W, self.H = int(dm.widthPixels), int(dm.heightPixels)
        self.den = float(A.getResources().getDisplayMetrics().density)

        self.stage = 'bitmap'
        # Çizim bitmap'i (çok büyük ekranlarda hız için biraz küçültülür)
        self.k = min(1.0, 1920.0 / max(self.W, self.H))
        self.bw = max(1, int(self.W * self.k))
        self.bh = max(1, int(self.H * self.k))
        Bmp = J("android.graphics.Bitmap")
        self.Cfg = J("android.graphics.Bitmap$Config")
        self.ink = Bmp.createBitmap(self.bw, self.bh, self.Cfg.ARGB_8888)
        self.cv = J("android.graphics.Canvas")(self.ink)
        self.Paint = J("android.graphics.Paint")
        self.Path = J("android.graphics.Path")
        self.Style = J("android.graphics.Paint$Style")
        self.Cap = J("android.graphics.Paint$Cap")
        self.Join = J("android.graphics.Paint$Join")
        self.PDMode = J("android.graphics.PorterDuff$Mode")
        self.PDXfer = J("android.graphics.PorterDuffXfermode")

        LP = J("android.view.WindowManager$LayoutParams")
        PF = J("android.graphics.PixelFormat")
        ptype = (LP.TYPE_APPLICATION_OVERLAY if sdk >= 26 else LP.TYPE_PHONE)
        base = (LP.FLAG_NOT_FOCUSABLE | LP.FLAG_NOT_TOUCH_MODAL
                | LP.FLAG_LAYOUT_IN_SCREEN | LP.FLAG_LAYOUT_NO_LIMITS)
        self.NT = LP.FLAG_NOT_TOUCHABLE
        self.LP, self.PF = LP, PF
        self.ptype, self.base = ptype, base

        self.stage = 'çizim penceresi'
        # 1) Çizim penceresi (başta "Dokun" modu: dokunuşları geçirir)
        clp = LP(self.W, self.H, ptype, base | self.NT, PF.TRANSLUCENT)
        clp.gravity = 51  # TOP | LEFT
        clp.alpha = 0.8   # Android 12+: geçirgen pencere için en çok 0.8
        try:
            clp.layoutInDisplayCutoutMode = 1
        except Exception:
            pass
        iv = J("android.widget.ImageView")(A)
        iv.setImageBitmap(self.ink)
        iv.setScaleType(J("android.widget.ImageView$ScaleType").FIT_XY)
        try:
            # LAYER_TYPE_SOFTWARE: bitmap'e Canvas ile çizilenler her
            # invalidate'te kesin görünsün.
            iv.setLayerType(1, None)
        except Exception:
            traceback.print_exc()
        iv.setOnTouchListener(self._touch(self.on_ink))
        self.wm.addView(iv, clp)
        self.canvas_view, self.canvas_lp = iv, clp

        self.stage = 'araç çubuğu'
        self.tb_lp = None
        self._tb_pos = (self.dp(8), self.dp(90))
        self._build_toolbar()

    # ---- araç şeridi --------------------------------------------------------
    def _build_toolbar(self):
        A = self.act
        ov = self.settings["overlay"]
        self.f = PSCALE[ov["psize"]]
        self.stage = 'araç çubuğu başlığı'
        root = J("android.widget.LinearLayout")(A)
        root.setOrientation(1)
        p = self.sd(5)
        root.setPadding(p, p, p, p)
        self._bg(root, WHITE_I, argb(0.91, 0.46, 0.11), 12, 2)

        head = J("android.widget.LinearLayout")(A)
        head.setOrientation(0)
        head.setGravity(16)
        title = J("android.widget.TextView")(A)
        title.setGravity(17)
        title.setTextSize(float(11 * self.f))
        try:
            title.setText(J("android.text.Html").fromHtml(
                "<b><font color='#2b303b'>zeki</font></b> "
                "<b><font color='#2b303b'>Kalem</font></b>"))
        except Exception:
            settext(title, "zeki Kalem")
        title.setOnTouchListener(self._touch(self._title_touch))
        self._av(head, title, self._lp(0, self.sd(26), 1.0))
        self.minb = self._ibtn("minus", self.toggle, pad=5)
        self._av(head, self.minb, self._lp(self.sd(24), self.sd(24)))
        self._av(root, head, self._lp(-1, -2))

        self.stage = 'düğme satırları'
        body = J("android.widget.LinearLayout")(A)
        body.setOrientation(1)
        self.body = body

        def mk(key, icon, fn):
            v = self._ibtn(icon, fn)
            self.btns[key] = (v, icon)
            return v

        rows = [
            [mk("hand", "hand", lambda: self.select("hand")),
             mk("pen", "pen", lambda: self.select("pen"))],
            [mk("er", "eraser", lambda: self.select("er")),
             mk("shape", "shape", lambda: self.select("shape"))],
            [mk("undo", "undo", self.undo),
             mk("clear", "trash", self.clear)],
            [mk("shot", "camera", self.screenshot),
             mk("set", "gear", self.open_settings)],
        ]
        for r in rows:
            self._av(body, self._row(r, 40), self._lp(-1, -2))
        close = self._ibtn("close", self.stop, bg=PINK_I, fg=(0.8, 0.1, 0.1),
                           pad=5)
        self._av(body, self._row([close], 28), self._lp(-1, -2))
        self._av(root, body, self._lp(-1, -2))

        self.stage = 'pencereye ekleme'
        width = self.sd(112)
        tlp = self.LP(width, -2, self.ptype, self.base, self.PF.TRANSLUCENT)
        tlp.gravity = 51
        old = self._tb_pos
        tlp.x = int(max(0, min(self.W - width, old[0])))
        tlp.y = int(max(0, min(self.H - self.sd(60), old[1])))
        self.wm.addView(root, tlp)
        self.tb_view, self.tb_lp = root, tlp
        try:
            root.setAlpha(float(ov["alpha"]))
        except Exception:
            traceback.print_exc()
        self._refresh_btns()

    def _rebuild_toolbar(self):
        """Panel boyutu değişince araç şeridini yeniden kurar."""
        self._hide_opts()
        old = self.tb_view
        if old is not None:
            self._tb_pos = (self.tb_lp.x, self.tb_lp.y)
            try:
                self.wm.removeView(old)
            except Exception:
                traceback.print_exc()
            self.tb_view = None
        self.btns = {}
        self._build_toolbar()

    # ---- araç şeridi davranışı ----------------------------------------------
    def _title_touch(self, e):
        a = e.getActionMasked()
        if a == 0:
            self._drag = (e.getRawX(), e.getRawY(), self.tb_lp.x, self.tb_lp.y)
            self._moved = False
        elif a == 2 and self._drag:
            x0, y0, lx, ly = self._drag
            dx, dy = e.getRawX() - x0, e.getRawY() - y0
            if abs(dx) + abs(dy) > self.dp(8):
                self._moved = True
            if self._moved:
                nx = int(max(0, min(self.W - self.tb_view.getWidth(), lx + dx)))
                ny = int(max(0, min(self.H - self.tb_view.getHeight(),
                                    ly + dy)))
                self.tb_lp.x = nx
                self.tb_lp.y = ny
                self.wm.updateViewLayout(self.tb_view, self.tb_lp)
                self._place_opt()
        elif a == 1:
            if not self._moved:
                self.screenshot()
            self._drag = None
        return True

    def toggle(self):
        if self.body.getVisibility() == 0:
            self.body.setVisibility(8)
            self._hide_opts()
            self.btns_min = "plus"
        else:
            self.body.setVisibility(0)
            self.btns_min = "minus"
        self._style_ibtn(self.minb, self.btns_min)
        self._refresh_btns()

    def _set_draw(self, on):
        """on=True: çizim penceresi dokunuşu yakalar. False: alta geçirir."""
        try:
            lp = self.canvas_lp
            if on:
                lp.flags = lp.flags & ~self.NT
                lp.alpha = 1.0
            else:
                lp.flags = lp.flags | self.NT
                lp.alpha = 0.8
            self.wm.updateViewLayout(self.canvas_view, lp)
        except Exception as e:
            traceback.print_exc()
            toast(u"Kalem modu a\u00e7\u0131lamad\u0131: %s" % str(e)[:150])

    def _refresh_btns(self):
        pc = tuple(self.settings[self.pen_tab]["color"])
        for k in ("hand", "pen", "er", "shape"):
            v, ic = self.btns[k]
            self._style_ibtn(v, ic, k == self.mode,
                             dot=pc if k == "pen" else None)
        v, ic = self.btns["set"]
        self._style_ibtn(v, ic, self.opt_mode == "settings")

    def select(self, key):
        if key == "hand":
            self.mode = "hand"
            self.tool = "hand"
            self._set_draw(False)
            self._hide_opts()
        else:
            same = (self.mode == key and self.opt_mode == key)
            self.mode = key
            self.tool = self.pen_tab if key == "pen" else key
            self._set_draw(True)
            if same:
                self._hide_opts()
            else:
                self._show_opts(key)
        self._refresh_btns()

    def set_tab(self, k):
        self.pen_tab = k
        self.mode = "pen"
        self.tool = k
        self._set_draw(True)
        self._show_opts("pen")
        self._refresh_btns()

    def open_settings(self):
        if self.opt_view is not None and self.opt_mode == "settings":
            self._hide_opts()
        else:
            self._show_opts("settings")
        self._refresh_btns()

    # ---- mini paneller (aracın yanında küçük balon pencere) -------------------
    def _hide_opts(self):
        self.opt_mode = None
        v = self.opt_view
        if v is not None:
            try:
                self.wm.removeView(v)
            except Exception:
                pass
            self.opt_view = None
            self.opt_lp = None

    def _opt_xy(self, h):
        tw = self.tb_view.getWidth() or self.sd(112)
        ow = self.sd(204)
        x = self.tb_lp.x + tw + self.dp(6)
        if x + ow > self.W:
            x = self.tb_lp.x - ow - self.dp(6)
        x = max(0, x)
        y = max(0, min(self.H - h, self.tb_lp.y))
        return int(x), int(y)

    def _place_opt(self):
        if self.opt_view is None or self.opt_lp is None:
            return
        try:
            x, y = self._opt_xy(self.opt_lp.height)
            self.opt_lp.x, self.opt_lp.y = x, y
            self.wm.updateViewLayout(self.opt_view, self.opt_lp)
        except Exception:
            traceback.print_exc()

    def _oadd(self, view, h_px):
        self._av(self.opt_box, view, self._lp(-1, h_px))
        self._oh += h_px

    def _orow(self, views, h):
        hp = self.sd(h) + 2 * self.dp(2)
        self._oadd(self._row(views, h), hp)

    def _show_opts(self, mode):
        self.opt_mode = mode
        A = self.act
        pad = self.sd(7)
        box = self.opt_view
        if box is None:
            box = J("android.widget.LinearLayout")(A)
            box.setOrientation(1)
            box.setPadding(pad, pad, pad, pad)
            self._bg(box, WHITE_I, ORANGE_I, 12, 1.5)
        box.removeAllViews()
        self.opt_box = box
        self._oh = 0
        st = self.settings
        key = None
        self._sz_lbl = self._sz_prev = self._ang_lbl = self._al_lbl = None

        if mode == "pen":
            tab = self.pen_tab
            key = tab
            names = (("pen", u"Ke\u00e7eli"), ("chisel", "Dolma"),
                     ("hl", "Fosforlu"))
            self._orow([
                self._btn(n, lambda kk=k: self.set_tab(kk),
                          bg=ON_I if k == tab else LIGHT_I, size=10)
                for k, n in names], 28)
            cur = tuple(st[tab]["color"])
            self._orow([
                self._dotc(c, tuple(c) == cur, lambda c=c: self.pick_color(c))
                for c in PALETTE], 20)
        elif mode == "er":
            key = "er"
        elif mode == "shape":
            self._orow([
                self._ibtn(ic, lambda kk=k: self.pick_shape(kk),
                           on=(self.shape == k), pad=7)
                for k, ic in (("line", "s_line"), ("arrow", "s_arrow"),
                              ("rect", "s_rect"), ("oval", "s_oval"))], 34)
            self._orow([self._label(
                u"Renk ve kal\u0131nl\u0131k: Ke\u00e7eli kalem", 9, True)], 14)
        elif mode == "settings":
            self._settings_opts()

        if key:
            self._slider_row(key)
            if key == "chisel":
                self._angle_row()

        total = self._oh + 2 * pad
        if self.opt_view is None:
            lp = self.LP(self.sd(204), total, self.ptype, self.base,
                         self.PF.TRANSLUCENT)
            lp.gravity = 51
            lp.x, lp.y = self._opt_xy(total)
            self.opt_view, self.opt_lp = box, lp
            self.wm.addView(box, lp)
            try:
                box.setAlpha(float(st["overlay"]["alpha"]))
            except Exception:
                pass
        else:
            self.opt_lp.height = total
            self._place_opt()

    def _slider_row(self, key):
        A = self.act
        lo, hi = SIZE_RANGE[key]
        cur = self.settings[key]["size"]
        row = J("android.widget.LinearLayout")(A)
        row.setOrientation(0)
        row.setGravity(16)
        self._sz_lbl = self._label(str(cur), 11)
        sb = self._seek(hi - lo, cur - lo,
                        lambda p, kk=key: self._size_changed(kk, p),
                        self.save_cb)
        self._sz_prev = J("android.widget.ImageView")(A)
        self._sz_prev.setImageBitmap(self._prev_bmp(key))
        self._av(row, self._sz_lbl, self._lp(self.sd(26), -1))
        self._av(row, sb, self._lp(0, -1, 1.0))
        self._av(row, self._sz_prev, self._lp(self.sd(44), self.sd(32)))
        self._oadd(row, self.sd(34) + 2 * self.dp(2))

    def _angle_row(self):
        A = self.act
        ang = self.settings["chisel"]["angle"]
        row = J("android.widget.LinearLayout")(A)
        row.setOrientation(0)
        row.setGravity(16)
        self._ang_lbl = self._label(u"A\u00e7\u0131: %d\u00b0" % ang, 10)
        sb = self._seek(180, ang, self._angle_changed, self.save_cb)
        self._av(row, self._ang_lbl, self._lp(self.sd(58), -1))
        self._av(row, sb, self._lp(0, -1, 1.0))
        self._oadd(row, self.sd(30) + 2 * self.dp(2))

    def _settings_opts(self):
        ov = self.settings["overlay"]
        self._orow([self._label("Panel boyutu", 10, True)], 14)
        self._orow([
            self._btn(n, lambda i=i: self.set_psize(i),
                      bg=ON_I if ov["psize"] == i else LIGHT_I, size=10)
            for i, n in enumerate((u"K\u00fc\u00e7\u00fck", "Orta",
                                   u"B\u00fcy\u00fck"))], 28)
        self._al_lbl = self._label(
            u"Panel saydaml\u0131\u011f\u0131: %d%%" % int(round(
                ov["alpha"] * 100)), 10, True)
        self._orow([self._al_lbl], 14)
        sb = self._seek(60, int(round(ov["alpha"] * 100)) - 40,
                        self._alpha_changed, self.save_cb)
        self._orow([sb], 28)
        self._orow([self._label(u"Ekran g\u00f6r\u00fcnt\u00fcs\u00fc", 10, True)], 14)
        self._orow([
            self._btn(n, lambda m=m: self.set_shot(m),
                      bg=ON_I if ov["shot"] == m else LIGHT_I, size=10)
            for m, n in (("app", "Alt uygulamayla"),
                         ("white", "Beyaz zeminde"))], 28)
        self._orow([self._label(u"Hakk\u0131nda", 10, True)], 14)
        self._orow([self._label(u"Zeki Durmu\u015f  \u2022  ver. %s" % VERSION,
                                10)], 20)

    # ---- mini panel olayları ----------------------------------------------------
    def _size_changed(self, key, p):
        v = SIZE_RANGE[key][0] + p
        self.settings[key]["size"] = v
        if self._sz_lbl is not None:
            settext(self._sz_lbl, str(v))
        if self._sz_prev is not None:
            self._sz_prev.setImageBitmap(self._prev_bmp(key))

    def _angle_changed(self, p):
        self.settings["chisel"]["angle"] = int(p)
        if self._ang_lbl is not None:
            settext(self._ang_lbl, u"A\u00e7\u0131: %d\u00b0" % p)
        if self._sz_prev is not None:
            self._sz_prev.setImageBitmap(self._prev_bmp("chisel"))

    def _alpha_changed(self, p):
        a = (p + 40) / 100.0
        self.settings["overlay"]["alpha"] = a
        if self._al_lbl is not None:
            settext(self._al_lbl, u"Panel saydaml\u0131\u011f\u0131: %d%%" %
                    (p + 40))
        for v in (self.tb_view, self.opt_view):
            if v is not None:
                try:
                    v.setAlpha(float(a))
                except Exception:
                    pass

    def set_psize(self, i):
        self.settings["overlay"]["psize"] = i
        self.save_cb()
        self._rebuild_toolbar()
        self._show_opts("settings")
        self._refresh_btns()

    def set_shot(self, m):
        self.settings["overlay"]["shot"] = m
        self.save_cb()
        self._show_opts("settings")

    def pick_color(self, c):
        self.settings[self.pen_tab]["color"] = tuple(c)
        self.save_cb()
        self._show_opts("pen")
        self._refresh_btns()

    def pick_shape(self, k):
        self.shape = k
        self.tool = "shape"
        self._show_opts("shape")

    # ---- çizim motoru ------------------------------------------------------
    def on_ink(self, e):
        try:
            a = e.getActionMasked()
            x, y = e.getX() * self.k, e.getY() * self.k
            if a == 0:
                if not self._seen and self.tool != "hand":
                    self._seen = True
                    toast(u"Kalem dokunu\u015fu al\u0131yor")
                self._down(x, y)
            elif a == 2:
                # Android hareketleri gruplar: aradaki noktaları da işle
                if self.tool in ("pen", "er", "chisel"):
                    k = self.k
                    for i in range(e.getHistorySize()):
                        self._move(e.getHistoricalX(i) * k,
                                   e.getHistoricalY(i) * k, False)
                self._move(x, y)
                if self._dr is not None:  # son nokta eşiğin altında kaldıysa
                    self._refresh()
            elif a in (1, 3):
                self._up(x, y)
        except Exception as ex:
            traceback.print_exc()
            self.cur = None
            msg = "[%s] %s" % (self.tool, str(ex)[:200])
            if msg != self._err_shown:  # her farklı hatayı bir kez göster
                self._err_shown = msg
                toast(u"\u00c7izim hatas\u0131: %s" % msg)
        return True

    def _pt(self, s):
        P = s.get("paint")
        if P is not None:
            return P
        P = self.Paint()
        P.setAntiAlias(True)
        t = s["tool"]
        if t == "chisel":
            P.setStyle(self.Style.FILL)
            P.setARGB(*argb4(*s["col"]))
        else:
            P.setStyle(self.Style.STROKE)
            P.setStrokeWidth(float(s["w"]))
            P.setStrokeJoin(self.Join.ROUND)
            if t == "hl":
                P.setStrokeCap(self.Cap.BUTT)
                P.setARGB(*argb4(*s["col"], a=0.35))
            elif t == "er":
                P.setStrokeCap(self.Cap.ROUND)
                P.setARGB(255, 0, 0, 0)
                P.setXfermode(self.PDXfer(self.PDMode.CLEAR))
            else:
                P.setStrokeCap(self.Cap.ROUND)
                P.setARGB(*argb4(*s["col"]))
        s["paint"] = P
        return P

    def _down(self, x, y):
        tool = self.tool
        if tool == "hand":
            return
        self.cur = None  # önceki vuruş yarım kaldıysa temizle
        key = "pen" if tool == "shape" else tool
        cfg = self.settings[key]
        w = self.dp(cfg["size"]) * self.k
        s = {"tool": tool, "shape": self.shape, "w": w,
             "col": tuple(cfg.get("color", (0, 0, 0))),
             "pts": [(x, y)], "sm": (x, y), "mid": (x, y)}
        if tool == "chisel":
            a = radians(cfg["angle"])
            s["nx"], s["ny"] = w * cos(a), w * sin(a)
        self.cur = s
        self.strokes.append(s)
        if tool in ("hl", "shape"):
            self.snap = self.ink.copy(self.Cfg.ARGB_8888, True)
        elif tool in ("pen", "er"):
            self.cv.drawPoint(float(x), float(y), self._pt(s))
            self._dirty(x, y, x, y, w)
        self._refresh()

    def _move(self, x, y, refresh=True):
        s = self.cur
        if s is None:
            return
        t = s["tool"]
        if t == "shape":
            s["pts"] = [s["pts"][0], (x, y)]
            self._live_full(s)
        else:
            sx, sy = s["sm"]
            nx, ny = sx + (x - sx) * 0.5, sy + (y - sy) * 0.5  # yumuşatma
            lx, ly = s["pts"][-1]
            if hypot(nx - lx, ny - ly) < self.dp(1) * self.k:
                return
            s["sm"] = (nx, ny)
            s["pts"].append((nx, ny))
            if t in ("pen", "er", "chisel"):
                self._dirty(lx, ly, nx, ny, s["w"])
            if t in ("pen", "er"):
                self._seg_quad(s)
            elif t == "chisel":
                self._seg_chisel(s, s["pts"][-2], s["pts"][-1])
            else:  # hl
                self._live_full(s)
        if refresh:
            self._refresh()

    def _up(self, x, y):
        s = self.cur
        if s is None:
            return
        t = s["tool"]
        if t == "shape":
            s["pts"] = [s["pts"][0], (x, y)]
            self._live_full(s)
        elif t in ("pen", "er") and len(s["pts"]) >= 2:
            path = self.Path()
            path.moveTo(float(s["mid"][0]), float(s["mid"][1]))
            path.lineTo(float(s["pts"][-1][0]), float(s["pts"][-1][1]))
            self.cv.drawPath(path, self._pt(s))
        elif t == "hl":
            self._live_full(s)
        self.cur = None
        if self.snap is not None:
            try:
                self.snap.recycle()
            except Exception:
                pass
            self.snap = None
        self._refresh()

    def _seg_quad(self, s):
        pts = s["pts"]
        if len(pts) < 3:
            return
        c, b = pts[-2], pts[-1]
        end = ((c[0] + b[0]) / 2.0, (c[1] + b[1]) / 2.0)
        path = self.Path()
        path.moveTo(float(s["mid"][0]), float(s["mid"][1]))
        path.quadTo(float(c[0]), float(c[1]), float(end[0]), float(end[1]))
        self.cv.drawPath(path, self._pt(s))
        s["mid"] = end

    def _seg_chisel(self, s, a, b):
        nx, ny = s["nx"], s["ny"]
        path = self.Path()
        path.moveTo(float(a[0] - nx), float(a[1] - ny))
        path.lineTo(float(a[0] + nx), float(a[1] + ny))
        path.lineTo(float(b[0] + nx), float(b[1] + ny))
        path.lineTo(float(b[0] - nx), float(b[1] - ny))
        path.close()
        self.cv.drawPath(path, self._pt(s))

    def _live_full(self, s):
        """Fosforlu ve şekiller: önceki hali geri koyup tamamını yeniden çiz."""
        self.cv.drawColor(0, self.PDMode.CLEAR)
        self.cv.drawBitmap(self.snap, 0.0, 0.0, None)
        self._render(s)

    def _render(self, s):
        cv, P, t, pts = self.cv, self._pt(s), s["tool"], s["pts"]
        if t == "shape":
            if len(pts) < 2:
                return
            (x0, y0), (x1, y1) = pts[0], pts[-1]
            k = s["shape"]
            if k == "line":
                cv.drawLine(float(x0), float(y0), float(x1), float(y1), P)
            elif k == "arrow":
                cv.drawLine(float(x0), float(y0), float(x1), float(y1), P)
                ang = atan2(y1 - y0, x1 - x0)
                hl = (self.dp(14) * self.k) + s["w"] * 2
                path = self.Path()
                a1, a2 = ang + pi - 0.5, ang + pi + 0.5
                path.moveTo(float(x1 + hl * cos(a1)), float(y1 + hl * sin(a1)))
                path.lineTo(float(x1), float(y1))
                path.lineTo(float(x1 + hl * cos(a2)), float(y1 + hl * sin(a2)))
                cv.drawPath(path, P)
            elif k == "rect":
                cv.drawRect(float(min(x0, x1)), float(min(y0, y1)),
                            float(max(x0, x1)), float(max(y0, y1)), P)
            elif k == "oval":
                cv.drawOval(float(min(x0, x1)), float(min(y0, y1)),
                            float(max(x0, x1)), float(max(y0, y1)), P)
        elif t == "chisel":
            for i in range(1, len(pts)):
                self._seg_chisel(s, pts[i - 1], pts[i])
        else:  # pen | hl | er
            if len(pts) < 2:
                cv.drawPoint(float(pts[0][0]), float(pts[0][1]), P)
                return
            path = self.Path()
            path.moveTo(float(pts[0][0]), float(pts[0][1]))
            for i in range(1, len(pts) - 1):
                mx = (pts[i][0] + pts[i + 1][0]) / 2.0
                my = (pts[i][1] + pts[i + 1][1]) / 2.0
                path.quadTo(float(pts[i][0]), float(pts[i][1]),
                            float(mx), float(my))
            path.lineTo(float(pts[-1][0]), float(pts[-1][1]))
            cv.drawPath(path, P)

    def _redraw_all(self):
        self.cv.drawColor(0, self.PDMode.CLEAR)
        for s in self.strokes:
            self._render(s)
        self._refresh()

    def _dirty(self, x0, y0, x1, y1, w):
        pad = w + self.dp(4) * self.k
        r = (min(x0, x1) - pad, min(y0, y1) - pad,
             max(x0, x1) + pad, max(y0, y1) + pad)
        d = self._dr
        self._dr = r if d is None else (min(d[0], r[0]), min(d[1], r[1]),
                                        max(d[2], r[2]), max(d[3], r[3]))

    def _refresh(self):
        d, self._dr = self._dr, None
        try:
            if d is None:
                self.canvas_view.invalidate()
            else:
                f = 1.0 / self.k
                self.canvas_view.invalidate(
                    max(0, int(d[0] * f)), max(0, int(d[1] * f)),
                    int(d[2] * f) + 1, int(d[3] * f) + 1)
        except Exception:
            pass

    def undo(self):
        if self.cur is None and self.strokes:
            self.strokes.pop()
            self._redraw_all()

    def clear(self):
        if self.cur is None:
            self.strokes = []
            self._redraw_all()

    # ---- ekran görüntüsü ----------------------------------------------------
    def _set_visible(self, show):
        """Araç çubuğu ve çizim penceresini gizler/gösterir (UI iş parçacığı)."""
        v = 0 if show else 4  # VISIBLE / INVISIBLE

        def f():
            for name in ("canvas_view", "tb_view", "opt_view"):
                w = getattr(self, name, None)
                if w is not None:
                    try:
                        w.setVisibility(v)
                    except Exception:
                        traceback.print_exc()
        ui(f)

    def screenshot(self):
        """Alttaki uygulama + çizdikleriniz birlikte PNG olarak kaydedilir.
        (Ekran paylaşımı izni verilmediyse: yalnızca çizimler, beyaz zeminde.)"""
        if not self.strokes:
            toast(u"Hen\u00fcz bir \u015fey yazmad\u0131n\u0131z")
            return
        if self._shooting:
            return
        self._shooting = True
        # Bekleme gerektiği için arayüzü kilitlememek adına ayrı iş parçacığı
        threading.Thread(target=self._shoot, daemon=True).start()

    def _shoot(self):
        try:
            SG = grab_class()
            shot = None
            use_app = self.settings["overlay"].get("shot", "app") == "app"
            if use_app and SG is not None and SG.isActive():
                self._set_visible(False)      # araç çubuğu + mürekkep gizli
                try:
                    time.sleep(0.35)          # alttaki uygulamanın temiz karesi
                    shot = SG.grab()
                finally:
                    self._set_visible(True)

            comp = None
            tag = ""   # dosya adına yazılan teşhis kodu (boşsa her şey tamam)
            if shot is not None:
                sw, sh = int(shot.getWidth()), int(shot.getHeight())
                # Küçük oran farkı sorun değil: compose() yazıyı kareye ölçekler.
                if abs(float(sw) / sh - float(self.bw) / self.bh) < 0.12:
                    comp = SG.compose(shot, self.ink)   # alt uygulama + yazı
                else:
                    tag = "oran%dx%d" % (sw, sh)
                shot.recycle()
            note = ""
            if comp is None:
                comp = J("android.graphics.Bitmap").createBitmap(
                    self.bw, self.bh, self.Cfg.ARGB_8888)
                c = J("android.graphics.Canvas")(comp)
                c.drawARGB(255, 255, 255, 255)
                c.drawBitmap(self.ink, 0.0, 0.0, None)
                import re
                if not use_app:
                    note = ""
                    tag = "ayar-beyaz"
                elif SG is None:
                    note = u" (Java s\u0131n\u0131f\u0131 yok: eski APK?)"
                    tag = "javayok"
                elif not SG.isActive():
                    e = str(SG.lastError() or "izin verilmedi")
                    note = u" (ekran payla\u015f\u0131m\u0131 kapal\u0131: %s)" % e
                    tag = "paylasimkapali-" + re.sub(r"[^A-Za-z0-9]", "", e)[:30]
                elif not tag:
                    e = str(SG.lastError() or "bos kare")
                    note = u" (kare al\u0131namad\u0131: %s)" % e
                    tag = "kareyok-" + re.sub(r"[^A-Za-z0-9]", "", e)[:30]
            # Arka planda uyarı (toast) görünmeyebilir: nedeni dosya adına yaz.
            name = "zekikalem_%s%s.png" % (
                time.strftime("%Y%m%d_%H%M%S"), ("_" + tag) if tag else "")
            where = save_bitmap(comp, name)
            comp.recycle()
            toast(u"Kaydedildi: %s%s" % (where, note))
        except Exception as e:
            traceback.print_exc()
            toast(u"Kaydedilemedi: %s" % e)
        finally:
            self._shooting = False


class Toolbar(BoxLayout):
    """Ana uygulama araç şeridi: ince üst çubuk + 2 sütunlu ikon ızgarası."""

    def __init__(self, board, settings, save_cb, root, **kw):
        super().__init__(orientation="vertical", size_hint=(None, None),
                         padding=dp(6), spacing=dp(4), **kw)
        self.board = board
        self.settings = settings
        self.save_cb = save_cb
        self.root_layout = root
        self.mode = "pen"
        self.pen_tab = "pen"
        self.minimized = False
        self.width = dp(116)
        self.head_h = dp(24)
        self.grid_h = dp(4 * 44 + 3 * 4)
        self.full_h = dp(12) + self.head_h + dp(4) + self.grid_h
        self.mini_h = dp(12) + self.head_h
        self.height = self.full_h

        with self.canvas.before:
            Color(*ORANGE)
            self.bg1 = RoundedRectangle(pos=self.pos, size=self.size,
                                        radius=[dp(12)])
            Color(1, 1, 1, 0.97)
            self.bg2 = RoundedRectangle(pos=self.pos, size=self.size,
                                        radius=[dp(10)])
        self.bind(pos=self._bg, size=self._bg)

        # Üst çubuk: logo (sürükle / dokununca ekran görüntüsü) + küçült + kapat
        head = BoxLayout(size_hint_y=None, height=self.head_h, spacing=dp(2))
        self.title = DragLabel(
            self, markup=True, font_size=dp(10.5), color=DARK,
            text="[b][color=2e7d32]zeki[/color][/b] "
                 "[i][b][color=c0392b]Kalem[/color][/b][/i]")
        self.min_btn = IconBtn("minus", self.toggle, size_hint=(None, 1),
                               width=dp(22))
        self.close_btn = IconBtn("close", lambda: App.get_running_app().stop(),
                                 fg=RED, bg=(1, 0.92, 0.92, 1),
                                 size_hint=(None, 1), width=dp(22))
        head.add_widget(self.title)
        head.add_widget(self.min_btn)
        head.add_widget(self.close_btn)
        self.add_widget(head)

        # Araç şeridi
        self.grid = GridLayout(cols=2, spacing=dp(4), size_hint_y=None,
                               height=self.grid_h)
        self.btns = {}

        def mk(key, icon, fn):
            b = IconBtn(icon, fn)
            self.btns[key] = b
            self.grid.add_widget(b)

        mk("hand", "hand", lambda: self.select("hand"))
        mk("pen", "pen", lambda: self.select("pen"))
        mk("er", "eraser", lambda: self.select("er"))
        mk("shape", "shape", lambda: self.select("shape"))
        mk("undo", "undo", self.undo)
        mk("clear", "trash", self.clear)
        mk("every", "globe", lambda: App.get_running_app().start_overlay())
        mk("set", "gear", self.open_settings)
        self.add_widget(self.grid)

        self.opt = MiniPanel(self)
        self.bind(pos=lambda *a: self.opt.place())
        self.board.tool = "pen"
        self.refresh()

    def _bg(self, *a):
        self.bg1.pos = self.pos
        self.bg1.size = self.size
        self.bg2.pos = (self.x + dp(2), self.y + dp(2))
        self.bg2.size = (self.width - dp(4), self.height - dp(4))

    def on_touch_down(self, touch):
        if super().on_touch_down(touch):
            return True
        return self.collide_point(*touch.pos)

    def clamp(self):
        p = self.parent
        if p:
            self.x = max(0, min(p.width - self.width, self.x))
            self.y = max(0, min(p.height - self.height, self.y))

    def toggle(self):
        top = self.top
        self.opt.hide()
        if self.minimized:
            self.add_widget(self.grid)
            self.height = self.full_h
            self.min_btn.icon = "minus"
        else:
            self.remove_widget(self.grid)
            self.height = self.mini_h
            self.min_btn.icon = "plus"
        self.min_btn._draw()
        self.minimized = not self.minimized
        self.top = top
        self.clamp()
        self.refresh()

    def refresh(self):
        for k in ("hand", "pen", "er", "shape"):
            dot = (tuple(self.settings[self.pen_tab]["color"])
                   if k == "pen" else None)
            self.btns[k].set_state(k == self.mode, dot)
        self.btns["set"].set_state(
            self.opt.parent is not None and self.opt.mode == "settings")

    def select(self, key):
        opt = self.opt
        if key == "hand":
            self.mode = "hand"
            self.board.tool = "hand"
            opt.hide()
        else:
            same = (self.mode == key)
            self.mode = key
            self.board.tool = self.pen_tab if key == "pen" else key
            if same and opt.parent is not None and opt.mode == key:
                opt.hide()
            else:
                opt.show(key)
        self.refresh()

    def set_tab(self, tab):
        self.pen_tab = tab
        self.mode = "pen"
        self.board.tool = tab
        self.opt.show("pen")
        self.refresh()

    def undo(self):
        """Son çizimi ya da son silmeyi geri alır."""
        self.board.undo()

    def clear(self):
        self.board.clear()

    def screenshot(self):
        """'zeki Kalem' yazısına dokununca: tahtadaki çizimi PNG kaydeder."""
        app = App.get_running_app()
        name = "zekikalem_%s.png" % time.strftime("%Y%m%d_%H%M%S")
        tmp = os.path.join(app.user_data_dir, name)
        try:
            self.board.export_to_png(tmp)
        except Exception:
            traceback.print_exc()
            try:
                tmp = Window.screenshot(name=tmp)
            except Exception as e:
                flash(self.root_layout, "Ekran görüntüsü alınamadı: %s" % e)
                return
        where = publish_png(tmp, name)
        flash(self.root_layout, "Kaydedildi: %s" % where)

    def open_settings(self):
        if self.opt.parent is not None and self.opt.mode == "settings":
            self.opt.hide()
        else:
            self.opt.show("settings")
        self.refresh()


ICON_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "icon.png")


class ZekiKalemApp(App):
    title = APP_NAME
    icon = ICON_PATH if os.path.exists(ICON_PATH) else ""

    def build(self):
        self.path = os.path.join(self.user_data_dir, "zeki_kalem_ayar.json")
        self.settings = self.load_settings()
        self.overlay = None
        root = FloatLayout()
        self.board = Board(self.settings)
        root.add_widget(self.board)
        self.tb = Toolbar(self.board, self.settings, self.save_settings, root)
        root.add_widget(self.tb)
        root.bind(size=lambda *a: self.tb.clamp())
        Clock.schedule_once(self.place_tb, 0)
        return root

    def place_tb(self, dt):
        self.tb.x = dp(8)
        self.tb.top = self.root.height - dp(40)
        self.tb.clamp()

    # ---- "Her yerde" modu ------------------------------------------------
    def start_overlay(self):
        if not HAVE_JNIUS:
            flash(self.root, "Bu özellik yalnızca Android'de (Pydroid 3) "
                             "çalışır.")
            return
        # Alttaki uygulamayı da ekran görüntüsüne katmak için ekran paylaşımı
        # izni gerekir. Önce "üzerinde göster" izni tamamlanmış olmalı.
        SG = grab_class()
        try:
            can_draw = bool(J("android.provider.Settings").canDrawOverlays(
                get_activity()))
        except Exception:
            can_draw = False
        if SG is not None and can_draw and not SG.isActive():
            if self._ask_capture(SG):
                return
        self._start_overlay_now()

    def _ask_capture(self, SG):
        """Sistemin 'ekranı yayınla' penceresini açar. True: bekleniyor."""
        try:
            from android import activity as p4a_act
        except Exception:
            traceback.print_exc()
            return False

        def on_result(req, res, data):
            if req != 7311:
                return
            try:
                p4a_act.unbind(on_activity_result=on_result)
            except Exception:
                pass
            ok = (res == -1 and data is not None)
            if ok:
                try:
                    SG.startService(get_activity(), res, data)
                except Exception as e:
                    traceback.print_exc()
                    ok = False
            self._capture_answered(ok)

        try:
            p4a_act.bind(on_activity_result=on_result)
            SG.ask(get_activity())
            return True
        except Exception as e:
            traceback.print_exc()
            return False

    @mainthread
    def _capture_answered(self, ok):
        if not ok:
            flash(self.root, "Ekran paylaşımına izin verilmedi: ekran "
                             "görüntüsünde alttaki uygulama olmaz, yalnızca "
                             "yazdıklarınız kaydedilir.", 5)
        Clock.schedule_once(lambda dt: self._start_overlay_now(), 0.6)

    def _start_overlay_now(self):
        try:
            if self.overlay is None:
                self.overlay = Overlay(self.settings, self.save_settings)
            r = self.overlay.start()
        except Exception as e:
            traceback.print_exc()
            flash(self.root, "Başlatılamadı: %s" % e, 6)
            return
        if r == "izin":
            flash(self.root,
                  "Açılan ekranda Zeki Kalem için 'Diğer uygulamaların "
                  "üzerinde göster' iznini açın, geri dönüp tekrar "
                  "'Her yerde'ye basın.", 8)
            return
        flash(self.root, "Zeki Kalem açılıyor... Önce 'Dokun' modundasınız; "
                         "uygulamanızı açıp Kalem'i seçin.", 4)
        Clock.schedule_once(self._after_overlay, 1.3)

    def _after_overlay(self, dt):
        ov = self.overlay
        self._tries = getattr(self, "_tries", 0) + 1
        if ov is not None and ov.active:
            self._tries = 0
            try:
                Clock._max_fps = 5  # gizli Kivy penceresi işlemciyi/GIL'i yemesin
            except Exception:
                pass
            try:
                get_activity().moveTaskToBack(True)
            except Exception:
                traceback.print_exc()
        elif ov is not None and ov.error:
            self._tries = 0
            flash(self.root, "Katman açılamadı: %s" % ov.error[:420], 20)
        elif self._tries < 12:
            Clock.schedule_once(self._after_overlay, 1.0)
        else:
            self._tries = 0
            flash(self.root, "Katman 12 saniyede açılmadı (takılmış olabilir).",
                  8)

    def on_pause(self):
        return True  # arka plana geçince uygulama kapanmasın

    def on_resume(self):
        try:
            Clock._max_fps = 60
        except Exception:
            pass

    def on_stop(self):
        if self.overlay is not None and self.overlay.active:
            self.overlay.stop()
        else:
            try:
                SG = grab_class()
                if SG is not None:
                    SG.stopService(get_activity())
            except Exception:
                traceback.print_exc()

    # ---- ayarlar ------------------------------------------------------------
    def load_settings(self):
        s = copy.deepcopy(DEFAULTS)
        try:
            with open(self.path) as f:
                data = json.load(f)
            for k, v in data.items():
                if k in s and isinstance(v, dict):
                    for kk, vv in v.items():
                        if kk in s[k]:
                            s[k][kk] = tuple(vv) if kk == "color" else vv
        except Exception:
            pass
        for k, (lo, hi) in SIZE_RANGE.items():  # kayıtlı kalınlığı sınırla
            try:
                s[k]["size"] = int(max(lo, min(hi, round(s[k]["size"]))))
            except Exception:
                s[k]["size"] = DEFAULTS[k]["size"]
        ov = s["overlay"]
        if ov.get("psize") not in (0, 1, 2):
            ov["psize"] = 1
        try:
            ov["alpha"] = float(max(0.4, min(1.0, ov["alpha"])))
        except Exception:
            ov["alpha"] = 1.0
        if ov.get("shot") not in ("app", "white"):
            ov["shot"] = "app"
        return s

    def save_settings(self):
        try:
            with open(self.path, "w") as f:
                json.dump(self.settings, f)
        except Exception:
            pass


if __name__ == "__main__":
    ZekiKalemApp().run()
