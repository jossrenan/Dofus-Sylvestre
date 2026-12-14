import html
import geo
from reportlab.pdfbase.pdfmetrics import stringWidth

COL = {"sea": "#2E5868", "grid": "#3C6878", "land": "#DCE3C4", "coast": "#6E6A45",
       "desert": "#E8D49C", "forest": "#9DB98A", "plain": "#E6E7BE", "snow": "#F4F7F8",
       "lake": "#5C8FA3", "mount": "#8C7D62", "dot": "#B9761A", "ink": "#2A2A1A", "ref": "#8A5A12"}


def _frame(W):
    k = W / (geo.XMAX - geo.XMIN)
    H = (geo.YMAX - geo.YMIN) * k
    X = lambda x: (x - geo.XMIN) * k
    Y = lambda y: (y - geo.YMIN) * k          # SVG : y vers le bas
    return k, H, X, Y


def _label_box(name, refs, fs, fb):
    w = max(stringWidth(name, fb, fs), stringWidth("ch. " + refs, fb, fs * 0.85)) + fs * 0.9
    h = fs * 2.35
    return w, h


def _label_pos(x, y, anchor, dy, w, h, fs):
    """Coin haut-gauche de l'étiquette (repère SVG)."""
    gap = fs * 0.7
    if anchor == "start":
        lx = x + gap
    elif anchor == "end":
        lx = x - gap - w
    else:
        lx = x - w / 2
    ly = y - h / 2 + dy * fs * 0.11 if anchor != "middle" else y + dy * fs * 0.11 - h / 2
    return lx, ly


