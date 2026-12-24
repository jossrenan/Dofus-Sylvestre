import glob
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

fr, fb, fi = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"
r = glob.glob("/usr/share/fonts/**/DejaVuSerif.ttf", recursive=True)
b = glob.glob("/usr/share/fonts/**/DejaVuSerif-Bold.ttf", recursive=True)
it = glob.glob("/usr/share/fonts/**/DejaVuSerif-Italic.ttf", recursive=True)
if r and b and it:
    pdfmetrics.registerFont(TTFont("Serif", r[0])); pdfmetrics.registerFont(TTFont("Serif-Bold", b[0]))
    pdfmetrics.registerFont(TTFont("Serif-Italic", it[0]))
    from reportlab.pdfbase.pdfmetrics import registerFontFamily
    registerFontFamily("Serif", normal="Serif", bold="Serif-Bold", italic="Serif-Italic", boldItalic="Serif-Bold")
    fr, fb, fi = "Serif", "Serif-Bold", "Serif-Italic"

GREEN = colors.HexColor("#2F5A1E"); BROWN = colors.HexColor("#5B3A1A"); GOLD = colors.HexColor("#8A6A2A")
ss = getSampleStyleSheet()
TITLE = ParagraphStyle("TI", parent=ss["Title"], fontName=fb, fontSize=26, leading=31, textColor=GREEN, alignment=TA_CENTER)
SUB = ParagraphStyle("SU", parent=ss["Normal"], fontName=fi, fontSize=12, leading=16, textColor=BROWN, alignment=TA_CENTER)
PART = ParagraphStyle("PA", parent=ss["Heading1"], fontName=fb, fontSize=18, leading=22, textColor=GREEN, spaceBefore=6, spaceAfter=8)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName=fb, fontSize=13, leading=16, textColor=BROWN, spaceBefore=10, spaceAfter=4)
BODY = ParagraphStyle("B", parent=ss["BodyText"], fontName=fr, fontSize=10.5, leading=15, spaceAfter=6, alignment=TA_JUSTIFY)
QUOTE = ParagraphStyle("Q", parent=BODY, fontName=fi, textColor=colors.HexColor("#444444"), leftIndent=18, rightIndent=18)
NOTE = ParagraphStyle("N", parent=BODY, fontSize=9, leading=12, textColor=colors.HexColor("#666666"))
CELL = ParagraphStyle("C", parent=BODY, fontSize=8.6, leading=11.2, spaceAfter=0, alignment=0)
BUL = ParagraphStyle("BU", parent=BODY, leftIndent=14, bulletIndent=4)

def P(t, s=BODY): return Paragraph(t, s)
def B(items): return [Paragraph(i, BUL, bulletText="•") for i in items]
def tbl(rows, widths, head=True):
    data = [[c if not isinstance(c, str) else P(c, CELL) for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#A89878")), ("VALIGN", (0, 0), (-1, -1), "TOP")]
    if head: st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6DCC8")))
    t.setStyle(TableStyle(st)); return t

FAN = "<font color='#9A4A1A'><b>[fan]</b></font>"
S = []

from reportlab.platypus import KeepTogether
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Circle
BOX = ParagraphStyle("BOX", parent=BODY, fontSize=9.8, leading=13.5)
BOXT = ParagraphStyle("BOXT", parent=BODY, fontName=fb, fontSize=10, textColor=BROWN, spaceAfter=2)
def pov(name, text):
    t = Table([[P(("Le point de vue d'" if name[:1] in "AEIOUYÂÉÈÊÎÔÛ" else "Le point de vue de ")+name, BOXT)], [P(text, BOX)]], colWidths=[16.4*cm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F4EEDF")),
                           ("BOX", (0, 0), (-1, -1), 0.8, GOLD), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    return KeepTogether([Spacer(1, 4), t, Spacer(1, 6)])

def world_map():
    import sys
    sys.path.insert(0, "/home/claude/build")
    import geo_render
    return geo_render.to_drawing(470, fr, fb, fi)

def dims_table():
    return tbl([
        ["Dimension", "Ce qu'on y trouve", "Chapitres"],
        ["Externam", "Le royaume des morts de Thanatena ; le Hall des Valeureux ; le Reliquaire", "VIII, XVI, XXVIII"],
        ["Ecaflipus", "Le repaire de Dardondakal", "VIII"],
        ["Éther", "La pyramide de Prosperus et le Vide", "XIII"],
        ["Destin du Monde", "Le sanctuaire des Nordes et le Feu primordial", "XIV"],
        ["Wukin et Wukang", "Les royaumes d'encre et de papier du dragon de Pandala", "XV, XXVIII"],
        ["Plan astral et Songes Infinis", "Le Rêve du Dragon de Draconiros ; l'Imaginarium de Belladone", "XVI, XXVIII"],
        ["Cauchemar des Ravageurs", "Le domaine d'Helzbeth et la naissance des Cavaliers", "XVI"],
        ["Royaumes des Cavaliers", "Blessure de Guerre, Désert de Misère, Royaume corrompu, Galère de Servitude", "XVI"],
        ["Sanctuaire du dernier espoir", "L'îlot du futur où se réunit le conseil du Dernier Espoir", "XXIV"],
        ["Mer de poussière et Akeranzu", "La route des âmes ; l'océan gris où erre Allisterine", "XXV, XXVII"],
        ["Sylve céleste", "Le jardin d'Eniripsa et de Sadida où renaît le Sylvestre", "XXIX"],
    ], [4*cm, 9.6*cm, 3.4*cm])

# ---------------- Couverture ----------------
S += [Spacer(1, 4*cm), P("Le chemin du Dofus Sylvestre", TITLE), Spacer(1, 0.4*cm),
      P("L'histoire du Monde des Douze, des premiers dragons jusqu'au petit pin d'Albuera", SUB), Spacer(1, 1.5*cm)]
S.append(P("Ce lore raconte uniquement le lore. Il est organisé en six parties, qui suivent l'ordre de l'histoire du monde, et non l'ordre dans lequel on fait les quêtes. "
           "Les éléments officiels (quêtes, récits d'Ankama) sont présentés sans marque. Les éléments qui viennent de wikis ou "
           f"de chronologies de fans sont signalés par {FAN}.", NOTE))
S.append(Spacer(1, 1*cm))
S.append(PageBreak())
S.append(P("<b>Sommaire</b>", H2))
SOM = ParagraphStyle("SOM", parent=CELL, fontSize=8.4, leading=10.6)
_items = ["<b>Première partie — Aux origines</b>",
    "&nbsp;&nbsp;&nbsp;I. Aux origines : les dragons et les Dofus",
    "&nbsp;&nbsp;&nbsp;II. Prysmaradoth, Incarnam et Externam",
    "&nbsp;&nbsp;&nbsp;III. Les dragons d'Osamodas : feu blanc et feu noir",
    "&nbsp;&nbsp;&nbsp;IV. Spiritia et la lignée des dragons élémentaires",
    "&nbsp;&nbsp;&nbsp;V. La famille démoniaque",
    "&nbsp;&nbsp;&nbsp;VI. Les dieux dans le récit",
    "&nbsp;&nbsp;&nbsp;VII. Thanatena et Externam",
    "<b>Deuxième partie — La quête des Dofus</b>",
    "&nbsp;&nbsp;&nbsp;VIII. Les six Dofus primordiaux et leurs gardiens",
    "&nbsp;&nbsp;&nbsp;IX. Hell Mina et le mal sous le tumulus",
    "&nbsp;&nbsp;&nbsp;X. Goultard, Médoroziam et le Dark Vlad",
    "&nbsp;&nbsp;&nbsp;XI. Les sorcières de Goultard",
    "&nbsp;&nbsp;&nbsp;XII. Le Maître Corbac, ancien Trépasseur",
    "&nbsp;&nbsp;&nbsp;XIII. Quatre sur six : l'Éther et l'Ombre",
    "&nbsp;&nbsp;&nbsp;XIV. Six sur six : les Nordes et le Feu primordial",
    "&nbsp;&nbsp;&nbsp;XV. Pandala : les dragons d'encre et de papier",
    "<b>Troisième partie — L'Éliocalypse</b>",
    "&nbsp;&nbsp;&nbsp;XVI. L'Éliocalypse : le cauchemar du Dieu mort",
    "&nbsp;&nbsp;&nbsp;XVII. Les quatre Cavaliers, fiche comparée",
    "&nbsp;&nbsp;&nbsp;XVIII. Le Néant et les Fléaux",
    "&nbsp;&nbsp;&nbsp;XIX. La pierre tourmentée, Entropix et les Ravageurs",
    "&nbsp;&nbsp;&nbsp;XX. Les Veilleurs, les Voyageurs et la Fratrie des Oubliés",
    "&nbsp;&nbsp;&nbsp;XXI. Le Mage Ax et l'Arbre des vagabonds",
    "&nbsp;&nbsp;&nbsp;XXII. Kabahal et le Dofus du Cauchemar",
    "&nbsp;&nbsp;&nbsp;XXIII. Helzbeth et le héros, une vieille histoire",
    "&nbsp;&nbsp;&nbsp;XXIV. Le conseil du Dernier Espoir",
    "<b>Quatrième partie — Le Prologue : le Dieu mort et la Reine cornue</b>",
    "&nbsp;&nbsp;&nbsp;XXV. Qui est le héros ? Le Dieu mort",
    "&nbsp;&nbsp;&nbsp;XXVI. L'ambre de Terrakourial et le Prologue",
    "&nbsp;&nbsp;&nbsp;XXVII. L'Akeranzu et les passages entre les mondes",
    "<b>Cinquième partie — Valonia et le Dofus Sylvestre</b>",
    "&nbsp;&nbsp;&nbsp;XXVIII. Valonia : la lance, le roi et l'arbre",
    "&nbsp;&nbsp;&nbsp;XXIX. Silvosse et la naissance du Sylvestre",
    "<b>Sixième partie — Portraits et repères</b>",
    "&nbsp;&nbsp;&nbsp;XXX. Rathrosk, le dragon paradoxal",
    "&nbsp;&nbsp;&nbsp;XXXI. Aure, la phénix et le fils de la Mort",
    "&nbsp;&nbsp;&nbsp;XXXII. Les fils rouges",
    "&nbsp;&nbsp;&nbsp;XXXIII. Galerie des personnages",
    "&nbsp;&nbsp;&nbsp;XXXIV. La frise du Krosmoz",
    "&nbsp;&nbsp;&nbsp;XXXV. Chronologie interne",
    "&nbsp;&nbsp;&nbsp;XXXVI. Lexique",
    "&nbsp;&nbsp;&nbsp;XXXVII. Glossaire illustré des lieux",
    "&nbsp;&nbsp;&nbsp;XXXVIII. Ce que le jeu laisse en suspens",
    "&nbsp;&nbsp;&nbsp;XXXIX. De Dofus à Wakfu et Waven",
    "&nbsp;&nbsp;&nbsp;XL. Canon et sources de fans",
    "&nbsp;&nbsp;&nbsp;XLI. Index des noms"]
_half = (len(_items) + 1) // 2
_rows = [[P(_items[i], SOM), P(_items[i + _half], SOM) if i + _half < len(_items) else ""] for i in range(_half)]
_t = Table(_rows, colWidths=[8.3*cm, 8.3*cm])
_t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 0.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 0.5)]))
S.append(_t)
S.append(PageBreak())

# ---------------- PARTIE 1 ----------------
S.append(Spacer(1, 6*cm))
S.append(P("Première partie", SUB))
S.append(P("Aux origines", TITLE))
S.append(PageBreak())
# ---------------- I (ancien I) ----------------
S.append(P("I. Aux origines : les dragons et les Dofus", PART))
S.append(P("Le Krosmoz et les dragons divins", H2))
S.append(P("Au commencement, la rencontre de deux énergies contraires, le Wakfu et la Stasis, engendre l'univers : le Krosmoz. "
           "Osamodas découvre ce qui deviendra le Monde des Douze, entouré de ses trois dragons : Ouronigride le noir, "
           "Hélioboros le blanc et Spiritia, le dragon multicolore surnommé « le Chatoyant ». Hélioboros et Ouronigride forment "
           "une masse d'énergie, et Spiritia achève la création du monde."))
S.append(P("De cette énergie naissent dix dragons. Les dragons blancs, guidés par Hélioboros, comptent Dardondakal le Sage. "
           "Les dragons noirs, attisés par Ouronigride, comptent Grougalorasalar le Fuligineux et « Celui dont on tait le nom ». "
           "Spiritia donne naissance aux quatre dragons élémentaires : Aerafal (l'Air), Aguabrial (l'Eau), Ignemikhal (le Feu) "
           "et Terrakourial (la Terre)."))
S.append(P("Les poupées de Sadida et la naissance des Dofus", H2))
S.append(P("« Dofus » signifie « œuf de dragon » dans la langue des dragons. Un dragon pond lorsqu'il ressent de l'amour, et la "
           "coutume veut qu'il offre son œuf à l'être aimé. Pour faire naître ces œufs, le dieu Sadida façonne une dizaine de "
           "poupées destinées à séduire les colosses. Seules six réussissent : six Dofus voient le jour. Leur pulsation répand "
           "l'Harmonie sur le monde et met fin à l'Âge primitif."))
S.append(P("« Les DOFUS émettent des pulsations et diffusent l'harmonie sur le Monde. » — Six Dofus, Fragments retrouvés, tome V", QUOTE))
S.append(P("Le piège de Djaul et le dragon Bolgrot", H2))
S.append(P("Le dieu démon Djaul veut s'emparer d'un Dofus. Il façonne une femme avec de l'eau de pluie pour tromper Aguabrial et "
           "lui voler son œuf. Le plan est découvert, mais de ce Dofus naît un dragon : Bolgrot. Bien plus tard, Bolgrot se lie "
           "d'amitié avec un jeune paysan iop, Rykke Errel. Quand Rykke lui présente la chanteuse Helséphine, le dragon devient fou "
           "d'amour, la tue et ravage tout sur son passage. Rykke le combat, le terrasse, et meurt de ses blessures. Dans les "
           "entrailles du dragon, les sages d'Amakna découvrent six œufs aux couleurs étranges : les Dofus primordiaux."))

S.append(PageBreak())
S.append(P("L'arbre des dragons et des Dofus", H2))
S.append(P(f"{FAN} Selon le wiki de fans, les premiers dragons seraient les enfants du Grand Dragon, divinité associée au Feu "
           "Noir, qui créa le Krosmoz avec la Grande Déesse Eliatrope. Parmi ses enfants figurent Thanatena, la Mort, et "
           "Prysmaradoth ; Rathrosk est le fils de Thanatena, Draconiros celui de Prysmaradoth.", NOTE))
S.append(tbl([
    ["Dragon", "Lignée", "Dofus", "Gardien(s) dans le récit"],
    ["Aerafal", "Élémentaire (Air), fils de Spiritia", "Émeraude", "Dark Vlad (Gúltar), qui l'aurait volé aux Shushus de Rushu"],
    ["Ignemikhal", "Élémentaire (Feu)", "Pourpre", "Le Minotot, dans le labyrinthe du Minotoror"],
    ["Aguabrial", "Élémentaire (Eau)", "Turquoise", "Le Dragon Cochon et le Chêne Mou, puis Aguabrial lui-même"],
    ["Terrakourial", "Élémentaire (Terre)", "Ocre", "Otomaï l'alchimiste"],
    ["Dardondakal le Sage", "Dragon blanc, issu d'Hélioboros", "Ivoire", "Jahash autrefois ; l'esprit de Dardondakal"],
    ["Grougalorasalar le Fuligineux", "Dragon noir, issu d'Ouronigride", "Ébène", "Julith autrefois ; Grougalorasalar"],
    ["Imagiro et Orukam (Imagirorukam)", "Dragons de papier et d'encre de Pandala", "Dorigami, Domakuro, Tacheté", "La famille Lenald (Dorigami)"],
    ["Rathrosk", "Petit-fils du Grand Dragon, fils de Thanatena", "Argenté, Argenté Scintillant", "Créé pour ramener la phénix Aure à la vie"],
    ["Draconiros", "Fils de Prysmaradoth, Maître des rêves", "Un Dofus où il se repose", "Enchaîné un temps par Servitude"],
    ["Bolgrot", "Né du Dofus volé d'Aguabrial", "—", "A englouti les six Dofus primordiaux"],
], [3.6*cm, 4.2*cm, 2.6*cm, 6.6*cm]))
S.append(Spacer(1, 10))
S.append(KeepTogether([P("Carte des lieux de l'histoire", H2), world_map()]))
S.append(PageBreak())
S.append(P("Les autres plans du Krosmoz", H2))
S.append(dims_table())
S.append(PageBreak())

# ---------------- II (ancien XXIX) Prysmaradoth ----------------
S.append(P("II. Prysmaradoth, Incarnam et Externam", PART))
S.append(P("Le dragon qui porte un monde", H2))
S.append(P(FAN + " " + "Selon les sites de fans, Prysmaradoth est un ancien dragon arc-en-ciel, fils du Grand Dragon, qui porte Incarnam sur son dos. Il serait le frère de Thanatena et le père de Spiritia ; c'est aussi de lui que proviennent les écailles de la sagesse, de la férocité, de l'endurance et du courage. Une nuit, les démons de la Shukrute tentèrent d'envahir l'archipel céleste ; avec l'aide de la déesse Sacrieur, il hérissa son échine de rochers tranchants et les chassa."))
S.append(P("Deux pôles du cycle des âmes", H2))
S.append(P(FAN + " " + "Les fans lisent le frère et la sœur comme deux pôles complémentaires : Incarnam, sur le dos de Prysmaradoth, accompagne l'arrivée des âmes dans l'existence ; Externam, sous l'autorité de Thanatena, accueille celles qui la quittent. Un pacte avec les Nordes, les tisseuses du destin, a permis à Thanatena de rester auprès de son frère : il lie ainsi la naissance et la mort."))
S.append(P("Incarnam, là où tout commence", H2))
S.append(P("Dans le jeu, tout héros commence sa vie sur Incarnam, une île qui flotte dans le ciel au-dessus d'Astrub. Ses premiers pas se font au Temple céleste, auprès de Ganymède. Avant de le laisser partir, celui-ci lui fait découvrir les statues des six Dofus primordiaux et la carte du Monde des Douze (quête « Réponses à tout »)."))
S.append(P("Au village, la bibliothécaire Fécaline la Sage explique que les Dofus gardent l'harmonie du Monde des Douze. Elle envoie le héros rencontrer des aventuriers qui les ont cherchés avant lui. Lykhen a failli réunir les six, puis y a renoncé : les rassembler aurait causé l'apocalypse. Oskar Khas, un ancien voleur, est mort en voulant prendre le Dofus Émeraude et n'est plus qu'un fantôme (quête « Espoirs et tragédies »)."))
S.append(P("Quand le héros est prêt, Fécaline l'envoie chez Maître Anemo, le gardien du portail. Le héros le franchit et arrive au Temple des Douze, à Astrub, où l'Envoyée des Douze l'accueille : il a quitté Incarnam pour de bon (quête « Destination Astrub »)."))
S.append(P(FAN + " " + "Selon les sites de fans, le village d'Incarnam est dirigé par la maire Ternette Nhin, chargée d'accueillir les nouvelles âmes. Une milice, les Kerubims, fondée par Kerubim Crépin, protège l'île des invasions de Shushus, des monstres et des bandits."))
S.append(P("Le talisman de Prysmaradoth", H2))
S.append(P("Le dragon revient dans la quête du Dofus Émeraude. Mériana reconstitue le talisman de Prysmaradoth à partir de ses écailles : en le portant, le héros devient un reflet du dragon et reçoit le courage, l'endurance et la férocité nécessaires pour affronter le Dark Vlad."))
S.append(P("Trois de ces écailles sont aux mains des bandits de Cania, Nomekop, Edasse et Eratz, que le héros doit vaincre (quête « Les bandits de Cania »). Pour fixer le pouvoir du dragon, il lui faut encore un pendentif en obsidienne, une fleur des Tourmentés et une bague enchantée du Meulou, qui permet de contrôler la transformation (quête « Draconanthropie »)."))
S.append(P("La traque ramène le héros là où il a commencé. Sur Incarnam, une mystérieuse inconnue lui demande qui a créé le Dofus Émeraude. Il répond Aerafal, et elle lui offre la quatrième écaille, celle de la sagesse. À la pointe de la Queue du Dragon, il affronte le Dark Vlad sous la forme d'un dragon. Le combat fini, Goultard apparaît : le Dark Vlad, c'était lui. Il remet le Dofus au héros pour l'avoir libéré de son double maléfique (quête « Ultime réminiscence », voir chapitre X)."))
S.append(PageBreak())

# ---------------- III (ancien XXXVI) Feu blanc / feu noir ----------------
S.append(P("III. Les dragons d'Osamodas : feu blanc et feu noir", PART))
S.append(P("Le jeu raconte la naissance du monde dans les « Fragments retrouvés », des livres que l'on peut lire en jeu. Osamodas se promenait avec ses trois dragons : Hélioboros, dragon du Feu blanc, Ouronigride, dragon du Feu noir, et Spiritia le Chatoyant. Ouronigride, le dragon noir à l'œil unique, happe des filaments du panache d'Hélioboros. Furieux, le Blanc le charge, et leur poursuite autour d'une roche inerte la chauffe jusqu'au magma : le monde est né."))
S.append(P("Il faut encore lui trouver un nom. Les dieux se disputent : Osamodas propose « Osamodia », et Sram un nom fait des initiales des dix dieux. Ce sera le Monde des Dix. Les dieux se rangent ensuite derrière les dragons pour leurs disciples : ceux d'Ouronigride serviront la magie noire, ceux d'Hélioboros la magie blanche, et Spiritia doit unir leurs vœux."))
S.append(tbl([
    ["Lignée", "Premiers fils", "Dans ce lore"],
    ["Feu blanc (Hélioboros)", "Gresgaoulian, Croulaklakoss, Dardondakal ; lignée associée à la magie blanche et à la vertu", "Dardondakal, gardien du Dofus Ivoire (VIII)"],
    ["Feu noir (Ouronigride)", "Gargoylone, « Celui dont on tait le nom » ; Grougalorasalar autrefois rangé ici", "Grougalorasalar, Dofus Ébène (VIII)"],
    ["Élémentaire (Spiritia)", "Aerafal, Aguabrial, Ignemikhal, Terrakourial", "Quatre Dofus primordiaux (VIII, IV)"],
], [3.6*cm, 8.2*cm, 5.2*cm]))
S.append(P("Les vieilles âmes", H2))
S.append(P("Dans le livre « Le Temps des Dragons », les souffles noir et blanc portent six vieilles âmes. Dardondakal, le Sage, s'incarne dans la première lumière du matin, pour la neuvième fois de son existence céleste. Croulaklakoss et Gresgaoulian naissent au-dessus de la mer. Côté noir, Grougalorasalar partage les éléments entre les trois âmes noires. L'une d'elles, destinée aux eaux noires, désobéit et part chercher un être à dévorer."))
S.append(P("Les deux lignées finissent par s'affronter. Selon « La Légende de Crocoburio », Croulaklakoss surveillait Grougalorasalar depuis des millénaires. Quand le dragon noir attaque Bonta avec son fils Crocoburio, Croulaklakoss en profite : il tue Crocoburio sous les yeux de son père."))
S.append(P("Chaque feu a aussi ses héritiers. Hélioboros protège l'Ordre du Cœur Vaillant, qu'il baptise lui-même, et donne la foudre blanche au centaure Ménalt (livre « L'Avènement d'Hyrkul »). Plus tard, Hyrkul détourne le feu d'Ouronigride en un dragon de foudre noire (livre « L'Aurore Pourpre »)."))
S.append(P("Le Feu noir a même laissé sa trace sur Frigost. Un guide de l'île raconte qu'Ouronigride vint pleurer au nord, « ou se moucher, les témoignages sont vagues » : de là viendraient les geysers et les Larmes d'Ouronigride."))
S.append(P(FAN + " " + "Selon les fans, Gresgaoulian, épris de l'Ecaflip Calypso, aurait lui aussi créé un Dofus, blanc, avant de le fossiliser sous terre après une attaque d'Ush Galesh."))
S.append(P("Grougalorasalar, entre deux lignées", H2))
S.append(P(FAN + " " + "Les anciens récits faisaient de Grougalorasalar un fils direct d'Ouronigride ; les wikis récents notent qu'il est désormais compté parmi les six dragons primordiaux, et que la lecture ancienne doit être nuancée. C'est l'une des nombreuses retouches du lore au fil des années."))
S.append(P("Celui dont on tait le nom", H2))
S.append(P(FAN + " " + "Selon les wikis de fans, « Celui dont on tait le nom » est l'un des premiers fils d'Ouronigride, dragon du Feu noir. Le jeu n'en dit pas davantage.", NOTE))
S.append(PageBreak())

