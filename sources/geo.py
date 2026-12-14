# Carte originale du Monde des Douze, placée d'après les coordonnées du jeu [x, y]
# (y négatif = nord). Formes des côtes dessinées à la main, approximatives.
XMIN, XMAX, YMIN, YMAX = -92, 54, -94, 46

# nom, couleur de fond, contour
LANDS = [
    ("Continent d'Amakna", "#B8D58C", [(-44, -60), (-36, -66), (-22, -68), (-8, -70), (4, -66), (10, -58),
                            (8, -46), (9, -34), (11, -24), (12, -14), (11, -6), (15, 2), (18, 10), (21, 18), (19, 30),
                            (15, 37), (6, 40), (-8, 42), (-24, 43), (-34, 37), (-38, 26), (-35, 12), (-37, 0),
                            (-39, -10), (-36, -20), (-32, -30), (-40, -42), (-47, -52)]),
    ("Île de Saharach", "#EAD39A", [(-4, -86), (6, -91), (18, -89), (22, -80), (16, -74), (6, -76), (-2, -78)]),
    ("Île de Frigost", "#EEF3F6", [(-84, -82), (-74, -89), (-62, -86), (-58, -72), (-61, -56), (-66, -42), (-74, -35), (-83, -40), (-87, -60)]),
    ("Île d'Otomaï", "#5E9A4E", [(-63, 10), (-55, 5), (-46, 9), (-42, 17), (-47, 25), (-56, 27), (-63, 21)]),
    ("Île du Minotoror", "#C2B08A", [(-48, -20), (-44, -21), (-42, -17), (-45, -13), (-48, -15)]),
    ("Île de Pandala", "#E3B06A", [(14, -44), (24, -51), (33, -47), (36, -34), (31, -21), (19, -19), (13, -29)]),
    ("Île de Grobe", "#9CC59A", [(35, -54), (41, -57), (44, -50), (39, -45), (35, -48)]),
    ("Atoll des possédés", "#8A5A5A", [(45, -61), (48, -60), (49, -57), (46, -56), (44, -58)]),
    ("Valonia (Albuera)", "#A9C7A0", [(31, -86), (35, -88), (37, -84), (34, -81), (31, -83)]),
    ("Valonia (Ereboria)", "#DCE6EA", [(38, -82), (42, -84), (44, -79), (40, -76), (37, -79)]),
    ("Valonia (Ephedrya)", "#C9B98E", [(45, -89), (48, -88), (49, -85), (46, -84), (44, -86)]),
    ("Îles Wabbit", "#C7DDA0", [(23, -15), (28, -16), (30, -10), (27, -3), (23, -6)]),
    ("Île de Moon", "#7FB06A", [(31, 9), (37, 8), (39, 13), (35, 17), (31, 15)]),
]

# nom, x, y, renvois (numérotation du livret), légende, ancrage (start/end), décalage vertical
MARKERS = [
    ("Astrub", 5, -18, "XXX", "Rathrosk, protecteur de la cité", "end", 0),
    ("Château d'Amakna", 3, -5, "XXIX", "Silvosse tue Simple", "start", 10),
    ("Montagne des Craqueleurs", -5, -8, "XIV, XXXI", "Caverne de Rathrosk", "end", 4),
    ("Marécages", -6, -3, "VIII, XIV", "Cabane de Mériana", "end", 12),
    ("Bois des Arak-haï", -12, -14, "XXIX", "Au cœur des Abraknydes, à l'ouest d'Astrub", "end", -6),
    ("Forêt Maléfique", -4, 17, "VIII, XXVI", "Dark Vlad ; la Reine cornue sous le tumulus", "start", 6),
    ("Brâkmar", -26, 35, "VIII, XIX", "Cité sombre ; Aurore pourpre", "end", 0),
    ("Bonta", -32, -56, "VIII, XIX", "Cité blanche ; Aurore pourpre", "start", 0),
    ("Plaines de Cania", -10, -40, "XVI", "La guerre de Cania", "start", 0),
    ("Bibliothèque du Maître Corbac", -15, -62, "XII", "Ancien Trépasseur", "start", -2),
    ("Otomaï", -54, 16, "VIII, IX", "Arbre Hakam ; Dofus Ocre", "middle", 14),
    ("Frigost", -72, -62, "VIII", "Dofus Ivoire", "middle", 14),
    ("Pandala", 21, -33, "XV, XXV", "Domakuro, Tacheté ; réceptacle des Dofus à Aerdala", "middle", 14),
    ("Grobe", 39, -51, "XV, XXV", "Dorigami ; baleine Bakujikera", "end", 4),
    ("Atoll des possédés", 46, -58, "XXII", "Kabahal et les Ravageurs", "end", -6),
    ("Valonia", 41, -80, "XXVIII", "Albuera, Ereboria, Ephedrya", "middle", 12),
    ("La Source", 21, 64, "VIII", "Lac originel et Temple Bellaphone, berceau des Dragons primordiaux", "middle", 14),
]
SKY = ("Incarnam", "II", "Dans le ciel, sur le dos de Prysmaradoth")


