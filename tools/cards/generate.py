#!/usr/bin/env python3
"""
generate.py — kartu README MaximaLabs, data-driven dari data.json.

Token dari CSS asli https://maximalabs.tech (org-style.css):
  bg #0A0A0B · surface #121215 · surface-2 #18181C · border #222228
  text #F4F4F5 · muted #A1A1AA · aksen amber #E8A33D · netral #EAEAE6
  display Barlow Condensed 700 (fallback Moho Condensed) · sans Geist · mono JetBrains Mono
  radius 10px kartu · 4px tag · 6px sel

Kanvas 820px: tampil 1:1 di desktop, ~350px di ponsel (skala 0.43).
Output: teks sebagai vector path (dedup glyph via defs/use), 2 tema (dark/light).

Cara pakai:
  python3 generate.py
"""
import json, re, pathlib
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

HERE = pathlib.Path(__file__).parent
FD = HERE / 'fonts'
W = 820

def _load(name):
    f = TTFont(str(FD / name))
    return f['head'].unitsPerEm, f.getBestCmap(), f.getGlyphSet(), f['hmtx']

FONTS = {
    'bc': _load('barlow-condensed-700.woff2'),
    'bc6': _load('barlow-condensed-600.woff2'),
    'g4': _load('geist-400.woff2'),
    'g6': _load('geist-600.woff2'),
    'jm': _load('jbm-400.woff2'),
    'jm6': _load('jbm-600.woff2'),
}

def measure(text, size, font, ls=0):
    upm, cmap, gs, hmtx = font
    w = 0.0
    for ch in text:
        g = cmap.get(ord(ch))
        w += (hmtx[g][0] / upm * size if g else size * 0.34) + ls
    return max(0.0, w - ls)

def fit_size(text, size, maxw, font, ls=0, min_size=11):
    while size > min_size and measure(text, size, font, ls) > maxw:
        size -= 0.5
    return size

def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def wrap(text, size, maxw, font, ls=0):
    words, lines, cur = text.split(), [], ''
    for wd in words:
        trial = (cur + ' ' + wd).strip()
        if measure(trial, size, font, ls) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur); cur = wd
    if cur: lines.append(cur)
    return lines