def to_svg(W=880, fb="Serif-Bold", interactive=True):
    k, H, X, Y = _frame(W)
    fs = 13
    o = [f'<svg viewBox="0 0 {W:.0f} {H:.0f}" xmlns="http://www.w3.org/2000/svg" role="group" '
         f'aria-label="Carte du Monde des Douze : lieux cliquables">',
         f'<rect width="{W:.0f}" height="{H:.0f}" rx="12" fill="{COL["sea"]}"/>']
    for gx in range(-80, 50, 20):
        o.append(f'<line x1="{X(gx):.1f}" y1="0" x2="{X(gx):.1f}" y2="{H:.0f}" stroke="{COL["grid"]}" stroke-width="0.6"/>')
    for gy in range(-80, 45, 20):
        o.append(f'<line x1="0" y1="{Y(gy):.1f}" x2="{W:.0f}" y2="{Y(gy):.1f}" stroke="{COL["grid"]}" stroke-width="0.6"/>')
    lands = geo.land_paths()
    o.append(f'<defs><clipPath id="cont"><path d="{geo.svg_path(lands[0][2], X, Y)}"/></clipPath></defs>')
    for name, col, pts in lands:
        o.append(f'<path d="{geo.svg_path(pts, X, Y)}" fill="{col}" stroke="{COL["coast"]}" stroke-width="1.8" stroke-linejoin="round"><title>{html.escape(name)}</title></path>')
    o.append('<g clip-path="url(#cont)">')
    for name, col, pts in geo.region_paths():
        o.append(f'<path d="{geo.svg_path(pts, X, Y)}" fill="{col}" stroke="#ffffff" stroke-opacity="0.55" stroke-width="1"><title>{html.escape(name)}</title></path>')
    o.append('</g>')
    o.append(f'<path d="{geo.svg_path(lands[0][2], X, Y)}" fill="none" stroke="{COL["coast"]}" stroke-width="1.8"/>')
    for x, y, r in geo.LAKES:
        o.append(f'<ellipse cx="{X(x):.1f}" cy="{Y(y):.1f}" rx="{r*k:.1f}" ry="{r*k*0.7:.1f}" fill="{COL["lake"]}"/>')
    for x, y in geo.MOUNTAINS:
        s = 1.6 * k
        o.append(f'<path d="M{X(x)-s:.1f},{Y(y)+s*0.6:.1f}L{X(x):.1f},{Y(y)-s*0.8:.1f}L{X(x)+s:.1f},{Y(y)+s*0.6:.1f}Z" '
                 f'fill="{COL["mount"]}" opacity="0.75"/>')
    for t, x, y in [("Saharach", 9, -83), ("Koalaks", -18, 7), ("Sidimote", -26, 22), ("Sufokia", 12, 26), ("Wabbits", 26, -9), ("Moon", 35, 13), ("Abraknydes", -14, -18)]:
        o.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" text-anchor="middle" font-size="{fs*0.82:.1f}" font-style="italic" fill="#3E3A2A">{t}</text>')
    # Incarnam, île céleste
    ix, iy = X(-30), Y(-88)
    o.append(f'<g class="z" data-n="Incarnam" tabindex="0" role="button" aria-label="Incarnam">'
             f'<ellipse cx="{ix:.1f}" cy="{iy:.1f}" rx="{10.5*k:.1f}" ry="{2.8*k:.1f}" fill="#F3F6FA" stroke="#9AA7B4"/>'
             f'<text x="{ix:.1f}" y="{iy+fs*0.35:.1f}" text-anchor="middle" font-size="{fs*0.9:.1f}" font-weight="600" fill="{COL["ink"]}">Incarnam (ciel) · ch. {geo.SKY[1]}</text></g>')
    for name, x, y, refs, label, anchor, dy in geo.MARKERS:
        px, py = X(x), Y(y)
        w, h = _label_box(name, refs, fs, fb)
        lx, ly = _label_pos(px, py, anchor, dy, w, h, fs)
        n = html.escape(name)
        o.append(f'<g class="z" data-n="{n}" tabindex="0" role="button" aria-label="{n}">'
                 f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{fs*0.42:.1f}" fill="{COL["dot"]}" stroke="#fff" stroke-width="1.4"/>'
                 f'<rect class="pill" x="{lx:.1f}" y="{ly:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{fs*0.45:.1f}" fill="#FFFDF5" fill-opacity="0.9"/>'
                 f'<text x="{lx+w/2:.1f}" y="{ly+fs*1.0:.1f}" text-anchor="middle" font-size="{fs:.1f}" font-weight="600" fill="{COL["ink"]}">{n}</text>'
                 f'<text x="{lx+w/2:.1f}" y="{ly+fs*2.0:.1f}" text-anchor="middle" font-size="{fs*0.85:.1f}" font-weight="600" fill="{COL["ref"]}">ch. {html.escape(refs)}</text></g>')
    o.append(f'<text x="{W-10:.0f}" y="{H-10:.0f}" text-anchor="end" font-size="{fs*0.8:.1f}" font-style="italic" fill="#E8EEF0">'
             f'Carte originale, d\'après les coordonnées du jeu ; côtes approximatives</text>')
    o.append("</svg>")
    return "".join(o), H