# ---------------- IV (ancien XXXII) Spiritia ----------------
S.append(P("IV. Spiritia et la lignée des dragons élémentaires", PART))
S.append(P("Quatre des six dragons des Dofus primordiaux, Aerafal, Aguabrial, Ignemikhal et Terrakourial, viennent d'un même dragon : Spiritia. Les sources ne s'accordent pourtant pas sur sa place dans l'arbre des dragons."))
S.append(P("Le dragon d'Osamodas", H2))
S.append(P("Le jeu raconte ses origines dans les « Fragments retrouvés », des livres que l'on peut lire en jeu. Spiritia est l'un des trois dragons du dieu Osamodas, avec Ouronigride le Noir et Hélioboros le Blanc. Pendant que les deux autres se poursuivent, Spiritia siffle sur l'épaule du dieu. D'une pichenette, Osamodas l'envoie se lover autour de l'astre en fusion, pour le protéger."))
S.append(P("Plus tard, pendant le chant des dragons blanc et noir, Spiritia insuffle la couleur au monde. L'eau, le feu, la terre et l'air quittent le noir et blanc, et chacun prend la couleur d'un gardien : Aguabrial bleu comme l'eau, Ignemikhal écarlate comme le feu, Terrakourial vert et ocre comme la terre, et Aerafal transparent comme l'air (livre « Le Temps des Dragons »)."))
S.append(P("Les élémentaires et leurs Dofus", H2))
S.append(P("Les jeunes dragons ne pondent pas tout de suite. Dans le livre « Le Temps des Dofus », Sram et Enutrof font fabriquer par Sadida dix poupées pour rendre les dragons amoureux. Six d'entre eux sont séduits, et chacun pond un Dofus primordial. Terrakourial crée le sien pour la poupée Maminala, qui avait gagné son cœur."))
S.append(P("Spiritia reste liée à ses enfants. Dans la quête « Les raisons de la colère », le héros recueille le Souffle de Spiritia sur une flamme du temple Osamodas. L'objet la décrit comme une créature aux écailles multicolores, considérée comme la mère des quatre dragons élémentaires. Il sert à apaiser la colère de Terrakourial, dans son rêve."))
S.append(P("La fille de Prysmaradoth ?", H2))
S.append(P(FAN + " " + "Une autre tradition fait de Spiritia l'enfant de Prysmaradoth, le dragon arc-en-ciel qui porte Incarnam. Elle s'appuie sur un détail : dans le livre-jeu « La Pyramide ocre », Prosperus Elementor appelle Terrakourial le petit-fils de Prysmaradoth. Le wiki anglais note que cela supposerait des générations intermédiaires entre le Grand Dragon et les dragons d'Osamodas, sans que leur lien exact soit établi."))
S.append(P(FAN + " " + "Les fiches de fans récentes vont plus loin : Spiritia n'y est plus la mère des élémentaires, présentés comme des fils du Grand Dragon, et elle devient la demi-sœur de Draconiros, le Maître des rêves. Le jeu, lui, garde l'image de la mère."))
S.append(tbl([
    ["Génération", "Dragons", "Dans ce lore"],
    ["1", "Le Grand Dragon (avec la Grande Déesse)", "I"],
    ["2", "Prysmaradoth, Thanatena", "VII, II"],
    ["3", "Spiritia (si elle est bien fille de Prysmaradoth), Rathrosk, Draconiros", "XXX, II, IV"],
    ["4", "Aerafal, Aguabrial, Ignemikhal, Terrakourial", "VIII, XXVI"],
], [2.6*cm, 9.6*cm, 4.8*cm]))
S.append(PageBreak())

# ---------------- V (ancien XVI) Famille démoniaque ----------------
def demon_tree():
    W, H = 470, 176
    d = Drawing(W, H)
    def box(x, y, w, name, sub, fill="#EADFC6"):
        d.add(Rect(x, y, w, 40, rx=6, ry=6, fillColor=colors.HexColor(fill), strokeColor=colors.HexColor("#8A7A5A"), strokeWidth=0.6))
        d.add(String(x + w/2, y + 25, name, fontName=fb, fontSize=8.5, textAnchor="middle", fillColor=BROWN))
        d.add(String(x + w/2, y + 10, sub, fontName=fi, fontSize=6.8, textAnchor="middle", fillColor=colors.HexColor("#444444")))
    box(150, 136, 170, "Les dix démons primordiaux", "premières âmes incarnées, avec les dix Dieux", "#E3D2B0")
    d.add(Line(235, 136, 235, 122, strokeColor=GOLD)); d.add(Line(43, 122, 427, 122, strokeColor=GOLD))
    xs = [(0, "Rushu", "tue sa fratrie", "#E7C3B8"), (96, "Helzbeth", "Mère des Ravageurs", "#EADFC6"),
          (192, "Reine cornue", "scellée dans l'ambre", "#EADFC6"), (288, "Médoroziam", "seul à fuir", "#EADFC6"),
          (384, "Autres", "Rasha, Nihile…", "#EFEADF")]
    for x, n, sub, f in xs:
        d.add(Line(x + 43, 122, x + 43, 110, strokeColor=GOLD)); box(x, 70, 86, n, sub, f)
    d.add(Line(43, 70, 43, 48, strokeColor=colors.HexColor("#9A4A1A"))); box(0, 8, 86, "Djaul", "bras droit de Rushu", "#F1E3DC")
    d.add(Line(235, 70, 235, 48, strokeColor=GOLD)); box(192, 8, 86, "Terrakourial", "dragon, son geôlier", "#DCE8D4")
    d.add(String(W - 4, 24, "Arbre simplifié, d'après les wikis de fans", fontName=fi, fontSize=6.5, textAnchor="end", fillColor=colors.HexColor("#555555")))
    return d

S.append(P("V. La famille démoniaque", PART))
S.append(P("Trois figures de ce lore, Helzbeth, la Reine cornue et Médoroziam, appartiennent à une même fratrie : celle de Rushu, le seigneur des démons. Le jeu le dit lui-même : Terrakourial met en garde le héros contre Médoroziam, qui verra mal qu'on ait empêché la libération de sa sœur, la Reine cornue."))
S.append(demon_tree())
S.append(P("Le fratricide de Rushu", H2))
S.append(P("Helzbeth le dit au héros : « mon cher frère » a éradiqué sa famille, et le tour de Rushu viendra. Elle rappelle aussi que les âmes infernales peuvent se réincarner, et qu'elle existait bien avant l'Horloge de Xélor."))
S.append(P(FAN + " " + "Selon les wikis de fans, dix démons s'incarnèrent dans le Krosmoz en même temps que les dix premiers Dieux. Quand les Dieux s'installèrent dans l'Ingloriom, ils laissèrent aux démons le plan inférieur, la Shukrute. Lassé de partager la vedette, Rushu élimina ses frères et sœurs et devint le seul roi des démons ; c'est pourquoi sa puissance rivalise avec celle des Dieux."))
S.append(P("Ce que deviennent les sœurs", H2))
S.extend(B([
    "Helzbeth finit en Externam, puis, devenue la Mère des Ravageurs, donne naissance aux Cavaliers de l'Éliocalypse dans son Cauchemar. Elle propose même au héros de réunir leurs deux consciences dans un seul corps pour se réincarner. Draconiros la condamne à un sommeil sans rêve : « Dors, Helzbeth. »",
    "La Reine cornue finit elle aussi en Externam quand Rushu se débarrasse de sa famille, puis se réincarne dans le Monde des Dix avant l'Horloge, comme le confirme Draconiros. Sa vie avec Terrakourial et sa prison d'ambre font l'objet du chapitre XXVI.",
]))
S.append(P("La Reine cornue a même ses fidèles : la secte du Haut-Sectateur Ouilbur la vénère sous le nom de Shushub-Niggrath. Selon Crâ, Terrakourial avait promis de l'épargner tant qu'elle restait dans la forêt. La Main Grise l'a marquée, et cette réincarnation était sa dernière : Terrakourial l'accueille alors dans son rêve pour lui éviter le Néant."))
S.append(P("Médoroziam", H2))
S.append(P("À Grobe, le héros croise une Rage de Médoroziam : « Mon cher frère t'a devancé, je suis déjà mort. » Le démon dit s'être emparé du corps « du barbare », juge que le héros n'est pas à son goût, et l'envoie vers « l'une de mes sœurs », la Mère des Ravageurs (quête « Au détour d'un rêve perdu »)."))
S.append(P(FAN + " " + "Pour les fans, ce barbare est Goultard (chapitre X). Selon une fiche de fans, Médoroziam finit dévoré par Bilby, le familier en gelée de Goultard, en voulant revenir dans son corps."))
S.append(P("Rushu et le Monde des Douze", H2))
S.append(P("Les livres du jeu racontent le reste. Dans « L'Horloge Divine de Xélor », Rushu, privé de sa part de temps, griffe les gemmes de l'horloge et y glisse des larves noires, jusqu'à imposer un douzième mois, confié à son fidèle Djaul. Dans « Naissance de Bolgrot », il indique à Djaul le chemin de l'antre d'Aguabrial pour trouver son Dofus. Et selon « L'Aurore Pourpre », Djaul et Rushu construisent Brâkmar en une nuit."))
S.append(pov("Médoroziam", "Frère de la Reine cornue, il a toutes les raisons d'en vouloir au héros qui a renouvelé le sceau, même s'il se dit déjà mort."))
S.append(PageBreak())

# ---------------- VI (ancien XVIII) Dieux ----------------
S.append(P("VI. Les dieux dans le récit", PART))
S.append(P("Les Douze ne sont pas de simples décors : plusieurs agissent, souvent en coulisses, et leurs choix pèsent sur l'histoire "
           "du Sylvestre."))
S.append(tbl([
    ["Divinité", "Ce qu'elle fait dans le récit", "Chap."],
    ["Crâ", "Traque la Reine cornue avec Rathrosk ; l'épargne par promesse à Terrakourial ; affronte Kalisthe au tir.", "XIII, XXVI"],
    ["Sram", "Aide la Reine cornue à échapper à sa sentence pendant des siècles, puis la trahit ; selon les récits des origines, convoite les Dofus avec Enutrof.", "I, XXVI"],
    ["Xélor", "Veut que la boîte à douze faces soit fabriquée ; possède Pandora pour effacer la mémoire de Servitude ; dirige Septange et les Veilleurs.", "XIV, XVI"],
    ["Sadida", "Crée les poupées et s'inquiète, avec Rathrosk, des grands arbres menacés par la Corruption.", "I, XVI"],
    ["Eniripsa", "Veille avec Sadida sur la Sylve céleste où renaît le Sylvestre.", "XXIX"],
    ["Enutrof", "Aimé de Barda Yaga ; dissout la confrérie des Enutrofors qui traque Aure.", "XXXI"],
    ["Osamodas", "Envoie les dragons dans le monde, ce qui rend les Dofus possibles.", "I"],
    ["Thanatena", "Reine d'Externam, mère de Rathrosk ; refuse de devenir le cinquième Cavalier.", "XVI, XXX"],
    ["Rushu", "Démon rival des Dieux ; ajoute le mois de Djaul ; guide Djaul vers les Dofus.", "I, V"],
], [2.6*cm, 12*cm, 2.4*cm]))
S.append(P("Ce que ce tableau révèle", H2))
S.append(P("Les dieux ne sont ni bons ni mauvais en bloc. Crâ fait passer une promesse avant une sentence ; Sram protège puis trahit ; "
           "Xélor veut qu'un objet capable d'asservir ses pairs soit fabriqué, puis efface les mémoires pour le protéger. Le héros n'agit jamais "
           "« au nom des dieux » : il compose avec eux, comme Rathrosk a fini par le faire."))
S.append(PageBreak())

# ---------------- VII (ancien XXI) Thanatena ----------------
S.append(P("VII. Thanatena et Externam", PART))
S.append(P("La Mort traverse tout ce lore : mère de Rathrosk, juge de la Reine cornue, reine du Hall des Valeureux, convoitée par les Cavaliers. Ce chapitre rassemble ce que l'on sait d'elle."))
S.append(P("La création d'Externam", H2))
S.append(P("Rathrosk le raconte au héros : sa mère est très mystérieuse, même pour lui. Elle a créé l'Externam à la demande des Nordes, qui en échange lui ont permis de ne pas quitter son frère Prysmaradoth. Elle a été la première à lier le fil de son destin à leur tapisserie."))
S.append(P(FAN + " " + "Selon les sites de fans, Thanatena est la fille du Grand Dragon. Externam accueillerait les âmes qui ont achevé leur cycle de réincarnation, et sa reine pourrait autoriser des réincarnations exceptionnelles."))
S.append(P("Sur place, les morts eux-mêmes ne savent pas trop qui elle est. Un Mâne nostalgique rapporte toutes sortes de rumeurs : une magicienne au service de la Mort, une déesse bannie d'Ingloriom, un dragon très ancien, la dernière survivante d'un peuple, ou une simple illusion."))
S.append(P("Le royaume des morts", H2))
S.append(P("Le livre « Souvenirs d'entre les mondes » décrit un royaume sans couleurs : la Mer de Poussière, l'Archipel des Ravageurs, les Dents du Krokmor, des galères démoniaques et des léviathans, la Nécropole, la Citadelle, le Pont des Derniers Soupirs et les Marches Funèbres. Le Feu Noir le menace."))
S.append(P("La reine intervient rarement. Scribes, huissiers, magistrats, Trépasseurs et Faucheurs la servent, et ce sont les Archontes qui rendent les verdicts. Qui demande audience doit offrir une relique : dans la quête du Dofus Ivoire, le héros fracasse pour cela un coffret d'Enutrosor."))
S.append(P("Les passeurs d'âmes", H2))
S.append(P(FAN + " " + "Selon les fans, Itspi est d'abord chargé de guider les morts ; après plusieurs abus, il doit fuir la colère de la reine."))
S.append(P("Le jeu présente Itspi comme une « créature d'Externam ». Dans le livre « La Reine, le peintre et la princesse », la Reine Écarlate Éphèdre pactise avec lui : elle lui fournit des âmes par des massacres, et de ce pacte naît Cire Momore, le gardien qui ne meurt pas."))
S.append(P("Les Trépasseurs guident aussi les âmes. Le Maître Corbac en fut un, Maisial le confirme : c'est à cette époque qu'il écrivit l'Opuscule du Crépuscule, dont il ne se souvient plus (voir chapitre XII)."))
S.append(P("Les Valkyrs guident les héros tombés au combat vers le Hall des Valeureux. Autrefois, par la grâce du dieu Iop, des vivants pouvaient y entrer pour combattre le champion de leur choix ; les dieux ont depuis abandonné le lieu. Une Valkyr rétablit cette faveur pour que le héros affronte le Chevalier de l'Automne (quête « Voyage au bout de l'Externam »)."))
S.append(P(FAN + " " + "La première Valkyr, Sigrun, aurait reçu la lance Heimër ; après une vision de l'Éliocalypse, elle l'aurait projetée sur Valonia, brisant l'île et donnant naissance aux Forgelances (voir chapitre XXVIII)."))
S.append(P("La Mort et ses lois", H2))
S.append(P("Les lois de Thanatena expliquent plusieurs destins du lore. La Reine cornue a été condamnée pour en avoir enfreint la plupart. Sigrid, le chevalier de l'Automne, a refusé la réincarnation pour garder ses souvenirs. Et l'âme qui a fini son cycle part dans le Néant : c'est pourquoi Terrakourial refuse de libérer la Reine cornue, et lui offre son rêve à la place (voir chapitre XXVI)."))
S.append(P("La reine n'épargne pas non plus son fils. Selon Karon, la Faucheuse a très mal vu le zèle de Rathrosk contre le peuple d'Arthodan, qui sortait beaucoup d'âmes du cycle."))
S.append(P("Les deux visages de la Mort", H2))
S.append(P("La Mort a deux visages : la souveraine du Pays Gris et la Grande Faucheuse. Thanatena le dit elle-même : « Elle et moi ne faisons qu'un, et pourtant, nous sommes différentes. »"))
S.append(P("Pour faire venir la Faucheuse, le héros a besoin d'un Trépasseur et du Glas du Maître Corbac. Elle vient pour une âme en fuite, Chabuz, caché parmi les Maudits, que le dieu des chachas noirs a accepté de ne plus protéger. Elle règle son sort, puis reproche au héros d'avoir utilisé un objet qui n'est pas à lui (quête « L'avis de la Mort »)."))
S.append(P("La tentation des Cavaliers", H2))
S.append(P("Dans la tour des Chants Pétrifiés, Servitude demande à Thanatena de devenir le cinquième Cavalier, la Mort. L'offre la tente. Trop de Douziens échappent à son jugement, et certains dieux ont plus d'influence qu'elle sans porter ses contraintes. Elle pourrait quitter « le trône d'os et de cendre » pour quelques siècles."))
S.append(P("Mécontente, elle met le héros à l'épreuve contre une Valkyr. C'est ensuite le héros qui plaide, sur le destin des âmes, la protection des Nordes et la nature des Fléaux, et elle objecte à chaque fois. Quand il invoque l'ordre établi, elle répond : « L'ordre établi par qui ? » Le monde finira de toute façon, ajoute-t-elle. L'amitié de son fils compte en faveur du héros. Elle finit par refuser de rejoindre les Cavaliers, parce que le doute est semé sur ses propres motivations."))
S.append(pov("Thanatena", "Elle ne se range ni du côté des vivants, ni de celui des Cavaliers, et elle ne croit pas à l'ordre établi. Ce qui la retient, c'est le doute sur ses propres raisons. Ce qu'elle reproche à son fils, c'est l'excès."))
S.append(PageBreak())

# ---------------- PARTIE 2 ----------------
S.append(Spacer(1, 6*cm))
S.append(P("Deuxième partie", SUB))
S.append(P("La quête des Dofus", TITLE))
S.append(PageBreak())
# ---------------- VIII (ancien II) ----------------
S.append(P("VIII. Les six Dofus primordiaux et leurs gardiens", PART))
S.append(P("Le Dofus Émeraude — Aerafal et Dark Vlad", H2))
S.append(P("L'Émeraude est l'œuf d'Aerafal, le dragon des vents. Il est tombé entre les mains de Dark Vlad, l'une des personnalités "
           "de Goultard, qui l'aurait dérobé aux Shushus de Rushu avant de le perdre face à Crail. Dans la quête, Mériana guide le "
           "héros contre ce démon. La traque s'achève sur Incarnam, à la Pointe de la Queue du Dragon, où le héros arrache enfin "
           "le Dofus au Dark Vlad."))
S.append(P("Le Dofus Pourpre — Ignemikhal et le Minotot", H2))
S.append(P("L'œuf d'Ignemikhal repose dans le labyrinthe du Minotoror. Le Minotot promet de le donner en échange du trésor de "
           "Totankama. Quand le héros le lui rapporte, le Minotot révèle sa duplicité : toucher le Dofus envoie dans un labyrinthe "
           "gardé par le Minogolem séculaire. Il faut encore vaincre un roublard dans la pièce même du Dofus pour l'emporter."))
S.append(P("Le Dofus Turquoise — Aguabrial, Furye et le spectre de Bolgrot", H2))
S.append(P("Le Turquoise était gardé par le Dragon Cochon et le Chêne Mou, jusqu'à ce qu'une sorcière s'en empare pour ressusciter "
           "un monstre du passé. Cette sorcière est Furye, la propre fille de Mériana, manipulée par l'esprit de Bolgrot. Mériana "
           "et Furye étaient autrefois des Gardiennes d'Amakna, et chacune a enfermé une part de son pouvoir dans un totem. Le héros "
           "réunit les quatre totems des points cardinaux, appelle l'âme de Furye au Rocher des Sacrifiés et la libère de "
           "l'emprise de Bolgrot. Aguabrial lui confie alors son œuf."))
S.append(P("Le Dofus Ocre — Terrakourial, Otomaï et la Reine cornue", H2))
S.append(P("Otomaï, l'alchimiste de l'arbre Hakam, garde le Dofus Ocre et le promet à qui capturera les âmes de toutes les créatures "
           "du monde : c'est l'Éternelle Moisson. L'histoire de l'Ocre se prolonge dans le succès « Ocre d'ambre » : Terrakourial "
           "a scellé dans l'ambre de la Forêt Maléfique une démone, la Reine cornue (voir chapitre XXVI)."))
S.append(P("Le Dofus Ivoire — Dardondakal, Hyrkul et la reine des morts", H2))
S.append(P("Dardondakal, le dragon blanc, est mort depuis longtemps, mais son esprit veille encore sur son œuf dans la dimension "
           "d'Ecaflipus. Son grand ennemi est Hyrkul le Tendancieux. Hyrkul était autrefois Lukryh, un jeune homme manipulé par "
           "« Celui dont on tait le nom », un dragon noir allié à Djaul. Devenu le plus fervent serviteur de Djaul, Hyrkul a mené "
           "l'Aurore Pourpre contre Bonta, tué Ménalt, puis traqué Dardondakal pendant huit ans pour l'abattre."))
S.append(P("Pour rendre la vie au dragon blanc, le héros descend jusqu'au Royaume des morts. Il obtient l'aide d'Agonie, détruit "
           "le phylactère d'Hyrkul et terrasse la liche. Thanatena, la reine des morts, apprend alors que les Nordes ont changé "
           "le destin de Dardondakal : elle cesse de s'opposer à sa réincarnation. Le dragon renaît sous les yeux du héros et lui "
           "remet son Dofus."))
S.append(P("Le Dofus Ébène — Grougalorasalar et le petit Crocoburio", H2))
S.append(P("Grougalorasalar, le dragon noir, a créé l'Ébène pour se tenir compagnie, oubliant qu'un œuf ne parle pas. Selon le "
           "Gamakna, le Dofus fut confié à l'Huppermage Julith de Brâkmar ; un jour, le Dofus attaqua Bonta de lui-même. Les Bontariens "
           "crurent à un ordre de Julith, et son époux Jahash, gardien de l'Ivoire, tenta de contenir le dragon au péril de sa vie."))
S.append(P("Dans la quête, Mériana confie au héros l'épée Crocobur, scellée dans un rocher. Le forgeron-dragon Volkaragnar la "
           "réveille, le héros la fait redevenir une légende dans les Songes Infinis, puis retrouve la réincarnation de "
           "Crocoburio, le fils de Grougalorasalar, liée à une petite fille, Léane. Mériana sépare leurs âmes. L'âme de "
           "Crocoburio entre dans l'œuf de Crocabulia, renaît à Incarnam, et le héros l'escorte jusqu'à son père. "
           "Grougalorasalar tient parole : le héros devient le gardien du Dofus Ébène."))
S.append(P("La Source : le Lac originel et les Bellaphones", H2))
S.append(P("Au sud-est du Monde des Douze s'étend la Source, un lac sacré nommé le Lac originel. Les quêtes de la Source en font le berceau des Dragons primordiaux. Six barrages magiques et le Temple Bellaphone le protègent, et une fresque du lac représente les six Dofus primordiaux."))
S.append(P("Ses gardiennes sont les Bellaphones, chacune liée à l'une des six couleurs primordiales : Turquoise, Pourpre, Émeraude, Ocre, Ébène et Ivoire. La première, Tiama, a reçu d'Aguabrial, le dragon des eaux, la garde du lac ; une fresque montre une Bellaphone sortant de l'eau pour tendre un objet bleu au dragon. Tiama a créé Zuhul, le gardien de la Source. Mais ses cinq sœurs, Guira, Elil, Ninma, Eresh et Utu, ont corrompu Zuhul et vaincu Tiama : les eaux se sont taries, et Zuhul a été scellé au fond du lac."))
S.append(P("Le héros y entre par un portail du village d'Amakna, guidé par Joris, de la confrérie des Maîtres des Zaap. Joris doute que les sœurs se soient retournées sans une influence extérieure. Tiama, endormie dans le lac, leur parle par l'esprit. Avec Joris, le héros purifie Zuhul au Temple Bellaphone ; l'histoire se conclut auprès des dragons, avec la création du Dofus de la Source (quête « Le nouveau gardien »)."))
S.append(PageBreak())

