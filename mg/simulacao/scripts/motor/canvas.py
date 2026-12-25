# ⚠️ AVISO: usar este motor em Python somente se o Rafa pedir.
#    O padrão do canal continua sendo o mg/cards.html renderizado pelo scripts/render_mg.js.
#
# Canvas 2D (o mesmo do Chrome) em Python, desenhado com o cairo, o harfbuzz e o freetype do sistema (via ctypes).
# Serve para rodar a cópia em Python do mg/cards.html na nuvem, onde o Chromium não pode ser baixado.
import ctypes as C, ctypes.util, math, os, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = {'Anton': 'Anton-Regular.ttf', 'Bebas Neue': 'BebasNeue-Regular.ttf', 'Archivo Black': 'ArchivoBlack-Regular.ttf'}

cairo = C.CDLL('libcairo.so.2')
hb = C.CDLL('libharfbuzz.so.0')
ft = C.CDLL('libfreetype.so.6')
vp, d, i32, u32 = C.c_void_p, C.c_double, C.c_int, C.c_uint

def _sig(lib, name, res, *args):
    f = getattr(lib, name); f.restype = res; f.argtypes = list(args); return f

class Matrix(C.Structure): _fields_ = [(n, d) for n in ('xx', 'yx', 'xy', 'yy', 'x0', 'y0')]
class Glyph(C.Structure): _fields_ = [('index', C.c_ulong), ('x', d), ('y', d)]
class TextExt(C.Structure): _fields_ = [(n, d) for n in ('x_bearing', 'y_bearing', 'width', 'height', 'x_advance', 'y_advance')]

S = {}
for name, res, args in [
    ('cairo_image_surface_create', vp, (i32, i32, i32)), ('cairo_image_surface_create_for_data', vp, (vp, i32, i32, i32, i32)),
    ('cairo_image_surface_get_data', vp, (vp,)), ('cairo_image_surface_get_stride', i32, (vp,)),
    ('cairo_surface_flush', None, (vp,)), ('cairo_surface_mark_dirty', None, (vp,)), ('cairo_surface_destroy', None, (vp,)),
    ('cairo_create', vp, (vp,)), ('cairo_destroy', None, (vp,)), ('cairo_save', None, (vp,)), ('cairo_restore', None, (vp,)),
    ('cairo_translate', None, (vp, d, d)), ('cairo_scale', None, (vp, d, d)), ('cairo_rotate', None, (vp, d)),
    ('cairo_identity_matrix', None, (vp,)), ('cairo_get_matrix', None, (vp, C.POINTER(Matrix))), ('cairo_set_matrix', None, (vp, C.POINTER(Matrix))),
    ('cairo_new_path', None, (vp,)), ('cairo_move_to', None, (vp, d, d)), ('cairo_line_to', None, (vp, d, d)),
    ('cairo_curve_to', None, (vp, d, d, d, d, d, d)), ('cairo_arc', None, (vp, d, d, d, d, d)), ('cairo_arc_negative', None, (vp, d, d, d, d, d)),
    ('cairo_rectangle', None, (vp, d, d, d, d)), ('cairo_close_path', None, (vp,)), ('cairo_new_sub_path', None, (vp,)),
    ('cairo_has_current_point', i32, (vp,)), ('cairo_get_current_point', None, (vp, C.POINTER(d), C.POINTER(d))),
    ('cairo_fill_preserve', None, (vp,)), ('cairo_stroke_preserve', None, (vp,)), ('cairo_clip_preserve', None, (vp,)),
    ('cairo_paint', None, (vp,)), ('cairo_paint_with_alpha', None, (vp, d)), ('cairo_fill', None, (vp,)),
    ('cairo_set_source_rgba', None, (vp, d, d, d, d)), ('cairo_set_source', None, (vp, vp)), ('cairo_set_source_surface', None, (vp, vp, d, d)),
    ('cairo_set_line_width', None, (vp, d)), ('cairo_set_line_cap', None, (vp, i32)), ('cairo_set_line_join', None, (vp, i32)),
    ('cairo_set_miter_limit', None, (vp, d)), ('cairo_set_dash', None, (vp, C.POINTER(d), i32, d)), ('cairo_set_operator', None, (vp, i32)),
    ('cairo_set_fill_rule', None, (vp, i32)),
    ('cairo_push_group', None, (vp,)), ('cairo_pop_group_to_source', None, (vp,)),
    ('cairo_copy_path', vp, (vp,)), ('cairo_append_path', None, (vp, vp)), ('cairo_path_destroy', None, (vp,)),
    ('cairo_pattern_create_linear', vp, (d, d, d, d)), ('cairo_pattern_create_radial', vp, (d, d, d, d, d, d)),
    ('cairo_pattern_add_color_stop_rgba', None, (vp, d, d, d, d, d)), ('cairo_pattern_create_for_surface', vp, (vp,)),
    ('cairo_pattern_set_extend', None, (vp, i32)), ('cairo_pattern_set_filter', None, (vp, i32)), ('cairo_pattern_destroy', None, (vp,)),
    ('cairo_ft_font_face_create_for_ft_face', vp, (vp, i32)), ('cairo_set_font_face', None, (vp, vp)), ('cairo_set_font_size', None, (vp, d)),
    ('cairo_font_options_create', vp, ()), ('cairo_font_options_set_hint_style', None, (vp, i32)),
    ('cairo_font_options_set_hint_metrics', None, (vp, i32)), ('cairo_font_options_set_antialias', None, (vp, i32)),
    ('cairo_set_font_options', None, (vp, vp)), ('cairo_glyph_path', None, (vp, vp, i32)), ('cairo_glyph_extents', None, (vp, vp, i32, C.POINTER(TextExt))),
    ('cairo_set_antialias', None, (vp, i32)),
]:
    S[name[6:]] = _sig(cairo, name, res, *args)