def smooth(pts):
    """Courbe fermée de Catmull-Rom convertie en segments de Bézier cubiques."""
    n = len(pts); segs = []
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        segs.append((c1, c2, p2))
    return pts[0], segs


import random, math

def roughen(pts, depth=3, amp=0.22, seed=1):
    """Déplacement des points milieux : donne un littoral irrégulier, toujours le même."""
    rnd = random.Random(seed)
    cur = list(pts)
    for lvl in range(depth):
        nxt = []
        n = len(cur)
        for i in range(n):
            a, b = cur[i], cur[(i + 1) % n]
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            off = (rnd.random() - 0.5) * 2 * amp * L / (1.6 ** lvl)
            m = ((a[0] + b[0]) / 2 - dy / L * off, (a[1] + b[1]) / 2 + dx / L * off)
            nxt += [a, m]
        cur = nxt
    return cur

# Régions du continent : nom, couleur, contour approximatif (coordonnées du jeu)
REGIONS = [
    ("Bonta", "#E9EEF6", [(-42, -64), (-24, -66), (-22, -50), (-34, -46), (-44, -52)]),
    ("Plaines de Cania", "#E2DC8E", [(-22, -66), (-4, -68), (6, -56), (6, -36), (0, -26), (-14, -21), (-30, -26), (-32, -36), (-22, -48)]),
    ("Astrub", "#F2E3BE", [(-1, -25), (10, -25), (11, -13), (3, -11), (-1, -15)]),
    ("Forêt des Abraknydes", "#5F8F4C", [(-20, -20), (-8, -21), (-2, -16), (-4, -10), (-14, -8), (-21, -12)]),
    ("Montagne des Craqueleurs", "#B7A386", [(-10, -11), (-1, -11), (1, -6), (-5, -4), (-11, -6)]),
    ("Marécages", "#8FAE8F", [(-11, -4), (-4, -4), (-3, 1), (-9, 3), (-13, 0)]),
    ("Amakna (village et château)", "#CFE2A6", [(-3, -4), (8, -6), (9, 4), (2, 6), (-3, 3)]),
    ("Montagne des Koalaks", "#A88E6A", [(-24, -4), (-11, -3), (-9, 8), (-12, 13), (-24, 10)]),
    ("Forêt Maléfique", "#4F5E4A", [(-10, 11), (0, 11), (2, 17), (-3, 22), (-10, 20)]),
    ("Landes de Sidimote", "#9C8F84", [(-34, 11), (-24, 10), (-12, 15), (-11, 27), (-22, 30), (-35, 26)]),
    ("Brâkmar", "#B05A48", [(-31, 29), (-18, 29), (-17, 38), (-25, 40), (-31, 35)]),
    ("Sufokia", "#86C1D6", [(8, 19), (17, 15), (18, 28), (14, 36), (7, 30)]),
]
MOUNTAINS = [(-7, -9), (-4, -9), (-21, 2), (-16, 4), (-14, -30), (-11, -28), (-75, -76), (-70, -80), (-72, -50)]
LAKES = [(-3, -42, 2.2)]

def land_paths():
    out = []
    for i, (name, col, pts) in enumerate(LANDS):
        depth = 3 if len(pts) > 10 else 2
        out.append((name, col, roughen(pts, depth=depth, amp=0.2, seed=7 + i)))
    return out

def region_paths():
    return [(name, col, roughen(pts, depth=2, amp=0.12, seed=31 + i)) for i, (name, col, pts) in enumerate(REGIONS)]

LEGEND = [(n, c) for n, c, _ in REGIONS] + [(n.replace("Île de ", "").replace("Île d'", "").replace("Île du ", ""), c) for n, c, _ in LANDS[1:8]] + [("Valonia", "#A9C7A0")]

def svg_path(pts, X, Y):
    start, segs = smooth(pts)
    d = f"M{X(start[0]):.1f},{Y(start[1]):.1f}"
    for c1, c2, p2 in segs:
        d += f"C{X(c1[0]):.1f},{Y(c1[1]):.1f} {X(c2[0]):.1f},{Y(c2[1]):.1f} {X(p2[0]):.1f},{Y(p2[1]):.1f}"
    return d + "Z"