# ---------------- IX (ancien XXVI) Hell Mina ----------------
S.append(P("IX. Hell Mina et le mal sous le tumulus", PART))
S.append(P("Le récit d'Otomaï", H2))
S.append(P("Gardien du Dofus Ocre, Otomaï explique qu'être gardien d'un Dofus, c'est aussi respecter les volontés du dragon qui l'a créé. Le Dofus lui a été confié, dit-il, « dans des circonstances qu'il m'est interdit de révéler ». Terrakourial avait une grande influence sur les forêts, et elle persiste après sa mort. Il y a deux mille ans, il a enfermé un mal ancien sous un tumulus, dans une forêt peuplée d'esprits : la Forêt Maléfique."))
S.append(P("À la mort du dragon, le mal s'est endormi. Les esprits ont quitté la forêt, remplacés par des Bworks et des créatures de la nuit, et le lieu est devenu le fief du Dark Vlad, même si la magie du dragon s'y maintient. Récemment, les Bworks ont été chassés et les esprits sont revenus. Otomaï demande au héros de veiller à ce que le mal ne soit jamais libéré."))
S.append(P("Les trois ambres", H2))
S.append(P("La quête du Dofus Ocre passe par trois ambres à purifier, avec un anneau que Terrakourial a créé dans sa jeunesse. L'ambre antédiluvien se trouve dans la Grotte Hesque (quête « Après lui, le déluge »), l'ambre enchanté auprès de l'Abraknyde Ancestral (« Comme un corbac sur sa branche »), et l'ambre spirituel à Plantala (« Rester planté là »)."))
S.append(P("Hell Mina", H2))
S.append(P("Le Bwodigardh révèle la suite : le Dark Vlad voudrait libérer le mal, et sa disciple Hell Mina l'aurait déjà réveillé en brûlant une grosse pierre rouge. Hell Mina règne sur le Tertre du long sommeil ; son âme est l'une de celles que réclame l'arche d'âmes d'Otomaï (quête « L'éternelle moisson »)."))
S.append(P("Elle se trahit elle-même. Elle cherche sa karne, Karnhell, qu'elle veut apprendre à monter pour impressionner Vlad, et répète les ordres reçus : garder le tertre, brûler les intrus et réduire le bloc d'ambre à néant par les flammes. Le sceau est d'ailleurs rongé par un feu spectral, nourri par un esprit boutefeu ; il faut l'aide de Koumiho pour le soumettre (quête « Quand les esprits s'échauffent »)."))
S.append(P(FAN + " " + "Selon une fiche de fans, Hell Mina aurait partagé la vie du Dark Vlad, qui aurait allumé la flamme de sa pertuisane."))
S.append(P("Le mal endormi est la Reine cornue", H2))
S.append(P("Le jeu l'établit : dans « La bête au bois dormant », le héros doit pénétrer dans le bloc d'ambre caché sous le tumulus pour parler à la Reine cornue. Le mal ancien enterré par Terrakourial, que le Dark Vlad et Hell Mina voulaient libérer, c'est elle. Draconiros précise qu'elle est la sœur d'Helzbeth (voir chapitre V)."))
S.append(P("Le Vieux moussu raconte son histoire. Reine sans royaume, elle errait à l'écart des Dix. Après sa rencontre avec Terrakourial, pour l'impressionner ou par simple cruauté, elle a commis des massacres, et Crâ et la Main Grise l'ont traquée pendant des mois. Dans la forêt, les deux dragons se sont battus. Terrakourial serait mort sans l'intervention de la démone, qui a failli dévorer le cœur de Crâ ; il l'en a empêchée. Après un marchandage, la Reine a été emprisonnée à jamais, et la forêt sacrifiée."))
S.append(P("Le serment de l'ambre", H2))
S.append(P("Dès la quête du Dofus Ocre, le héros entre une première fois dans le bloc d'ambre et y change d'apparence. La Reine cornue le prend d'abord pour un allié du Dark Vlad, puis reconnaît en lui « une présence, un souffle ancien ». Furieuse de son silence, elle envoie ses esprits l'attaquer, et le héros renforce le sceau."))
S.append(P("À la fin de « La bête au bois dormant », la libérer romprait le serment et la mènerait au Néant. Terrakourial lui propose une autre issue : le rejoindre dans son rêve, « un automne éternel ». Il prévient aussi le héros que Médoroziam n'appréciera pas qu'on ait empêché la libération de sa sœur. Le Prologue est donc bien la conclusion de ce que la quête du Dofus Ocre avait commencé."))
S.append(pov("Otomaï", "Il sait pourquoi on lui a confié l'Ocre, mais n'a pas le droit de le dire, et il respecte la volonté du dragon. Son arche d'âmes et sa vigilance sur la forêt sont deux façons de garder ce que Terrakourial a laissé derrière lui."))
S.append(PageBreak())

# ---------------- X (ancien XXIII) Goultard ----------------
S.append(P("X. Goultard, Médoroziam et le Dark Vlad", PART))
S.append(P("Goultard apparaît dans le lore comme le guerrier immortel qui reporte de dix à quinze ans son duel contre le Cavalier Guerre. Son histoire relie trois fils : la fratrie de Rushu, la Forêt Maléfique et la Reine cornue."))
S.append(P("Le demi-dieu", H2))
S.append(P(FAN + " " + "Selon les récits d'Ankama repris par les fans (court métrage et manga), Goultard est né de la Iop Cabotine et du dieu Iop, ce qui lui vaut une force surhumaine et l'immortalité. Il grandit dans les landes de Sidimote, fonde une famille et cesse un temps de se battre."))
S.append(P("Katar et la possession", H2))
S.append(P(FAN + " " + "Au service de Djaul, le Sacrieur Katar porte en lui le démon Médoroziam, qui se nourrit de la colère de son hôte. Pour le transférer, Katar doit réveiller la rage de Goultard : il massacre sa famille. Fou de rage, Goultard le terrasse, et Médoroziam passe dans le corps du demi-dieu. Djaul espérait en faire le remplaçant d'Hyrkul."))
S.append(P("Le Dark Vlad", H2))
S.append(P(FAN + " " + "Possédé par Médoroziam, Goultard devient le Dark Vlad, Iop sanguinaire qui règne sur la Forêt Maléfique et garde le Dofus Émeraude. Le héros le croise dès la quête du Dofus Émeraude, puis dans le Prologue, où il tente avec Hell Mina de libérer la Reine cornue."))
S.append(P("Dans le jeu, Hell Mina garde au fond d'un tumulus un bloc d'ambre dont elle ne doit laisser approcher personne, et le Dark Vlad voudrait libérer ce qu'il contient (quête « Arrête-la si tu peux »). C'est la Reine cornue, sœur de Médoroziam et de Rushu. Terrakourial prévient le héros que Médoroziam verra d'un mauvais œil qu'on ait empêché sa libération (quête « La bête au bois dormant », voir chapitre IX)."))
S.append(P("Parti retrouver ses souvenirs, le Dark Vlad confie un temps son repaire à Hell Mina. Mériana donne alors au héros un mémoriamètre pour suivre sa trace (quête « Retourner voir le Dark Vlad, toujours sans mourir »). La piste s'achève sur Incarnam, où le Dark Vlad redevient Goultard (voir chapitre II)."))
S.append(P(FAN + " " + "Dans le manga, c'est déjà Mériana qui le libère de sa haine et le rend à Goultard, pendant qu'Oskar Khas et un aventurier le distraient. Plus tard, Médoroziam le quitte pour le corps de Katar, revenu en zombie."))
S.append(P("Le duel avec Guerre", H2))
S.append(P("Le jeu s'attarde sur sa promesse envers Guerre. Le Cavalier cherche un guerrier immortel à affronter, pour ne pas mettre toutes les époques à feu et à sang. Le héros retrouve Goultard à Gisgoul, devant sa propre statue, mais le duel est repoussé de dix à quinze ans. Faute de pouvoir attendre, le héros trouve un autre adversaire : Sigrid d'Astirite, le Chevalier de l'Automne, qui accepte d'affronter Guerre (quêtes « Au-delà de la gloire » et « Voyage au bout de l'Externam »)."))
S.append(P("Les autres démons de Goultard", H2))
S.append(P(FAN + " " + "Goultard a aussi vaincu de nombreux Shushus. Rubilax, l'un des mille Shushus envoyés par Rushu en l'an 24, finit enfermé dans une épée : Goultard le force à fusionner avec son épée maléfique Mashwar, puis l'offre à son disciple Tristepin, qu'il surnomme Pipoune. Rubilax devient ainsi le compagnon de Tristepin dans Wakfu."))
S.append(PageBreak())

# ---------------- XI (ancien XXVII) Sorcières ----------------
S.append(P("XI. Les sorcières de Goultard", PART))
S.append(P(FAN + " " + "Le court métrage et le manga ne racontent pas la même vie de Goultard. Dans le court métrage, il épouse une seule femme. Dans le tome 6 du manga, il en épouse trois : les Sœurs Sombres, trois jeunes sorcières volant sur leur balai, venues piller son village. Vaincues, elles tombent amoureuses de lui et fondent une famille avec lui."))
S.append(P(FAN + " " + "Le manga les nomme Kiki, Azra et Elvie. Ce sont des sorcières des landes de Sidimote, pas foncièrement mauvaises, qui partagent tout, jusqu'à leurs conquêtes. Avec elles, Goultard a vite de nombreux enfants : trois dans la bande-annonce du court métrage, quatre dans le manga."))
S.append(P(FAN + " " + "Ce bonheur ne dure pas. Katar enlève et tue toute la famille pour réveiller la rage de Goultard, et le démon Médoroziam passe en lui (voir chapitre X)."))
S.append(P("Trois personnalités pour supporter l'éternité", H2))
S.append(P(FAN + " " + "Le manga donne aussi à Goultard trois personnalités dans le même corps : Goultard, Vald et le Dark Vlad. Les deux personnalités de substitution n'ont pas conscience d'être Goultard et n'ont donc pas à porter le souvenir des êtres chers disparus. C'est ainsi que l'immortel rend l'éternité supportable."))
S.append(P("Algathe et la naissance du Dark Vlad", H2))
S.append(P(FAN + " " + "Dans le hors-série « Les Shushus de Rushu », Goultard, devenu un danger, a été scellé dans une grotte par des chaînes magiques. Une jeune sorcière, Algathe, le libère en échange de son aide : quatre Shushus marchent sur son village. Il accepte, surtout parce qu'elle lui plaît."))
S.append(P(FAN + " " + "Les Shushus réclament le Dofus de Goultard en échange de la vie d'Algathe. Pour qu'il ne cède pas, les habitants du village la tuent eux-mêmes. La rage de Goultard est telle qu'elle fait naître le Dark Vlad, qui massacre les Shushus et les habitants. C'est aussi dans cette aventure qu'il obtient le Dofus Émeraude, celui que le héros lui reprendra (voir chapitre II)."))
S.append(P("Les sorcières du jeu", H2))
S.append(P("Dans le jeu, les sorcières veillent plus qu'elles ne pillent. Quatre Gardiennes protégeaient autrefois Amakna, chacune d'un point cardinal : Mama Ayuto au nord, Badmorva à l'est, Mériana au sud et Furye à l'ouest. Chacune a placé une part de sa magie dans un totem. Celui de Furye, corrompu par Bolgrot, éveille une colère irrépressible chez qui le touche (voir chapitre VIII)."))
S.append(P("Barda Yaga, la mère de Mériana, est une sorcière Enutrof amoureuse du dieu Enutrof. Le héros la retrouve près du cirque de Cania, aux prises avec une truche. C'est elle qui lui conseille ensuite de faire dissoudre par le dieu Enutrof la confrérie qui traque la phénix Aure (quête « Le silence est d'Aure », voir chapitre XXXI)."))
S.append(P("Les sorcières du lore", H2))
S.append(P("Plusieurs sorcières traversent ainsi ce lore : les Sœurs Sombres et Algathe dans la vie de Goultard, les quatre Gardiennes d'Amakna et Barda Yaga.", NOTE))
S.append(PageBreak())

# ---------------- XII (ancien XXXI) Corbac ----------------
S.append(P("XII. Le Maître Corbac, ancien Trépasseur", PART))
S.append(P("Le Maître Corbac apparaît dans deux arcs éloignés du lore : la quête du Dofus Pourpre et l'Éliocalypse. Le fil qui les relie est son passé de Trépasseur."))
S.append(P("Le passeur devenu bibliothécaire", H2))
S.append(P("Maisial, membre des Veilleurs, le dit dans le jeu : le Maître Corbac est un ancien Trépasseur, de ceux qui guident les âmes vers Externam."))
S.append(P(FAN + " " + "Selon les wikis de fans, il a abandonné cette mission pour se consacrer à sa bibliothèque, au nord de Cania, et a changé la plupart des membres de sa confrérie en corbacs, officiellement pour les protéger d'une folie grandissante. Il tirerait son pouvoir d'un Crâne de Cristal mystique créé par Thanatena : tant que le crâne reste intact, il est immortel."))
S.append(P("C'est à cette époque qu'il a écrit l'Opuscule du Crépuscule. Il ne s'en souvient plus."))
S.append(P("Le Dofus Pourpre", H2))
S.append(P("Le héros le croise d'abord en adversaire. À Astrub, le bibliothécaire Oz Dralett lui apprend que le Livre des Taures se trouve chez le Maître Corbac, et des roublards espions attaquent aussitôt. Mériana demande alors au héros de vaincre le Maître et de rapporter le livre et un os (quête « Le livre des Taures »)."))
S.append(P("Mériana lui confie aussi un Os enchanté du Maître Corbac, à pointer vers le trône de pierre du labyrinthe du Minotoror pour savoir comment obtenir le Dofus."))
S.append(P("D'autres quêtes passent par sa bibliothèque. La voyante Natacha Manka doit consulter ses ouvrages pour comprendre un mauvais augure, et c'est en battant le Maître qu'on obtient son Guide (quêtes « Oiseau de mauvais augure » et « Voler dans les plumes »). Sa magie protège aussi la forestière Cornelia Granpa contre une Sadida corrompue armée d'un œuf noir (quête « Les derniers d'entre nous »)."))
S.append(P("L'avis de la Mort", H2))
S.append(P("Dans l'Éliocalypse, le héros a besoin de lui pour une raison précise : ancien Trépasseur, il est le seul à pouvoir faire venir Thanatena sous sa forme de Grande Faucheuse. Pour l'approcher, le héros doit convaincre Virgil que c'est une question de vie ou de mort, puis s'incliner devant le Maître dans la salle du trône."))
S.append(P("Le Maître n'aide pas gratuitement. Il exige le feu dévoreur qui consume l'âme d'Ilyzaelle, et ne promet qu'un « peut-être ». En échange, il remet le Glas du Maître Corbac, qui ne sert qu'une fois : si la Mort juge le déplacement inutile, elle ne se montre pas et tue l'imprudent."))
S.append(P("Si le héros l'avertit que la guerre de Cania menace sa bibliothèque, il lui vend pour 2 kamas un dernier conseil : la Mort déteste être bernée. Les chachas noirs en savent quelque chose, elle leur a donné neuf vies et pas une de plus. Une fois appelée, la Faucheuse reproche d'ailleurs au héros d'avoir utilisé un glas qui ne lui appartenait pas (quête « L'avis de la Mort », voir chapitre VII)."))
S.append(P("Le Crâne de Cristal", H2))
S.append(P("Dans la quête « Larmes fatales », Blair demande au héros de vaincre le Maître dans son donjon et de l'interroger. Le héros doit ensuite choisir : détruire le Crâne de Cristal Mystique, ou le garder pour le rapporter au Maître."))
S.append(PageBreak())

# ---------------- XIII (ancien III) ----------------
S.append(P("XIII. Quatre sur six : l'Éther et l'Ombre", PART))
S.append(P("Mériana prévient le héros d'une menace. L'Éther est une dimension lointaine où les énergies s'équilibrent. Prosperus Elementor, le premier Huppermage, y a bâti une pyramide pour enfermer une particule de Vide, qui veut ramener la matière au Néant. Une ombre l'a attaqué pendant qu'il l'inspectait ; il s'est sacrifié pour la repousser, mais la victoire n'était que temporaire. Ces ombres sont le reflet d'Ombre, le Multiman, père des Obscuranti, fasciné par le Néant."))
S.append(P("Rimanda, doyenne des Huppermages, Otomaï et Mériana décident de piéger l'âme d'Ombre dans une pierre scellée sur la pyramide. Seule la puissance combinée des quatre Dofus élémentaires peut contenir une telle créature. Rimanda reconnaît le héros : c'était elle, l'inconnue croisée sur Incarnam pendant la quête de l'Émeraude."))
S.append(P("Piéger une ombre", H2))
S.append(P("Le Vide s'est réveillé, et les ombres sont encore très nombreuses. On ne peut pas tuer Ombre, car il n'est pas un être vivant ; depuis la Dimension Obscure, il cherche à détruire la pyramide. La pierre scellée sur la paroi aspirera toute ombre qui s'en approche (quête « La dernière pierre »)."))
S.append(P("C'est le héros qui taille cette pierre d'âme chez Otomaï, avec des artefacts élémentaires pris aux Bworks et un totem confié par le mage bwork Huskul. Le sort de Capture d'âme ne suffit pas pour une telle créature. À Pandala, le héros trouve un sort plus puissant, puis parle aux esprits élémentaires en posant les quatre Dofus devant la statue du réceptacle (quête « Les coûts du sort »)."))
S.append(P("Avant l'assaut, Joris Jurgen prive Ombre du pouvoir de créer des Obscuranti. Avec Nabrisa, le héros entre dans la Pyramide d'Ombre et affronte son âme, capturée grâce à la pierre (quête « Une ombre au tableau »)."))
S.append(P("Kalisthe, l'archère maudite", H2))
S.append(P("À peine la victoire acquise, une archère, Kalisthe, surgit avec ses acolytes Miss Teigne et Miss Tique. Pour elle, le héros n'est pas le gardien légitime des Dofus, et ne le sera jamais. Elle l'aveugle d'une flèche, et la magie de Mériana ne le guérit que pour un temps."))
S.append(P("Kalisthe a été maudite par sa propre mère, la déesse Crâ, pour s'être prétendue meilleure archère qu'elle. Aveuglée par cette malédiction, elle convoite les Dofus pour retrouver les dragons et se soigner avec leur sang (quête « Mississitudes »)."))
S.append(P("C'est pourtant le héros qui va chercher ce sang, pour son propre remède. Chaque dragon a son prix. Aguabrial veut « de l'eau qui n'existe pas », Aerafal le feu du ciel, capturé dans une cage à foudre, et Ignemikhal la fin des adeptes du Dieu Cornu dans les grandes cités. Terrakourial semble mort : le héros rejoint son âme dans son rêve et trompe son gardien Polter avec un faux Dofus Ocre fourni par Otomaï."))
S.append(P("Avec les quatre sangs, le Nectar céleste et un pépin de pomme d'or offert par Kokillette, Rosal prépare la potion qui rend la vue au héros (quête « Un remède draconien »)."))
S.append(P("Reste Kalisthe. Changé en corbac par Kokillette, le héros suit un corbac espion jusqu'à elle. La déesse Crâ apparaît alors et lance un défi : vaincre l'« œil sombre », la Malédiction de Crâ, sinon sa fille restera aveugle pour toujours. Le héros l'emporte. Kalisthe retrouve la vue et part se réconcilier avec son amie Kokillette (quête « Le destin de Kalisthe »)."))
S.append(P("Mériana annonce aux dragons qu'ils sont hors de danger. Le héros reçoit le titre « Ami des Dragons », et la quête des six Dofus peut reprendre (voir chapitre XIV)."))
S.append(PageBreak())