class Card:
    G = 8
    def __init__(self, w, h, th, label, radius=10):
        self.w, self.h, self.t, self.radius = w, h, th, radius
        self.label = esc(label)
        self.parts, self.defs = [], {}
        self.seq = 0
    def add(self, s): self.parts.append(s)
    def uid(self, p):
        self.seq += 1
        return f'{p}{self.seq}'
    def frame(self, fill=None, border=True, bg=None):
        t, g, r = self.t, self.G, self.radius
        w, h = self.w - g * 2, self.h - g * 2
        if bg:
            self.add(f'<rect x="{g}" y="{g}" width="{w}" height="{h}" rx="{r}" fill="{bg}"/>')
        if fill:
            self.add(f'<rect x="{g}" y="{g}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>')
        if border:
            self.add(f'<rect x="{g+0.5}" y="{g+0.5}" width="{w-1}" height="{h-1}" rx="{r}" fill="none" stroke="{t["border"]}" stroke-width="1"/>')
    def open_clip(self, x, y, w, h, rx=0):
        cid = self.uid('clip')
        self.defs[cid] = f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath>'
        self.add(f'<g clip-path="url(#{cid})">')
    def close_clip(self): self.add('</g>')
    def text(self, txt, x, y, size, font='g4', fill=None, ls=0, anchor='start', opacity=1.0):
        fill = fill or self.t['text']
        f = FONTS[font]
        upm, cmap, gs, hmtx = f
        scale = size / upm
        w = measure(txt, size, f, ls)
        xx = x if anchor == 'start' else (x - w if anchor == 'end' else x - w / 2)
        uses, cx, missing = [], xx, []
        for ch in txt:
            gname = cmap.get(ord(ch))
            if gname is None:
                missing.append(ch); cx += size * 0.34 + ls
                continue
            gid = f'{font}-{gname}'
            if gid not in self.defs:
                pen = SVGPathPen(gs)
                gs[gname].draw(pen)
                self.defs[gid] = pen.getCommands()
            uses.append(f'<use href="#{gid}" transform="translate({cx:.1f},{y:.1f}) scale({scale:.4f},{-scale:.4f})"/>')
            cx += hmtx[gname][0] / upm * size + ls
        if missing:
            raise SystemExit(f'glyph hilang di font {font}: {"".join(missing)!r} pada {txt!r}')
        if uses:
            self.add(f'<g fill="{fill}" fill-opacity="{opacity}">{"".join(uses)}</g>')
        return w
    def rect(self, x, y, w, h, fill, rx=0, opacity=1.0, stroke=None, sop=1.0):
        extra = f' stroke="{stroke}" stroke-opacity="{sop}" stroke-width="1"' if stroke else ''
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" fill-opacity="{opacity}"{extra}/>')
    def line(self, x1, y1, x2, y2, stroke, opacity=0.2, width=1):
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-opacity="{opacity}" stroke-width="{width}"/>')
    def circle(self, cx, cy, r, stroke=None, opacity=1.0, width=1, fill='none'):
        if stroke:
            self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{stroke}" stroke-opacity="{opacity}" stroke-width="{width}"/>')
        else:
            self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" fill-opacity="{opacity}"/>')
    def dot(self, x, y, r, fill, ring=False, opacity=1.0):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" fill-opacity="{opacity}"/>')
        if ring:
            self.add(f'<circle cx="{x}" cy="{y}" r="{r*2.4}" fill="none" stroke="{fill}" stroke-opacity="{opacity*0.34}" stroke-width="1.4"/>')
    def chip(self, x, y, txt, fg, size=13, padx=9, h=26, anchor='start'):
        w = measure(txt, size, FONTS['jm'], 0.6) + padx * 2
        if anchor == 'end': x -= w
        self.add(f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="4" fill="{self.t["card2"]}" stroke="{self.t["border"]}" stroke-width="1"/>')
        self.text(txt, x + w / 2, y + h / 2 + size * 0.36, size, 'jm', fg, ls=0.6, anchor='middle')
        return w
    def arrow(self, x, y, s, color, opacity=1.0):
        self.add(f'<path d="M{x} {y}h{s}M{x+s*0.58} {y-s*0.36}L{x+s} {y}L{x+s*0.58} {y+s*0.36}" fill="none" stroke="{color}" stroke-opacity="{opacity}" stroke-width="{max(1.6,s*0.11)}" stroke-linecap="square"/>')
    def out(self):
        if self.defs:
            d = ''.join(v if k.startswith(('clip', 'grad')) else f'<path id="{k}" d="{v}"/>' for k, v in self.defs.items())
            self.parts.insert(0, f'<defs>{d}</defs>')
        body = ''.join(self.parts)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
               f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{self.label}">{body}</svg>')
        def rnd(m):
            v = float(m.group(0))
            return f'{v:.1f}' if abs(v) >= 1 else f'{v:.4f}'.rstrip('0').rstrip('.')
        return re.sub(r'\d+\.\d+', rnd, svg)

# ---------------- tema ----------------
DARK = dict(
    page='#0A0A0B', card='#121215', card2='#18181C', border='#222228', border2='#2E2E36',
    text='#F4F4F5', muted='#A1A1AA', faint='#78787F',
    cream='#EAEAE6', amber='#E8A33D', green='#22C55E',
)
def light_theme():
    return dict(
        page='#ECE8DD', card='#FBF8F0', card2='#F2EDE0', border='#D8D2C0', border2='#B9B2A0',
        text='#161613', muted='#4A4740', faint='#6B675C',
        cream='#161613', amber='#8A5A12', green='#2E7D32',
    )

def amber_of(th, dark):
    return th['amber']

# ---------------- artwork: torus seperti hero situs ----------------
def torus(c, cx, cy, th, dark, R=186):
    amber = th['amber']
    # cincin luar + tick
    c.circle(cx, cy, R, stroke=amber, opacity=0.22, width=1.2)
    import math
    ticks = []
    for i in range(48):
        a = math.radians(i * 7.5)
        r1 = R + 6
        r2 = R + (14 if i % 4 == 0 else 10)
        x1, y1 = cx + r1 * math.cos(a), cy + r1 * math.sin(a)
        x2, y2 = cx + r2 * math.cos(a), cy + r2 * math.sin(a)
        ticks.append(f'M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}')
    c.add(f'<path d="{"".join(ticks)}" fill="none" stroke="{amber}" stroke-opacity="0.3" stroke-width="1.2"/>')
    # torus: elips berputar
    n = 18
    for i in range(n):
        ang = i * (180 / n)
        op = 0.34 if i % 2 == 0 else 0.2
        c.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{R*0.80:.0f}" ry="{R*0.30:.0f}" transform="rotate({ang:.1f} {cx} {cy})" '
              f'fill="none" stroke="{amber}" stroke-opacity="{op}" stroke-width="1.5"/>')
    c.dot(cx, cy, 5, amber, opacity=0.9)

