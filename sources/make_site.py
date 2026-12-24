import re, json, html
from reportlab.graphics import renderSVG
from reportlab.graphics.shapes import Drawing
from reportlab.platypus import Paragraph, Table, KeepTogether, Spacer, PageBreak

src = open("make_lore.py").read()
code = src[:src.index("def deco(")]
ns = {}
exec(compile(code, "make_lore", "exec"), ns)
S = ns["S"]

def r2i(r):
    v = {"I":1,"V":5,"X":10,"L":50}; t=0
    for i,c in enumerate(r):
        t += -v[c] if i+1<len(r) and v[c]<v[r[i+1]] else v[c]
    return t

def mk(t):
    t = t.replace("<font color='#9A4A1A'><b>[fan]</b></font>", '<span class="fan">fan</span>')
    t = re.sub(r"<font[^>]*>", "", t).replace("</font>", "")
    t = t.replace("<br/>", "<br>")
    t = re.sub(r" ([?!;:»])", "\u00a0\\1", t); t = t.replace("« ", "«\u00a0")
    t = re.sub(r"(chapitres? )([IVXL]+)\b", lambda m: m.group(1)+f'<a class="cref" href="#ch-{r2i(m.group(2))}">{m.group(2)}</a>', t)
    return t

def link_roman_list(t):
    if re.fullmatch(r"(?:[IVXL]+(?:, | à ))*[IVXL]+(?: …)?", t.strip()):
        return re.sub(r"\b([IVXL]+)\b", lambda m: f'<a class="cref" href="#ch-{r2i(m.group(1))}">{m.group(1)}</a>', t)
    t = re.sub(r"\(((?:[IVXL]+, )*[IVXL]+)\)", lambda m: "("+re.sub(r"\b([IVXL]+)\b", lambda k: f'<a class="cref" href="#ch-{r2i(k.group(1))}">{k.group(1)}</a>', m.group(1))+")", t)
    return t

# Pictogrammes du glossaire des lieux : reportlab écrit « ... » en titre et en description. Le pictogramme est le seul
# endroit où le type de lieu est donné : il devient le titre (lu par les lecteurs d'écran), la description vide disparaît.
TYPE_LIEU = {"forêt": "Forêt", "cité": "Cité", "île": "Île", "montagne": "Montagne", "désert": "Désert", "dimension": "Autre dimension"}
LIEU_TYPE = {n: TYPE_LIEU[k] for k, n, t, c in ns["LIEUX"]}

def titrer(s, titre):
    return s.replace("<svg ", '<svg role="img" ', 1).replace("<title>...</title>\n\t<desc>...</desc>\n\t", f"<title>{titre}</title>\n\t", 1)

def ids_uniques(s, n):
    """Chaque pictogramme a ses propres identifiants (reportlab écrit id="clip" et id="group" dans chacun : 16 fois le
    même id dans la page) ; viewBox et preserveAspectRatio, écrits deux fois (ici puis par reportlab), une seule fois."""
    s = s.replace('id="clip"', f'id="clip-{n}"').replace("url(#clip)", f"url(#clip-{n})").replace(' id="group"', "")
    for att in ("viewBox", "preserveAspectRatio"):
        vus = re.findall(rf' {att}="[^"]*"', s[:s.index(">")])
        for v in vus[1:]: s = s.replace(v, "", 1)
    return s

N_SVG = [0]

def svg(d, titre=None):
    s = renderSVG.drawToString(d)
    s = s[s.index("<svg"):]
    s = re.sub(r'width="[\d.]+" height="[\d.]+"', f'viewBox="0 0 {d.width} {d.height}" preserveAspectRatio="xMidYMid meet"', s, count=1)
    if titre:
        N_SVG[0] += 1
        return ids_uniques(titrer(s, titre), N_SVG[0])
    return s

def cell(c, titre=None):
    if isinstance(c, Paragraph): return link_roman_list(mk(c.text))
    if isinstance(c, Drawing): return '<span class="ico">'+svg(c, titre)+'</span>'
    if isinstance(c, str): return html.escape(c)
    return ""