# ---------------- XV (ancien V) ----------------
S.append(P("XIV. Six sur six : les Nordes et le Feu primordial", PART))
S.append(P("Dans la gueule du dragon", H2))
S.append(P("Porteur des six Dofus, le héros est transporté dans le Destin du Monde. Trois Nordes l'y attendent. Clothurde, la plus petite, choisit les fils et les pelotes, et préfère jouer. Lachandi place les fils sur le métier. Atroskulda, la plus vieille, les coupe impitoyablement. Elles lui demandent de recueillir le souffle des six dragons pour raviver le Feu primordial."))
S.append(P("Chaque dragon réagit à sa façon. Aerafal rappelle que le feu crée autant qu'il détruit. Grougalorasalar n'a aucune envie d'aider, mais accepte de nourrir le Feu : avec un peu de chance, dit-il, il sera même débarrassé du héros. Ignemikhal crache un geyser de feu et s'étonne que le héros l'absorbe. Aguabrial, qui croit au destin, le baigne d'eau primordiale. Terrakourial, mort et visité en songe, se demande si ce ne sont pas les Dofus qui contrôlent leurs gardiens. Dardondakal raconte qu'autrefois ce feu brûlait en chaque être vivant, jusqu'à ce que la naissance du « rejeton d'Aguabrial » l'éteigne."))
S.append(P("Une fois la flamme ravivée, Clothurde félicite le héros comme un enfant : il lui reste à se jeter dans le feu pour avoir « le pouvoir d'un dieu ! Bon, ça durera pas longtemps, et ça risque de faire un peu mal ». Atroskulda est plus claire : c'est la fin, celle du héros et celle du Monde des Douze."))
S.append(P("Trois façons d'échapper au destin", H2))
S.append(P("Rathrosk, petit-fils du Grand Dragon, sauve le héros in extremis. Il n'aime pas le destin et propose plusieurs façons d'y échapper. La sienne passe par la mort et la réincarnation. Mériana, demi-dragonne et fille du dieu Enutrof, conseille de couper les fils de la tapisserie du destin. Rimanda, qui a déjà coupé ses propres fils d'argent, propose une rédemption plutôt qu'une destruction. Mériana prévient aussi que les Kèrdes, « filles contrefaites du destin », traquent le héros ; seul le souffle des dragons peut les blesser."))
S.append(P("S'armer contre le destin", H2))
S.append(P("Rimanda fait fabriquer au héros un Troisième Œil, pour voir les fils. Chaque ingrédient est une petite quête : le spectre de Badmorva réclame un flocon maudit de Frigost, Maewin veut qu'on rende sa joie au chien Pistou, Galaethiel presse un oignon pour verser une « larme divine », et le Marchand de sable vend son sable 600 reflets."))
S.append(P("Viennent ensuite les Ciseaux du destin. La Nimbos Valdi Vivargent fournit le grithril contre des peaux de gobelins et de bworks, Gobanos le forge, et Maha Shoja l'enchante avec des éclats de destins brisés, pris au comte Harebourg et à Vortex (quête « S'armer contre le destin »)."))
S.append(P("Couper les fils", H2))
S.append(P("Le héros coupe trois fils : celui du passé, gardé par des fantômes liés à la tombe de Ménalt ; celui du présent, gardé par les marionnettes du Destin ; et celui du futur. Il ne le fait pas seul. Le fantôme de Snuffles écarte les Centorors qui gardent le passé, Artand tire un double six et vient combattre les pantins, et Aisling lit l'incantation contre les Larmes de l'Ogre."))
S.append(P("Au rouet du futur, avant le dernier coup de ciseaux, Septange apparaît. Selon le Grand Chronomaître, le monde finira un jour, mais ni maintenant ni de la main du héros. Elle propose de rejoindre les Veilleurs, gardiens du Kontinuum, puis repart avec Aisling, qui ne se souviendra pas de leur rencontre. Elle laisse un message : un vieil ami attend le héros à la taverne d'Incarnam."))
S.append(pov("Clothurde", "La plus petite des Nordes ne menace pas : elle joue. Elle choisit les fils comme on choisit des jouets, et parle du sacrifice du héros comme d'une récompense. C'est cette cruauté d'enfant qui inquiète. La sentence, elle, vient d'Atroskulda."))
S.append(P("Le choix et le combat contre les Nordes", H2))
S.append(P("Dans le sanctuaire du Destin du Monde, les trois Nordes demandent au héros s'il va déchaîner le Feu primordial. Le héros choisit sa voie, et ce choix est définitif. Chaque voie donne un titre et un allié qui combat à ses côtés. La liberté : Rathrosk, et le titre de Vent du Krosmoz. Les dieux : Mériana, Élu des Dieux. La Balance : Rimanda, Champion Éternel. Les démons : Djaul, Griffe des Démons. Le Kontinuum : Septange, Gardien du Kontinuum. Le destin accepté à ses propres conditions donne le titre de Main du Destin."))
S.append(P("Il affronte ensuite les trois Nordes : Lachandi le Fuseau, Atroskulda les Ciseaux et Clothurde la Bobine, unies dans la Colère des Nordes. Après la victoire, chaque protecteur dit où le nom du héros est désormais inscrit : sur l'obélisque d'Ingloriom pour Mériana, dans le palais de Rushu pour Djaul, sur le socle du sablier de Xélor pour Septange, en lettres d'argent sur la Tapisserie pour Lachandi."))
S.append(P("À la taverne d'Incarnam, Lykhen Lesurviven trinque avec le héros, comme il l'avait promis : « les Nordes ne sont pas invincibles ». Ganymède conclut : le héros a réuni les six Dofus, mais les Douziens comptent désormais sur lui face aux menaces à venir."))
S.append(PageBreak())
S.append(P("XV. Pandala : les dragons d'encre et de papier", PART))
S.append(P("Le réveil de Pandala et le Domakuro", H2))
S.append(P("Pour approcher le Grandapan, le héros doit d'abord gagner la confiance de la Daimya Hikomi, princesse de Pandala. Il traverse l'Éther avec le Grandapan, mérite trois recommandations et rejoint les dragons Imagiro et Orukam pour retrouver la patte divine de la déesse Pandawa. Région après région, il récupère les griffes élémentaires de l'île."))
S.append(P("Le Domakuro, Dofus d'encre, a un gardien qui refuse de s'en séparer : le Maître Pandore, seigneur des Pandikazes. Selon Orukam, le Maître a même altéré l'essence de l'œuf. La Daimya fournit au héros une aide clandestine, et le Domakuro finit par lui revenir (quête « Sang d'encre »)."))
S.append(P("Grobe et le Dorigami", H2))
S.append(P("Le Dorigami, Dofus de papier, était confié à la famille Lenald, qui le gardait depuis des siècles. Les Pandawas de Feudala, alliés aux Wabbits, les ont chassés. Ronald le Sage Lenald a alors caché l'œuf sur l'île de Grobe et a pactisé avec la déesse Inali pour qu'un Yokai le protège. Une marque laissée par le Dark Vlad l'empêche aujourd'hui d'y retourner. Les anciens gardiens Lenald sont morts sous ses attaques et errent, maudits, sur l'île."))
S.append(P("Le Shogun Tofugawa, revenu en fantôme avec son Armée de Brume, a confié le Dofus au Yokai Péki Garou, devenu incontrôlable avec le réveil de Pandala. Après la mort du Yokai, Tofugawa renie le marché passé avec le héros et laisse Ronald au bord de la mort. Imagiro punit le Shogun à sa façon : sa douleur sera seulement atténuée, jamais effacée (quête « Requiem pour un Yokai »)."))
S.append(P("Grobe est hantée d'histoires tragiques : celle de Koumiho, la Kitsoune à neuf queues, libérée par un samouraï amoureux d'elle puis sacrifiée par Tofugawa ; celle du samouraï maudit Minamoto Tsuneyoshi ; celle du chaman Tonam Etamwa, à l'origine de la malédiction. Tonam avait caché son grimoire à la bibliothèque, déguisé par enchantement en livre pour enfants, « Le Vilain petit koinkoin ». La sorcière Hakamori en tire un porte-bonheur pour approcher le feu maudit."))
S.append(P("Une fois le Dorigami retrouvé, il est remis à Imagiro, et Ronald accepte que le héros en devienne le gardien. Mais Imagirorukam, le dragon de Pandala, reste endormi, perdu dans un songe."))
S.append(P("Le Wukin, le Wukang et le Dofus Tacheté", H2))
S.append(P("Le Wukin et le Wukang sont deux dimensions liées aux royaumes d'encre et de papier. La Main de Pandawa est la clé du jardin secret du dragon de Pandala. La déesse explique que les cinq éléments sont ses griffes, que le Wukang danse dans sa paume et que le Wukin tourbillonne entre ses doigts. Elle ajoute que les Dofus ne sont plus que des coquilles vides, et que le héros devient leur nouveau gardien. Elle lui demande de rapporter les souffles des dragons d'encre et de papier, Orukam et Imagiro, qui ont tous deux perdu la mémoire."))
S.append(P("Avant d'ouvrir le jardin, Pandawa exige encore que le héros accompagne le moine Zangzang jusqu'à la Pandalousie. Pendant ce voyage, il est traqué par les Shinobis de la Paume du tigre, des fanatiques qui croient servir la déesse. L'un d'eux, Keltra Ekazumi, s'oppose au retour du dragon : selon lui, il n'apportera que le malheur aux Pandawas."))
S.append(P("Le dragon coupé en deux", H2))
S.append(P("Dans son jardin, Imagirorukam raconte ce qui lui est arrivé. Il a remonté les siècles pour préparer Pandala, est allé trop loin et s'est retrouvé face à celui qu'il était. Un reflet déformé est né, a tenté de l'anéantir et l'a coupé en deux. Le héros affronte ce reflet pour que « les Deux redeviennent Un », et obtient le Dofus Tacheté (quête « En ce jardin qui nous unit »)."))
S.append(P("Affaibli par la disparition des Dofus primordiaux, le dragon avait dû partir. La déesse Pandawa a veillé sur l'île à sa place, et y a gagné en influence."))
S.append(P("Les mots des Pandawas", H2))
S.append(P("Imagirorukam le dit lui-même : « J'ai donné des mots aux Pandawas. » Le livre « Les Mots pour le dire » raconte la légende. Kian Zhi, dit le taciturne, était un Pandawa muet qui comptait les tonneaux et perdait la mémoire. En rêve, il rencontra le dragon, dont le souffle, mêlant Wukin et Wukang, libéra les mots emprisonnés dans son corps ; ces mots devinrent des esprits. Au matin, les Pandawas, jusque-là tout blancs, portaient des taches et savaient écrire. Kian, lui, ne se réveilla pas. Les fourrures tachetées des Pandawas portent depuis l'empreinte du Dofus du dragon."))
S.append(PageBreak())

# ---------------- PARTIE 3 ----------------
S.append(Spacer(1, 6*cm))
S.append(P("Troisième partie", SUB))
S.append(P("L'Éliocalypse", TITLE))
S.append(PageBreak())
# ---------------- XVI (ancien VI) ----------------
S.append(P("XVI. L'Éliocalypse : le cauchemar du Dieu mort", PART))
S.append(P("Les anomalies et la dissonance", H2))
S.append(P("Tout commence par des anomalies temporelles. L'Envoyée de Xélor enrôle le héros dans l'enquête, qui mène au Xélorium, "
           "à la Fraktale et à Draconiros. Ces anomalies annoncent une catastrophe venue du futur : l'Éliocalypse."))
S.append(P("Draconiros, Maître des rêves", H2))
S.append(P("Draconiros est le Maître des rêves, qui veille sur le sommeil des Douziens. Il a créé le Puits des Songes Infinis pour "
           "que le Rêve continue de se rêver lui-même :"))
S.append(P("« Un puits où les mondes, matériel et onirique, se mélangent, où les rêveurs se confrontent à leurs craintes et à leurs "
           "espoirs. » — Draconiros, maître des Songes", QUOTE))
S.append(P(f"{FAN} Le wiki de fans en fait le fils du dragon Prysmaradoth, vivant dans le Rêve du Dragon, au cœur du plan astral. "
           "Persuadé qu'un jour les mortels ne rêveront plus, il aurait créé le Puits en 648, puis enquêté en 649 sur les cauchemars "
           "inhabituels des Douziens, ce qui le mène sur la piste de l'Éliocalypse."))
S.append(P(f"{FAN} Selon le wiki de fans, dans le froid du Long Descendre, Djaul provoque une rupture de l'harmonie des Dofus "
           "primordiaux. Cette dissonance bouleverse l'ordre du monde et fait naître le cauchemar d'un dieu mort. "
           "Helzbeth, la Mère des Ravageurs, s'en empare pour l'offrir à ses protégés, et la dimension devient le Cauchemar des "
           "Ravageurs. De ce cauchemar naissent quatre Fléaux, qui se lient par un pacte."))
S.append(P("Les quatre Cavaliers", H2))
S.append(P("Guerre, Misère, Corruption et Servitude sont des consciences anciennes, nourries des peurs, des ambitions et de "
           "l'égoïsme des Douziens. Guerre règne sur la Blessure de Guerre, Misère sur un désert de privation, Corruption sur "
           "un royaume rongé par la décadence, et Servitude sur sa Galère. Helzbeth leur confie la Pierre tourmentée, grâce à "
           "laquelle ils asservissent la conscience du Monde des Douze."))
S.append(P("L'Opuscule du Crépuscule et la cinquième monture", H2))
S.append(P("Maisial cherche un livre de prophéties, l'Opuscule du Crépuscule, qui pourrait révéler l'issue de l'Éliocalypse. Son "
           "auteur est le Maître Corbac, qui l'a écrit du temps où il était un Trépasseur et ne s'en souvient plus. La piste mène à "
           "la tour des Chants Pétrifiés, au cœur de la montagne, où les quatre Cavaliers sont réunis. Servitude y sacrifie du "
           "sang de Kanigs pour appeler Thanatena, reine d'Externam, et lui demande de devenir le cinquième Cavalier : la Mort. "
           "Pour la rallier, les Cavaliers veulent déclencher une guerre à Cania."))
S.append(P("Guerre et le chevalier de l'Automne", H2))
S.append(P("Guerre veut embraser toutes les époques pour trouver un guerrier immortel à sa mesure. Pour l'en empêcher, le héros "
           "lui promet un champion. Goultard, le plus puissant guerrier du Krosmoz, accepte de l'affronter… mais dans dix à quinze "
           "ans. Le héros découvre alors que le mystérieux chevalier de l'Automne, maître d'armes légendaire d'Astrub, est en "
           "réalité une femme, Sigrid d'Astirite. Elle ne s'est jamais réincarnée pour garder ses souvenirs, y compris ceux de "
           "Rathrosk, et attend au Hall des Valeureux, en Externam."))
S.append(P("Dans la Blessure de Guerre, les Lyéros, soldats qui ont commis des crimes sous l'emprise de Guerre avant de se "
           "retourner contre elle, aident le héros. Il donne au chevalier un nouveau corps d'armure. Sigrid accepte de rester "
           "combattre Guerre pour canaliser ses pulsions, et Guerre, amusée, limite ses actions sur le Monde des Douze."))
S.append(pov("Guerre", "Elle n'écrase pas les Lyéros parce qu'elle apprécie leur façon de faire la guerre : réfléchir plutôt que "
             "foncer tête baissée. Elle ne cherche pas la destruction pour elle-même, mais un adversaire digne d'elle ; tant "
             "qu'elle s'amuse, elle se tient tranquille."))
S.append(P("Misère et la sacoche d'Allisterine", H2))
S.append(P("Dans le désert de Misère, les ressources sont rares et des collecteurs d'impôts gardent l'oasis. Le héros aide Mazaithe "
           "à en sortir et à libérer sa sœur Cozaithe. Misère se dit volée par une étrangère : Allisterine lui a dérobé un sac lumineux qui absorbait sa vie. C'est une relique, dont la nature est révélée au chapitre XXV. Allisterine a disparu, et seule sa sacoche reste. "
           "C'est elle que le héros retrouvera plus tard, perdue dans l'océan de poussière."))
S.append(P("Servitude, Draconiros et la boîte à douze faces", H2))
S.append(P("Dans la Galère de Servitude, le héros trouve un « artefact enchaîné » : Draconiros lui-même. Épuisé d'avoir réparé le "
           "plan astral et le Puits des Songes, il s'était reposé dans son Dofus ; Servitude en a profité pour l'enchaîner et puiser "
           "sa force. Le dragon-forgeron Volkaragnar aide le héros à briser les chaînes. Draconiros révèle alors le vrai dessein de "
           "Servitude : asservir les Douze dieux."))
S.append(P("Pour cela, Servitude veut la boîte à douze faces du « projet Méthée », qui contient la mémoire et une partie du pouvoir de "
           "chacun des Douze. Septange en avait la garde, mais elle a disparu avec la boîte. Grâce à la montre de Martalo, le héros "
           "remonte le temps jusqu'à Pandora. Xélor la possède pour effacer de la mémoire de Servitude tout ce qu'il savait de la "
           "boîte."))
S.append(pov("Servitude", "Draconiros explique que Servitude est une conscience ancienne, incarnée lors de l'Éliocalypse, qui n'a "
             "jamais rêvé. Quand le dragon a tenté de lui faire faire un rêve, Servitude n'y a vu qu'un projet : asservir les Douze "
             "dieux."))
S.append(P("Corruption et les grands arbres", H2))
S.append(P("Pour Corruption, la branche « Mort et renouveau » montre Rathrosk et le dieu Sadida inquiets pour les grands arbres du "
           "monde. La Corruption les menace. Avec les cinq mérydes, le héros crée une idole pour détruire les bourgeons parasites. "
           "C'est cette même Corruption qui gagnera Silvosse (chapitre XXIX)."))
S.append(P("Prise de conscience", H2))
S.append(P("Maisial et Xélor envoient le héros empêcher deux catastrophes : la guerre de Cania, déclenchée par l'empoisonnement "
           "d'un ambassadeur kanig, et l'alliance de Thanatena, la Mort, avec les Cavaliers. Il découvre le pacte des Cavaliers, "
           "le rôle de Pandora et la clé du rituel, affronte les Cavaliers et le Tourment éliocalyptique, puis réveille l'esprit "
           "du Monde des Douze."))
S.append(P("Le Pandamonium, Helzbeth et le Dofus cauchemardesque", H2))
S.append(P("Draconiros envoie le héros vérifier les prophéties d'Eliotrope : elles révèlent que Djaul et la Mère des sept mers "
           "sont liés aux Ravageurs et à l'Éliocalypse. Kabahal guide le héros jusqu'à Helzbeth, qui l'éprouve dans le combat des "
           "Peurs, révèle que le cauchemar est lié aux Cavaliers et veut se réincarner en le possédant. Kabahal, de son côté, "
           "a créé un Dofus né du Cauchemar des Ravageurs."))
S.append(P("Dans « Un héritage tourmenté », il faut opposer l'Harmonie à la Dissonance pour maîtriser ce Dofus. Rimanda, le "
           "démonologue Kro'Li et le grimoire de Rewona fournissent le sortilège ; Entropix combat aux côtés du héros contre les "
           "quatre Cavaliers. Maïmane, protecteur d'Octolliard, apporte le Totem de l'équilibre : des siècles plus tôt, il aurait "
           "capturé les émotions des Douziens dans des statuettes pour mettre fin à la guerre des cités. Helzbeth apparaît, "
           "furieuse. À la fin, le héros reçoit un Dofus fait de l'essence de son propre cauchemar, dont il doit désormais veiller "
           "le songe."))
S.append(P("Entretemps, une renaissance", H2))
S.append(P("La baleine de Grobe entend une voix qui appelle le héros depuis l'océan de poussière : celle d'Allisterine, membre "
           "disparue du dernier conseil d'espoir. Le héros la guide hors de ces eaux grâce au médaillon de Fallanster, puis "
           "affronte les quatre Cavaliers. C'est dans cette quête qu'Allisterine lui révèle sa vraie nature : le chapitre XXV "
           "lui est entièrement consacré."))
S.append(P(f"{FAN} Le wiki de fans situe la suite dans l'Ère du Wakfu : le conseil du dernier espoir tente de stopper "
           "l'Éliocalypse, les Cavaliers placent l'esprit du monde sous leur emprise, le Panthéon chute, puis l'Éliocalypse "
           "prend fin et l'ère du Waven commence.", NOTE))
S.append(PageBreak())

# ---------------- XVII (ancien XXVIII) Cavaliers ----------------
S.append(P("XVII. Les quatre Cavaliers, fiche comparée", PART))
S.append(tbl([
    ["", "Guerre", "Misère", "Servitude", "Corruption"],
    ["Royaume", "Blessure de Guerre", "Désert de Misère, Sentence de la Balance", "Galère de Servitude, Fers de la Tyrannie", "Royaume corrompu, Arbre de mort"],
    ["Ce qu'il veut", "Un guerrier immortel à sa mesure", "Retrouver le sac lumineux volé", "Asservir les Douze grâce à la boîte", "Contrôler tous les arbres via le Grand Arbre"],
    ["Ses victimes", "Les Lyéros, désinhibés", "Les habitants de l'oasis, sous l'impôt", "Les esclaves de la Galère ; Draconiros", "Les Sadidas, faits « élus » ; l'arbre torturé"],
    ["L'allié du héros", "Sigrid, le chevalier de l'Automne", "Mazaithe et Cozaithe", "Draconiros, Volkaragnar, Xélor", "Rathrosk, Dogabah, Kernuros"],
    ["L'issue", "Sigrid reste le combattre ; Guerre se modère", "Il libère Cozaithe ; la relique retourne au Reliquaire", "Xélor efface sa mémoire de la boîte", "Kernuros scelle l'arbre en se sacrifiant"],
    ["Succès", "La guerre éternelle", "Jugement dernier", "Prisonniers de la mer", "Je suis malade, complètement malade"],
], [2.6*cm, 3.6*cm, 3.6*cm, 3.6*cm, 3.6*cm]))
S.append(P("Corruption, le récit complet", H2))
S.append(P("Dans la dimension de Corruption, une ronce née de la magie sadida guide le héros vers les survivants. Le chef Orobranche "
           "explique que Corruption a fait des Sadidas ses élus ; la prêtresse Monotropa enseigne que, selon Corruption, la mort et la "
           "putréfaction font partie du cycle de la vie. L'ermite Dogabah révèle que l'Arbre de mort est une bouture de l'arbre de "
           "vie du Monde des Douze, et qu'il asservit les esprits faibles."))
S.append(P("Au cœur de l'arbre, le héros trouve Rathrosk, qui protège le Grand Arbre contre la corruption passant par l'arbre des "
           "vagabonds. Corruption, immortel car il se régénère à chaque mort, ne peut être vaincu que par un pouvoir divin. C'est "
           "Kernuros, petit dieu du Renouveau, qui scelle l'arbre au prix de son sacrifice ; puis il réapparaît, accompagné d'autres "
           "Kernuros. Le renouveau a fonctionné : Corruption ne peut plus corrompre d'autres arbres."))
S.append(pov("Kernuros", "Il voulait détruire l'arbre, puis comprend qu'il n'est pas mauvais en lui-même, seulement torturé. "
             "Il choisit de le sceller plutôt que de l'abattre : la même leçon que Silvosse, sauvé plutôt que tué."))
S.append(P("Ce que les quatre ont en commun", H2))
S.append(P("Aucun Cavalier n'est tué : chacun est apaisé, détourné ou privé de son outil. C'est cohérent avec ce qu'ils sont, des peurs "
           "devenues des êtres : on ne tue pas une peur, on lui retire ce qui la nourrit."))
S.append(PageBreak())

# ---------------- XVIII (ancien XXV) Néant / Fléaux ----------------
S.append(P("XVIII. Le Néant et les Fléaux", PART))
S.append(P("Le Néant", H2))
S.append(P(FAN + " " + "Selon les wikis de fans, Externam, parfois appelé le Pays Gris, juge les âmes. Celle qui n'a pas accompli sa destinée est renvoyée vers Incarnam pour une nouvelle vie ; celle dont le cycle est terminé est bannie dans le Néant, un vide infini entre les univers. Certaines âmes refusent de quitter leur passé et deviennent des fantômes."))
S.append(P("Le jeu montre que le Néant n'est pas seulement une fin. Sur Pandala, le sage Seijin Zena révèle au héros que son âme vient du Néant : elle s'est incarnée sur Incarnam en attendant d'accomplir une destinée extraordinaire (quête « Questions existentielles »)."))
S.append(P("Ce Néant donne tout son poids à plusieurs scènes du lore. La Reine cornue vit sa dernière réincarnation : si Terrakourial la libérait, elle finirait dans le Néant. Sigrid, en refusant de se réincarner, a choisi l'errance plutôt que l'oubli. Et la malédiction de Valonia condamne ses morts à ne jamais atteindre Externam."))
S.append(P("Le pays gris", H2))
S.append(P("Externam a ses lois, et même son administration. Les âmes des morts, les Mânes, attendent leur audience dans une citadelle tenue par un huissier. Une balance pèse chaque âme : si elle reste en équilibre, le Mâne peut espérer revivre (quête « Le pays gris »)."))
S.append(P("Pour y entrer vivant, il faut franchir la Blessure d'Erazal, gardée par Ilyzaelle. C'est Oskar Khas, le fantôme d'Incarnam, qui souffle au héros l'idée d'un masque mortuaire (quête « Examen de passage »). Le héros vient plaider la réincarnation du dragon blanc Dardondakal. Thanatena refuse d'abord : le dragon a été trop crédule et s'est fait berner par un Douzien (quête « Casse en Enutrosor », voir chapitre VIII)."))
S.append(P("Les Fléaux", H2))
S.append(P("Dans les quêtes de l'Éliocalypse, les « Fléaux » désignent les quatre Cavaliers. Quand Servitude demande à Thanatena de devenir le cinquième, la Mort, c'est au héros de l'en dissuader. Deux de ses arguments portent : les Fléaux sont esclaves de leur nature et ne sont pas plus libres qu'elle, et Externam a besoin de sa reine (quête « L'avis de la Mort », voir chapitre VII)."))
S.append(P(FAN + " " + "Les fans y voient des manifestations des peurs les plus profondes et des actes les plus égoïstes des Douziens. Ils seraient nés du Cauchemar des Ravageurs, le cauchemar du Dieu mort provoqué par la dissonance des Dofus."))
S.append(P("Le jeu donne sa propre version. Dans « Descendre aux cendres », le Cauchemar des Ravageurs affirme être né des peurs inconscientes du héros, avant que la Mère des Ravageurs ne l'offre aux Fléaux. Si le héros est le Dieu mort, les deux récits se rejoignent (voir chapitre XXV)."))
S.append(PageBreak())