# ---------------- kartu ----------------
def hero_card(th, dark, d):
    lede = wrap(d['lede'], 20, 470, FONTS['g4'])[:3]
    # susun meta_row jadi maksimal 2 baris di bawah lede
    meta_rows, cur, curw = [], [], 0
    maxw = W - 72
    for item in d['meta_row']:
        iw = 16 + measure(item['text'], 14, FONTS['jm'], 0.4) + 22
        if cur and curw + iw > maxw:
            meta_rows.append(cur); cur, curw = [], 0
        cur.append((item, iw)); curw += iw
    if cur: meta_rows.append(cur)
    top = 62
    ybase = 158 + len(d['hero_lines']) * 84 - 20
    meta_y = ybase + len(lede) * 27 + 22
    h = meta_y + len(meta_rows) * 26 + 52
    c = Card(W, h, th, d['labels']['hero'])
    c.frame(fill=th['card'])
    pad = 36
    c.open_clip(8, 8, W - 16, h - 16, 10)
    torus(c, 640, 214, th, dark)
    c.close_clip()
    k = d['kicker'].upper()
    kw = measure(k, 14, FONTS['jm6'], 1.6)
    kx = pad + 44
    c.line(pad, top, pad + 32, top, th['amber'], 0.95, 1.4)
    c.text(k, kx, top + 5, 14, 'jm6', th['amber'], ls=1.6)
    c.line(kx + kw + 12, top, kx + kw + 44, top, th['amber'], 0.95, 1.4)
    y = 158
    for i, (word, col) in enumerate(d['hero_lines']):
        colr = th['amber'] if col == 'amber' else th['text']
        c.text(word, pad - 2, y + i * 84, 88, 'bc', colr, ls=0.8)
    for j, ln in enumerate(lede):
        c.text(ln, pad, ybase + j * 27, 20, 'g4', th['muted'], opacity=0.96)
    for r, row in enumerate(meta_rows):
        mx = pad
        yy = meta_y + r * 26
        for item, iw in row:
            c.dot(mx + 4, yy - 4, 4, th['amber'] if item.get('amber') else th['cream'], opacity=0.95)
            c.text(item['text'], mx + 16, yy, 14, 'jm', th['muted'], ls=0.4)
            mx += iw
    c.line(pad, h - 46, W - pad, h - 46, th['border2'], 0.9)
    c.text('maximalabs.tech', pad, h - 22, 14, 'jm', th['faint'], ls=0.4)
    c.text(d['snap_label'], W - pad, h - 22, 14, 'jm', th['faint'], ls=0.4, anchor='end')
    return c

def stats_card(th, cells, snap, label):
    c = Card(W, 196, th, label)
    c.frame(fill=th['card'])
    n = len(cells)
    pad = 28
    cw = (W - pad * 2) / n
    for i, (big, l1, l2, is_amber) in enumerate(cells):
        x = pad + cw * i + cw / 2
        col = th['amber'] if is_amber else th['text']
        bs = fit_size(big, 52, cw - 14, FONTS['bc'], 0.6)
        c.text(big, x, 84, bs, 'bc', col, ls=0.6, anchor='middle')
        s1 = fit_size(l1.upper(), 12, cw - 12, FONTS['jm'], 0.8)
        c.text(l1.upper(), x, 112, s1, 'jm', th['muted'], ls=0.8, anchor='middle')
        if l2:
            s2 = fit_size(l2, 12, cw - 12, FONTS['jm'], 0.2)
            c.text(l2, x, 131, s2, 'jm', th['faint'], ls=0.2, anchor='middle')
        if i: c.line(pad + cw * i, 34, pad + cw * i, 140, th['border'], 1)
    c.line(pad, 158, W - pad, 158, th['border'], 1)
    c.rect(pad, 170, 7, 7, th['amber'])
    c.text(snap, W - pad, 178, 13, 'jm', th['faint'], ls=0.3, anchor='end')
    return c