class HBInfo(C.Structure): _fields_ = [('codepoint', u32), ('mask', u32), ('cluster', u32), ('v1', u32), ('v2', u32)]
class HBPos(C.Structure): _fields_ = [('xa', i32), ('ya', i32), ('xo', i32), ('yo', i32), ('v', u32)]
class HBFeat(C.Structure): _fields_ = [('tag', u32), ('value', u32), ('start', u32), ('end', u32)]
H = {}
for name, res, args in [
    ('hb_blob_create_from_file', vp, (C.c_char_p,)), ('hb_face_create', vp, (vp, u32)), ('hb_face_get_upem', u32, (vp,)),
    ('hb_font_create', vp, (vp,)), ('hb_font_set_scale', None, (vp, i32, i32)), ('hb_buffer_create', vp, ()),
    ('hb_buffer_destroy', None, (vp,)), ('hb_buffer_add_utf8', None, (vp, C.c_char_p, i32, u32, i32)),
    ('hb_buffer_guess_segment_properties', None, (vp,)), ('hb_shape', None, (vp, vp, C.POINTER(HBFeat), u32)),
    ('hb_buffer_get_glyph_infos', C.POINTER(HBInfo), (vp, C.POINTER(u32))), ('hb_buffer_get_glyph_positions', C.POINTER(HBPos), (vp, C.POINTER(u32))),
    ('hb_feature_from_string', i32, (C.c_char_p, i32, C.POINTER(HBFeat))),
]:
    H[name[3:]] = _sig(hb, name, res, *args)
_ftlib = vp(); ft.FT_Init_FreeType(C.byref(_ftlib))