# ---------------- XIX (ancien XXXV) Pierre tourmentée ----------------
S.append(P("XIX. La pierre tourmentée, Entropix et les Ravageurs", PART))
S.append(P("Le Cauchemar des Ravageurs", H2))
S.append(P("Dans le jeu, Draconiros le dit clairement : c'est la Mère des sept mers, la Mère des Ravageurs, qui guide les Ravageurs et « a enfanté le cauchemar ». Il ajoute plus tard que ce cauchemar est né de l'inconscient du héros (voir chapitre XXII)."))
S.append(P(FAN + " " + "Selon les wikis de fans, le Cauchemar est une dimension sans couleur du plan astral, une représentation chaotique de Bonta et de Brâkmar. Il s'ancrerait invisiblement dans les âmes des Bontariens et des Brâkmariens : sans le savoir, chaque génération l'attise. Il aurait influencé Julith et conduit le roi Léorictus à la folie."))
S.append(P("Dans le présent, les Douziens font d'étranges cauchemars. Le héros entre dans ceux de plusieurs rêveurs et rapporte des pierres à Draconiros. Il traque ensuite quatre Horlemars et les capture avec un attrape-cauchemar."))
S.append(P("L'Aurore Pourpre", H2))
S.append(P("La première grande bataille entre Bonta et Brâkmar est racontée dans un livre du jeu, « L'Aurore Pourpre ». Hyrkul y tue Ménalt, commandeur de l'Ordre du Cœur Vaillant, avec le Feu Noir, et l'aube rouge donne son nom à la bataille. Le héros la revisite dans la quête « Aux frontières du réel », où des Xélors, les Enfants de Many, rêvent d'une nouvelle Aurore. Un donjon permet aussi de revivre la Bataille de l'Aurore Pourpre."))
S.append(P(FAN + " " + "Selon les fans, la bataille a lieu le 12 Septange de l'an 26 et ouvre les guerres des Cités."))
S.append(P("La pierre tourmentée", H2))
S.append(P("La pierre tourmentée n'est pas l'origine du Cauchemar : elle vient après, et d'un endroit inattendu. C'est le héros lui-même qui l'a rapportée du futur. Draconiros explique que son essence se mêle à celle du démon. Vidée de sa substance, elle a nourri les Cavaliers avant qu'ils ne s'incarnent. Les quatre Fléaux s'en servent pour asservir la conscience du Monde des Douze."))
S.append(P("Pour briser leur pacte, le héros, aidé de Septange et de sa fille Pandora, sème la discorde entre les Cavaliers dans la caverne de la conscience, puis bat le Tourment Éliocalyptique (quête « Prise de conscience »). Le Veilleur Martalo prévient pourtant que neutraliser les Cavaliers n'empêchera pas l'Éliocalypse ; cela peut seulement changer le futur."))
S.append(P("Entropix, l'enfant du paradoxe", H2))
S.append(P("Le héros assiste à sa naissance. Au Mégalithe du Xélorium, Fraktale touche un « pixel perpétuel », et un petit chronomorphe apparaît, qui se met à le suivre (quête « Chaque chose en son temps »). Entropix ne parle pas : il affiche des mots ou des symboles sur ses pixels. Grâce à lui, le héros remonte le temps et libère Martalo d'une boucle temporelle ; le Veilleur voit en lui « une singularité douée de conscience » (quête « Ce sera mieux avant »). Plus tard, Entropix sauve in extremis le héros et le Veilleur Joullier des Cavaliers."))
S.append(P("Draconiros révèle d'où il vient. Quand la pierre est confiée aux Fléaux, elle crée un paradoxe : un morceau de temps se détache d'un songe de Senga Egrab, passe par le Xélorium et arrive dans le Monde des Douze. S'il reste, les prophéties s'effaceront des mémoires, et les Cavaliers pourront revenir sans que personne y soit préparé."))
S.append(P("Pour que tout ne recommence pas, il doit disparaître : le héros s'excuse, Entropix, apeuré, puise dans le Dofus, et le héros doit l'affronter devant une faille temporelle. Il en reste un fragment, le Pixel d'Entropix, que l'Envoyée de Xélor remet au héros et qui ouvre des anomalies cachées. Après « Un héritage tourmenté », Entropix réapparaît pourtant, transformé, pour orienter le héros vers Allisterine."))
S.append(pov("Entropix", "Né par accident, il aide ceux qui doivent le détruire. C'est l'un des personnages les plus tragiques de l'Éliocalypse : un fragment de rêve qui n'a jamais demandé à exister."))
S.append(PageBreak())

# ---------------- XX (ancien XXII) Veilleurs ----------------
S.append(P("XX. Les Veilleurs, les Voyageurs et la Fratrie des Oubliés", PART))
S.append(P("La boîte à douze faces que Servitude convoite a une histoire plus ancienne, racontée dans les quêtes du Dofus des Veilleurs."))
S.append(P("L'Explorancienne et la Fratrie", H2))
S.append(P("L'Ordre des Voyageurs explore les dimensions divines. Tout commence par une disparition : l'archéologue Vardo, parti chercher une relique pour l'Explorancienne, chef de l'Ordre, est retrouvé prisonnier sous l'océan. Il révèle que l'Explorancienne s'appelle en réalité Écho, et qu'elle dirige une guilde secrète, la Fratrie des Oubliés (quête « Le disparu de Sufokia »)."))
S.append(P("Un messager invisible, dont on ne voit que les pieds, attire ensuite le héros au temple Sram. Gein le Silencieux sort d'un cercueil. Il agit pour le dieu Sram et ne parle que par bouts de papier : le premier dit « Belle journée pour mourir ! », le second qu'il a besoin d'aide (quête « Rendez-vous avec la mort »)."))
S.append(P("L'enquête mène en Enutrosor. L'agente Bloude y montre le trafic : la Fratrie vole de l'orichor raffiné. Il en faut énormément de brut pour en obtenir très peu, et selon elle l'Ordre n'a été créé que pour le collecter (quête « Secret de fabrication »). Son journal ajoute qu'Écho a falsifié un rapport au Major Qiu et envoyé les chercheurs en missions périlleuses. En Srambad, un imposteur déguisé en Gein vole même au héros les rapports qui prouvent qu'Écho surveille ses propres gradés."))
S.append(P("La légende de Méthée", H2))
S.append(P("L'histoire de la boîte est contée dans l'Historibus Compendium, au Xélorium. Méthée, une magicienne mortelle, grava les runes du « Dodécariam » et sculpta la boîte aux douze faces, capable de contenir la mémoire et une partie du pouvoir de chacun des Douze. Elle fut dénoncée avant d'y enfermer les dieux et, par la volonté de Xélor, enchaînée à un rocher pour l'éternité. La page suivante du livre est arrachée."))
S.append(P("En cherchant la page manquante, le héros suit la Voyageuse Olivie Frange jusqu'à un mégalithe où Méthée est toujours enchaînée. Olivie récite la page, comme absente. Secouée, elle quitte les Voyageurs pour chercher des réponses (quête « C'est dans la boîte »). Gein en tire la conclusion : Écho veut prendre le pouvoir de tous les Dieux."))
S.append(P("Crise d'identité", H2))
S.append(P("Devant les Voyageurs, Écho reprend sa vraie forme et fige tout le monde dans le temps ; le héros et Gein la combattent. Mais la guide des Veilleurs, Septange, révèle qu'elle-même n'est autre qu'Olivie Frange. Sur ordre de Xélor, elle efface les mémoires : Écho doit rester à la tête de l'Ordre, et la boîte doit être fabriquée, car Xélor la récupérera en temps voulu. Seul le héros s'en souviendra."))
S.append(P(FAN + " " + "Selon les biographies de fans, le vrai chef de la Fratrie serait Oropo, l'amant d'Écho, qui en serait la stratège."))
S.append(P("Le fil jusqu'à l'Éliocalypse", H2))
S.append(P("Bien plus tard, dans le Sanctuaire du dernier espoir, Martalo apprend au héros que Septange avait la garde de la boîte et qu'elle a disparu. Le jeu révèle aussi que Septange est la mère de Pandora (quête « Prise de conscience »). Le héros remonte le temps jusqu'à Pandora, que Xélor possède pour effacer la boîte de la mémoire de Servitude."))
S.append(P("Draconiros explique pourquoi le Cavalier la convoite : Servitude n'avait jamais rêvé, et c'est grâce à lui qu'elle a rêvé d'asservir les Douze. Pour l'approcher, le héros l'attire en prétendant que son chien Bavdur est blessé, puis lui rend le chien une fois sa mémoire effacée (quête « Une boîte pour les asservir tous »). Deux fois, Xélor protège la boîte en effaçant des souvenirs : celui des Voyageurs, puis celui d'un Cavalier."))
S.append(pov("Xélor", "Il laisse une conspiratrice fabriquer une arme capable d'asservir ses pairs, parce qu'il compte s'en emparer. Le « but noble » qu'invoque Septange n'est jamais précisé."))
S.append(PageBreak())

# ---------------- XXI (ancien XXX) Mage Ax ----------------
S.append(P("XXI. Le Mage Ax et l'Arbre des vagabonds", PART))
S.append(P("Le Mage Ax est l'alchimiste d'Astrub. Il apparaît à deux moments clés de l'Éliocalypse, toujours lié à l'Arbre des vagabonds, un grand kaliptus."))
S.append(P("L'auteur de l'Almanax", H2))
S.append(P("Le Mage Ax a écrit l'Almanax avec la bénédiction de la déesse Mahiya. Son frère cadet Théodoran et sa nièce, qui a travaillé avec lui, veillent sur le sanctuaire. Il a ses manies : c'est après son omelette qu'il envoie le héros dans le puits des Songes infinis, où erre un fragment de son subconscient."))
S.append(P("La corruption par les racines", H2))
S.append(P("Dans un futur imprévu, Rathrosk demande au héros de vérifier l'état de l'Arbre des vagabonds et des grands arbres dans son présent. Lui retourne dans le Grand Arbre pour ralentir la corruption, et doit vite repartir : la voix de Corruption cherche à entrer dans sa tête, alors que le héros semble immunisé. Selon Rathrosk, l'Arbre des vagabonds n'est qu'un lieu de passage, et le mal vient de la dimension de Corruption."))
S.append(P("Pour atteindre l'arbre, il faut une potion de Bivoak, du nom de son inventeur koalak, faite de feuilles de kaliptus « pour ancrer la téléportation ». Sur l'arbre, un certain Bivoak dit que ce kaliptus est devenu son foyer. Dans l'arbre du présent, un bourgeon parasite a déjà pris racine, et la Forme astrale du Mage Ax y apparaît (quête « Un pouvoir mérydique »)."))
S.append(P("Le dieu Sadida ne peut pas défaire seul l'œuvre de Corruption, trop proche de sa propre essence. Il forge une idole, et les mérydes Dek, Jébédaï, Grüg, Inkola et Eidnas y versent leur pouvoir. Avec elle, le héros éradique l'influence de Corruption à son époque."))
S.append(P("L'Arbre de mort", H2))
S.append(P("Dans la dimension de Corruption, des Sadidas se sont ralliés au « grand Putride ». L'ermite Dogabah, exilée pour s'être opposée à leur chef Orobranche, change le héros en plante pour qu'il entre dans l'Arbre de mort, né d'une bouture de l'arbre de vie (quête « Les racines du mal »)."))
S.append(P("Au retour, le héros trouve Kernuros, très affaibli, qui se présente comme le dieu du Renouveau. Le héros arrose ses fleurs et lui amène des fidèles. Kernuros juge que l'Arbre de mort n'est pas foncièrement mauvais. Il se sacrifie et disparaît en une boule d'énergie, avec laquelle le héros scelle l'arbre (quête « Mort et renouveau »)."))
S.append(P("C'est aussi sous les frondaisons de l'arbre que passe le messager de Prosperus Elementor. Rimanda remet au héros une bague à lui montrer, pour joindre son père, qui monte la garde dans l'Éther, et obtenir la rune originelle contre le Dofus créé par Kabahal dans le cauchemar."))
S.append(P("Rathrosk dans le futur", H2))
S.append(P("Dans ce futur, Rathrosk confie qu'il a passé des années à restaurer le Grand Arbre avec son amie, avec succès. Au moment du Chaos d'Ogrest, il a cherché le héros, mais n'a trouvé que son Dofus ; depuis, il se tient à l'écart des affaires des mortels. C'est l'une des rares fois où le jeu laisse entrevoir le destin du héros après l'Âge des Dofus."))
S.append(P("Le livre « Souvenirs d'entre les mondes » rappelle d'où vient son surnom de Vagabond : c'est la phénix Aure, née d'une florétoile sur une branche du Grand Arbre, qui le lui a donné."))
S.append(P(FAN + " " + "Rathrosk ne nomme pas l'amie avec qui il a restauré le Grand Arbre. Le lien d'Aure avec cet arbre fait d'elle une candidate, mais rien ne le confirme."))
S.append(pov("Rathrosk, dans le futur", "Il ne reconnaît pas d'abord le héros, puis le Dofus Argenté le convainc qu'il vient d'une autre époque. Le bourreau des Dieux est devenu jardinier : son dernier combat est pour un arbre."))
S.append(PageBreak())

# ---------------- XXII (ancien XXXIII) Kabahal ----------------
S.append(P("XXII. Kabahal et le Dofus du Cauchemar", PART))
S.append(P("Les disparus de Grobe", H2))
S.append(P("Tout commence par une enquête. Une prêtresse des Douze signale des disciples disparus. Le héros remonte la piste chez les Bworks, les Gobelins et les Porkass, jusqu'au port des Ravageurs, sur Grobe (quête « Toute possession dépossède »)."))
S.append(P("Pour approcher le chef des Possédés, il explore le Pandamonium, enivre la tavernière avec des boissons pandawas et entre dans la carcasse d'une baleine (quête « Le chant du Pandamonium »). C'est là que vit Kabahal."))
S.append(P("Le chaman possédé", H2))
S.append(P("Kabahal se présente lui-même comme « un chaman et un nécromant ». Il s'est installé dans la baleine parce que son esprit est un guide des morts, plus disponible que les Trépasseurs. Cet esprit, Bakujikera, raconte au héros qu'elle a été assassinée il y a plus de six cents ans, quand l'Horloge était encore jeune. Son squelette a été repêché, et depuis, la magie de Kabahal torture son âme."))
S.append(P(FAN + " " + "Selon les wikis de fans, Kabahal était un chaman pandawa. Les Ravageurs, les démons d'Helzbeth, auraient débarqué sur un atoll au large de Grobe pour posséder des Douziens ; les sources datent cette arrivée tantôt de l'an 541, tantôt de l'an 651."))
S.append(P("Un Dofus né d'un cauchemar", H2))
S.append(P("À partir du Cauchemar des Ravageurs, Kabahal crée un Dofus par un rituel lié à la dissonance des Dofus. Il le décrit comme « une célébration de la Dissonance », fait de sang, de larmes, de soufre et de sacrifices, sans qu'aucun dragon y ait part. Ce Dofus rend le Cauchemar inaccessible à Draconiros, le Maître des rêves. C'est un renversement complet de la règle du chapitre I : un œuf né non de l'amour, mais de la peur."))
S.append(P("Un livre du jeu l'avait annoncé. La prophétie de Senga Egrab parle de la dissonance des Dofus provoquée par Djaul, d'un cauchemar qui hantera le sommeil, de la guerre des deux cités, puis des Ravageurs qui préparent les Cavaliers. Elle se termine sur les Six, « début de la fin »."))
S.append(P("Trouver le nom du démon", H2))
S.append(P("Interrogé, Djaul nie à sa manière et renvoie le héros à l'Abecedarius Daemonica, à la lettre X. Il faut ensuite le démonologiste Ilaster Kro'Li pour obtenir le nom du démon, qu'il ne fait que chuchoter (quête « Le début de la fin »). Kro'Li ne veut pas de kamas, mais une faveur : une page du grimoire de la sorcière Rewona. Il l'avale, puis écrit la formule du sortilège."))
S.append(P("La doyenne des Huppermages, Rimanda, juge l'œuf démoniaque impossible à détruire. Il faut lui opposer l'Harmonie, grâce à la rune originelle que seul son père, Prosperus Elementor, sait graver. Prosperus veille dans l'Éther, et Rimanda envoie le héros le joindre par l'Arbre des vagabonds (voir chapitre XXI). Son messager grave dans l'esprit du héros le tracé de la rune."))
S.append(P("Reprendre le Dofus", H2))
S.append(P("Draconiros, gardien du réceptacle des Dofus, charge le héros de maîtriser ce Dofus. Le héros rééquilibre les pyramides prismatiques de Bonta pour opposer l'Harmonie à la Dissonance. Kabahal lui remet une étoile de corail, et la baleine le porte à travers l'Océan Gris, fait de cendres, jusqu'à l'archipel des Ravageurs (quête « Descendre aux cendres »)."))
S.append(P("Sous la mâchoire du cauchemar, le héros récite le sortilège trouvé avec Kro'Li. Il neutralise les Cavaliers avec l'aide d'Entropix et d'un allié providentiel, puis libère Draconiros."))
S.append(P("La fin de l'Éliocalypse", H2))
S.append(P("Draconiros juge Helzbeth, la Mère des Ravageurs, et la condamne à un sommeil sans rêve (voir chapitre V). Il révèle qu'Entropix est un paradoxe, puis combine la pierre tourmentée au Dofus de Kabahal. Il remet au héros le Dofus né de son propre cauchemar : il devra désormais veiller sur ce songe, sans espérer en faire sa marionnette. Avec le temps, prédit-il, l'esprit redeviendra un simple mauvais rêve."))
S.append(P("La quête clôt le chapitre de l'Éliocalypse et annonce un nouvel arc sur l'identité réelle du héros."))
S.append(pov("Draconiros", "Le Maître des rêves ne tue pas Helzbeth : il la condamne à un sommeil sans rêve. C'est la peine qu'il inflige à la mère des cauchemars ; et c'est un rêve à surveiller qu'il confie au héros."))
S.append(PageBreak())

# ---------------- XXIII (ancien XXXVII) Helzbeth ----------------
S.append(P("XXIII. Helzbeth et le héros, une vieille histoire", PART))
S.append(P("Avant même la révélation d'Allisterine, plusieurs quêtes de l'Éliocalypse avaient préparé le terrain. Relues à la lumière du chapitre XXV, elles changent de sens."))
S.append(P("Au détour d'un rêve perdu", H2))
S.append(P("Le premier indice vient de Grobe. La Rage de Médoroziam flaire le héros : « Je reconnais l'odeur de ton âme. Tu n'es pas celui que tu prétends être. » Puis, presque amusée, elle se demande s'il ne serait pas l'un des leurs. Dans les ruines des songes perdus, un Onigori diabolique ajoute : « La Mère veille sur toi… Elle protège les siens. »"))
S.append(P("Draconiros devine que le héros a déjà visité ces lieux, et parle d'une blessure ancienne. Cette Mère est probablement la Mère des Ravageurs, dit-il, « mais le doute est permis » (quête « Au détour d'un rêve perdu »)."))
S.append(P("Le début de la fin", H2))
S.append(P("Draconiros pose la main sur le front du héros pour voir le cauchemar : il l'influence encore, et leur lien persiste. Il suit des traces d'âme jusqu'à l'Océan Gris et reconnaît Helzbeth : « Toi qui fus reine… et qui n'es maintenant que poussière. » C'est la Mère des sept mers qui a créé ce cauchemar et guide les Ravageurs. Devant la pierre tourmentée rapportée du futur, il constate que son essence se mêle à celle du démon : c'est elle qui a permis aux Cavaliers d'asservir la conscience du Monde des Douze."))
S.append(P("Descendre aux cendres", H2))
S.append(P("Kabahal juge qu'il est temps que le héros rencontre la Mère. Avec une étoile de corail, la baleine Bakujikera lui fait traverser l'Océan Gris en écartant les cendres de son chant. Elle reconnaît sur lui l'empreinte du démon-cauchemar qui l'a tuée : « Tu portes la marque de mon bourreau », même si son aura est différente. Sur l'archipel des Ravageurs, un Démoloch devenu timonier invoque Helzbeth par la prière."))
S.append(P("Ce que dit la Mère des Ravageurs", H2))
S.extend(B([
    "Elle connaît le héros, et ne s'attendait pas à le voir sous cette forme. Elle l'éprouve en lui faisant affronter ses anciennes peurs.",
    "Elle sent en lui un feu capable de détruire des mondes. Avoir retrouvé les six Dofus n'est, pour elle, qu'une étape vers sa vraie nature.",
    "Son frère est Rushu, et c'est probablement lui qui l'a tuée (voir chapitre V).",
    "Elle justifie le cauchemar : en attisant le conflit éternel, il empêche les mortels de devenir esclaves de forces qui les dépassent. Les Ravageurs attendaient depuis des siècles, et le réveil d'Imagirorukam a tout précipité.",
    "Elle reconnaît que le cauchemar ne vient pas entièrement d'elle. Sur le plan astral, dans le froid du Long Descendre, le Cauchemar des Ravageurs révèle qu'il est né des peurs inconscientes du héros, qui en est donc le véritable créateur : « Par ta main, j'ai péri… mais par ta volonté, je suis né. »",
    "Elle dit connaître le héros depuis bien plus longtemps qu'il ne le pense. Il l'a déjà trahie autrefois, dans un passé dont il ne se souvient pas, et sa confiance en lui reste donc « toute relative ».",
    "Bloquée en Externam, elle veut se réincarner en le possédant, deux consciences partageant un même corps. Ce ne serait pas une première : « nous avons déjà expérimenté ce genre de partenariat, bien que tu ne t'en souviennes pas ». En échange, elle propose des indices sur son identité.",
]))
S.append(P("Vaincue, elle lui lance encore que détruire ce qu'il a créé est présomptueux : « tu n'étais pas seul dans l'histoire ». Draconiros la retrouve alors : « C'est donc ici que tu te caches, Helzbeth. » Elle a enfreint toutes les règles. Il ne lui en veut pas, c'est sa nature, mais il doit la punir : « Dors… pour que les Douziens se réveillent. »"))
S.append(P("Relire l'Éliocalypse", H2))
S.append(P("Tout se répond. Le Dieu mort fait un cauchemar ; Helzbeth s'en empare et y lâche ses Ravageurs ; de ce cauchemar naissent les Fléaux ; le héros qui les combat est ce dieu, et la démone qu'il a trahie autrefois veut maintenant habiter son corps. Quand Draconiros la condamne à un sommeil sans rêve, il retire à la mère des cauchemars exactement ce qu'elle avait volé : un rêve."))
S.append(PageBreak())

# ---------------- XXIV (ancien XXXVIII) Dernier Espoir ----------------
S.append(P("XXIV. Le conseil du Dernier Espoir", PART))
S.append(P("Dans le futur où l'Éliocalypse a eu lieu, une poignée de dirigeants a tenté d'arrêter les Cavaliers. Le jeu raconte leur histoire dans les livres du Sanctuaire du dernier espoir."))
S.append(P("Huit dirigeants", H2))
S.append(P("Le « Registre du sanctuaire » est écrit par Pandora, l'Explorancienne de cette époque. Bonta et Brâkmar ont été rayées de la carte, et la reine Dayatsu a été assassinée. Le lieu, protégé des Cavaliers, devient le Sanctuaire du dernier espoir, et ils ne sont plus que huit. Frida Mofette de Sufokia et le duc d'Amakna représentent leurs nations. Astrub a envoyé Allisterine, la descendante de Fallanster. Denn Kratz, Krâ Kleure et Krysaor commandent les armées des Sacrieurs, des Crâs et des Iops. Un seul dragon a répondu à l'appel, et il y a Pandora elle-même."))
S.append(P("La première bataille est un désastre. Des soldats se retournent les uns contre les autres, et le duc meurt parmi ses troupes. Krysaor défie Guerre pour que Denn Kratz puisse organiser la retraite. Les morts serviront à la forge de Guerre, et les survivants deviennent esclaves de Servitude."))
S.append(P("À quatre voix contre une, le conseil décide d'explorer les domaines des Cavaliers. Frida et le dragon rapportent l'orichor des portails. Allisterine prend le désert de Misère, Frida le monde de Guerre, Kleure, à contrecœur, le domaine de Corruption, et le dragon la galère de Servitude. Un « Historique des exécutions » aligne ensuite, date après date, la mort de Denn Kratz."))
S.append(P("Pandora laisse aussi des notes plus intimes. Allisterine, âgée, a perdu tous ses proches et contemple souvent son médaillon, son seul lien avec le monde d'avant. Pandora, à qui Xélor a épargné le passage des ans, s'amuse de penser qu'elle pourrait être sa grand-mère. Le portail vers la création du pacte fonctionne grâce à Otomaï, aux six Dofus et à Joullier, un Veilleur que Pandora ne pardonne pas d'avoir trahi Xélor."))
S.append(P(FAN + " " + "Selon les wikis de fans, le conseil découvre que les Cavaliers tirent leur puissance d'un pacte et de la pierre tourmentée. Il emprunte un tunnel temporel pour remonter à la création du pacte, mais échoue : tous sont éliminés, sauf Draconiros, fait prisonnier par Servitude."))
S.append(P("Ce que le jeu en montre", H2))
S.extend(B([
    "Draconiros est le dragon du conseil et son seul survivant : c'est lui qui est enchaîné sur la Galère de Servitude.",
    "Au présent, le héros délivre Joullier, prisonnier sur la galère, qui raconte avoir assisté à la défaite du conseil (quête « Veilleur sous surveillance »). Dans la caverne de la source, le héros découvre que le pouvoir des Cavaliers vient des Douziens eux-mêmes (quête « La source de tous les maux »).",
    "Le héros finit le travail du conseil : Septange vient avec sa fille Pandora, obtient grâce à lui un fragment de l'Esprit du Monde, puis il dresse les quatre Cavaliers les uns contre les autres pour fragiliser le pacte (quête « Prise de conscience »).",
    "Krâ Kleure est le général venu trop tard aider les Sadidas du Royaume corrompu (chapitre XVII).",
    "Allisterine a volé à Misère la relique du Dieu mort ; c'est elle qui révèle au héros sa nature (chapitre XXV).",
]))
S.append(P("Le grand débordement", H2))
S.append(P("Dans un récit officiel publié en 2020, le Veilleur Martalo, réfugié au Sanctuaire du dernier espoir, voit apparaître les silhouettes des membres du conseil, qu'il reconnaît grâce aux prophéties. Une seule manque : Allisterine. Ce récit prépare sa réapparition dans l'océan de poussière."))
S.append(P("Une famille unie", H2))
S.append(P("Pour sauver Allisterine, perdue dans l'entretemps, le héros va chercher son médaillon, béni dans la chapelle Féca et gardé par un Bélier divin. Le médaillon brille à l'entrée d'Externam comme un phare et la guide hors de l'océan de poussière. À la fin d'« Entretemps, une renaissance », Allisterine demande qu'on le remette à sa grand-mère, Allisteria. Fille de Fallanster, Allisteria n'a jamais connu sa mère. Le héros le lui porte à Astrub : c'est à elle qu'il était destiné à l'origine."))
S.append(P("Une famille se trouve ainsi réunie à travers les époques, au moment même où le héros apprend qu'il a, lui, oublié la sienne."))
S.append(PageBreak())