def section_head(th, numeral, kicker, title, sub, label):
    sub_lines = wrap(sub, 17, 700, FONTS['g4'])[:2] if sub else []
    h = 118 + len(sub_lines) * 24
    c = Card(W, h, th, label, radius=0)
    c.line(8, 18, W - 8, 18, th['border'], 1)
    # numeral badge + kicker (pola .meta-row situs: #02 · // proyek)
    nw = measure(numeral, 12, FONTS['jm'], 1) + 14
    c.add(f'<rect x="36" y="38" width="{nw:.1f}" height="22" rx="4" fill="{th["card"]}" stroke="{th["border2"]}" stroke-width="1"/>')
    c.text(numeral, 36 + nw / 2, 53, 12, 'jm', th['amber'], ls=1, anchor='middle')
    c.text(kicker, 36 + nw + 12, 54, 13, 'jm', th['muted'], ls=0.8)
    c.text(title.upper(), 36, 96, 38, 'bc', th['text'], ls=0.8)
    for j, ln in enumerate(sub_lines):
        c.text(ln, 36, 122 + j * 24, 17, 'g4', th['muted'], opacity=0.95)
    return c

def now_card(th, kicker, tag, rows, label):
    laid = [(r, wrap(r['text'], 19, 500, FONTS['g4'])[:3]) for r in rows]
    body = sum(max(40, len(ls) * 24 + 12) + 16 for _, ls in laid)
    h = 104 + body
    c = Card(W, h, th, label)
    c.frame(fill=th['card'])
    pad = 32
    c.rect(pad, 42, 9, 9, th['amber'])
    c.text(kicker.upper(), pad + 20, 52, 15, 'jm6', th['cream'], ls=2.4)
    c.text(tag, W - pad, 52, 13, 'jm', th['faint'], ls=0.4, anchor='end')
    c.line(pad, 78, W - pad, 78, th['border'], 1)
    y = 112
    for i, (item, lines) in enumerate(laid):
        scol = th['green'] if item['col'] == 'green' else th['amber']
        c.dot(pad + 4, y - 6, 4.5, scol, opacity=0.95)
        for j, ln in enumerate(lines):
            c.text(ln, pad + 22, y + j * 24, 19, 'g4', th['text'], opacity=0.95)
        c.chip(W - pad, y - 20, item['status'], scol, size=12, padx=9, h=24, anchor='end')
        y += len(lines) * 24 + 18
        if i < len(laid) - 1:
            c.line(pad, y - 12, W - pad, y - 12, th['border'], 0.8)
            y += 12
    return c

def proj_card(th, dark, p, label):
    pad = 32
    desc = wrap(p['desc'], 18, W - pad * 2 - 20, FONTS['g4'])[:3]
    h = 128 + len(desc) * 25 + 62
    c = Card(W, h, th, label)
    c.frame(fill=th['card'])
    acc = th['amber'] if p.get('amber') else th['cream']
    # kicker kategori
    c.text(p['kicker'].upper(), pad, 44, 13, 'jm', th['amber'], ls=1.4)
    # status kanan atas: titik + kata
    st = p['status']
    sw = measure(st, 14, FONTS['jm'], 0.6)
    c.dot(W - pad - sw - 14, 39, 4, th['green'] if p['status_col'] == 'green' else th['muted'], opacity=0.95)
    c.text(st, W - pad, 44, 14, 'jm', th['muted'], ls=0.6, anchor='end')
    # judul display
    ns = fit_size(p['name'].upper(), 34, W - pad * 2 - 180, FONTS['bc'], 0.8)
    c.text(p['name'].upper(), pad - 1, 86, ns, 'bc', th['text'], ls=0.8)
    y = 116
    for j, ln in enumerate(desc):
        c.text(ln, pad, y + j * 25, 18, 'g4', th['muted'], opacity=0.96)
    y += len(desc) * 25 + 10
    # spec tags
    tx = pad
    for tag in p['tags']:
        tx += c.chip(tx, y, tag, th['muted'], size=12, padx=9, h=26) + 8
    # link kanan bawah
    if p.get('link'):
        lx = W - pad
        c.text(p['link'], lx, y + 19, 15, 'jm', th['amber'], ls=0.4, anchor='end')
        lw = measure(p['link'], 15, FONTS['jm'], 0.4)
        c.line(lx - lw, y + 24, lx, y + 24, th['amber'], 0.7)
        c.arrow(lx - lw - 26, y + 13, 13, th['amber'], 0.95)
    return c