def to_drawing(W, fr, fb, fi):
    """Même carte pour le PDF (repère reportlab : y vers le haut)."""
    from reportlab.graphics.shapes import Drawing, Rect, String, Line, Circle, Path, Ellipse, Polygon
    from reportlab.lib import colors
    c = lambda h: colors.HexColor(h)
    k, H, X, Ysvg = _frame(W)
    Y = lambda y: H - Ysvg(y)
    fs = 6.4
    d = Drawing(W, H)
    d.add(Rect(0, 0, W, H, fillColor=c(COL["sea"]), strokeColor=c("#8A6A2A"), strokeWidth=0.8))
    for gx in range(-80, 50, 20):
        d.add(Line(X(gx), 0, X(gx), H, strokeColor=c(COL["grid"]), strokeWidth=0.3))
    for gy in range(-80, 45, 20):
        d.add(Line(0, Y(gy), W, Y(gy), strokeColor=c(COL["grid"]), strokeWidth=0.3))

    def path(pts, fill, stroke=None, sw=0, op=1):
        start, segs = geo.smooth(pts)
        p = Path(fillColor=c(fill), strokeColor=c(stroke) if stroke else None, strokeWidth=sw, fillOpacity=op)
        p.moveTo(X(start[0]), Y(start[1]))
        for c1, c2, p2 in segs:
            p.curveTo(X(c1[0]), Y(c1[1]), X(c2[0]), Y(c2[1]), X(p2[0]), Y(p2[1]))
        p.closePath()
        return p
    for name, col, pts in geo.land_paths():
        d.add(path(pts, col, COL["coast"], 0.9))
    for name, col, pts in geo.region_paths():
        d.add(path(pts, col, "#FFFFFF", 0.4))
    for x, y, r in geo.LAKES:
        d.add(Ellipse(X(x), Y(y), r * k, r * k * 0.7, fillColor=c(COL["lake"]), strokeColor=None))
    for x, y in geo.MOUNTAINS:
        s = 1.6 * k
        d.add(Polygon([X(x) - s, Y(y) - s * 0.6, X(x), Y(y) + s * 0.8, X(x) + s, Y(y) - s * 0.6],
                      fillColor=c(COL["mount"]), strokeColor=None, fillOpacity=0.75))
    for t, x, y in [("Saharach", 9, -83), ("Koalaks", -18, 7), ("Sidimote", -26, 22), ("Sufokia", 12, 26), ("Wabbits", 26, -9), ("Moon", 35, 13), ("Abraknydes", -14, -18)]:
        d.add(String(X(x), Y(y), t, fontName=fi, fontSize=fs * 0.82, textAnchor="middle", fillColor=c("#3E3A2A")))
    ix, iy = X(-30), Y(-88)
    d.add(Ellipse(ix, iy, 10.5 * k, 2.8 * k, fillColor=c("#F3F6FA"), strokeColor=c("#9AA7B4"), strokeWidth=0.5))
    d.add(String(ix, iy - fs * 0.35, "Incarnam (ciel) · ch. " + geo.SKY[1], fontName=fb, fontSize=fs * 0.9, textAnchor="middle", fillColor=c(COL["ink"])))
    for name, x, y, refs, label, anchor, dy in geo.MARKERS:
        px, py = X(x), Ysvg(y)
        w, h = _label_box(name, refs, fs, fb)
        lx, ly = _label_pos(px, py, anchor, dy, w, h, fs)
        d.add(Rect(lx, H - ly - h, w, h, rx=fs * 0.45, ry=fs * 0.45, fillColor=c("#FFFDF5"), fillOpacity=0.9, strokeColor=None))
        d.add(Circle(px, H - py, fs * 0.42, fillColor=c(COL["dot"]), strokeColor=colors.white, strokeWidth=0.7))
        d.add(String(lx + w / 2, H - ly - fs * 1.0, name, fontName=fb, fontSize=fs, textAnchor="middle", fillColor=c(COL["ink"])))
        d.add(String(lx + w / 2, H - ly - fs * 2.0, "ch. " + refs, fontName=fb, fontSize=fs * 0.85, textAnchor="middle", fillColor=c(COL["ref"])))
    d.add(String(W - 6, H - 9, "Carte originale, d'après les coordonnées du jeu ; côtes approximatives", fontName=fi, fontSize=5.8, textAnchor="end", fillColor=c("#E8EEF0")))
    from reportlab.graphics.shapes import Group
    rows = (len(geo.LEGEND) + 4) // 5
    pad = rows * 11 + 8
    outer = Drawing(W, H + pad)
    g = Group(*d.contents); g.translate(0, pad); outer.add(g)
    outer.add(Rect(0, 0, W, pad, fillColor=c("#22404C"), strokeColor=None))
    for i, (n, col) in enumerate(geo.LEGEND):
        cx = 6 + (i % 5) * 93; cy = pad - 13 - (i // 5) * 11
        outer.add(Rect(cx, cy, 8, 7, fillColor=c(col), strokeColor=c("#FFFFFF"), strokeWidth=0.3))
        outer.add(String(cx + 11, cy + 1, n, fontName=fr, fontSize=5.8, fillColor=c("#F0F4F2")))
    return outer