# ---------------- PARTIE 4 ----------------
S.append(Spacer(1, 6*cm))
S.append(P("Quatrième partie", SUB))
S.append(P("Le Prologue : le Dieu mort et la Reine cornue", TITLE))
S.append(PageBreak())
# ---------------- XXV (ancien XXXIV) Le héros ----------------
S.append(P("XXV. Qui est le héros ? Le Dieu mort", PART))
S.append(P("Les deux quêtes qui précèdent directement « La bête au bois dormant » dans la chaîne du Sylvestre ne parlent plus des "
           "Dofus : elles parlent du héros lui-même. Ce chapitre en est le cœur."))
S.append(P("Au détour d'un rêve perdu : la marque de l'enfer", H2))
S.append(P("Devant le réceptacle des Dofus, Draconiros demande si les six Dofus réunis et leur gardien pourraient arrêter une "
           "invasion démoniaque : selon lui, ils peuvent accomplir presque tous les miracles, à condition de le vouloir vraiment. "
           "Selon la voie choisie, c'est Mériana, Rathrosk, Djaul, Lachandi, Septange ou Rimanda qui a guidé la destinée du héros. Ce personnage lui demande s'il est prêt à se tourner vers ce qui a été oublié, et lui confie un coffret que lui seul "
           "pourra ouvrir, au bon moment."))
S.append(P("La déesse Sacrieur perçoit dans son aura une part sombre, la marque de l'enfer, et l'accuse de faire allégeance à "
           "Rushu. Après le combat contre la Douleur persistante, un Onigori diabolique révèle que « la Mère » veille sur lui, car "
           "il fait partie de ses rangs. Enfin, la Rage de Médoroziam, part d'ombre du Dark Vlad, affirme que le héros pourrait être un démon lui aussi, mais refuse d'en dire plus : trop de regards se posent sur lui. La Mère des Ravageurs, dit-elle, "
           "brûle de le rencontrer."))
S.append(P("Entretemps, une renaissance : la révélation", H2))
S.append(P("La baleine de Grobe entend une voix qui appelle le héros, celle d'une personne qui n'existe pas encore : Allisterine, "
           "membre du conseil du Dernier Espoir, perdue dans l'océan gris de l'entretemps. La déesse Féca explique que ce qui la "
           "retient n'est pas son médaillon, mais une relique convoitée par Misère. Allisterine est donc la voleuse du sac "
           "lumineux du chapitre XVI."))
S.append(P("En Externam, Allisterine parle au héros comme à un dieu. Il n'a pas besoin des Dofus pour être l'égal d'un dieu, dit-elle, "
           "car il en est un : le Dieu de la mort. Quand elle lui fait toucher la relique du Dieu mort, sa véritable apparence se "
           "révèle. Le coffret reçu au début contient un os identique à la relique ; les deux fusionnent. Le héros comprend qu'il "
           "possédait depuis le début une relique de lui-même, datant de l'époque où il était un dieu, et que d'autres fragments "
           "de son corps sont dispersés sur le Monde des Douze. Grâce à ce pouvoir, il affronte seul les quatre Cavaliers. "
           "Allisterine part sans regrets, heureuse d'avoir rencontré « le dieu oublié »."))
S.append(P("Ce que cela change", H2))
S.extend(B([
    "<b>Les Cavaliers.</b> Ils sont nés du cauchemar d'un dieu mort. Si le héros est ce dieu, les Fléaux sont ses propres "
    "cauchemars, et le Dofus qu'il reçoit à la fin de l'Éliocalypse, « né de son propre cauchemar », prend un sens littéral.",
    "<b>Misère.</b> Le sac lumineux qui absorbait sa vie contenait une relique du Dieu mort : un fragment du héros.",
    f"<b>Helzbeth.</b> {FAN} Selon le wiki de fans, bloquée en Externam, elle veut se réincarner en prenant possession de la "
    "réincarnation du Dieu mort. Le jeu montre qu'elle veut se réincarner en possédant le héros : les deux affirmations "
    "désignent la même personne.",
    f"<b>Médoroziam.</b> {FAN} Médoroziam aurait trouvé un os de dieu mort, « mort avant le début des temps », et l'aurait enterré sur le Monde des Douze avant d'être tué par Rushu. Le dieu Ouginak aurait ensuite brisé l'os entre ses crocs. Aucune source ne "
    "dit s'il s'agit du même dieu.",
]))
S.append(P("Note sur Senga Egrab : les sources récentes désignent ainsi une prophétesse dont le songe a laissé échapper "
           "Entropix, et non le Dieu mort.", NOTE))
S.append(pov("Allisterine", "Elle a volé une relique à Misère, s'est perdue entre les époques, et n'a tenu que pour rendre au "
             "héros ce qu'il avait oublié. Pour elle, le porteur des Dofus n'a jamais été un simple mortel."))
S.append(PageBreak())

# ---------------- XXVI (ancien VII) ----------------
S.append(P("XXVI. L'ambre de Terrakourial et le Prologue", PART))
S.append(P("Dans la Forêt Maléfique, le sceau de Terrakourial est menacé. Un feu s'y est déclaré, puis des flammes glaciales "
           "alimentées par l'Esprit boutefeu, qui refuse de s'arrêter ; avec l'aide de Surivitna, de Koumiho et d'Inali, le héros "
           "finit par l'éteindre. Grâce à l'Anneau Ocre d'Otomaï, il fusionne ensuite avec le bloc d'ambre et découvre ce qu'il "
           "retient : la Reine cornue, une démone. La prison tient."))
S.append(P("Qui est la Reine cornue ?", H2))
S.append(P("La Reine cornue est la sœur d'Helzbeth et de Rushu. Quand Rushu décida d'éliminer toute sa famille, elle fut envoyée "
           "en Externam, comme sa sœur. Mais contrairement à Helzbeth, elle se réincarna dans le Monde des Dix, à l'Âge primitif. "
           "Souveraine sans royaume, discrète, elle chassait dans la forêt de Terrakourial."))
S.append(P("Le rêve du dragon", H2))
S.append(P("Terrakourial ne se souvient plus pourquoi il l'a scellée, et trouve ce choix paradoxal : elle ne lui avait fait aucun "
           "tort. Il rêve souvent d'une époque où la Main Grise écrasait ceux qui s'opposaient aux Dix. Une reine revenue d'entre "
           "les morts chassait dans sa forêt ; il la menaçait, elle l'ignorait. Il aurait pu la vaincre, mais elle mettait fin à sa "
           "solitude. Ils ont vécu ainsi des années, immortels, sans compter le temps."))
S.append(P("La traque", H2))
S.append(P("Selon le Vieux moussu, la rencontre avec Terrakourial donna de l'assurance à la Reine, qui commit des massacres pour "
           "impressionner le dragon. Crâ et Rathrosk la traquèrent pendant des mois. Pour la défendre, Terrakourial affronta "
           "Rathrosk et faillit mourir ; il dut la vie à l'intervention de la Reine. Folle de rage, elle faillit vaincre Crâ, mais "
           "Terrakourial l'arrêta au moment où la déesse allait dévorer le cœur d'un dieu. De longues négociations suivirent, avec "
           "la vie de la démone en jeu, et aboutirent au sceau d'ambre."))
S.append(P("Selon Crâ, la Main Grise avait marqué la Reine du signe des archontes pour avoir enfreint la plupart des lois de "
           "Thanatena ; sa réincarnation était la dernière. Crâ ne l'épargne que parce qu'elle a promis à Terrakourial de ne pas la "
           "tuer tant que la démone reste dans la forêt. Sram, lui, l'aurait aidée à échapper à sa sentence pendant des siècles, "
           "avant de la trahir."))
S.append(P("Le second sceau", H2))
S.append(P("Le héros empêche Dark Vlad et Hell Mina de libérer la Reine. Dans l'ambre, elle le hait : Terrakourial l'a enfermée deux "
           "fois, la seconde grâce au sceau renouvelé par le héros. Le dragon dit n'avoir aucun regret, mais reconnaît une dette "
           "envers elle. La libérer romprait sa promesse et la condamnerait au Néant ; il lui propose donc de rejoindre son rêve. "
           "Il met en garde contre Médoroziam, qui verra mal qu'on ait empêché la libération de sa sœur."))
S.append(pov("Terrakourial", "Il a choisi l'enfermement plutôt que la mort pour celle qui avait brisé sa solitude. Il ne regrette "
             "rien, mais il sait qu'il lui doit la vie : le rêve qu'il lui offre est sa seule façon de tenir à la fois sa promesse "
             "à Crâ et sa dette envers elle."))
S.append(P("C'est sur cette histoire d'amour scellée dans l'ambre que s'ouvre le Prologue des Dofus, « La bête au bois dormant », "
           "porte d'entrée vers l'histoire du Dom de Pin."))

# ---------------- XXVII (ancien XXXIX) Akeranzu ----------------
S.append(P("XXVII. L'Akeranzu et les passages entre les mondes", PART))
S.append(P("La route des âmes", H2))
S.append(P(FAN + " " + "Selon le wiki de fans, l'Akeranzu est la route des âmes de Pandala : un fleuve qui prend sa source sur le plan matériel et coule jusqu'à l'Éther, en traversant la mer de poussière, le rêve des morts et les songes oubliés. L'élixir des Trépasseurs permet de le voir ; Karon, le plus vieux des Trépasseurs, propose de le remonter."))
S.append(P("Le jeu fait réellement descendre le fleuve au héros. Après avoir bu l'élixir des Trépasseurs, il reçoit la bénédiction « Je vois des gens qui sont morts » et peut suivre la route des âmes jusqu'au ponton brumeux de Karon. La traversée coûte 4 444 kamas, et qui marchande y laisse la vie (quête « Jusqu'à leur dernier soupir »)."))
S.append(P("Sur la jonque fantôme, des Lémures attaquent pour voler le fluide spirituel des passagers. Une halte mène dans le rêve des morts, une version rêvée de l'ancienne Grobe, où les Pandawas venaient honorer leurs ancêtres."))
S.append(P("La quête raconte aussi l'histoire du Guide errant, un samouraï qui avait trahi un maître sans doute cruel. Toute sa vie, la Kitsoune Koumiho l'avait suivi. Après sa mort sur Grobe, il est devenu gardien de la grande traversée (voir chapitre XV)."))
S.append(P("Un fleuve au cœur du lore", H2))
S.extend(B([
    "Les Ravageurs quittent le Cauchemar en traversant l'Akeranzu, puis se laissent porter jusqu'à l'atoll des Possédés.",
    "La mer de poussière qu'il traverse est celle où la baleine de Grobe entend la voix d'Allisterine. Grâce à un médaillon, le héros sort Allisterine de ces eaux poussiéreuses et la guide vers les portes d'Onékros (quête « Entretemps, une renaissance », voir chapitre XXV).",
    "Dans « Au détour d'un rêve perdu », Draconiros explique que le héros a déjà traversé une contrée onirique pendant son voyage sur l'Akeranzu, et qu'il est lié à celui ou celle qui l'a créée. Il pense à la Mère des Douleurs.",
]))
S.append(P("Les autres passages", H2))
S.append(P("L'Akeranzu n'est pas la seule porte entre les mondes. Pour entrer dans le Cauchemar des Ravageurs, il faut jeter un Rêve d'harmonie dans un puits démoniaque et placer les douze classes sur un pentacle. La statue du Ch'Tyx ouvre alors les yeux, et le héros doit soutenir son regard (quête « Le poids de son regard »)."))
S.append(P("À la Taverne du Pandazaap, un bocal posé sur le comptoir mène à l'Éther, à la croisée des mondes : une route sinueuse entre le monde des esprits et le Monde des Douze. Le héros y croise le Grandapan et les dragons Imagiro et Orukam, protecteurs de Pandala (quête « À la croisée des mondes »)."))
S.append(P("La brèche de Médoroziam", H2))
S.append(P(FAN + " " + "Selon un récit humoristique repris par les fans, Médoroziam, démon à tête de canidé, voulut enterrer un os en plein dans l'univers : en creusant, il déchira la trame de l'Univers et ouvrit une brèche vers le monde des démons."))
S.append(P(FAN + " " + "Rushu exploite aussi ces failles. Selon les fans, en l'an 24, Karibd et Silar ouvrent un portail vers la Shukrute, et sa première invasion du Monde des Douze échoue face à Goultard."))
S.append(PageBreak())

# ---------------- PARTIE 5 ----------------
S.append(Spacer(1, 6*cm))
S.append(P("Cinquième partie", SUB))
S.append(P("Valonia et le Dofus Sylvestre", TITLE))
S.append(PageBreak())
# ---------------- XXVIII (ancien VIII) ----------------
S.append(P("XXVIII. Valonia : la lance, le roi et l'arbre", PART))
S.append(P("Le roi Arthodan et la Main Grise", H2))
S.append(P("Il y a longtemps, Valonia était une seule île, gouvernée par le roi Arthodan. Monté sur le trône à dix-huit ans, juste "
           "et aimé, il ne croyait pas aux Dieux : ils ne protégeaient pas son peuple lors des mauvaises récoltes, alors que leurs "
           "prêtres vivaient dans l'abondance. Il décida d'affranchir son peuple de la croyance divine. Un dragon terrorisait "
           "Valonia ; Arthodan le combattit sept jours et sept nuits, armé de la lance Heimër, et le vainquit, ce qui fit de lui "
           "l'ennemi des Dieux. Rathrosk, appelé la Main Grise, se présenta alors comme l'exécuteur de la sentence divine. Il "
           "réduisit en poussière le roi et ses douze gardes, puis maudit l'île : les âmes qui y meurent y errent sans repos."))
S.append(P(f"La lance Heimër a brisé Valonia en trois îles : Albuera, Ereboria et Ephedrya. {FAN} Le wiki de fans situe cette "
           "fracture il y a environ mille ans."))
S.append(P("Les sept Forgelances", H2))
S.append(P("Des émissaires douziens débarquent sur l'archipel pour une mission inconnue. Beaucoup meurent ; une vision de fin du "
           "monde fait fuir les autres. Sept atteignent le sommet du mont d'Albuera, où une lance immense est plantée dans la roche. "
           "Au lever du soleil, ils frappent ensemble un feu de leurs marteaux, et chaque coup forge une Lance du Serment : Noa, "
           "Sigel, Jormun, Elding, Ydra, Muspel et Mani. Ils redescendent Forgelances, liés au serment de transmettre la prophétie "
           "et de s'affranchir des Dieux. Mais la Lance Originelle, façonnée par les souvenirs des anciens Valoniens, s'épuise à "
           "mesure que ces souvenirs disparaissent."))
S.append(P("La colonie, la forêt et la corruption", H2))
S.append(P("Sur Albuera, la colonie de la Nouvelle Albuera exploite la forêt. Les animaux, menés par le Rakoopeur, roi de la "
           "Futaie enneigée, s'organisent en rebelles pour la défendre. Sur Ephedrya, la sorcière exilée Belladone enlève des enfants "
           "et les enferme dans des livres menant à l'Imaginarium ; certains, restés là-bas une quinzaine d'années, en reviennent "
           "vieillis. Sur Ereboria, la reine nimbo Nascherite doit inhumer le roi Skori avec toutes ses armes pour que les âmes "
           "nimbos puissent enfin rejoindre l'Externam avec Karon le Trépasseur."))
S.append(P("Le véritable ennemi est ailleurs : la Jarl Gidrud rappelle que l'ennemi commun est la corruption de la forêt, pas les animaux. "
           "Il y a dix-sept ans, le Forgelance Magni, porteur de la lance Muspel, vint éradiquer une menace dans la forêt. Le jeune "
           "Thorbjarn le suivit et le gêna ; Magni dut choisir entre sauver l'enfant et sauver le Grand Arbre de la corruption. "
           "Il abattit l'arbre contaminé. Thorbjarn s'en sent encore responsable."))
S.append(P("Le Serment renouvelé", H2))
S.append(P("Le héros réunit les sept porteurs des Lances du Serment. Les deux derniers sont Namuna, qui reforge Jormun dans la Forge astrale du Wukin et du Wukang, et Ilyzaelle, gardienne de la Blessure d'Erazal : le roi Beldarion la remplace à son poste. Les "
           "Forgelances renouvellent leur serment ; dans la conscience d'Heimër, le héros repousse l'Avatar du Reliquaire, qui "
           "voulait ramener la Lance en Externam. La Lance n'est plus menacée."))
S.append(P("Le Dom de Pin", H2))
S.append(P("Sur Albuera vit Gobdepin, un gobelin collectionneur de Dofus. Après la rencontre avec Grunob, directeur d'école, et son ancien élève, le "
           "scribe Gobalden, Gobdepin confie au héros l'un de ses trésors pour le protéger des rebelles de la Futaie : une pomme de "
           "pin qu'un gobelin prétend être un œuf de dragon. C'est le Dom de Pin."))
S.append(P(f"{FAN} D'après le wiki de fans, ce n'est pas une simple pomme de pin : le Dofus Sylvestre serait né de l'amitié entre "
           "Silvosse et un arbre ancien, le père des pins d'Albuera. À la disparition de l'arbre, ses pouvoirs se seraient éteints "
           "jusqu'à ce qu'il redevienne un simple réceptacle, le Dom de Pin."))
S.append(PageBreak())

# ---------------- XXIX (ancien IX) ----------------
S.append(P("XXIX. Silvosse et la naissance du Sylvestre", PART))
S.append(P("Les signes", H2))
S.append(P("Tout commence par un enfant perdu : Simple, le fils de Saule, caché dans le Bois des Arak-haï, que le héros ramène au "
           "temple Sadida. Les Arak-haï se multiplient ; leur reine Nyée a été ensorcelée. Silvosse, protecteur du mois de Flovor, "
           "n'arrive plus à se faire comprendre des plantes de la Forêt Sombre. Le héros les interroge à sa place et découvre que "
           "le Chêne Mou a été manipulé par une poupée envoyée par le Dieu Feuillu. Cette poupée l'a poussé à se méfier de Silvosse, accusé d'avoir conclu un pacte avec les Bontariens."))
S.append(P("Cornelia Granpa, prisonnière des ronces, mène le héros vers un œuf noir confié à une Sadida corrompue, adepte de la "
           "Fonge Noire. La secte est démasquée, la fanatique vaincue, et l'œuf remis au Maître Corbac. Silvosse demande ensuite au "
           "héros de méditer dans la forêt de Plantala pour apaiser les esprits, et de ramener chez lui la pousse d'un bûcheron "
           "pandawa ; l'ambre spirituel est purifié."))
S.append(P("La trahison", H2))
S.append(P("Au château d'Amakna, des champs pourrissent et des paysans disparaissent, parfois changés en Abraknydes. Simple, devenu "
           "disciple sadida, tente de protéger les champs avec des grigris et un terreau magique venu de Grobe. Un esprit "
           "malfaisant se révèle, puis Silvosse en personne. Le héros l'accuse d'être lié au Cavalier Corruption, mais Silvosse prend la "
           "défense du Cavalier : pour lui, les Douziens menacent la nature, et les maladies des céréales sont une arme contre eux. Simple lui "
           "reproche de sacrifier inutilement les plantes. Silvosse le tue, avec son Abraknyde, et disparaît."))
S.append(pov("Silvosse", "Il ne se voit pas comme un traître. Pour lui, ce sont les Douziens qui menacent la nature, et les "
             "maladies des céréales ne sont qu'une arme pour la défendre. Simple, en lui "
             "reprochant de sacrifier inutilement les plantes, touche précisément ce qu'il croit protéger, et Silvosse "
             "le tue."))
S.append(P("Qui nous protège du Protecteur ?", H2))
S.append(P("Au temple Sadida, Epuop Tik comprend que Corruption influence Silvosse. Au temple Xélor, Amine révèle comment appeler "
           "les Protecteurs des mois. Maïmane apparaît : il faut l'aide des Dieux pour arrêter Silvosse, et reforger le Ménologium, "
           "un bouclier qui protège de la corruption. Le héros rassemble les Sigils des douze Protecteurs, de Jiva à Djaul, puis "
           "les douze morceaux du Ménologium dans l'Horloge de Xélor. Le bouclier, reforgé, reçoit la bénédiction des quatre saisons "
           "et celle de Mahiya."))
S.append(P("Flovoraison : le réceptacle", H2))
S.append(P("Au temple Eniripsa, Elya Wood explique qu'il faut un réceptacle pour soigner Silvosse : le Dom de Pin. Dans la sylve "
           "céleste, la déesse Eniripsa et le dieu Sadida expliquent le rituel. Le héros retrouve quatre graines du grand arbre "
           "d'Albuera, renoue le pacte avec les champignons de Valonia et dompte les esprits sauvages. Il dépose le Dom de Pin et "
           "les graines dans la grande fleur de la sylve. Le Dom de Pin se régénère en Dofus Sylvestre, puis devient le Dofus "
           "Verdoyant."))
S.append(P("Le soin et la graine", H2))
S.append(P("Le héros affronte Silvosse, non pour le vaincre mais pour le libérer. Le fantôme de Simple, l'enfant qu'il a tué, "
           "demande qu'on lui donne le Dofus Verdoyant. Silvosse est soigné et se libère de la corruption. Il offre au héros le "
           "Dofus Sylvestre et lui demande de planter une graine, avec l'aide des six Dofus primordiaux, à l'endroit où Magni avait abattu "
           "le Grand Arbre d'Albuera. Un petit pin y apparaît."))
S.append(P("L'histoire se referme ainsi sur elle-même : l'arbre que Magni dut abattre pour arrêter la corruption repousse grâce "
           "au gardien des six Dofus, et le protecteur de la nature, corrompu, est sauvé par l'enfant qu'il avait tué.", QUOTE))
S.append(PageBreak())

# ---------------- PARTIE 6 ----------------
S.append(Spacer(1, 6*cm))
S.append(P("Sixième partie", SUB))
S.append(P("Portraits et repères", TITLE))
S.append(PageBreak())
# ---------------- XXX (ancien XIV) Rathrosk ----------------
S.append(P("XXX. Rathrosk, le dragon paradoxal", PART))
S.append(P("Aucun personnage ne traverse autant d'arcs que Rathrosk, et aucun n'y joue des rôles aussi opposés. Il est tour à tour "
           "le bourreau et le sauveur, le chasseur et le protecteur. Ce chapitre rassemble ses visages."))