def method_card(th, dark, d, label):
    """Satu metode, lima proyek AI-Driven — hub amber dengan lima simpul."""
    h = 340
    c = Card(W, h, th, label)
    c.frame(fill=th['card'])
    hubx, huby = W / 2, 96
    c.dot(hubx, huby, 7, th['amber'], ring=True)
    c.text('SATU METODE', hubx, huby - 22, 15, 'jm6', th['amber'], ls=2.4, anchor='middle')
    nodes = d['projects']
    n = len(nodes)
    x0, x1 = 96, W - 96
    for i, p in enumerate(nodes):
        px = x0 + (x1 - x0) * i / (n - 1)
        py = 224
        c.line(hubx, huby + 12, px, py - 16, th['cream'], 0.2, 1.4)
    for i, p in enumerate(nodes):
        px = x0 + (x1 - x0) * i / (n - 1)
        py = 224
        oss = p.get('oss', False)
        col = th['green'] if oss else th['cream']
        c.dot(px, py, 6, col, ring=True)
        ns = fit_size(p['name'], 20, 150, FONTS['bc'], 0.6)
        c.text(p['name'].upper(), px, py + 30, ns, 'bc', th['text'], ls=0.6, anchor='middle')
        c.text(p['kicker'].upper(), px, py + 52, 11.5, 'jm', th['faint'], ls=0.8, anchor='middle')
    c.line(36, 296, W - 36, 296, th['border'], 1)
    c.text(d['method_note'], W / 2, 322, 15, 'g4', th['muted'], anchor='middle')
    return c

def ship_card(th, repo, num, title, date, label):
    c = Card(402, 186, th, label)
    c.frame(fill=th['card'])
    c.text(f'{repo} #{num}', 24, 44, 16, 'jm', th['amber'], ls=0.5)
    yy = 82
    for ln in wrap(title, 20, 354, FONTS['g4'])[:3]:
        c.text(ln, 24, yy, 20, 'g4', th['text'], opacity=0.95); yy += 25
    c.line(24, 148, 378, 148, th['border'], 1)
    c.dot(29, 167, 4, th['green'], opacity=0.95)
    c.text('merged', 42, 171, 14, 'jm', th['muted'], ls=0.3)
    c.text(date, 378, 171, 14, 'jm', th['faint'], ls=0.2, anchor='end')
    return c

def post_card(th, tag, title, date, source, label):
    c = Card(402, 196, th, label)
    c.frame(fill=th['card'])
    c.text(tag.upper(), 24, 42, 12, 'jm', th['amber'], ls=1.6)
    yy = 82
    for ln in wrap(title, 25, 354, FONTS['bc'], 0.4)[:4]:
        c.text(ln, 24, yy, 25, 'bc', th['text'], ls=0.4); yy += 28
    c.line(24, 156, 378, 156, th['border'], 1)
    c.text(date, 24, 178, 14, 'jm', th['faint'], ls=0.3)
    c.text(source, 378, 178, 14, 'jm', th['faint'], ls=0.3, anchor='end')
    return c

def stack_card(th, items, cols, label):
    rows = (len(items) + cols - 1) // cols
    chh, pad, gap, top = 66, 32, 10, 84
    gw = (W - pad * 2 - gap * (cols - 1)) / cols
    h = top + rows * chh + (rows - 1) * gap + 30
    c = Card(W, h, th, label)
    c.frame(fill=th['card'])
    c.rect(pad, 36, 9, 9, th['amber'])
    c.text('PERANGKAT', pad + 20, 46, 15, 'jm6', th['cream'], ls=2.4)
    c.line(pad, 62, W - pad, 62, th['border'], 1)
    for i, (name, sub) in enumerate(items):
        r, q = divmod(i, cols)
        x = pad + q * (gw + gap)
        y = top + r * (chh + gap)
        c.rect(x, y, gw, chh, th['card2'], rx=6, stroke=th['border'])
        ns = fit_size(name, 19, gw - 14, FONTS['g6'])
        c.text(name, x + gw / 2, y + 29, ns, 'g6', th['text'], anchor='middle')
        c.text(sub, x + gw / 2, y + 49, 12.5, 'jm', th['faint'], anchor='middle')
    return c

def social_card(th, name, sub, label):
    c = Card(402, 112, th, label)
    c.frame(fill=th['card'])
    c.rect(24, 26, 8, 8, th['amber'])
    c.text(name.upper(), 42, 40, 24, 'bc', th['text'], ls=1.2)
    ssize = fit_size(sub, 16, 354, FONTS['g4'])
    for j, ln in enumerate(wrap(sub, ssize, 354, FONTS['g4'])[:2]):
        c.text(ln, 24, 70 + j * 22, ssize, 'g4', th['muted'], opacity=0.94)
    return c