class Font:
    def __init__(self, fname):
        path = os.path.join(HERE, 'fonts', FONTS[fname]).encode()
        self.face = vp(); ft.FT_New_Face(_ftlib, path, 0, C.byref(self.face))
        self.cface = S['ft_font_face_create_for_ft_face'](self.face, 2)  # FT_LOAD_NO_HINTING
        f = H['face_create'](H['blob_create_from_file'](path), 0); self.upem = H['face_get_upem'](f)
        self.hbf = H['font_create'](f); H['font_set_scale'](self.hbf, self.upem, self.upem)
        self.cache = {}
    def shape(self, s, nolig):
        key = (s, nolig)
        if key not in self.cache:
            b = H['buffer_create'](); H['buffer_add_utf8'](b, s.encode(), -1, 0, -1); H['buffer_guess_segment_properties'](b)
            feats = (HBFeat * 2)()
            n = 0
            if nolig:
                for fs in (b'liga=0', b'clig=0'): H['feature_from_string'](fs, -1, C.byref(feats[n])); n += 1
            H['shape'](self.hbf, b, feats, n)
            ln = u32(); inf = H['buffer_get_glyph_infos'](b, C.byref(ln)); pos = H['buffer_get_glyph_positions'](b, C.byref(ln))
            self.cache[key] = [(inf[i].codepoint, pos[i].xa / self.upem, pos[i].xo / self.upem, pos[i].yo / self.upem) for i in range(ln.value)]
            H['buffer_destroy'](b)
        return self.cache[key]
FONT = {k: Font(k) for k in FONTS}
_FOPT = S['font_options_create'](); S['font_options_set_hint_style'](_FOPT, 1); S['font_options_set_hint_metrics'](_FOPT, 1)

NAMED = {'transparent': (0, 0, 0, 0), 'white': (1, 1, 1, 1), 'black': (0, 0, 0, 1)}
def parse_color(c):
    if isinstance(c, tuple): return c
    c = c.strip()
    if c in NAMED: return NAMED[c]
    if c.startswith('#'):
        h = c[1:]
        if len(h) == 3: h = ''.join(x * 2 for x in h)
        return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, 1.0)
    m = re.match(r'rgba?\(([^)]*)\)', c)
    v = [float(x) for x in m.group(1).split(',')]
    return (v[0] / 255, v[1] / 255, v[2] / 255, v[3] if len(v) > 3 else 1.0)

OPS = {'source-over': 2, 'destination-in': 8, 'overlay': 16, 'destination-out': 9, 'lighter': 12, 'copy': 1}

class Gradient:
    def __init__(self, pat): self.pat = pat
    def addColorStop(self, o, col):
        r, g, b, a = parse_color(col); S['pattern_add_color_stop_rgba'](self.pat, o, r, g, b, a)
class Pattern:
    def __init__(self, img): self.img = img