S.append(tbl([
    ["Visage", "Ce qu'il fait", "Arc"],
    ["Fils de la Mort", "Né en Externam, fils de Thanatena et petit-fils du Grand Dragon ; il entend la voix des morts.", "I, XXVIII"],
    ["Ami d'Aure", "Sans nom, il est nommé par la phénix Aure ; à sa mort, il crée l'œuf qui la ramène à la vie (Argenté Scintillant).", "I"],
    ["Bourreau des Dieux", "Parti en Ingloriom pour devenir un dieu, il devient la Main Grise ; Aure désapprouve et ils se séparent.", "XXVIII"],
    ["Chasseur", "Avec Crâ, il traque la Reine cornue et manque de tuer Terrakourial.", "XXVI"],
    ["Exterminateur", "Il fait tomber Valonia et Arthodan ; une malédiction condamne les âmes de l'île à errer.", "XXVIII"],
    ["Sauveur", "Il arrache le héros aux Nordes et lui propose de s'affranchir du destin.", "XIV"],
    ["Protecteur", "Protecteur d'Astrub, seul dragon qui ne soit pas l'ennemi des Nimbos ; il s'inquiète des grands arbres.", "I, XVI"],
], [3.2*cm, 11.2*cm, 2.6*cm]))
S.append(P("Karon s'en souvient très bien : quand Rathrosk a anéanti le peuple de Valonia, la Grande Faucheuse a vu d'un très "
           "mauvais œil l'excès de zèle de son fils, qui arrachait tant d'âmes au cycle des réincarnations. La relation entre la Mort "
           "et son fils est donc houleuse, ce qui éclaire le paradoxe : même la Mort trouve qu'il est allé trop loin."))
S.append(pov("Rathrosk", "Il propose au héros de mourir pour s'affranchir du destin, mais lui laisse une chance s'il prouve qu'il "
             "peut tenir tête aux trois Nordes. Pour lui, la liberté vaut plus que la vie : c'est le choix qu'il a fait lui-même en "
             "quittant le service des dieux."))
S.append(pov("Sigrid, le chevalier de l'Automne", "Elle a refusé de se réincarner pour ne pas oublier, notamment Rathrosk. Que "
             "la plus grande guerrière d'Astrub préfère l'errance à l'oubli du dragon dit beaucoup de ce qu'il a été pour la cité."))
S.append(PageBreak())

# ---------------- XXXI (ancien XVII) Aure ----------------
S.append(P("XXXI. Aure, la phénix et le fils de la Mort", PART))
S.append(P("Le Dofus Argenté Scintillant est né d'un deuil. Le jeu raconte l'histoire dans deux livres, les « Souvenirs d'entre les mondes »."))
S.append(P("La florétoile", H2))
S.append(P("Aure, la première des phénix, guide les âmes des défunts. Elle naît d'une florétoile sur une branche du Grand Arbre. Rathrosk, le fils de Thanatena, métamorphosé en écureuil, a attendu son éclosion, et c'est le premier mot d'Aure qui donne son nom au dragon. Ils voyagent ensemble à travers le Krosmoz."))
S.append(P("À la mort d'Aure, Rathrosk parcourt le Pays Gris, menace les dieux et supplie les Nordes, qui restent inflexibles ; Atroskulda, elle, souriait. Le dragon crée alors un œuf d'argent d'où Aure revient à la vie, et depuis, la phénix meurt et renaît de ses cendres. Par son chant, elle lui apprend la compassion : il pleure pour la première fois."))
S.append(P("En Externam, Aure demande à Thanatena d'aider les âmes errantes. La reine des morts érige des statues à l'image de la phénix, qui ressuscitent ceux dont l'heure n'est pas venue : ce sont les statues de phénix que les joueurs connaissent."))
S.append(P("La séparation", H2))
S.append(P("C'est Enutrof qui vante à Rathrosk le statut de dieu. Le dragon part pour l'Ingloriom et devient le bourreau des Dix, sous le nom de Main Grise. Aure, vouée à sauver les âmes, se sépare de lui. La rupture vient un siècle plus tard, quand Rathrosk exécute un dieu mineur. L'ami qui l'a ramenée de la mort s'est mis à donner la mort au nom des Dieux."))
S.append(P("La sorcière et l'oiseau de feu", H2))
S.append(P("Un vieux récit raconte qu'une phénix offrit une pierre d'étoile à une sorcière Enutrof amoureuse du dieu Enutrof. Cette sorcière est Barda Yaga, et Mériana le dit elle-même : « elle est aussi celle qui m'a donné la vie »."))
S.append(P("Les pierres d'étoiles expliquent la traque. Dans « Le silence est d'Aure », le héros lit les deux livres et un conte trouvé au temple enutrof. Une confrérie de chasseurs d'étoiles veut capturer une phénix pour extraire des pierres solaires à la source. Aure se cache d'eux."))
S.append(P("Les retrouvailles", H2))
S.append(P("Le héros convainc le dieu Enutrof de dissoudre la confrérie. En Externam, Thanatena avoue avoir été contrariée quand son fils a ramené Aure ; elle l'a pourtant exemptée, avec les phénix, d'une loi qu'elle avait instaurée, et leur séparation l'a attristée. Elle accepte d'aider à les réunir et transforme le héros en fantôme."))
S.append(P("Sous forme humaine, Aure doute que Rathrosk ait changé, mais accepte de le revoir. Elle a souffert de le voir rejoindre l'Ingloriom ; il se dit prêt à changer. Il raconte avoir rêvé dans son Dofus et cherché la florétoile sans la trouver, puis s'être réveillé quand ses songes se sont arrêtés. Le chef des chasseurs d'étoiles se met soudain à étouffer : c'est l'œuvre de Rathrosk, qui laisse pourtant l'Enutrofor en paix. Le Dofus Argenté devient Scintillant, et brille désormais « comme un amour perdu dont la flamme brûlerait à nouveau »."))
S.append(P(FAN + " " + "Selon une fiche de fans, Rathrosk aurait aussi créé un second Dofus Argenté pour réincarner le chevalier de l'Automne, qui aurait préféré rester en Externam."))
S.append(pov("Aure", "Elle ne pardonne pas à Rathrosk ce qu'il a fait, mais elle accepte de vérifier s'il a changé. Le geste final du dragon, épargner un ennemi, est la réponse qu'elle attendait."))
S.append(P("Ce que cela change pour la suite", H2))
S.append(P("Rathrosk reparaît dans « L'avis de la Mort » : c'est lui qui conseille au héros de ne pas sous-estimer Externam, la création de sa mère pour les trois Nordes. Le héros convainc ensuite Thanatena de ne pas devenir le cinquième Cavalier (voir chapitre VII)."))
S.append(PageBreak())

# ---------------- XXXII (ancien X) ----------------
S.append(P("XXXII. Les fils rouges", PART))
S.append(P("Le destin et les Nordes", H2))
S.append(P("Les Nordes tissent la tapisserie du destin : Lachandi tient le Fuseau, Atroskulda les Ciseaux, Clothurde la Bobine. "
           "Le fil traverse tout le parcours. Ce sont elles qui ont changé le destin de Dardondakal et permis sa renaissance ; ce "
           "sont elles qui tentent de pousser le héros dans le Feu primordial ; et c'est en coupant ses fils d'argent, comme "
           "Rimanda avant lui, que le héros s'affranchit d'elles. Septange et les Veilleurs du Kontinuum rappellent que la fin du "
           "monde viendra, mais pas encore."))
S.append(P("L'Harmonie et la Dissonance", H2))
S.append(P("Les six Dofus diffusent l'Harmonie depuis leur naissance. Quand Djaul brise cette harmonie, la dissonance donne "
           "naissance au cauchemar du Dieu mort, aux Ravageurs et aux Cavaliers. Il faut à nouveau opposer l'Harmonie à la "
           "Dissonance pour maîtriser le Dofus cauchemardesque. Le Totem de l'équilibre de Maïmane et l'équilibre du Wukin et du "
           "Wukang reprennent la même idée."))
S.append(P("La Corruption", H2))
S.append(P("La corruption ronge d'abord les grands arbres du monde, puis les champs d'Amakna, puis le Protecteur Silvosse lui-même. "
           "Elle est l'œuvre du Cavalier Corruption. Sur Valonia, elle a déjà frappé le Grand Arbre d'Albuera. Le Sylvestre est la "
           "réponse : un Dofus né d'un lien entre un Protecteur et un arbre, régénéré par les Dieux de la vie, qui sert à guérir "
           "plutôt qu'à combattre."))
S.append(P("Les dragons, la mort et la réincarnation", H2))
S.append(P("Les dragons ne meurent jamais vraiment : Grougalorasalar se réincarne dans son Dofus, Dardondakal renaît une fois son "
           "destin changé, Crocoburio entre dans l'œuf de Crocabulia. Rathrosk propose même au héros de mourir pour se réincarner. "
           "Les Dofus sont à la fois des œufs, des prisons et des réceptacles d'âmes."))
S.append(P("Les Dieux et ceux qui s'en affranchissent", H2))
S.append(P("Arthodan refuse les Dieux et en meurt ; les Forgelances jurent de s'en affranchir ; Rathrosk exécute la sentence divine "
           "mais déteste le destin ; Rimanda coupe ses propres fils. Le choix final de « La fin… ou le commencement » met le héros "
           "devant la même question : suivre les Dieux, la Balance, les démons, le Kontinuum, sa propre liberté, ou accepter le "
           "destin à ses conditions."))
S.append(PageBreak())

# ---------------- XXXIII (ancien XI) ----------------
S.append(P("XXXIII. Galerie des personnages", PART))
S.append(P("La dernière colonne renvoie aux chapitres où le personnage apparaît : c'est la fiche à suivre pour retrouver toute son histoire.", NOTE))
S.append(tbl([
    ["Personnage", "Qui il est", "Rôle dans l'histoire", "Chapitres"],
    ['Mériana', "Sorcière des marécages, demi-dragonne, fille d'Enutrof", 'Guide la quête des Dofus ; mère de Furye', 'II, VIII, XI, XII, XIII, XIV, XXV, XXXI'],
    ['Furye', "Fille de Mériana, ancienne Gardienne d'Amakna", 'Sorcière manipulée par Bolgrot ; libérée par le héros', 'VIII'],
    ['Rimanda', 'Doyenne des Huppermages, Dame de Rok', "A coupé ses fils d'argent ; montre comment couper ceux du héros", 'XIII, XIV, XVI, XXV, XXXII'],
    ['Otomaï', "Alchimiste de l'arbre Hakam", "Gardien de l'Ocre ; confie l'Anneau Ocre", 'I, VIII, IX, XIII, XXVI'],
    ['Rathrosk', 'Petit-fils du Grand Dragon ; « la Main Grise »', 'A exécuté Arthodan ; sauve le héros des Nordes ; lié au Dofus Argenté', 'I, IV, VI, VII, XIV, XVI, XVII, XXI, XXV …'],
    ['Draconiros', 'Maître des rêves, fils de Prysmaradoth', "Guide l'enquête de l'Éliocalypse", 'I, IV, XVI, XVII, XIX, XXI, XXII, XXIII, XXIV …'],
    ['Lachandi, Atroskulda, Clothurde', 'Les trois Nordes', 'Tissent le destin ; veulent raviver le Feu primordial', 'XIV, XXV, XXXII'],
    ['Septange', 'Veilleuse du Kontinuum', "Annonce que la fin du monde n'est pas pour maintenant", 'VI, XIV, XVI, XIX, XX, XXV, XXXII, XXXVIII, XXXIX'],
    ['Djaul', 'Dieu démon', "Vole l'œuf d'Aguabrial ; brise l'harmonie des Dofus", 'I, V, VI, VIII, X, XIV, XVI, XXV, XXIX …'],
    ['Bolgrot', 'Dragon né du Dofus volé', 'Tue Helséphine ; contient les six Dofus ; manipule Furye', 'I, VIII'],
    ['Hyrkul / Lukryh', 'Liche, serviteur de Djaul', 'Tue Dardondakal ; vaincu par le héros', 'VIII, X, XIX'],
    ['Thanatena', 'La Mort, reine des morts', 'Tentée par les Cavaliers ; laisse renaître Dardondakal', 'I, II, IV, VI, VII, VIII, XII, XVI, XVIII …'],
    ['Helzbeth', 'La Mère des Ravageurs', "S'empare du cauchemar ; arme les Cavaliers", 'V, XVI, XIX, XXII, XXIII, XXV, XXVI'],
    ['Guerre, Misère, Corruption, Servitude', 'Les quatre Cavaliers', "Fléaux de l'Éliocalypse", 'I, VI, VII, X, XVI, XVII, XX, XXI, XXIV …'],
    ['Kabahal', 'Lié aux Ravageurs', 'Crée le Dofus du cauchemar', 'XVI, XXI, XXII, XXIII'],
    ['Maïmane', "Protecteur d'Octolliard", "Organise le sauvetage de Silvosse ; Totem de l'équilibre", 'XVI, XXIX, XXXII'],
    ['Silvosse', 'Protecteur de Flovor', 'Corrompu, tue Simple ; sauvé, donne le Sylvestre', 'XVI, XVII, XXVIII, XXIX, XXXII'],
    ['Simple', 'Fils de Saule, disciple sadida', 'Tué par Silvosse ; son fantôme demande sa guérison', 'XXIX'],
    ['Arthodan', 'Roi de Valonia', 'Refuse les Dieux ; tué par Rathrosk', 'XXVIII, XXX, XXXII'],
    ['Magni', 'Forgelance, porteur de Muspel', 'Abat le Grand Arbre corrompu', 'XXVIII, XXIX'],
    ['Nascherite', "Reine nimbo d'Ereboria", 'Doit inhumer le roi Skori avec toutes ses armes', 'XXVIII'],
    ['Gobdepin', 'Gobelin collectionneur', 'Confie le Dom de Pin au héros', 'XXVIII'],
    ['Kalisthe', 'Archère maudite par Crâ', 'Aveugle le héros ; guérie avec le sang des dragons', 'VI, XIII'],
    ['Terrakourial', "Dragon de la Terre, créateur de l'Ocre", "Scelle la Reine cornue dans l'ambre ; lui ouvre son rêve", 'I, III, IV, V, VI, VII, VIII, IX, XIII …'],
    ['Reine cornue', "Démone primordiale, sœur de Rushu et d'Helzbeth", 'Scellée sous le tumulus de la Forêt Maléfique', 'V, VI, VII, VIII, IX, X, XVIII, XXVI, XXX …'],
    ['Aure', 'Phénix, guide des âmes', "Nomme Rathrosk ; renaît grâce à l'Argenté Scintillant", 'I, VI, XXX, XXXI'],
    ['Goultard', 'Demi-dieu, fils de Iop', 'Possédé par Médoroziam, devient le Dark Vlad', 'V, VIII, X, XI, XVI'],
    ['Médoroziam', 'Démon primordial, frère de Rushu', 'Habite le Dark Vlad ; frère de la Reine cornue', 'V, X, XXV, XXVI, XXVII, XXXVIII'],
    ['Rushu', 'Seigneur des démons', 'Tue sa fratrie ; ajoute le mois de Djaul', 'I, V, VI, VIII, X, XXIII, XXV, XXVI'],
    ['Prysmaradoth', 'Dragon arc-en-ciel portant Incarnam', 'Ses écailles forment le talisman contre le Dark Vlad', 'I, II, IV, VII, XVI'],
    ["Sigrid d'Astirite", "Le chevalier de l'Automne", 'Reste combattre Guerre', 'VII, XVI, XVII, XVIII, XXX'],
    ['Allisterine', 'Membre du conseil du Dernier Espoir', "Vole la relique à Misère ; révèle au héros qu'il est le Dieu mort", 'XVI, XIX, XXIII, XXIV, XXV, XXVII, XXXVIII'],
    ['Entropix', "Chronomorphe né d'un paradoxe", 'Combat aux côtés du héros, puis doit disparaître', 'XVI, XIX, XXII, XXV'],
    ['Mage Ax', "Alchimiste d'Astrub", "Conduit le héros à l'Arbre des vagabonds", 'XXI, XXII'],
    ['Maître Corbac', 'Ancien Trépasseur', "Auteur de l'Opuscule ; remet le Glas pour appeler Thanatena", 'VII, XII, XVI, XXIX'],
    ['Kernuros', 'Petit dieu du Renouveau', "Scelle l'Arbre de mort en se sacrifiant", 'XVII'],
], [3.2*cm, 4.4*cm, 5.6*cm, 3.8*cm]))
S.append(PageBreak())

# ---------------- XXXIV (ancien XXIV) Frise ----------------
def frise():
    W, H = 470, 650
    d = Drawing(W, H)
    eras = [("Âge primitif", 650, 520, "#E6DCC8"), ("Âge des Dofus", 520, 150, "#DCE8D4"),
            ("Ère du Wakfu", 150, 60, "#DCE6EE"), ("Ère de Waven", 60, 0, "#E8DDEE")]
    for name, top, bot, col in eras:
        d.add(Rect(0, bot, 92, top - bot, fillColor=colors.HexColor(col), strokeColor=None))
        d.add(String(46, (top + bot)/2 - 3, name, fontName=fb, fontSize=8, textAnchor="middle", fillColor=BROWN))
    d.add(Line(120, 8, 120, 642, strokeColor=GOLD, strokeWidth=2))
    ev = []
    bands = {"Âge primitif": (650, 520), "Âge des Dofus": (520, 150), "Ère du Wakfu": (150, 60), "Ère de Waven": (60, 0)}
    groups = [
        ("Âge primitif", [("Aube du Krosmoz", "Le Grand Dragon et la Grande Déesse ; dix Dieux et dix démons s'incarnent", "I, II"),
                          ("Fratricide de Rushu", "Il tue ses frères et sœurs ; Helzbeth et la Reine cornue en Externam", "V"),
                          ("Aure et Rathrosk", "La phénix nomme le dragon ; l'œuf qui la ramène à la vie", "XXXI"),
                          ("La Main Grise", "Rathrosk bourreau des Dieux ; la Reine cornue scellée dans l'ambre", "XXVI, XXX"),
                          ("Les six Dofus", "Ponte des Dofus primordiaux ; règne de l'Harmonie", "I, VIII")]),
        ("Âge des Dofus", [("An 0", "Création du temps ; Rushu impose le mois de Djaul", "I, V"),
                           ("An 10", "Djaul trompe Aguabrial ; la dissonance fait naître le cauchemar du Dieu mort", "I, XVI"),
                           ("An 24–26", "Invasion des Shushus ; Aurore pourpre ; Goultard devient le Dark Vlad", "X, XIX"),
                           ("An 132", "Hyrkul tue Dardondakal", "VIII"),
                           ("Valonia", "Arthodan et Heimër ; Rathrosk maudit l'île", "XXVIII"),
                           ("Ordre des Voyageurs", "Écho démasquée ; Septange efface les mémoires", "XX"),
                           ("Époque du héros", "Quête des six Dofus ; Quatre sur six ; Six sur six ; Pandala", "VIII à XV"),
                           ("An 541 ou 651 (selon les sources)", "Les Ravageurs débarquent sur l'atoll ; Kabahal", "XXII"),
                           ("An 648–649", "Draconiros crée le Puits des Songes et enquête sur les cauchemars", "XVI"),
                           ("Éliocalypse", "Les Cavaliers apaisés ; Thanatena refuse d'être la Mort", "XVI, XVII"),
                           ("Fin de l'Éliocalypse", "Dofus du Cauchemar ; Helzbeth condamnée au sommeil sans rêve", "XXII, XXIII"),
                           ("Le Prologue", "Le héros apprend qu'il est le Dieu mort ; second sceau de l'ambre", "XXV, XXVI"),
                           ("Le Sylvestre", "Silvosse soigné ; le Dom de Pin devient le Dofus Sylvestre", "XXVIII, XXIX")]),
        ("Ère du Wakfu", [("789", "Ogrest réunit les six Dofus : début du Chaos", "XXXIX"),
                          ("969–990", "Wakfu ; retour de la Grande Déesse Eliatrope", "XXXIX"),
                          ("Vers 1000", "La Grande Vague ; futur du conseil du Dernier Espoir", "XXXIX, XXIV")]),
        ("Ère de Waven", [("1010–1023", "Waven : les Havre-Îles ; Lance Dur, roi d'Albuera", "XXXIX")]),
    ]
    for era, items in groups:
        top, bot = bands[era]
        step = (top - bot) / (len(items) + 0.5)
        for k, (t, txt, ch) in enumerate(items):
            ev.append((top - step * (k + 0.75), t, txt, ch))
    for y, t, txt, ch in ev:
        d.add(Circle(120, y, 4, fillColor=GREEN, strokeColor=colors.white, strokeWidth=0.8))
        d.add(String(132, y + 2, t, fontName=fb, fontSize=8.2, fillColor=GREEN))
        d.add(String(132, y - 8, txt, fontName=fr, fontSize=7, fillColor=colors.HexColor("#333333")))
        d.add(String(W, y + 2, ch, fontName=fi, fontSize=7, textAnchor="end", fillColor=GOLD))
    return d
S.append(P("XXXIV. La frise du Krosmoz", PART))
S.append(P("Les dates absolues viennent de chronologies de fans ; l'ordre relatif vient des quêtes. À droite, les chapitres où "
           "l'événement est raconté.", NOTE))
S.append(frise())
S.append(PageBreak())

# ---------------- XXXV (ancien XII) ----------------
S.append(P("XXXV. Chronologie interne", PART))
S.append(P("Les dates viennent surtout de chronologies de fans et doivent être prises comme indicatives. L'ordre relatif des "
           "événements, lui, vient des quêtes.", NOTE))
S.append(tbl([
    ["Quand", "Événement", "Source"],
    ["Aube du Krosmoz", "Wakfu et Stasis engendrent l'univers ; Osamodas et ses trois dragons ; Spiritia achève le monde", "Gamakna, JOL"],
    ["Âge primitif", "Naissance des dix dragons ; les poupées de Sadida ; ponte des six Dofus et règne de l'Harmonie", "Millenium, JOL"],
    ["-211", "Ponte des Dofus primordiaux ; passage de l'Âge primitif à l'Âge des Dofus", "Chronologie de fans"],
    ["An 0", "Création du temps avec l'Horloge de Xélor", "Chronologie de fans"],
    ["An 10", "Djaul trompe Aguabrial ; naissance de Bolgrot ; l'Harmonie est brisée", "Chronologie de fans"],
    ["Ensuite", "Rykke Errel tue Bolgrot ; les six Dofus sont retrouvés", "Récit officiel"],
    ["An 24–26", "Lukryh devient Hyrkul ; première Aurore Pourpre ; Goultard devient le Dark Vlad", "Chronologie de fans"],
    ["An 132", "Hyrkul tue Dardondakal", "Chronologie de fans"],
    ["Il y a environ mille ans", "Arthodan et Heimër ; Rathrosk maudit l'île ; Valonia se brise en trois", "Wiki de fans"],
    ["Il y a 17 ans", "Magni abat le Grand Arbre d'Albuera corrompu", "Quête « Par l'héritage qui vous lie »"],
    ["Époque du héros", "Quête des six Dofus ; Quatre sur six ; Six sur six ; Pandala ; Valonia", "Quêtes"],
    ["An 649", "Draconiros enquête sur les cauchemars des Douziens", "Wiki de fans"],
    ["An 651", "Les Ravageurs débarquent sur l'Atoll des possédés et recrutent Kabahal", "Wiki de fans"],
    ["Époque du héros", "Le Dofus cauchemardesque ; Silvosse corrompu puis sauvé ; le Sylvestre ; le petit pin", "Quêtes"],
    ["Ère du Wakfu", "Le conseil du dernier espoir ; chute du Panthéon ; fin de l'Éliocalypse", "Wiki de fans"],
], [3.4*cm, 10*cm, 3.6*cm]))

# ---------------- XXXVI (ancien XIII) ----------------
S.append(P("XXXVI. Lexique", PART))
S.append(tbl([
    ["Terme", "Définition"],
    ["Krosmoz", "L'univers de Dofus, né de la rencontre du Wakfu et de la Stasis."],
    ["Dofus", "« Œuf de dragon » dans la langue des dragons."],
    ["Harmonie / Dissonance", "La pulsation apaisante des six Dofus, et sa rupture provoquée par Djaul."],
    ["Feu primordial", "Flamme qui brûlait autrefois en chaque être vivant ; les Nordes veulent la raviver."],
    ["Nordes", "Les trois tisseuses du destin : Lachandi, Atroskulda, Clothurde."],
    ["Fils d'argent", "Les fils qui relient le passé, le présent et le futur d'un être."],
    ["Kontinuum", "L'ordre du temps protégé par les Veilleurs de Xélor."],
    ["Éther", "Dimension lointaine où les énergies s'équilibrent ; prison du Vide."],
    ["Éliocalypse", "La catastrophe venue du futur, portée par les quatre Cavaliers."],
    ["Cauchemar des Ravageurs", "Dimension née du cauchemar du Dieu mort (voir chapitre XXV)."],
    ["Pierre tourmentée", "Artefact confié par Helzbeth aux Cavaliers."],
    ["Dofus cauchemardesque", "Dofus créé par Kabahal à partir du Cauchemar des Ravageurs."],
    ["Wukin / Wukang", "Dimensions de l'encre et du papier liées au dragon de Pandala."],
    ["Externam", "Le monde des morts, où les âmes doivent se rendre."],
    ["Lance Originelle (Heimër)", "Lance du roi Arthodan, qui brisa Valonia ; source du pouvoir des Forgelances."],
    ["Lances du Serment", "Les sept lances forgées par les premiers Forgelances."],
    ["Ménologium", "Bouclier qui protège de la corruption, forgé à partir des Sigils des douze Protecteurs."],
    ["Protecteurs des mois", "Gardiens des douze mois du calendrier ; Silvosse protège Flovor."],
    ["Dom de Pin", "Réceptacle en pomme de pin ; forme éteinte du Sylvestre selon le wiki de fans."],
    ["Dofus Verdoyant", "Forme du Sylvestre qui sert à soigner Silvosse."],
], [4.4*cm, 12.6*cm]))
S.append(PageBreak())