def cta_card(th, big, sub, label, link):
    lines = wrap(sub, 19, 700, FONTS['g4'])[:3]
    h = 86 + len(lines) * 25 + 74
    c = Card(W, h, th, label)
    c.frame(fill=th['card'])
    c.text(big.upper(), 36, 74, 42, 'bc', th['amber'], ls=1.2)
    y0 = 110
    for j, ln in enumerate(lines):
        c.text(ln, 36, y0 + j * 25, 19, 'g4', th['muted'], opacity=0.95)
    dy = y0 + len(lines) * 25 + 4
    c.line(36, dy, W - 36, dy, th['border'], 1)
    c.text(link, W - 36, dy + 34, 16, 'jm', th['cream'], ls=0.4, anchor='end')
    tw = measure(link, 16, FONTS['jm'], 0.4)
    c.arrow(W - 36 - tw - 28, dy + 28, 14, th['amber'], 0.95)
    return c

# ---------------- build ----------------
def validate(d):
    need = ['snapshot_date', 'sources', 'snap_label', 'kicker', 'hero_lines', 'lede', 'meta_row',
            'labels', 'titles', 'micro', 'stats', 'now', 'projects', 'shipped', 'posts',
            'stack', 'stack_cols', 'socials', 'cta', 'method_note']
    for k in need:
        if k not in d: raise SystemExit(f'data.json invalid: kunci "{k}" hilang')
    if not re.match(r'^\d{4}-\d{2}-\d{2}$', d['snapshot_date']):
        raise SystemExit('snapshot_date harus YYYY-MM-DD')
    return d

def build(data_path):
    d = validate(json.loads(pathlib.Path(data_path).read_text()))
    outdir = (HERE / d.get('outdir', '../../profile/assets/cards')).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    written = []
    for tname, th, dark in (('dark', DARK, True), ('light', light_theme(), False)):
        cards = {}
        cards['hero'] = hero_card(th, dark, d)
        cells = [(s['big'], s['l1'], s.get('l2', ''), s.get('amber', False)) for s in d['stats']]
        cards['stats'] = stats_card(th, cells, d['snap_label'], d['labels']['stats'])
        cards['now'] = now_card(th, d['titles']['now'], d['micro']['now'], d['now'], d['labels']['now'])
        cards['h-featured'] = section_head(th, '#02', d['micro']['featured'], d['titles']['featured'], d['titles']['featured_sub'], d['labels']['featured'])
        for p in d['projects']:
            cards[f"proj-{p['slug']}"] = proj_card(th, dark, p, p['alt'])
        cards['h-method'] = section_head(th, '#03', d['micro']['method'], d['titles']['method'], d['titles']['method_sub'], d['labels']['method'])
        cards['metode'] = method_card(th, dark, d, d['labels']['metode'])
        cards['h-shipped'] = section_head(th, '#04', d['micro']['shipped'], d['titles']['shipped'], d['titles']['shipped_sub'], d['labels']['shipped'])
        for i, s in enumerate(d['shipped']):
            cards[f'ship-{i+1}'] = ship_card(th, s['repo'], s['num'], s['title'], s['date'], s['alt'])
        cards['h-research'] = section_head(th, '#05', d['micro']['research'], d['titles']['research'], d['titles']['research_sub'], d['labels']['research'])
        for i, p in enumerate(d['posts']):
            cards[f'post-{i+1}'] = post_card(th, p['tag'], p['title'], p['date'], p['source'], p['alt'])
        cards['stack'] = stack_card(th, [(x[0], x[1]) for x in d['stack']], d['stack_cols'], d['labels']['stack'])
        cards['h-connect'] = section_head(th, '#06', d['micro']['connect'], d['titles']['connect'], d['titles']['connect_sub'], d['labels']['connect'])
        for i, s in enumerate(d['socials']):
            cards[f'social-{i+1}'] = social_card(th, s['name'], s['sub'], s['alt'])
        cards['cta'] = cta_card(th, d['cta']['big'], d['cta']['sub'], d['labels']['cta'], d['cta']['link'])
        for key, card in cards.items():
            fp = outdir / f'{key}-{tname}.svg'
            fp.write_text(card.out())
            written.append((fp.name, fp.stat().st_size))
    total = sum(v for _, v in written)
    print(f'{len(written)} kartu ({len(written)//2} desain × 2 tema) → {outdir}')
    print(f'total {total//1024}KB, terbesar {max(v for _, v in written)//1024}KB')

if __name__ == '__main__':
    build(HERE / 'data.json')