class Image:
    """superfície ARGB32 (pré-multiplicada) com contexto próprio, como um <canvas> fora da tela"""
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.surf = S['image_surface_create'](0, w, h)
        self.ctx = Ctx(self)
    def array(self):
        S['surface_flush'](self.surf)
        st = S['image_surface_get_stride'](self.surf); p = S['image_surface_get_data'](self.surf)
        buf = (C.c_ubyte * (st * self.h)).from_address(p)
        return np.ndarray((self.h, st // 4, 4), np.uint8, buf)[:, :self.w]   # BGRA pré-multiplicado, vista sem cópia
    def rgba(self):
        a = self.array().astype(np.float32); al = a[..., 3:4]
        rgb = np.where(al > 0, a[..., [2, 1, 0]] * 255 / np.maximum(al, 1), 0)
        return np.concatenate([np.clip(rgb + .5, 0, 255), al], -1).astype(np.uint8)
    def clear(self):
        self.array()[:] = 0; S['surface_mark_dirty'](self.surf)

def gauss_blur(a, sigma):
    if sigma <= 0: return a
    r = int(math.ceil(sigma * 3)); x = np.arange(-r, r + 1); k = np.exp(-x * x / (2 * sigma * sigma)); k /= k.sum()
    out = np.zeros_like(a)
    p = np.pad(a, ((0, 0), (r, r)))
    for i, w in enumerate(k): out += w * p[:, i:i + a.shape[1]]
    p = np.pad(out, ((r, r), (0, 0))); out2 = np.zeros_like(a)
    for i, w in enumerate(k): out2 += w * p[i:i + a.shape[0], :]
    return out2

class State:
    def __init__(self):
        self.fill = (0, 0, 0, 1); self.stroke = (0, 0, 0, 1); self.alpha = 1.0; self.op = 'source-over'
        self.lw = 1.0; self.shadowColor = (0, 0, 0, 0); self.shadowBlur = 0; self.shadowOffsetX = 0; self.shadowOffsetY = 0
        self.font = ('Anton', 10.0); self.align = 'left'; self.base = 'alphabetic'; self.ls = 0.0; self.dash = []
        self.cap = 0; self.join = 0; self.accum = False
    def copy(self):
        s = State(); s.__dict__.update(self.__dict__); s.dash = list(self.dash); return s

class Ctx:
    def __init__(self, img):
        self.img = img; self.cr = S['create'](img.surf); self.st = State(); self.stack = []
        S['set_font_options'](self.cr, _FOPT); S['set_miter_limit'](self.cr, 10)
    # ---- estado ----
    def save(self): S['save'](self.cr); self.stack.append(self.st.copy())
    def restore(self):
        if self.stack: S['restore'](self.cr); self.st = self.stack.pop()
    def __setattr__(self, k, v):
        m = {'fillStyle': 'fill', 'strokeStyle': 'stroke', 'globalAlpha': 'alpha', 'globalCompositeOperation': 'op', 'lineWidth': 'lw',
             'shadowColor': 'shadowColor', 'shadowBlur': 'shadowBlur', 'shadowOffsetY': 'shadowOffsetY', 'shadowOffsetX': 'shadowOffsetX',
             'textAlign': 'align', 'textBaseline': 'base', 'letterSpacing': 'ls', 'lineCap': 'cap', 'lineJoin': 'join', 'shadowAccum': 'accum'}
        if k in m:
            if k in ('fillStyle', 'strokeStyle', 'shadowColor') and isinstance(v, str): v = parse_color(v)
            if k == 'letterSpacing': v = float(str(v).replace('px', ''))
            if k == 'lineCap': v = {'butt': 0, 'round': 1, 'square': 2}[v]
            if k == 'lineJoin': v = {'miter': 0, 'round': 1, 'bevel': 2}[v]
            if k == 'globalAlpha':
                if not (v == v) or v < 0 or v > 1: return   # o canvas ignora valores fora de [0,1]
            setattr(self.st, m[k], v)
        elif k == 'font':
            mm = re.match(r'\s*(?:\S+\s+)?([\d.]+)px\s+"?([^"]+)"?', v)
            object.__setattr__(self, '_dummy', 0); self.st.font = (mm.group(2).strip(), float(mm.group(1)))
        else: object.__setattr__(self, k, v)
    def setFont(self, size, family='Anton'): self.st.font = (family, float(size))
    def setLineDash(self, a): self.st.dash = list(a)
    # ---- transformações ----
    def translate(self, x, y): S['translate'](self.cr, x, y)
    def scale(self, x, y):
        if x == 0 or y == 0: x = x or 1e-9; y = y or 1e-9
        S['scale'](self.cr, x, y)
    def rotate(self, a): S['rotate'](self.cr, a)
    def setTransform(self, *a): S['identity_matrix'](self.cr)
    # ---- caminho ----
    def beginPath(self): S['new_path'](self.cr)
    def moveTo(self, x, y): S['move_to'](self.cr, x, y)
    def lineTo(self, x, y):
        # Chrome não desenha a ponta redonda de um segmento de comprimento zero; o cairo desenha uma bolinha.
        if S['has_current_point'](self.cr):
            x0, y0 = d(), d(); S['get_current_point'](self.cr, C.byref(x0), C.byref(y0))
            if abs(x0.value - x) < 4e-3 and abs(y0.value - y) < 4e-3: return  # o cairo guarda o ponto em ponto fixo (1/256 px)
        S['line_to'](self.cr, x, y)
    def closePath(self): S['close_path'](self.cr)
    def rect(self, x, y, w, h): S['rectangle'](self.cr, x, y, w, h)
    def quadraticCurveTo(self, cx, cy, x, y):
        x0, y0 = d(), d(); S['get_current_point'](self.cr, C.byref(x0), C.byref(y0)); x0, y0 = x0.value, y0.value
        S['curve_to'](self.cr, x0 + 2 / 3 * (cx - x0), y0 + 2 / 3 * (cy - y0), x + 2 / 3 * (cx - x), y + 2 / 3 * (cy - y), x, y)
    def arc(self, x, y, r, a0, a1, ccw=False):
        if r <= 0: S['line_to'](self.cr, x, y); return
        if not ccw and a1 - a0 >= 2 * math.pi: a1 = a0 + 2 * math.pi
        (S['arc_negative'] if ccw else S['arc'])(self.cr, x, y, r, a0, a1)
    def ellipse(self, x, y, rx, ry, rot, a0, a1):
        m = Matrix(); S['get_matrix'](self.cr, C.byref(m)); S['translate'](self.cr, x, y); S['rotate'](self.cr, rot); S['scale'](self.cr, rx, ry)
        if a1 - a0 >= 2 * math.pi: a1 = a0 + 2 * math.pi
        S['new_sub_path'](self.cr); S['arc'](self.cr, 0, 0, 1, a0, a1); S['set_matrix'](self.cr, C.byref(m))
    def roundRect(self, x, y, w, h, r):
        if w < 0: x, w = x + w, -w
        if h < 0: y, h = y + h, -h
        r = max(0.0, min(r, w / 2, h / 2)); cr = self.cr
        S['new_sub_path'](cr)
        if r <= 0: S['rectangle'](cr, x, y, w, h); return
        S['arc'](cr, x + w - r, y + r, r, -math.pi / 2, 0); S['arc'](cr, x + w - r, y + h - r, r, 0, math.pi / 2)
        S['arc'](cr, x + r, y + h - r, r, math.pi / 2, math.pi); S['arc'](cr, x + r, y + r, r, math.pi, 3 * math.pi / 2); S['close_path'](cr)
    # ---- fontes de cor ----
    def createLinearGradient(self, x0, y0, x1, y1): return Gradient(S['pattern_create_linear'](x0, y0, x1, y1))
    def createRadialGradient(self, x0, y0, r0, x1, y1, r1): return Gradient(S['pattern_create_radial'](x0, y0, r0, x1, y1, r1))
    def createPattern(self, img, rep='repeat'): return Pattern(img)
    def _src(self, style, cr=None):
        cr = cr or self.cr
        if isinstance(style, tuple): S['set_source_rgba'](cr, *style)
        elif isinstance(style, Gradient): S['set_source'](cr, style.pat)
        elif isinstance(style, Pattern):
            p = S['pattern_create_for_surface'](style.img.surf); S['pattern_set_extend'](p, 1); S['set_source'](cr, p); S['pattern_destroy'](p)
    # ---- desenho genérico com globalAlpha, composição e sombra ----
    def _draw(self, op_fn, style):
        st, cr = self.st, self.cr
        if st.alpha <= 0: return
        if isinstance(style, tuple) and style[3] <= 0 and st.op == 'source-over': return
        if st.shadowColor[3] > 0 and (st.shadowBlur > 0 or st.shadowOffsetX or st.shadowOffsetY): self._shadow(op_fn, style)
        S['set_operator'](cr, OPS[st.op])
        if st.alpha >= 1:
            self._src(style); op_fn(cr)
        else:
            S['push_group'](cr); S['set_operator'](cr, 2); self._src(style); op_fn(cr)
            S['pop_group_to_source'](cr); S['set_operator'](cr, OPS[st.op]); S['paint_with_alpha'](cr, st.alpha)
        S['set_operator'](cr, 2)
    def _shadow(self, op_fn, style):
        st = self.st; W, Hh = self.img.w, self.img.h
        tmp = _scratch(W, Hh); tcr = tmp.ctx.cr
        m = Matrix(); S['get_matrix'](self.cr, C.byref(m)); S['set_matrix'](tcr, C.byref(m))
        path = S['copy_path'](self.cr); S['new_path'](tcr); S['append_path'](tcr, path); S['path_destroy'](path)
        S['set_line_width'](tcr, st.lw); S['set_line_cap'](tcr, st.cap); S['set_line_join'](tcr, st.join)
        S['set_font_options'](tcr, _FOPT)
        self._src(style, tcr); op_fn(tcr); S['identity_matrix'](tcr)
        al = tmp.array()[..., 3].astype(np.float32) / 255
        ys, xs = np.nonzero(al > 0)
        tmp.clear()
        if len(ys) == 0: return
        sg = st.shadowBlur / 2; pad = int(math.ceil(sg * 3)) + 2
        y0, y1, x0, x1 = max(0, ys.min() - pad), min(Hh, ys.max() + pad + 1), max(0, xs.min() - pad), min(W, xs.max() + pad + 1)
        b = gauss_blur(al[y0:y1, x0:x1], sg)
        # shadowAccum: muitos pontos de LED, cada um com a sua sombra no canvas; somadas uma por cima da outra
        b = 1 - np.exp(-b * st.shadowColor[3]) if st.accum else b * st.shadowColor[3]
        self._paint_mask(b, x0 + st.shadowOffsetX, y0 + st.shadowOffsetY, st.shadowColor)
    def _paint_mask(self, b, x0, y0, col):
        h, w = b.shape; arr = np.zeros((h, w, 4), np.uint8)
        arr[..., 3] = np.clip(b * 255 + .5, 0, 255); a = b
        for ch, v in ((2, col[0]), (1, col[1]), (0, col[2])): arr[..., ch] = np.clip(a * v * 255 + .5, 0, 255)
        arr = np.ascontiguousarray(arr)
        surf = S['image_surface_create_for_data'](arr.ctypes.data, 0, w, h, w * 4)
        cr = self.cr; S['save'](cr); S['identity_matrix'](cr); S['set_operator'](cr, OPS[self.st.op])
        S['set_source_surface'](cr, surf, x0, y0); S['paint_with_alpha'](cr, self.st.alpha); S['restore'](cr)
        S['surface_destroy'](surf)
    def _stroke_setup(self, cr):
        st = self.st; S['set_line_width'](cr, st.lw); S['set_line_cap'](cr, st.cap); S['set_line_join'](cr, st.join)
        if st.dash: arr = (d * len(st.dash))(*st.dash); S['set_dash'](cr, arr, len(st.dash), 0)
        else: S['set_dash'](cr, None, 0, 0)
    def fill(self): self._draw(lambda cr: S['fill_preserve'](cr), self.st.fill)
    def stroke(self):
        def f(cr): self._stroke_setup(cr); S['stroke_preserve'](cr)
        self._draw(f, self.st.stroke)
    def clip(self): S['clip_preserve'](self.cr)
    def _with_own_path(self, build, fn):
        p = S['copy_path'](self.cr); S['new_path'](self.cr); build(); fn(); S['new_path'](self.cr); S['append_path'](self.cr, p); S['path_destroy'](p)
    def fillRect(self, x, y, w, h):
        if w == 0 or h == 0: return
        self._with_own_path(lambda: S['rectangle'](self.cr, x, y, w, h), self.fill)
    def strokeRect(self, x, y, w, h): self._with_own_path(lambda: S['rectangle'](self.cr, x, y, w, h), self.stroke)
    def clearRect(self, x, y, w, h):
        def f():
            S['set_operator'](self.cr, 0); S['fill_preserve'](self.cr); S['set_operator'](self.cr, 2)
        self._with_own_path(lambda: S['rectangle'](self.cr, x, y, w, h), f)
    def drawImage(self, img, x, y):
        def f(cr):
            S['rectangle'](cr, x, y, img.w, img.h); S['fill_preserve'](cr)
        p = S['copy_path'](self.cr); S['new_path'](self.cr)
        st, cr = self.st, self.cr
        S['set_operator'](cr, OPS[st.op]); S['set_source_surface'](cr, img.surf, x, y); S['rectangle'](cr, x, y, img.w, img.h)
        if st.alpha >= 1: S['fill'](cr)
        else: S['save'](cr); S['clip_preserve'](cr); S['paint_with_alpha'](cr, st.alpha); S['restore'](cr)
        S['set_operator'](cr, 2); S['new_path'](cr); S['append_path'](cr, p); S['path_destroy'](p)
    # ---- texto ----
    def _glyphs(self, s, x, y):
        fam, size = self.st.font; f = FONT[fam]; ls = self.st.ls
        sh = f.shape(s, ls != 0); pen = 0.0; gl = []
        for gid, xa, xo, yo in sh:
            gl.append((gid, pen + xo * size, -yo * size)); pen += xa * size + ls
        w = pen
        dx = {'left': 0, 'start': 0, 'center': -w / 2, 'right': -w, 'end': -w}[self.st.align]
        arr = (Glyph * len(gl))(*[Glyph(g, x + dx + gx, y + gy) for g, gx, gy in gl])
        return f, size, arr, len(gl), w
    def measureText(self, s):
        fam, size = self.st.font; f = FONT[fam]; ls = self.st.ls
        w = sum(xa * size for _, xa, _, _ in f.shape(s, ls != 0)) + ls * len(f.shape(s, ls != 0))
        return w
    def inkBox(self, s):
        """(left, right, ascent, descent) da tinta, com o ponto de alinhamento à esquerda em x=0 (actualBoundingBox*)"""
        al = self.st.align; self.st.align = 'left'
        f, size, arr, n, w = self._glyphs(s, 0, 0); self.st.align = al
        cr = _measure_cr(); S['set_font_face'](cr, f.cface); S['set_font_size'](cr, size)
        # como o Chrome (Skia): cada glifo tem caixa em pixels inteiros (arredondada para fora), somada na posição dele
        L = R = T = B = None
        for i in range(n):
            g = Glyph(arr[i].index, 0, 0); e = TextExt(); S['glyph_extents'](cr, C.byref(g), 1, C.byref(e))
            if e.width == 0 and e.height == 0: continue
            gx, gy = arr[i].x, arr[i].y
            l, r = gx + math.floor(e.x_bearing), gx + math.ceil(e.x_bearing + e.width)
            t, b = gy + math.floor(e.y_bearing), gy + math.ceil(e.y_bearing + e.height)
            L = l if L is None else min(L, l); R = r if R is None else max(R, r)
            T = t if T is None else min(T, t); B = b if B is None else max(B, b)
        if L is None: return 0, 0, 0, 0
        return L, R, -T, B
    def _text_path(self, s, x, y, cr):
        f, size, arr, n, w = self._glyphs(s, x, y)
        S['set_font_face'](cr, f.cface); S['set_font_size'](cr, size); S['glyph_path'](cr, arr, n)
    def fillText(self, s, x, y):
        if not s: return
        p = S['copy_path'](self.cr); S['new_path'](self.cr); self._text_path(s, x, y, self.cr)
        self._draw(lambda cr: (S['set_fill_rule'](cr, 0), S['fill_preserve'](cr)), self.st.fill)
        S['new_path'](self.cr); S['append_path'](self.cr, p); S['path_destroy'](p)
    def strokeText(self, s, x, y):
        if not s: return
        p = S['copy_path'](self.cr); S['new_path'](self.cr); self._text_path(s, x, y, self.cr)
        self.stroke()
        S['new_path'](self.cr); S['append_path'](self.cr, p); S['path_destroy'](p)

_SCR = {}
def _scratch(w, h):
    k = (w, h)
    if k not in _SCR: _SCR[k] = Image(w, h)
    return _SCR[k]
_MC = []
def _measure_cr():
    if not _MC: im = Image(4, 4); _MC.append(im)
    return _MC[0].ctx.cr