# ---------------- XXXVII (ancien XX) Lieux ----------------
def icon(kind):
    d = Drawing(18, 14)
    col = {"forêt": "#4F7A3A", "cité": "#8A6A2A", "dimension": "#6B5B95", "île": "#3E7FA0", "montagne": "#7A6F65", "désert": "#C9A15A"}[kind]
    if kind == "forêt":
        d.add(Circle(6, 8, 5, fillColor=colors.HexColor(col), strokeColor=None)); d.add(Circle(12, 7, 4, fillColor=colors.HexColor("#6E9A52"), strokeColor=None))
    elif kind == "cité":
        d.add(Rect(3, 1, 5, 9, fillColor=colors.HexColor(col), strokeColor=None)); d.add(Rect(9, 1, 6, 12, fillColor=colors.HexColor("#A88A4A"), strokeColor=None))
    elif kind == "dimension":
        d.add(Circle(9, 7, 6, fillColor=None, strokeColor=colors.HexColor(col), strokeWidth=1.4)); d.add(Circle(9, 7, 2.5, fillColor=colors.HexColor(col), strokeColor=None))
    elif kind == "île":
        d.add(Rect(0, 0, 18, 5, fillColor=colors.HexColor(col), strokeColor=None)); d.add(Circle(9, 5, 5, fillColor=colors.HexColor("#C9B98A"), strokeColor=None))
    elif kind == "montagne":
        from reportlab.graphics.shapes import Polygon
        d.add(Polygon([1, 1, 9, 13, 17, 1], fillColor=colors.HexColor(col), strokeColor=None))
    else:
        d.add(Rect(0, 1, 18, 4, fillColor=colors.HexColor(col), strokeColor=None)); d.add(Circle(13, 10, 3, fillColor=colors.HexColor("#E0B040"), strokeColor=None))
    return d
S.append(P("XXXVII. Glossaire illustré des lieux", PART))
S.append(P("Les pictogrammes indiquent le type de lieu : forêt, cité, île, montagne, désert ou autre dimension.", NOTE))
LIEUX = [
    ("forêt", "Forêt Maléfique", "Où Terrakourial a scellé la Reine cornue dans l'ambre.", "XXVI"),
    ("forêt", "Bois des Arak-haï", "Domaine de Silvosse, où le héros retrouve Simple.", "XXIX"),
    ("cité", "Astrub", "Cité protégée par Rathrosk ; patrie du chevalier de l'Automne.", "I, XVI, XXX"),
    ("cité", "Brâkmar", "Cité démoniaque élevée en une nuit par Djaul et Rushu.", "V"),
    ("cité", "Château d'Amakna", "Où les champs pourrissent et où Silvosse tue Simple.", "XXIX"),
    ("montagne", "Tour des Chants Pétrifiés", "Où les Cavaliers appellent Thanatena.", "XVI"),
    ("île", "Valonia", "Île maudite par Rathrosk ; terre des Forgelances.", "XXVIII"),
    ("île", "Pandala et Grobe", "Royaume du Domakuro, île du Dorigami.", "XV"),
    ("désert", "Désert de Misère", "Oasis gardée par les collecteurs d'impôts.", "XVI"),
    ("dimension", "Externam", "Royaume des morts de Thanatena ; Hall des Valeureux, Reliquaire.", "XVI, XXXI"),
    ("dimension", "Plan astral", "Rêve du Dragon et Puits des Songes de Draconiros.", "XVI"),
    ("dimension", "Galère de Servitude", "Navire où Draconiros est enchaîné.", "XVI"),
    ("dimension", "Blessure de Guerre", "Champ de bataille de Guerre et des Lyéros.", "XVI"),
    ("dimension", "Shukrute", "Plan des démons, laissé par les Dieux à Rushu.", "V"),
    ("dimension", "Sylve céleste", "Jardin d'Eniripsa et de Sadida où renaît le Sylvestre.", "XXIX"),
]
rows = [["", "Lieu", "Ce qui s'y passe", "Chap."]] + [[icon(k), n, t, c] for k, n, t, c in LIEUX]
S.append(tbl(rows, [1*cm, 4*cm, 9.6*cm, 2.4*cm]))
S.append(PageBreak())

# ---------------- XXXVIII (ancien XIX) Mystères ----------------
S.append(P("XXXVIII. Ce que le jeu laisse en suspens", PART))
S.append(P("La boîte à douze faces et le projet Méthée", H2))
S.append(P("Dans le jeu, la boîte est liée au « projet Méthée ». Martalo s'étonne que le héros la connaisse, car à "
           "son époque elle n'est pas encore achevée. Dans « Crise d'identité », Septange explique que la boîte doit être fabriquée "
           "et que Xélor la récupérera en temps voulu, « dans un but noble »."))
S.append(P(f"{FAN} Selon le wiki de fans, l'idée revient à Méthée, et la Fratrie des Oubliés compte s'en servir pour rivaliser avec les "
           "dieux. Mais la boîte exigerait d'énormes quantités d'Orichor raffiné ; d'où la création, dans l'ombre, des Voyageurs "
           "dimensionnels chargés d'en collecter.", NOTE))
S.append(P("Septange, la gardienne disparue", H2))
S.append(P("Septange, la guide des Veilleurs, le dit elle-même au héros : « Tu m'as autrefois connue sous un autre nom… "
           "celui d'Olivie Frange. » Elle était membre des Voyageurs dimensionnels. Sur ordre de Xélor, elle efface la mémoire "
           "de l'Ordre des Voyageurs. Elle avait la garde de la boîte et a disparu avec elle ; le jeu ne dit pas encore où."))
S.append(P(f"{FAN} Selon le wiki de fans, elle avait été atteinte du mal dimensionnel avant de recouvrer la raison."))
S.append(P("Le sac lumineux de Misère", H2))
S.append(P("Allisterine avait volé à Misère un sac lumineux qui absorbait sa vie. À la fin de "
           "« L'avis de la Mort », la relique retourne au Reliquaire d'Externam. « Entretemps, une renaissance » révèle ensuite qu'il s'agit d'une relique du "
           "Dieu mort (chapitre XXV)."))
S.append(P("Ce qu'a fait Sram", H2))
S.append(P("Terrakourial ne sait pas ce que Sram a fait pour la Reine cornue, « car celui-ci trahit tout le monde ». Pourquoi un dieu "
           "a-t-il caché une démone à la sentence de Thanatena pendant des siècles, et pourquoi l'a-t-il livrée ?"))
S.append(P("La vengeance de Médoroziam", H2))
S.append(P("La quête du Prologue se termine sur une suite annoncée. Médoroziam, un frère de la Reine cornue, n'a pas encore agi."))
S.append(PageBreak())

# ---------------- XXXIX (ancien XV) Wakfu / Waven ----------------
S.append(P("XXXIX. De Dofus à Wakfu et Waven", PART))
S.append(P("L'histoire du Sylvestre ne s'arrête pas avec le dernier dialogue. L'univers d'Ankama, le Krosmoz, se poursuit dans "
           "d'autres jeux et séries, et plusieurs fils de ce lore y trouvent leur suite. Toute la chronologie ci-dessous vient de "
           f"wikis et sites de fans {FAN}."))
S.append(tbl([
    ["Année", "Événement", "Lien avec ce lore"],
    ["−211 à 789", "Âge des Dofus", "Toutes les quêtes du lore s'y déroulent."],
    ["789", "Ogrest réunit les six Dofus primordiaux, affronte les dieux et pleure au sommet du mont Zinit : le Chaos d'Ogrest commence.", "Les six Dofus du chapitre VIII passent entre ses mains."],
    ["969", "Début de l'Ère du Wakfu vue par le jeu Wakfu", "Le monde est noyé par les larmes d'Ogrest."],
    ["990", "Apparition de la Grande Déesse Eliatrope (Wakfu, saison 4)", "Avec le Grand Dragon, elle forme le couple fondateur du chapitre I."],
    ["Vers 1000", "La Grande Vague, puis l'Éliocalypse", "Les quatre Cavaliers du chapitre XVI frappent pour de bon."],
    ["1010", "Ère de Waven : il ne reste que les Havre-Îles, les dieux sont très affaiblis", "Ce que Septange a voulu éviter."],
    ["1023", "Dernière aventure du comte Lance Dur, Forgelance et roi d'Albuera", "Les Forgelances et Albuera du chapitre XXVIII."],
], [2.4*cm, 8.2*cm, 6.4*cm]))
S.append(P("Les fils qui continuent", H2))
S.extend(B([
    "<b>L'Éliocalypse.</b> Dans Dofus, le héros affronte des Cavaliers venus d'un futur possible. Dans Waven, ce futur a eu lieu : "
    "les terres ont été ravagées et les dieux ne survivent qu'affaiblis.",
    "<b>Les Forgelances et Albuera.</b> Le peuple guerrier rencontré à Valonia devient, des siècles plus tard, celui du comte "
    "Lance Dur, roi d'Albuera.",
    "<b>Les Dofus.</b> Les six œufs que le héros apprend à connaître sont ceux qu'Ogrest réunit, ce qui ouvre l'Ère du Wakfu.",
    "<b>Le Grand Dragon et la Grande Déesse.</b> Le couple fondateur du chapitre I reparaît dans la série Wakfu.",
]))
S.append(P("Les dates exactes restent discutées entre sites de fans : l'un place Waven en 1000, l'autre la Grande Vague en 1000 et "
           "Waven en 1010. Ce lore retient la seconde version.", NOTE))
S.append(PageBreak())

# ---------------- XL (ancien XL) ----------------
S.append(P("XL. Canon et sources de fans", PART))
S.append(P("Canon (quêtes et récits officiels)", H2))
S.extend(B([
    "Les récits des quêtes résumés dans les première à cinquième parties, d'après les guides de quêtes.",
    "Les récits officiels d'Ankama : Gamakna hors-série 2, devblog des Songes infinis, récit « Le grand débordement ».",
    "La légende de Rykke Errel et de Bolgrot.",
]))
S.append(P("Sources de fans", H2))
S.append(P(f"Tout ce qui vient de wikis ou de chronologies de fans est marqué {FAN} dans le texte : dates absolues, généalogies "
           "des dragons, histoire de Goultard d'après le manga, origine des démons primordiaux, détails sur Externam. Ces "
           "informations s'appuient sur des sources officielles mais sont reformulées par des fans."))
S.append(P("Quand les sources ne disent pas la même chose", H2))
S.append(tbl([
    ["Sujet", "Version A", "Version B", "Chap."],
    ["Arrivée des Ravageurs sur l'atoll", "An 541", "An 651", "XXII"],
    ["Spiritia", "L'un des trois dragons d'Osamodas", "Enfant de Prysmaradoth (d'après « La Pyramide ocre »)", "IV"],
    ["Grougalorasalar", "Fils direct d'Ouronigride (anciens récits)", "L'un des six dragons primordiaux (wikis récents)", "III"],
    ["Allisterine", "Fille d'Allisteria", "Petite-fille d'Allisteria (ce que dit le jeu)", "XXIV"],
    ["Début de l'Ère de Waven", "Vers l'an 1000", "En l'an 1010", "XXXIX"],
    ["Senga Egrab", "Nom du Dieu mort (anciennes chronologies)", "Prophétesse dont le songe libère Entropix (sources récentes)", "XIX, XXV"],
    ["Épouse(s) de Goultard", "Une seule (court métrage)", "Trois sorcières (manga, tome 6)", "XI"],
], [3.6*cm, 5*cm, 6.2*cm, 2.2*cm]))
S.append(P("Sources, par partie", H2))
SRC = ParagraphStyle("SRC", parent=CELL, fontSize=7.6, leading=9.6)
_src = [
    ["Partie", "Sources principales"],
    ["Aux origines", "JOL (Background de Dofus, Les Dofus) ; Millenium (Les six Dofus primordiaux) ; Breakflip (Gamakna hors-série 2) ; "
     "wikis Krosmoz, Wakfu et Dofus RP (Dragon, Prysmaradoth, Spiritia, 10 Démons primordiaux, Medoroziam, Reine Cornue, Crâ, "
     "Thanatena, Externam) ; Univers Krosmoz (Prysmaradoth, Incarnam et Externam, Ouronigride, Thanatena) ; Wikipédia (Krosmoz)."],
    ["La quête des Dofus", "Dofus pour les Noobs (quêtes des six Dofus, Quatre sur six, Six sur six, Pandala, La raison du plus fort, "
     "Le serment de l'ambre, Taures et détours) ; JOL (Dofus Turquoise, Dofus élémentaires, Grobe, Dofus Tacheté, Rykke Errel, "
     "Hyrkul, Goultard le Barbare) ; Dofuserie (Dans la gueule du dragon, Tertre du long sommeil) ; Dofus Wiki (The Cania Bandits, "
     "Draconthropy) ; wikis Wakfu et Krosmoz (Goultard, Rubilax) ; Otakia et Animeka (Goultard, Dofus tome 6) ; wiki Dofus Touch "
     "(Maître Corbac) ; hodéon (guide de La Source : Open Source, La Bellaphone endormie, La fureur de la protectrice, Le nouveau gardien)."],
    ["L'Éliocalypse", "Dofus pour les Noobs (Les quatre volontés, Au-delà de la gloire, Voyage au bout de l'Externam, Avis de "
     "tempête, Briser ses chaînes, Une boîte pour les asservir tous, Mort et renouveau, Un pouvoir mérydique, Le début de la fin, "
     "Descendre aux cendres, Crise d'identité) ; Dofuserie, Dofus-portals et Guide Dofus (L'avis de la Mort, Les racines du mal, "
     "Un héritage tourmenté, Rendez-vous avec la mort, C'est dans la boîte) ; devblog Dofus (Les Songes infinis) ; wikis Dofus RP "
     "(Eliocalypse, 4 Cavaliers, Draconiros, Kabahal, Ravageurs, Entropix, Cauchemar des ravageurs, Dernier Espoir, Septange) ; "
     "site officiel Dofus (Le grand débordement)."],
    ["Le Prologue", "Dofus pour les Noobs (Au détour d'un rêve perdu, Entretemps une renaissance, La bête au bois dormant) ; "
     "Dofuserie (Entretemps) ; Doflex (La bête au bois dormant) ; wikis Dofus RP (Os du dieu mort, Helzbeth, Trépasseur, Karon)."],
    ["Valonia et le Sylvestre", "Dofus pour les Noobs (quêtes de Valonia et du Sylvestre, Qui nous protège du Protecteur) ; "
     "Dofuserie et Dofus-portals (Par l'héritage qui vous lie) ; wiki Dofus RP (Albuera, Dofus Sylvestre, Rebelles de la futaie)."],
    ["Portraits et repères", "Dofuserie et Dofus pour les Noobs (Le silence est d'Aure) ; Univers Krosmoz (Rathrosk, Ère du Waven, "
     "chronologies) ; wikis Krosmoz (Ère de Waven, Lance Dur, Timeline) ; chronologie de fans publiée sur GitHub."],
]
S.append(Table([[P(c, SRC if i else CELL) for c in r] for i, r in enumerate(_src)], colWidths=[3.4*cm, 13.6*cm],
               style=TableStyle([("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#A89878")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                 ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6DCC8"))])))
INDEX_ROWS = [('Aerafal', '4, 5, 9, 10, 15, 21'), ('Aguabrial', '4, 5, 9, 10, 15, 21, 50, 52, 53'), ('Akeranzu', '2, 7, 40'), ('Albuera', '42, 43, 44, 45, 49, 52, 53, 57'), ('Allisteria', '35'), ('Allisterine', '7, 26, 27, 30, 34, 35, 37, 38, 40, 51, 56'), ('Arthodan', '42, 47, 49, 50, 52, 53, 54'), ('Atroskulda', '21, 22, 49, 50, 53'), ('Aure', '2, 5, 12, 47, 48, 51, 52'), ('Bakujikera', '34'), ('Barda Yaga', '12, 19, 48'), ('Belladone', '7, 42'), ('Bolgrot', '4, 5, 15, 50, 53'), ('Clothurde', '21, 22, 49, 50, 53'), ('Corruption', '12, 25, 26, 27, 28, 32, 44, 49, 50'), ('Crâ', '12, 20, 21, 39, 40, 47, 51'), ('Dardondakal', '4, 5, 7, 9, 15, 21, 49, 50, 52, 53'), ('Dark Vlad', '2, 5, 8, 15, 17, 18, 19, 23, 37, 39, 51, 52, 53'), ('Dieu mort', '2, 34, 35, 36, 37, 51, 52, 56'), ('Djaul', '4, 11, 12, 15, 18, 22, 25, 27, 37, 44, 49, 50, 51, 52, 53'), ('Draconiros', '5, 7, 10, 25, 26, 27, 28, 30, 32, 33, 34, 35, 37, 50, 52, 53, 55'), ('Écho', '31, 52'), ('Eniripsa', '7, 12, 44, 55'), ('Entropix', '2, 27, 30, 33, 38, 51'), ('Enutrof', '12, 21, 48, 50'), ('Externam', '2, 7, 8, 11, 12, 13, 20, 25, 26, 29, 34, 37, 39, 42, 43, 47, 48, 52, 54, 55, 56'), ('Fallanster', '27, 35'), ('Forgelance', '13, 42, 49, 51, 54, 55, 57'), ('Gein', '31'), ('Goultard', '2, 11, 15, 18, 19, 25, 51, 52'), ('Grand Dragon', '5, 8, 10, 13, 21, 47, 52, 57'), ('Grougalorasalar', '4, 5, 9, 16, 21, 49'), ('Guerre', '7, 18, 25, 26, 28, 50, 51, 55'), ('Hélioboros', '4, 5, 9, 10'), ('Hell Mina', '2, 17, 18, 39'), ('Helzbeth', '2, 7, 11, 25, 27, 30, 33, 34, 37, 39, 50, 51, 52, 54'), ('Hyrkul', '15, 18, 30, 50, 52, 53'), ('Ignemikhal', '4, 5, 9, 10, 15, 21'), ('Imagiro', '5, 23'), ('Incarnam', '2, 6, 8, 10, 15, 16, 21, 29, 51'), ('Kabahal', '2, 27, 32, 33, 34, 50, 52, 53, 54'), ('Kalisthe', '12, 21, 51'), ('Katar', '18'), ('Kernuros', '28, 51'), ("Kro'Li", '27, 33'), ('Lachandi', '21, 22, 37, 49, 50, 53'), ('Mage Ax', '2, 32, 33, 51'), ('Magni', '42, 45, 51, 53'), ('Maisial', '25, 27'), ('Martalo', '26, 31, 35, 56'), ('Mazaithe', '26, 28'), ('Maître Corbac', '2, 6, 13, 20, 25, 44, 51'), ('Médoroziam', '2, 11, 18, 37, 38, 39, 40, 51, 56'), ('Mériana', '8, 15, 16, 19, 20, 21, 22, 37, 48, 50'), ('Misère', '7, 25, 26, 28, 35, 37, 38, 50, 51, 55, 56'), ('Néant', '2, 13, 21, 29, 39'), ('Nordes', '2, 7, 8, 13, 15, 21, 22, 47, 48, 49, 50, 53'), ('Ogrest', '32, 52, 57'), ('Osamodas', '2, 4, 9, 10, 12, 53'), ('Otomaï', '5, 6, 15, 17, 21, 39, 50'), ('Ouronigride', '4, 5, 9, 10'), ('Pandora', '12, 26, 27, 31, 35'), ('Prysmaradoth', '2, 5, 8, 10, 13, 25, 50, 51'), ('Rathrosk', '2, 5, 10, 12, 13, 21, 22, 26, 28, 32, 37, 39, 42, 47, 48, 49, 50, 51, 52, 53, 55'), ('Reine cornue', '2, 11, 12, 13, 15, 17, 18, 29, 36, 39, 47, 51, 52, 55, 56'), ('Rimanda', '21, 22, 27, 37, 49, 50'), ('Rubilax', '18'), ('Rushu', '5, 11, 12, 15, 18, 34, 37, 38, 39, 51, 52, 55'), ('Rykke Errel', '4, 53'), ('Sadida', '4, 7, 12, 26, 28, 32, 35, 44, 53, 55'), ('Senga Egrab', '30, 38'), ('Septange', '12, 21, 22, 26, 30, 31, 37, 49, 50, 52, 56, 57'), ('Servitude', '5, 7, 12, 13, 25, 26, 28, 31, 35, 50, 55'), ('Sigrid', '13, 26, 28, 29, 47, 51'), ('Silvosse', '2, 27, 28, 43, 44, 45, 49, 50, 52, 53, 54, 55'), ('Simple', '44, 45, 50, 55'), ('Spiritia', '2, 4, 5, 8, 9, 10, 53'), ('Sram', '12, 31, 39, 56'), ('Terrakourial', '2, 4, 5, 9, 10, 11, 12, 13, 15, 17, 21, 29, 39, 40, 47, 51, 55, 56'), ('Thanatena', '2, 5, 7, 8, 10, 12, 13, 15, 20, 25, 27, 29, 39, 47, 48, 50, 51, 52, 55, 56'), ('Valkyr', '13'), ('Valonia', '2, 6, 13, 29, 41, 42, 44, 47, 49, 50, 52, 53, 54, 55, 57'), ('Volkaragnar', '16, 26, 28'), ('Xélor', '11, 12, 25, 26, 27, 28, 30, 31, 44, 53, 56')]
if INDEX_ROWS:
    S.append(PageBreak())
    S.append(P("XLI. Index des noms", PART))
    S.append(P("Pages où le nom apparaît dans le texte (hors index et sources).", NOTE))
    half = (len(INDEX_ROWS) + 1) // 2
    L, R = INDEX_ROWS[:half], INDEX_ROWS[half:]
    IDX = ParagraphStyle("IDX", parent=CELL, fontSize=7.8, leading=9.4)
    rows = [[P(f"<b>{a}</b> {b}", IDX), P(f"<b>{c}</b> {e}", IDX) if i < len(R) else ""] for i, (a, b) in enumerate(L) for c, e in [R[i] if i < len(R) else ("", "")]]
    t = Table(rows, colWidths=[8.3*cm, 8.3*cm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOTTOMPADDING", (0, 0), (-1, -1), 1), ("TOPPADDING", (0, 0), (-1, -1), 1)]))
    S.append(t)

def deco(c, d):
    c.saveState()
    c.setStrokeColor(GOLD); c.setLineWidth(0.6)
    c.line(2*cm, A4[1]-1.4*cm, A4[0]-2*cm, A4[1]-1.4*cm)
    c.line(2*cm, 1.4*cm, A4[0]-2*cm, 1.4*cm)
    c.setFont(fi, 8); c.setFillColor(colors.HexColor("#777777"))
    c.drawString(2*cm, 1*cm, "Le chemin du Dofus Sylvestre — lore")
    c.drawRightString(A4[0]-2*cm, 1*cm, str(d.page))
    c.restoreState()

out = "/home/claude/build/Dofus_Sylvestre_le_lore.pdf"
doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=2.2*cm, rightMargin=2.2*cm, topMargin=2*cm, bottomMargin=2*cm,
                        title="Le chemin du Dofus Sylvestre — lore", author="Claude")
doc.build(S, onFirstPage=lambda c, d: None, onLaterPages=deco)
print("OK", out)