def table(t):
    rows = t._cellvalues
    first = rows[0][0]
    if isinstance(first, Paragraph) and first.style.name == "BOXT":
        return f'<div class="pov"><p class="povt">{mk(first.text)}</p><p>{mk(rows[1][0].text)}</p></div>'
    if isinstance(first, Paragraph) and first.style.name in ("SOM", "IDX"):
        return None
    h = '<div class="tw"><table class="stack"><thead><tr>' + "".join(f"<th>{cell(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>"
    for r in rows[1:]:
        titre = LIEU_TYPE.get(r[1].text) if len(r) > 1 and isinstance(r[1], Paragraph) else None   # ligne du glossaire des lieux
        h += "<tr>" + "".join(f"<td>{cell(c, titre)}</td>" for c in r) + "</tr>"
    return h + "</tbody></table></div>"

parts=[]; cur=None; ch=None; buf=[]; cover_done=False; pending_label=None; inlist=False
def flush():
    global buf, inlist
    if ch is not None:
        if inlist: buf.append("</ul>"); inlist=False
        ch["html"] = "".join(buf)
    buf=[]

def walk(items):
    global cur, ch, cover_done, pending_label, inlist
    for f in items:
        if isinstance(f, KeepTogether): walk(f._content); continue
        if isinstance(f, (Spacer, PageBreak)): continue
        if isinstance(f, Paragraph):
            st = f.style.name; t = f.text
            if st != "BU" and inlist: buf.append("</ul>"); inlist = False
            if st == "TI":
                if not cover_done: cover_done = True; continue
                flush(); ch = None
                cur = {"label": pending_label, "title": html.unescape(t), "chapters": []}; parts.append(cur); continue
            if st == "SU":
                pending_label = t; continue
            if st == "PA":
                flush()
                m = re.match(r"([IVXL]+)\. (.*)", t)
                ch = {"n": r2i(m.group(1)), "roman": m.group(1), "title": re.sub(r" ([?!;:»])", "\u00a0\\1", html.unescape(m.group(2))), "html": ""}
                if "Index des noms" in ch["title"]: ch = None; continue
                cur["chapters"].append(ch); continue
            if ch is None: continue
            if st == "BU":
                if not inlist: buf.append("<ul>"); inlist = True
                buf.append(f"<li>{mk(t)}</li>"); continue
            tag = {"H2": "h2", "Q": "blockquote", "N": "p class=\"note\"", "SRC": "p class=\"note\""}.get(st, "p")
            buf.append(f"<{tag}>{mk(t)}</{tag.split()[0]}>"); continue
        if ch is None: continue
        if inlist: buf.append("</ul>"); inlist = False
        if isinstance(f, Table):
            r = table(f)
            if r: buf.append(r)
            continue
        if isinstance(f, Drawing):
            if abs(f.height - 176) < 1: continue                       # arbre démoniaque : remplacé par un schéma du site
            if f.height >= 600:
                buf.append('<p class="seeview"><a class="btn" href="#frise">Ouvrir la frise interactive</a></p>'); continue
            if f.width >= 460:
                buf.append('<p class="seeview"><a class="btn" href="#carte">Ouvrir la carte interactive</a></p>'); continue
            buf.append('<figure class="drw">' + svg(f) + "</figure>"); continue
walk(S); flush()

# carte
wm = src[src.index("def world_map():"):src.index("def dims_table():")]
zones = []
for m in re.finditer(r'zone\((\d+), (\d+), (\d+), (\d+), "([^"]+)", "([^"]*)", "([^"]*)"', wm):
    x,y,w,h = map(int, m.groups()[:4]); zones.append({"x":x,"y":330-y-h,"w":w,"h":h,"name":m.group(5),"refs":m.group(6),"label":m.group(7)})
li = src[src.index("LIEUX = ["):]; li = li[:li.index("\n]\n")+3]
LIEUX = eval(li.split("=",1)[1])
dims = src[src.index("def dims_table():"):]; dims = dims[dims.index("["):dims.index("], [4*cm")+1]
DIMS = eval(dims)[1:]
fr = src[src.index("    groups = ["):]; fr = fr[fr.index("["):fr.index("\n    ]\n")+6]
GROUPS = eval(fr)
import sys; sys.path.insert(0, "/home/claude/build")
import geo, geo_render
mapsvg, _ = geo_render.to_svg(880)
markers = [{"name": n, "refs": r, "label": l} for n, x, y, r, l, a, dy in geo.MARKERS] + [{"name": "Incarnam", "refs": geo.SKY[1], "label": geo.SKY[2]}]
data = {"parts": parts, "zones": zones, "mapsvg": mapsvg, "legend": geo.LEGEND, "markers": markers, "lieux": [{"kind":k,"name":n,"text":t,"refs":c} for k,n,t,c in LIEUX],
        "dims": [{"name":a,"text":b,"refs":c} for a,b,c in DIMS],
        "frise": [{"era":e,"items":[{"t":a,"txt":b,"refs":c} for a,b,c in it]} for e,it in GROUPS]}
json.dump(data, open("site/content.json","w"), ensure_ascii=False)
print(sum(len(p["chapters"]) for p in parts), "chapitres;", len(zones), "zones;", len(json.dumps(data))//1024, "Ko")
for p in parts: print(p["label"], "|", p["title"], [c["n"] for c in p["chapters"]])
