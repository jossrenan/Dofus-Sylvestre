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
        ["Cauchemar des Ravageurs", "Le domaine d'Helzbeth et l'incarnation des Cavaliers", "XVI"],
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
    "&nbsp;&nbsp;&nbsp;IX. Le Dofus Ocre : Otomaï, Hell Mina et le mal sous le tumulus",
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
S.append(P("Au commencement, la rencontre de deux énergies contraires, le Wakfu et la Stasis, engendre l'univers : le Krosmoz. Un livre du jeu raconte la suite comme une promenade. Osamodas découvre un astre froid, où un panneau en lettres de feu annonce : « Ici, il n'y a rien. » Il s'y promène avec ses trois dragons : Ouronigride le noir, Hélioboros le blanc et Spiritia, le dragon multicolore surnommé « le Chatoyant »."))
S.append(P("La naissance du monde est un jeu qui dégénère. Ouronigride arrache des filaments au panache d'Hélioboros, et les deux dragons se poursuivent autour de la roche jusqu'à en faire jaillir le magma. D'une pichenette, Osamodas envoie Spiritia se lover autour de l'astre pour le protéger : Spiritia achève ainsi la création du monde. Les dix dieux forment ensuite un cercle et lui donnent les quatre éléments. Reste à le nommer : Osamodas propose « Osamodia », Sram un nom fait des initiales des dieux, et l'on s'accorde sur le Monde des Dix. Osamodas, lui, veut « Ordre et Méthode » : un monde précédent, petit et bleu, abandonné par Iop, a été rasé par une météorite. Les dieux régnaient alors déjà sur deux autres mondes, et Sadida s'étonne que le petit monde bleu n'ait pas été protégé par des Dofus."))
S.append(P("Le chant des dragons porte de grandes et vieilles âmes, et dix dragons naissent de cette énergie. Les dragons blancs, guidés par Hélioboros, comptent Dardondakal le Sage, qui s'incarne pour la neuvième fois dans la première lumière du matin, Croulaklakoss et Gresgaoulian. Les dragons noirs, attisés par Ouronigride, comptent Grougalorasalar le Fuligineux et deux autres âmes : l'une se jette dans les profondeurs de la terre, l'autre désobéit au partage, avide de dévorer l'esprit d'un être vivant. Spiritia donne naissance aux quatre dragons élémentaires : Aerafal (l'Air), Aguabrial (l'Eau), Ignemikhal (le Feu) et Terrakourial (la Terre)."))
S.append(P("Les poupées de Sadida et la naissance des Dofus", H2))
S.append(P("Dans la langue des dragons, un livre du jeu le dit, « Dofus » signifie « œuf de dragon ». Un dragon pond lorsqu'il ressent de l'amour, et la coutume veut qu'il offre son œuf à l'être aimé. Sans Dofus, prévient Enutrof, le monde finira par sombrer dans le chaos : Sram et Enutrof poussent donc Sadida à agir. Le dieu façonne dix poupées en peau de kralamoure, munies de bâtons d'amour et de « miroirs d'amour » : le dragon tombe amoureux de son propre reflet. Seules six réussissent : six Dofus voient le jour, et leur pulsation répand l'Harmonie sur le monde."))
S.append(P("« Les DOFUS émettent des pulsations et diffusent l'harmonie sur le Monde. » — Six Dofus, Fragments retrouvés, tome V", QUOTE))
S.append(P("Les Dofus attirent aussitôt Rushu et ses démons, tenus à distance par un pacte. Iop réclame une horloge pour compter les pulsations, et Xélor la fabrique."))
S.append(P("Le piège de Djaul et le dragon Bolgrot", H2))
S.append(P("Djaul, le démon gardien du mois de Descendre, guidé par Rushu, veut un Dofus. Il se cache dans l'antre d'Aguabrial et ensorcelle l'eau des pluies : il en sort une ondine d'une grande beauté, qui séduit le dragon bleu. Elle obtient de lui un œuf, et pendant un mois Djaul veille, à travers elle, à ce que sa magie grandisse. L'alchimiste Ereziah Melkewel, venu demander conseil au dragon, flaire le subterfuge. Il offre à l'ondine « les têtes à clic et à clac », des bracelets qui sont en réalité des menottes et la privent de son énergie. Démasqué, Djaul attaque, blesse Ereziah, puis abandonne le Dofus et s'enfuit. L'ondine n'était qu'un succube ; Aguabrial l'achève dans un torrent."))
S.append(P("Honteux, le dragon s'apprête à détruire l'œuf, preuve de sa faute. C'est alors qu'il éclot : Bolgrot est né, fruit des artifices de Djaul. Au même instant, sous l'or gris accumulé par Aguabrial, le Dofus Turquoise primordial frémit. Sa pulsation devient irrégulière : les Dofus ne battent plus en rythme, et l'Harmonie cesse de s'écouler sur le monde."))
S.append(P("Bien plus tard, Bolgrot rencontre Rykke Errel, un jeune paladin iop entraîné depuis l'enfance à tuer des dragons. Au lieu de le réduire en poussière, le dragon se prosterne devant lui et lui jure fidélité ; les deux amis se promènent dans les champs et boivent des bières en terrasse. Quand Rykke lui présente sa compagne, la magicienne Helséphine, le dragon devient fou, « de colère ou de jalousie ? » dit le livre, la tue et ravage tout sur son passage. Rykke le combat, le terrasse, et meurt de ses blessures. Dans les entrailles du dragon, les sages d'Amakna découvrent six œufs aux couleurs étranges : les Dofus primordiaux. Persuadés qu'ils feraient de leur porteur l'égal des dieux, ils décident de les cacher."))
S.append(P("La peur de Bolgrot ne s'est jamais éteinte. Un livre raconte qu'un sorcier osamodas, Bethel Akarna, chassé du temple d'Osamodas pour avoir voulu créer un Dofus en asservissant l'âme d'un dragon de l'eau, se vantait de pouvoir le ramener ; en 492, une tempête éclate, un dragon est aperçu, et les quatre Gardiennes d'Amakna l'affrontent."))
S.append(P("Un autre livre du jeu, « La Famille DuCiel », donne une légende différente : Noël y trouve des Dofus dans une grotte, et dix d'entre eux éclosent en ancêtres des classes. Ce lore suit le récit des livres sur Osamodas et Bolgrot.", NOTE))
S.append(PageBreak())
S.append(P("L'arbre des dragons et des Dofus", H2))
S.append(P(f"{FAN} Selon le wiki de fans, les premiers dragons seraient les enfants du Grand Dragon, divinité associée au Feu "
           "Noir, qui créa le Krosmoz avec la Grande Déesse Eliatrope. Parmi ses enfants figurent Thanatena, la Mort, et "
           "Prysmaradoth ; Draconiros serait le fils de Prysmaradoth. Le jeu confirme au moins que Rathrosk est le fils de Thanatena et le petit-fils du Grand Dragon.", NOTE))
S.append(tbl([
    ["Dragon", "Lignée", "Dofus", "Gardien(s) dans le récit"],
    ["Aerafal", "Élémentaire (Air), fils de Spiritia", "Émeraude", "Le Dark Vlad"],
    ["Ignemikhal", "Élémentaire (Feu)", "Pourpre", "Le Minotot, dans le labyrinthe du Minotoror"],
    ["Aguabrial", "Élémentaire (Eau)", "Turquoise", "Le Dragon Cochon et le Chêne Mou, puis Aguabrial lui-même"],
    ["Terrakourial", "Élémentaire (Terre)", "Ocre", "Otomaï l'alchimiste"],
    ["Dardondakal le Sage", "Dragon blanc, issu d'Hélioboros", "Ivoire", "Jahash autrefois ; l'esprit de Dardondakal"],
    ["Grougalorasalar le Fuligineux", "Dragon noir, issu d'Ouronigride", "Ébène", "Julith autrefois ; Grougalorasalar"],
    ["Imagiro et Orukam (Imagirorukam)", "Dragons de papier et d'encre de Pandala", "Dorigami, Domakuro, Tacheté", "La famille Lenald (Dorigami)"],
    ["Rathrosk", "Petit-fils du Grand Dragon, fils de Thanatena", "Argenté, Argenté Scintillant", "Créé pour ramener la phénix Aure à la vie"],
    ["Draconiros", "Maître des rêves", "Un Dofus où il se repose", "Enchaîné un temps par Servitude"],
    ["Bolgrot", "Né d'un œuf d'Aguabrial, par la ruse de Djaul", "—", "A englouti les six Dofus primordiaux"],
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
S.append(P("Incarnam est une île qui flotte dans le ciel, au-dessus d'Astrub. Selon la légende que rapporte Mériana, elle repose sur le dos de Prysmaradoth, le « dragon aux mille couleurs ». Le jeu lui donne une sœur, Thanatena : à la demande des Nordes, les tisseuses du destin, elle a créé l'Externam, et en échange elle a pu rester auprès de son frère (chapitre VII)."))
S.append(P(FAN + " " + "Selon les sites de fans, Prysmaradoth est aussi le fils du Grand Dragon et le père de Spiritia. Le jeu ne le dit pas."))
S.append(P("Deux pôles du cycle des âmes", H2))
S.append(P(FAN + " " + "Les fans lisent le frère et la sœur comme deux pôles complémentaires : Incarnam, sur le dos de Prysmaradoth, accompagne l'arrivée des âmes dans l'existence ; Externam, sous l'autorité de Thanatena, accueille celles qui la quittent. Le pacte avec les Nordes lierait ainsi la naissance et la mort."))
S.append(P("Le jeu, lui, confie aux Aigles Célestes l'arrivée des âmes : quand une jeune âme quitte le temple d'Incarnam, elle a oublié qui elle était autrefois, et ils veillent à ce qu'elle prenne « un nouveau départ, sans craintes ni regrets ». Ce sont leurs cousins, les phénix, qui guident les défunts (XXI). Toutes les âmes ne sont pas pressées de revivre : des esprits s'attardent sur l'île, et la milice les pousse à se réincarner, pour qu'Incarnam ne soit pas envahie de fantômes mélancoliques. Le cimetière d'Incarnam est maudit : les morts s'y relèvent en chafers, car leurs âmes restent liées à l'Externam."))
S.append(P("Les légendes de l'île", H2))
S.append(P("Chaque dieu a laissé sur Incarnam un vestige gravé de sa légende (quête « Des vestiges de légende »), et deux d'entre elles parlent des démons. Dans la première, les démons de la Shukrute tentent une nuit d'envahir l'archipel céleste ; par la volonté de la déesse Sacrieur, des rochers tranchants se dressent, « comme si l'échine du dragon de pierre » se hérissait, et les démons sont chassés. L'archipel retrouve la paix, mais son harmonie originelle est perdue pour toujours."))
S.append(P("Dans la seconde, Iop se dresse seul contre une armée démoniaque. Par ennui, il finit par jeter son épée ; les démons s'enfuient, et l'arme divine reste plantée dans le sol d'Incarnam. L'invasion n'est pas qu'une légende : le shushu Bulak a profité d'une tentative d'invasion d'Incarnam, il y a plus de mille ans, pour passer dans le Monde des Douze (XV). Une autre légende explique l'origine des trois Crânes : trois frères brigands attaquèrent sans le savoir Sram et Enutrof, venus sur l'île recruter des disciples ; ils périrent, leurs complices devinrent des chafers, et Sram dressa trois stèles."))
S.append(P("Incarnam, là où tout commence", H2))
S.append(P("Tout héros commence sa vie sur Incarnam. Ses premiers pas se font au Temple céleste, auprès de Ganymède, le plus sage des Aigles Célestes. Avant de le laisser partir, celui-ci lui fait découvrir les statues des six Dofus primordiaux et la carte du Monde des Douze (quête « Réponses à tout »). Le village est dirigé par la maire Ternette Nhin, et protégé par une milice qui porte le nom de Kerubim Crépin, qui en a été membre."))
S.append(P("Au village, la bibliothécaire Fécaline la Sage explique que les Dofus gardent l'harmonie du Monde des Douze, et envoie le héros rencontrer des aventuriers qui les ont cherchés avant lui (quête « Espoirs et tragédies »). Le vieux Lykhen dit d'abord avoir renoncé à réunir les six, de peur de l'apocalypse, puis se dédit : « Cette histoire de fin du monde n'est qu'une fable. » Sa vraie leçon est ailleurs : le plus important n'est pas de trouver les œufs de dragon. Oskar Khas, un ancien voleur, n'est plus qu'un fantôme. Son dernier gros coup visait un Dofus : une magicienne lui avait assuré qu'il deviendrait le nouveau gardien du Dofus Émeraude."))
S.append(P("Quand le héros est prêt, Fécaline l'envoie chez Maître Anemo, le gardien du portail. Le héros le franchit et arrive au Temple des Douze, à Astrub, où l'Envoyée des Douze l'accueille : il a quitté Incarnam pour de bon (quête « Destination Astrub »)."))
S.append(P("Le talisman de Prysmaradoth", H2))
S.append(P("Le dragon revient dans la quête du Dofus Émeraude. Mériana reconstitue le talisman de Prysmaradoth à partir de ses écailles : en le portant, le héros devient un reflet du dragon et reçoit le courage, l'endurance et la férocité nécessaires pour affronter le Dark Vlad."))
S.append(P("Trois de ces écailles, celles du Courage, de la Férocité et de l'Endurance, sont aux mains des bandits de Cania, Nomekop, Edasse et Eratz : le héros peut les vaincre, ou se procurer leur butin autrement (quête « Les bandits de Cania »). Pour fixer le pouvoir du dragon, il lui faut encore un pendentif en obsidienne, à arracher au cou d'un magicien bwork caché dans la tour de Gisgoul, le village d'enfance de Goultard, une fleur des Tourmentés et une bague enchantée du Meulou, qui permet de contrôler la transformation. Mériana prononce alors l'invocation, « Prysmaradoth, dragon aux mille couleurs, montre-moi ton reflet ! », et achève le rituel en arrachant prestement un poil du nez du héros (quête « Draconanthropie »)."))
S.append(P("Le retour sur Incarnam", H2))
S.append(P("La traque ramène le héros là où il a commencé. Mériana ne peut pas l'y suivre, pour des raisons qu'elle juge trop longues à expliquer. Sur l'île, la rumeur dit que le Dark Vlad a mis le feu à plusieurs ballons célestes, et un milicien l'a vu atterrir en pleine nuit dans le cimetière, sur une karne volante. Il y a réveillé un chafer de la bande des trois Crânes. Ce mort raconte qu'autrefois, le Dark Vlad les avait tirés de la tombe : « Il avait besoin de nous pour voler un Dofus. » Et il livre sa destination sans hésiter : la pointe de la Queue du Dragon, un endroit sacré selon Mériana."))
S.append(P("Une mystérieuse inconnue sonde alors le héros. Elle lui trouve du courage, de l'endurance et de la férocité, mais lui demande : « N'y a-t-il pas une autre vertu qui te fait défaut ? » Quand il répond qu'Aerafal a créé le Dofus Émeraude, elle lui offre la quatrième écaille, l'Écaille de la Clairvoyance, en suggérant qu'Aerafal souhaite peut-être qu'il trouve son Dofus."))
S.append(P("Devenu reflet du dragon, le héros affronte le Dark Vlad à la pointe de la Queue du Dragon. Le combat fini, Goultard apparaît : le Dark Vlad, c'était lui. Il remet le Dofus au héros pour l'avoir libéré de son double maléfique, car l'œuf est « lié à trop de mauvais souvenirs ». Mériana avoue enfin que la vilaine sorcière noire qui avait approché le Dark Vlad, c'était elle (quête « Ultime réminiscence », voir chapitres X et XI)."))
S.append(PageBreak())

# ---------------- III (ancien XXXVI) Feu blanc / feu noir ----------------
S.append(P("III. Les dragons d'Osamodas : feu blanc et feu noir", PART))
S.append(P("Le jeu raconte la naissance du monde dans les « Fragments retrouvés », des livres que l'on peut lire en jeu. Osamodas avait longtemps marché, pour se remettre de l'humour du dieu Iop, quand il trouva le vide : un panneau aux lettres de feu annonçait « Ici, il n'y a rien », près d'un astre froid. Il se promenait avec ses trois dragons : Hélioboros, dragon du Feu blanc, Ouronigride, dragon du Feu noir, et Spiritia le Chatoyant, qui sifflait sur son épaule. Ouronigride, le dragon noir à l'œil unique, happe des filaments du panache d'Hélioboros. Furieux, le Blanc le charge, et leur poursuite autour de la roche inerte la chauffe jusqu'au magma : le monde est né."))
S.append(P("Il faut encore lui trouver un nom. Les dieux se disputent : Osamodas propose « Osamodia », et Sram un nom fait des initiales des dix dieux. Ce sera le Monde des Dix. Les dieux se partagent ensuite entre les deux feux, cinq pour la magie noire et cinq pour la magie blanche, ce que Iop tient pour une garantie d'équilibre. Sadida, Xélor, Enutrof et Sram suivent les disciples d'Osamodas vers le noir ; Eniripsa, Féca, Iop, Crâ et Ecaflip vont vers le blanc. Ceux d'Ouronigride serviront la magie noire, ceux d'Hélioboros la magie blanche, et Spiritia doit unir leurs vœux."))
S.append(tbl([
    ["Lignée", "Premiers fils", "Dans ce lore"],
    ["Feu blanc (Hélioboros)", "Gresgaoulian, Croulaklakoss, Dardondakal ; lignée de la magie blanche", "Dardondakal, gardien du Dofus Ivoire (VIII)"],
    ["Feu noir (Ouronigride)", "« Celui dont on tait le nom » ; Grougalorasalar autrefois rangé ici", "Grougalorasalar, Dofus Ébène (VIII)"],
    ["Élémentaire (Spiritia)", "Aerafal, Aguabrial, Ignemikhal, Terrakourial", "Quatre Dofus primordiaux (VIII, IV)"],
], [3.6*cm, 8.2*cm, 5.2*cm]))
S.append(P("Les vieilles âmes", H2))
S.append(P("Dans le livre « Le Temps des Dragons », les souffles noir et blanc portent six vieilles âmes. Dardondakal, le Sage, s'incarne dans la première lumière du matin, pour la neuvième fois de son existence céleste. Croulaklakoss et Gresgaoulian naissent au-dessus de la mer. Côté noir, Grougalorasalar partage entre les trois âmes noires les parts de nuit, de profondeur souterraine et d'abysses. L'une d'elles, destinée aux eaux noires, désobéit et part chercher un être à dévorer."))
S.append(P("Les deux lignées finissent par s'affronter. Dardondakal était proche de Bonta, et il fut tué par Hyrkul, le champion de Brâkmar, que possédait un dragon noir ; Croulaklakoss vint secourir la cité pour venger ce frère. Selon « La Légende de Crocoburio », il surveillait Grougalorasalar depuis des millénaires. Quand le dragon noir attaque Bonta avec son fils Crocoburio, les archers de la cité percent Crocoburio de leurs flèches. Grougalorasalar hésite devant le corps de son fils, et Croulaklakoss profite de cette hésitation pour lui porter un coup fatal. Les témoins virent alors un dragon pleurer au moment de sa mort, chose jamais vue d'une créature si sombre. Il s'est réincarné depuis, au moins deux cents ans avant la quête du Dofus Ébène, en restant discret."))
S.append(P("Chaque feu a aussi ses héritiers. Hélioboros protège l'Ordre du Cœur Vaillant, qu'il baptise lui-même, et donne la foudre blanche au centaure Ménalt (livre « L'Avènement d'Hyrkul »). Plus tard, Hyrkul détourne le feu d'Ouronigride en un dragon de foudre noire, et Ménalt l'accuse de sacrilège : « Tu souilles le feu d'Ouronigride ! » (livre « L'Aurore Pourpre »)."))
S.append(P("Le culte des trois dragons dure encore. Au temple d'Osamodas, les fidèles allument une bougie draconique pour solliciter les trois dragons divins et tous leurs descendants (quête « Le dragon blanc »). Trois statues gardent le temple, blanche, noire et multicolore à l'origine ; selon un livre du jeu, elles sont devenues rouges après une course qui dégénéra en bataille de Tofus et de Bouftous."))
S.append(P("Le Feu noir a même laissé sa trace sur Frigost. Un guide de l'île raconte qu'Ouronigride vint pleurer au nord, « ou se moucher, les témoignages sont vagues » : de là viendraient les geysers et les Larmes d'Ouronigride."))
S.append(P(FAN + " " + "Selon les fans, Gresgaoulian, épris de l'Ecaflip Calypso, aurait lui aussi créé un Dofus, blanc, avant de le fossiliser sous terre après une attaque d'Ush Galesh."))
S.append(P("Grougalorasalar, entre deux lignées", H2))
S.append(P("Le jeu range Grougalorasalar parmi les six dragons des Dofus primordiaux, et « Le Temps des Dragons » en fait l'une des trois âmes noires."))
S.append(P(FAN + " " + "Les anciens récits faisaient de lui un fils direct d'Ouronigride ; les wikis récents notent que cette lecture doit être nuancée. C'est l'une des nombreuses retouches du lore au fil des années."))
S.append(P("Celui dont on tait le nom", H2))
S.append(P("Le jeu en dit plus qu'on ne croit. « Celui dont on tait le nom » est un dragon noir : la légende veut que prononcer son vrai nom attire la malédiction, d'où cette formule. Il possédait déjà Hyrkul avant la première Aurore Pourpre, et après la défaite de celui-ci contre Ulgrude, il l'a maintenu en vie par le Feu Noir, resserrant ainsi son emprise. Il a fini par l'abandonner, et Hyrkul est devenu une liche."))
S.append(P("Les dragons noirs ne sont pourtant pas foncièrement maléfiques : c'est le Feu Noir qui les pousse vers la destruction, et Grougalorasalar, lui, savait contrôler ses pulsions. Les deux feux peuvent même s'unir : les Trépamorts sont faits de feu noir et de feu blanc à la fois."))
S.append(P(FAN + " " + "Selon les wikis de fans, « Celui dont on tait le nom » est l'un des premiers fils d'Ouronigride."))
S.append(PageBreak())

# ---------------- IV (ancien XXXII) Spiritia ----------------
S.append(P("IV. Spiritia et la lignée des dragons élémentaires", PART))
S.append(P("Quatre des six dragons des Dofus primordiaux, Aerafal, Aguabrial, Ignemikhal et Terrakourial, viennent d'un même dragon : Spiritia. Les sources ne s'accordent pourtant pas sur sa place dans l'arbre des dragons."))
S.append(P("Le dragon d'Osamodas", H2))
S.append(P("Le jeu raconte ses origines dans les « Fragments retrouvés », des livres que l'on peut lire en jeu. Spiritia est l'un des trois dragons du dieu Osamodas, avec Ouronigride le Noir et Hélioboros le Blanc. Pendant que les deux autres se poursuivent, Spiritia siffle sur l'épaule du dieu un air très connu des dragons prismatiques. D'une pichenette, Osamodas l'envoie se lover autour de l'astre en fusion, pour le protéger."))
S.append(P("Plus tard, pendant le chant des dragons blanc et noir, Spiritia insuffle la couleur au monde. L'eau, le feu, la terre et l'air quittent le noir et blanc, et chacun prend la couleur d'un gardien : Aguabrial bleu comme l'eau, Ignemikhal écarlate comme le feu, Terrakourial vert et ocre comme la terre, et Aerafal transparent comme l'air (livre « Le Temps des Dragons »). Un autre livre leur donne leurs surnoms : Aerafal le Venteux, Aguabrial le Coulant, Ignemikhal le Téméraire et Terrakourial le Boueux."))
S.append(P("Les élémentaires et leurs Dofus", H2))
S.append(P("Les jeunes dragons ne pondent pas tout de suite. Dans le livre « Le Temps des Dofus », Enutrof prévient qu'un monde sans Dofus finira dans le chaos. Or les dragons élémentaires « ne pensent qu'à s'amuser ». Sram et Enutrof font donc fabriquer par Sadida dix poupées, qui sont des miroirs d'amour : le dragon s'éprend d'une part de lui-même, et cet amour se condense en un œuf. Six dragons sont séduits, et chacun pond un Dofus primordial. Terrakourial crée le sien pour la poupée Maminala, qui avait gagné son cœur."))
S.append(P("Le feu des Dofus compte encore pour les dragons. Ignemikhal le dit au héros : sans lui, le monde ne serait qu'une roche froide et grise."))
S.append(P("La mère des élémentaires", H2))
S.append(P("Au temple, on dit que le souffle de Spiritia a donné naissance aux élémentaires et qu'elle commande au vent, au feu, à l'eau et à la terre ; on la prie à genoux devant un brasier éternel. Dans la quête « Les raisons de la colère », le héros y recueille le Souffle de Spiritia. L'objet la décrit comme une créature aux écailles multicolores, considérée comme la mère des quatre dragons élémentaires, et il sert à apaiser la colère de Terrakourial, dans son rêve."))
S.append(P("Les dragons eux-mêmes parlent d'elle ainsi. Pour Terrakourial, la dragonne prismatique est « un peu comme notre mère », et elle n'a jamais quitté ses enfants des yeux. Terrakourial bénit le héros d'un « Puisse la Prismatique veiller sur toi comme elle veille sur nous », et Aguabrial d'un « Que le souffle de Spiritia te protège »."))
S.append(P("Les descendants des élémentaires", H2))
S.append(P("La lignée continue. Dans les quêtes du Dofus Vulbis, Terrakourial apprend qu'il a une fille, Tylezia, une dragonne de rubis, quand le héros lui porte un rubis, reflet de son âme. Tylezia a eu un fils, Tyzerion, né du Vulbis, tué par Crocabulia avant d'avoir pu créer son propre Dofus. La rancune de Terrakourial vient d'ailleurs de loin : Osamodas dit avoir créé un Dofus avec une infime part de l'essence du dragon, avant même l'apparition des Primordiaux."))
S.append(P("Les Bellaphones, eux, se réclament des lignées des dragons : Elil pour celle d'Aerafal, Tiama, la doyenne, pour Aguabrial, Guira pour Ignemikhal et Ninma pour Terrakourial, et encore Utu et Eresh pour les dragons blanc et noir. Les premiers Bellaphones apprirent à combattre auprès de la première née de la lignée d'Ignemikhal."))
S.append(P("Terrakourial, enfin, réveillé en songe, donne de son sang et demande qu'on replante la forêt primordiale dans des terres désertes, gelées et stériles : « La forêt primordiale renaîtra en ces endroits... si le destin le veut. »"))
S.append(P("La fille de Prysmaradoth ?", H2))
S.append(P(FAN + " " + "Une autre tradition fait de Spiritia l'enfant de Prysmaradoth, le dragon aux mille couleurs. Elle s'appuie sur un détail : dans le livre-jeu « La Pyramide ocre », Prosperus Elementor appelle Terrakourial le petit-fils de Prysmaradoth. Le wiki anglais note que cela supposerait des générations intermédiaires entre le Grand Dragon et les dragons d'Osamodas, sans que leur lien exact soit établi."))
S.append(P(FAN + " " + "Les fiches de fans récentes vont plus loin : Spiritia n'y est plus la mère des élémentaires, présentés comme des fils du Grand Dragon, et elle devient la demi-sœur de Draconiros, le Maître des rêves. Le jeu, lui, garde l'image de la mère."))
S.append(tbl([
    ["Génération", "Dragons", "Dans ce lore"],
    ["1", "Le Grand Dragon (avec la Grande Déesse)", "I"],
    ["2", "Prysmaradoth, Thanatena", "VII, II"],
    ["3", "Spiritia (si elle est bien fille de Prysmaradoth), Rathrosk, Draconiros (fils de Prysmaradoth selon les fans)", "XXX, II, IV"],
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
S.append(P("Plusieurs figures de ce lore, Helzbeth, la Reine cornue, Médoroziam et Nihile, appartiennent à une même fratrie : celle de Rushu, le seigneur des démons. Le jeu le dit lui-même : Terrakourial met en garde le héros contre Médoroziam, qui verra mal qu'on ait empêché la libération de sa sœur, la Reine cornue, et Helzbeth parle de « ma sœur Nihile », dont elle soupçonne Draconiros d'être l'esclave."))
S.append(P("Le fratricide de Rushu", H2))
S.append(P("Helzbeth le dit au héros : « mon cher frère » a éradiqué sa famille, et le tour de Rushu viendra. Elle rappelle aussi que les âmes infernales peuvent se réincarner, et qu'elle existait bien avant l'Horloge de Xélor. La Reine cornue, elle, renie froidement toute histoire de famille : « Tu t'es usé les yeux sur mon arbre généalogique ? Peu importe. »"))
S.append(P(FAN + " " + "Selon les wikis de fans, dix démons s'incarnèrent dans le Krosmoz en même temps que les dix premiers Dieux. Quand les Dieux s'installèrent dans l'Ingloriom, ils laissèrent aux démons le plan inférieur, la Shukrute. Lassé de partager la vedette, Rushu élimina ses frères et sœurs et devint le seul roi des démons ; c'est pourquoi sa puissance rivaliserait avec celle des Dieux."))
S.append(P("Ce que deviennent les sœurs", H2))
S.append(P("Helzbeth finit en Externam, puis devient la Mère des Ravageurs. Les Cavaliers de l'Éliocalypse ne sont pas ses enfants : « Nous existons depuis toujours... mais nous avons été appelés. » C'est elle qui a permis leur venue et les a guidés jusqu'au Cauchemar, qu'elle a enfanté. Elle propose même au héros de réunir leurs deux consciences dans un seul corps pour se réincarner. Draconiros la condamne à un sommeil sans rêve : « Dors, Helzbeth. »"))
S.append(P("La Reine cornue finit elle aussi en Externam quand Rushu se débarrasse de sa famille, puis se réincarne dans le Monde des Dix avant l'Horloge, comme le confirme Draconiros. La déesse Crâ avait promis à Terrakourial d'épargner la vie de la Reine cornue tant qu'elle ne quittait pas la forêt. La Main Grise l'avait marquée du signe des archontes, et cette réincarnation était sa dernière : Terrakourial l'accueille alors dans son rêve pour lui éviter le Néant. Sa vie avec Terrakourial et sa prison d'ambre font l'objet du chapitre XXVI."))
S.append(P("Une autre démone, Shushub-Niggrath, prisonnière d'un arbre de la Forêt Maléfique et adorée par la secte du Haut-Sectateur Ouilbur, cherche un corps pour rejoindre sa « belle endormie » et venir en aide à sa semblable (quête « La campagne hallucinée »)."))
S.append(P("Médoroziam", H2))
S.append(P("Avant d'habiter des hôtes plus évolués, Médoroziam a possédé toutes sortes d'animaux. À Grobe, le héros croise une Rage de Médoroziam : « Mon cher frère t'a devancé, je suis déjà mort. » Elle se demande s'il est « l'un d'entre nous », dit s'être emparée du corps « du barbare », et prétend que « même le pouvoir des Dofus ne peut éteindre le feu » qui brûle sur l'île. Jugeant le héros pas à son goût, elle l'envoie vers « l'une de mes sœurs », la Mère des Ravageurs (quêtes « Au détour d'un rêve perdu » et « La loi du plus faible »)."))
S.append(P(FAN + " " + "Pour les fans, ce barbare est Goultard (chapitre X). Selon une fiche de fans, Médoroziam finit dévoré par Bilby, le familier en gelée de Goultard, en voulant revenir dans son corps."))
S.append(P("Rushu et le Monde des Douze", H2))
S.append(P("Les livres du jeu racontent le reste. Rushu voulait devenir un dieu, avec des fidèles à son image, et cela lui fut refusé ; un livre accuse la déesse Sacrieur de lui avoir « ravi sa place au panthéon », un autre dit qu'elle dut passer une épreuve imposée par Rushu pour y entrer. Quand les Dix se penchent sur le monde, Rushu les appelle « mes frères », mais Iop lui ferme la porte : l'équilibre exige cinq dieux de magie noire et cinq de magie blanche. Rushu promet alors de respecter leur pacte, avant de s'enquérir des Dofus d'un air faussement naïf. En compensation, il bâtit Brâkmar, une ville-temple où ses fidèles arboreraient des ailes rouges ; selon « L'Aurore Pourpre », Djaul et Rushu la construisent en une nuit."))
S.append(P("Dans « L'Horloge Divine de Xélor », Rushu, privé de sa part de temps, griffe les gemmes de l'horloge et y glisse des larves noires. Il impose un douzième mois en prétendant que seul l'un des siens pourrait éviter aux larves de pourrir, et les dieux, par souci d'équité, le tolèrent : c'est le mois de Djaul. Le calendrier compte d'ailleurs une autre démone, Hécate, protectrice de joullier. Dans « Naissance de Bolgrot », Rushu indique encore à Djaul le chemin de l'antre d'Aguabrial pour trouver son Dofus."))
S.append(P("Un pacte de non-agression avec les dieux interdit aux démons d'envahir le Monde des Douze. Accusé un jour d'avoir organisé une invasion, Rushu s'est démené pour obtenir une enquête : selon Djaul, des inspecteurs de l'Ingloriom ont attesté de sa bonne foi. Il a pourtant ses armées : selon un livre du jeu, les Dopeuls seraient des fidèles qui ont renié leurs dieux pour le vénérer, et dont la déferlante s'est brisée contre Amakna ; et le démon Uk'Not'Allag, qui a asservi Amakna en cherchant les Dofus, était son lige. Il tient ses démons d'une poigne de fer. Les Shushus, démons à l'âme éparpillée en milliers de fragments, n'ont pas le droit de rester sans permission dans le Monde des Douze, et le « Démonarque » fait traquer Bulak, qui s'y est offert plus de mille ans de vacances."))
S.append(P("Djaul, qui se dit « l'Œil Noir de Rushu », tient la désobéissance pour le crime suprême : « Nul ne doit désobéir à Rushu ! » Par lui, Rushu sait qui a réuni les six Dofus, et Djaul propose au héros de renverser les Douze : « nous régnerions ensemble. Enfin, ensemble sous la malfaisance de Rushu. » Un porteur des six Dofus permettrait enfin de conquérir le Monde des Douze."))
S.append(P("Draconiros rappelle pourtant que Rushu et ses séides ne sont pas les seuls démons du Krosmoz, et qu'il arrive qu'un démon devienne un cauchemar, ou inversement."))
S.append(pov("Médoroziam", "Frère de la Reine cornue, il a toutes les raisons d'en vouloir au héros qui a renouvelé le sceau de la prison d'ambre de sa sœur (chapitre XXVI), même s'il se dit déjà mort."))
S.append(PageBreak())

# ---------------- VI (ancien XVIII) Dieux ----------------
S.append(P("VI. Les dieux dans le récit", PART))
S.append(P("Les Douze ne sont pas de simples décors : plusieurs agissent, souvent en coulisses, et leurs choix pèsent sur l'histoire du Sylvestre. Au commencement, ils étaient dix, réunis autour d'Osamodas pour faire chacun un don au nouveau monde (chapitre III)."))
S.append(tbl([
    ["Divinité", "Ce qu'elle fait dans le récit", "Chap."],
    ["Crâ", "Traque la Reine cornue avec Rathrosk ; l'épargne par promesse à Terrakourial ; aveugle sa fille Kalisthe pour la punir, et lui rend la vue quand le héros prend sa place.", "XIII, XXVI"],
    ["Sram", "Aide la Reine cornue à échapper à sa sentence pendant des siècles, puis la trahit ; selon les récits des origines, veut avec Enutrof que naissent les Dofus, pour protéger le monde.", "I, XXVI"],
    ["Xélor", "Veut que la boîte à douze faces soit fabriquée ; possède Pandora pour effacer la mémoire de Servitude ; charge le héros de briser le pacte des Cavaliers.", "XIV, XVI"],
    ["Sadida", "Crée les poupées ; ne peut défaire seul la Corruption, trop proche de sa propre essence, et fabrique une idole nourrie par les Mérydes.", "I, XVI"],
    ["Eniripsa", "Se retire avec Sadida dans un « coin de paradis », loin du vacarme des autres dieux.", "XXIX"],
    ["Enutrof", "Aimé de Barda Yaga ; dissout la confrérie des Enutrofors qui traque Aure.", "XXXI"],
    ["Osamodas", "Envoie les dragons dans le monde, ce qui rend les Dofus possibles.", "I"],
    ["Thanatena", "Reine d'Externam, mère de Rathrosk ; refuse de devenir le cinquième Cavalier.", "XVI, XXX"],
    ["Rushu", "Démon rival des Dieux ; ajoute le mois de Djaul.", "I, V"],
], [2.6*cm, 12*cm, 2.4*cm]))
S.append(P("Ce que les dieux disent au héros", H2))
S.extend(B([
    "Enutrof est lui-même un dragon doré, et le plus âgé des dix dieux. Il défend d'abord ses disciples chasseurs d'étoiles (« l'appât du gain est une qualité »), puis dissout leur confrérie et veut parler du bon vieux temps avec Barda Yaga (chapitre XXXI).",
    "Osamodas a créé un Dofus avec une part de l'essence de Terrakourial, avant les Primordiaux. Il dit n'avoir pas voulu la mort du dragon des forêts, a adopté sa petite-fille Tylezia, lui propose d'en faire une déesse, puis impose au héros le silence sur ce secret (chapitre IV).",
    "Crâ a changé en bête l'un des meilleurs veneurs de sa Chasse Sauvage, qui avait outrepassé ses prérogatives (quête « La proie des vérités »).",
    "Iop a démoli à coups de poing l'une des tours de la Fratrie des Oubliés, et les Douze ont décidé de suivre son exemple ; Sram raconte avoir découvert que Raval avait créé les Trépamorts, et avoir dû ruser pour forcer les dieux à réagir (chapitre XX).",
    "Ouginak affirme être intervenu lui-même à Astrub pour protéger ses intérêts, et voit dans ces événements une nouvelle épreuve pour ses fidèles (quête « Battre le fer tant qu'il est chaud »).",
    "La boîte à douze faces renfermerait la mémoire et une partie du pouvoir de chacun des dieux. Xélor parle par Pandora, assez puissante pour rester consciente pendant qu'il occupe son corps ; après l'Éliocalypse, le monde se meurt, et il charge le héros de briser l'union des Cavaliers.",
    "Féca dit n'avoir aucun goût pour l'ostentatoire, contrairement à ses pairs, et protège ses fidèles, gardiens et bergers (quête « Leçon d'histoire »).",
    "Sacrieur juge l'allégeance du héros à Rushu de façade : il reste avant tout un disciple des Douze (chapitre XXV).",
    "Ecaflip se montre sous une autre apparence, sous le nom de Chester : il serait malvenu, dit-il, de paraître sous sa véritable apparence.",
    "Pandawa garde le jardin où Imagirorukam a mis son Dofus à l'abri (quête « Main dans la main », voir chapitre XV).",
]))
S.append(P("Ce que ce tableau révèle", H2))
S.append(P("Les dieux ne sont ni bons ni mauvais en bloc. Crâ fait passer une promesse avant une sentence, mais punit sa propre fille ; Sram protège puis trahit ; Xélor veut qu'un objet capable d'asservir ses pairs soit fabriqué, puis efface les mémoires pour le protéger. Le héros n'agit jamais « au nom des dieux » : il compose avec eux, comme Rathrosk a fini par le faire."))
S.append(PageBreak())

# ---------------- VII (ancien XXI) Thanatena ----------------
S.append(P("VII. Thanatena et Externam", PART))
S.append(P("La Mort traverse tout ce lore : mère de Rathrosk, reine dont la Reine cornue a enfreint les lois, reine du Hall des Valeureux, convoitée par les Cavaliers. Ce chapitre rassemble ce que l'on sait d'elle."))
S.append(P("La création d'Externam", H2))
S.append(P("Rathrosk le raconte au héros : sa mère est très mystérieuse, même pour lui. Elle a créé l'Externam à la demande des Nordes, qui en échange lui ont permis de ne pas quitter son frère Prysmaradoth. Elle a été la première à lier le fil de son destin à leur tapisserie."))
S.append(P(FAN + " " + "Selon les sites de fans, Thanatena est la fille du Grand Dragon ; le jeu ne le dit pas."))
S.append(P("Sur place, les morts eux-mêmes ne savent pas trop qui elle est. Un Mâne nostalgique rapporte toutes sortes de rumeurs : une magicienne au service de la Mort, une déesse bannie d'Ingloriom, un dragon très ancien, la dernière survivante d'un peuple, ou une simple illusion."))
S.append(P("Le royaume des morts", H2))
S.append(P("Le livre « Souvenirs d'entre les mondes » décrit un royaume sans couleurs : la Mer de Poussière, l'Archipel des Ravageurs, les Dents du Krokmor, des galères démoniaques et des léviathans, la Nécropole, la Citadelle, le Pont des Derniers Soupirs et les Marches Funèbres. Le Feu Noir le menace."))
S.append(P("La reine intervient rarement. Scribes, huissiers, magistrats, Trépasseurs et Faucheurs la servent, et ce sont les Archontes qui rendent les verdicts. Qui demande audience doit offrir une relique : dans la quête du Dofus Ivoire, le héros fracasse pour cela un coffret d'Enutrosor."))
S.append(P("Les passeurs d'âmes", H2))
S.append(P(FAN + " " + "Selon les fans, Itspi est d'abord chargé de guider les morts ; après plusieurs abus, il doit fuir la colère de la reine."))
S.append(P("Le jeu présente Itspi comme une « créature d'Externam ». Dans le livre « La Reine, le peintre et la princesse », la Reine Écarlate Éphèdre pactise avec lui : elle lui fournit des âmes par des massacres, et de ce pacte naît Cire Momore, le gardien qui ne meurt pas."))
S.append(P("Les Trépasseurs guident aussi les âmes. Le Maître Corbac en fut un, Maisial le confirme : c'est à cette époque qu'il écrivit l'Opuscule du Crépuscule, dont il ne se souvient plus (voir chapitre XII)."))
S.append(P("Les Valkyrs guident les héros tombés au combat vers le Hall des Valeureux et ses six cent quarante portes. Autrefois, par la grâce du dieu Iop, des vivants pouvaient y entrer pour combattre le champion de leur choix ; les dieux ont depuis abandonné le lieu. Une Valkyr rétablit cette faveur pour que le héros affronte le Chevalier de l'Automne (quête « Voyage au bout de l'Externam »)."))
S.append(P(FAN + " " + "La première Valkyr, Sigrun, aurait reçu la lance Heimër ; après une vision de l'Éliocalypse, elle l'aurait projetée sur Valonia, brisant l'île et donnant naissance aux Forgelances (voir chapitre XXVIII)."))
S.append(P("La Mort et ses lois", H2))
S.append(P("Les lois de Thanatena expliquent plusieurs destins du lore. La Reine cornue en a enfreint la plupart, et porte le signe des archontes. Rathrosk suppose que Sigrid, le chevalier de l'Automne, a refusé la réincarnation pour garder ses souvenirs, sans en être sûr. Et l'âme qui a fini son cycle part dans le Néant : c'est pourquoi Terrakourial refuse de libérer la Reine cornue, et lui offre son rêve à la place (voir chapitre XXVI)."))
S.append(P("La reine n'épargne pas non plus son fils. Selon Karon, la Faucheuse a très mal vu le zèle de Rathrosk contre le peuple d'Arthodan, qui sortait beaucoup d'âmes du cycle."))
S.append(P("Les deux visages de la Mort", H2))
S.append(P("La Mort a deux visages : la souveraine du Pays Gris et la Grande Faucheuse. Thanatena le dit elle-même : « Elle et moi ne faisons qu'un, et pourtant, nous sommes différentes. »"))
S.append(P("Pour faire venir la Faucheuse, le héros a besoin d'un Trépasseur et du Glas du Maître Corbac. Elle vient pour une âme en fuite, Chabuz, caché parmi les Maudits, que le dieu des chachas noirs a accepté de ne plus protéger. Elle règle son sort, puis reproche au héros d'avoir utilisé un objet qui n'est pas à lui (quête « L'avis de la Mort »)."))
S.append(P("La tentation des Cavaliers", H2))
S.append(P("Dans la tour des Chants Pétrifiés, Servitude demande à Thanatena de devenir le cinquième Cavalier, la Mort. L'offre la tente. Trop de Douziens échappent à son jugement, et certains dieux ont plus d'influence qu'elle sans porter ses contraintes. Elle pourrait quitter « le trône d'os et de cendre » pour quelques siècles."))
S.append(P("Quand le héros vient l'en dissuader, elle le met d'abord à l'épreuve contre elle, parce qu'il a attiré l'attention d'une de ses Valkyrs. C'est ensuite le héros qui plaide, sur le destin des âmes, la protection des Nordes et la nature des Fléaux, et elle objecte à chaque fois. Quand il invoque l'ordre établi, elle répond : « L'ordre établi par qui ? » Le monde finira de toute façon, ajoute-t-elle. L'amitié de son fils compte en faveur du héros. Elle finit par refuser de rejoindre les Cavaliers, parce que le doute est semé sur ses propres motivations."))
S.append(pov("Thanatena", "Elle ne se range ni du côté des vivants, ni de celui des Cavaliers, et elle ne croit pas à l'ordre établi. Ce qui la retient, c'est le doute sur ses propres raisons. Ce qu'elle reproche à son fils, c'est l'excès."))
S.append(PageBreak())

# ---------------- PARTIE 2 ----------------
S.append(Spacer(1, 6*cm))
S.append(P("Deuxième partie", SUB))
S.append(P("La quête des Dofus", TITLE))
S.append(PageBreak())
# ---------------- VIII (ancien II) ----------------
S.append(P("VIII. Les six Dofus primordiaux et leurs gardiens", PART))
S.append(P("Le réceptacle des Dofus", H2))
S.append(P("Tout commence à Astrub, chez Fallanster. Le héros porte un message du conseil d'Astrub à la Daimya Hikomi, sur Pandala, et entend parler d'un lieu sacré de l'île lié à la légende des six Dofus primordiaux. Le Pandarin Sudopong l'envoie chez Surivitna, le chaman du village, chargé par le Grandapan d'évaluer les candidats à la « grande réunification des Dofus ». Surivitna lui parle d'une idole en forme de dragon, présente sur l'île depuis toujours : que se passera-t-il quand les Dofus seront réunis dans ses six mains griffues ? Pour le savoir, il faut « ouvrir les yeux ». Une pinte du visionnaire bue devant le réceptacle, une vision apparaît, et le héros doit l'affronter."))
S.append(P("Surivitna le met ensuite sur la piste de Ronald le Lenald. Il faut prouver qu'on est « folt et lusé » comme un Lenald, traverser l'île des Wabbits et tirer le vieux sage des souterrains pour qu'il parle enfin des six Dofus. Avant l'expédition, le héros reçoit au temple la bénédiction des Douze, puis tente de parler au seigneur de la Forêt Maléfique, le Dark Vlad, qui ne répond qu'en lâchant ses monstres. Ronald finit par avouer qu'il y a bien un Dofus sur Pandala, et l'envoie chez une magicienne capable de trouver les œufs des dragons primordiaux : Mériana. Avec elle, la quête commence vraiment."))
S.append(P("Six dragons, six œufs", H2))
S.append(P("Chaque dragon primordial a son surnom et son précepte, selon un livre du jeu. Aerafal le Venteux : « Tu ne seras pas tête en l'air. » Aguabrial le Coulant : « Tu n'hésiteras jamais à te jeter à l'eau. » Ignemikhal le Téméraire ne cuit ses aliments qu'à la flamme. Terrakourial le Boueux prend chaque premier dimanche du mois un bain de boue. Dardondakal le Sage évite les nuits blanches, et Grougalorasalar le Fuligineux ne craint ni les ombres ni les ténèbres. Qui désobéit doit servir de grattoir aux six dragons."))
S.append(P("Le Dofus Ocre", H2))
S.append(P("L'Ocre est l'œuf de Terrakourial, le dragon des forêts, surnommé le Boueux. Le livre que le jeu lui consacre cite ceux qui l'ont possédé : le Kralamoure Géant, Vil Smisse, puis Otomaï. Selon une légende, Terrakourial aurait d'ailleurs été tué par le kralamoure géant, dont un énorme crâne repose dans la tourbière. L'œuf a connu peu de gardiens, car peu de Douziens sont capables de contrôler une force qui peut faire trembler la terre."))
S.append(P("Mériana envoie le héros sur l'île d'Otomaï, auprès du plus célèbre alchimiste du Monde des Douze. Otomaï étudie les Dofus depuis longtemps : leur forme, leur poids, tout ce qui se mesure, sans savoir ce qui distingue un Dofus qui donnera un dragon d'un autre. Le prix de son aide est une collection d'âmes : c'est l'Éternelle Moisson. Son assistante remet au héros une liste de créatures, et il doit capturer l'âme de dizaines de gardiens de donjon, du Bouftou Royal au Minotoror, de Hell Mina au Maître Corbac, jusqu'à celle du Kralamoure."))
S.append(P("Le Dofus Émeraude : Aerafal, le Dark Vlad et Goultard", H2))
S.append(P("L'Émeraude est l'œuf d'Aerafal, le dragon des vents, surnommé le Venteux. Sa description dans le jeu ne l'épargne pas : il a « la même couleur qu'un tofu malade », et le dragon qui en est sorti devait avoir le mal de l'air. Le livre que le jeu lui consacre cite ceux qui l'ont possédé : le Dark Vlad, Kerubim et Nomekop le Crapoteur."))
S.append(P("L'œuf est tombé entre les mains du Dark Vlad, le double maléfique de Goultard, seigneur de la Forêt Maléfique. Pour Mériana, c'est un « gardien illégitime ». Il avait perdu le Dofus et a réveillé les morts pour le reprendre. Mériana convainc le héros de partir le chercher : après quelques plantes des marais et une mixture de son chaudron, il retourne dans la clairière du Dark Vlad et n'y trouve qu'Hell Mina, ensorcelée. Une lettre du Dark Vlad et la boussole de Mériana le lancent sur sa trace."))
S.append(P("La boussole mène d'abord chez Toungousa, une apprentie de Surivitna. Elle a vu passer sur la côte un Iop aux cheveux de feu, accompagné d'une présence maléfique : l'esprit de Tonam Etamwa, un chaman mort depuis plus de deux siècles. Au cimetière de Bonta, la tombe de maître Nabur est vide. Ce maître d'armes des temps anciens, qui avait formé de nombreux héros, a été tué par le Dark Vlad après lui avoir soustrait un Dofus ; le passage de son meurtrier l'a réveillé après plus de trois siècles. Avec l'aide de Kerubim Crépin, le héros retrouve sa famille, et Nabur peut enfin reposer auprès des siens."))
S.append(P("À Bonta, le passage du Dark Vlad a laissé d'autres traces. L'éleveur Hogias, lui, n'a pas oublié : sa famille avait la charge des écuries royales, jusqu'au jour où le Dark Vlad est entré dans Bonta et a tué le roi."))
S.append(P("Le Dark Vlad est bien plus coriace que prévu. Pour le vaincre, il faut le talisman de Prysmaradoth, fait d'écailles de dragon détenues par trois bandits de Cania : Nomekop le Crapoteur, Edasse le Trouble-fête et Eratz le Revendicateur, qui gardent les écailles de Courage, de Férocité et d'Endurance."))
S.append(P("La traque s'achève sur Incarnam, la terre céleste où naissent les héros. Malo Crâne avoue que c'est le Dark Vlad qui a tiré les Trois Crânes de leur sommeil éternel, parce qu'il avait besoin d'eux. Une mystérieuse inconnue lui offre une quatrième écaille, puis Strig l'emmène en ballon céleste, depuis l'aire de l'Envol jusqu'à la Pointe de la Queue du Dragon. Là, il vainc le Dark Vlad. Celui qui se tient ensuite devant lui, c'est Goultard, libéré de son double. Il lui cède l'œuf, lié à trop de mauvais souvenirs : avec le Dark Vlad, dit-il, une grande partie de sa haine l'a quitté."))
S.append(pov("Goultard", "Pour lui, l'œuf est lié à trop de mauvais souvenirs : ceux de ce que son double a fait en son nom. Le confier au héros, c'est déposer un fardeau qu'il a porté trop longtemps."))
S.append(P("Le Dofus Turquoise : Aguabrial, Furye et Bolgrot", H2))
S.append(P("Le Turquoise est l'œuf d'Aguabrial, le dragon des eaux, surnommé le Coulant. Le livre que le jeu lui consacre cite ceux qui l'ont possédé : le Dragon Cochon, Dodge et le Chêne Mou."))
S.append(P("D'après Mériana, Aguabrial cherche un nouveau gardien. Pour obtenir une entrevue, il faut deux clefs : la Clef Dentée du Dragon Cochon et la Clef Griffue du Chêne Mou. Au village des Brigandins, Mama Ayuto conduit le héros vers une île mystérieuse. Au bout de son sanctuaire, Aguabrial le reçoit froidement : les mortels sont obsédés par les Dofus, pourquoi lui confierait-il le sien ?"))
S.append(P("Son ami l'alchimiste Ereziah Melkewel raconte alors l'histoire de l'œuf. Une sorcière s'en était emparée : Furye, l'ancienne Gardienne de l'Ouest d'Amakna, tombée sous l'influence de Bolgrot. Ce dragon au cœur noir, né des manigances du démon Djaul, était le fils d'Aguabrial, renié par lui, et il avait voulu prendre le Dofus de son père. Pour l'en empêcher, Mériana avait accepté de sacrifier sa propre fille. Mériana et Furye étaient autrefois des Gardiennes d'Amakna, et chacune avait enfermé une part de son pouvoir dans un totem."))
S.append(P("La candidature du héros est retenue à une condition : délivrer l'âme de Furye, toujours consumée par la colère de Bolgrot. Ereziah lui confie une dague née d'une larme d'Aguabrial, capable de détruire cette influence. Il faut d'abord faire paraître l'esprit du dragon : le Mage Ax lui tisse un voile astral. Muni des parchemins de Mériana et de Mama Ayuto, il entre dans la Dimension Abyssale, au large de Sufokia. L'esprit de Bolgrot reconnaît sur lui l'empreinte de son « détestable géniteur »."))
S.append(P("Pour obliger l'esprit de Furye à se montrer, il faut quatre totems, un par point cardinal, chacun béni par un disciple. Celui du Sud est enterré en Amakna et demande une pelle enchantée forgée à Bonta. Celui de l'Est exige la marque d'une sorcière, Badmorva, dont le spectre hante le rivage frigostien. Celui du Nord passe par les automates des Brigandins. Celui de l'Ouest, sur l'île d'Otomaï, est gardé par la « Terre d'Amakna » elle-même."))
S.append(P("Mama Ayuto remet au héros la Conque des Regrets, dont le son porte jusqu'en Externam. Les totems placés, il souffle dans la conque, au Rocher des Sacrifiés. Furye apparaît, furieuse d'être arrachée à la mort : elle maudit sa mère, qui l'a sacrifiée, et Aguabrial, qui a renié son fils. Vaincue et libérée du feu de Bolgrot, son âme peut enfin partir. Aguabrial, qui voit désormais dans le héros plus qu'un aventurier, lui confie le Dofus Turquoise."))
S.append(pov("Furye", "Elle n'a pas choisi sa chute : sa mère l'a sacrifiée pour garder l'œuf hors de portée de Bolgrot. Sa colère contre Mériana et contre le dragon qui renia son fils est celle d'une gardienne trahie par ceux qu'elle servait."))
S.append(P("Le Dofus Pourpre : Ignemikhal et le labyrinthe du Minotot", H2))
S.append(P("Le Pourpre est l'œuf d'Ignemikhal, le dragon des flammes, surnommé le Téméraire. Le livre que le jeu lui consacre cite ceux qui l'ont possédé : Crail, Goultard et le Minotoror."))
S.append(P("Avant d'affronter le Minotoror, Mériana veut un ancien grimoire dont une formule pourrait servir. Le héros fait le tour des savants et des libraires, jusqu'à Oz Dralett, à Astrub : la piste mène au Maître Corbac, à qui il faut voler le Livre des Taures. Mériana lui confie aussi un os enchanté du Maître, à pointer vers le trône de pierre du labyrinthe."))
S.append(P("Lorkos, un archéologue qui connaît les vingt-cinq salles du labyrinthe du Minotoror, guide le héros jusqu'au Refuge des Cent Détours, où Apisaphé soigne les aventuriers blessés avec un lait doré. Le Minotoror vaincu, le sortilège de vérité lancé sur le trône de l'antichambre révèle le vrai maître des lieux et gardien de l'œuf : le Minotot, un magicien taure qui regardait les combats, caché par sa magie."))
S.append(P("Le Minotot propose un marché : le Dofus contre le masque de Totankama, sculpté par l'un de ses ancêtres. Protégé de la malédiction des pilleurs par une perle de lait doré, l'anneau de Tot et de la poudre d'éternaile, et aidé par Tatine, qui organise les chasses aux trésors pour Enutrof, le héros rapporte le masque. Mais le Minotot le trompe : son âme reste prisonnière du labyrinthe, gardée par le Minogolem séculaire."))
S.append(P("Furieuse d'une tromperie de plus, Apisaphé confie au héros une clef qui ouvre, derrière le trône de pierre, un passage vers la vraie salle du Dofus. Seul un Taure peut s'en servir : Gavroch, un jeune Taure parti explorer le monde, accepte d'aider le héros, à condition de le voir à l'œuvre. Ils vainquent ensemble le Royalmouth, puis Soun Rinos, un Roublard lui aussi sur la piste du Dofus. Gavroch ouvre l'escalier, et le héros devient le nouveau gardien du Dofus Pourpre."))
S.append(P("Un Tofu le suit depuis le labyrinthe. Selon Mériana, il est maudit, et il faut le libérer sans violence. Rendu à sa forme, c'est Éner Brelloq, un chasseur de trésors qui avait voulu marchander avec le Minotot, et qui a erré des années sous forme de tofu."))
S.append(P("Le Dofus Ébène : Grougalorasalar et Crocoburio", H2))
S.append(P("L'Ébène est l'œuf de Grougalorasalar, le dragon noir, surnommé le Fuligineux. Selon sa description, le dragon en est né et le considère comme son bien le plus précieux ; dans sa solitude, il a oublié qu'un œuf, aussi magique soit-il, ne parle pas. Le livre que le jeu lui consacre cite ceux qui l'ont possédé : Julith, Joris et Zabelle."))
S.append(P("Selon le Gamakna, le Dofus fut confié à l'Huppermage Julith de Brâkmar ; un jour, il attaqua Bonta de lui-même. Les Bontariens crurent à un ordre de Julith, et son époux Jahash, gardien de l'Ivoire, tenta de contenir le dragon au péril de sa vie. Grougalorasalar, père de Crocoburio, finit tué devant Bonta, il y a plus de cinq siècles, par le dragon blanc Croulaklakoss, venu venger la mort de son frère Dardondakal. Selon Mériana, son âme vivrait encore dans l'Ébène, le plus mystérieux des six Dofus."))
S.append(P("Pour devenir le gardien de l'œuf, il faut convaincre le Fuligineux, qui ne veut qu'une chose : retrouver son fils, Crocoburio. Tout commence par une épée plantée dans un rocher des marécages : Crocobur, que le dragon noir avait offerte à son fils. Le forgeron-dragon Volkaragnar, qui l'a forgée, accepte de la réveiller, et l'idée de contrarier Grougalorasalar ne lui déplaît pas. L'épée est trempée dans le lac gelé de Frigost, la fournaise de Feudala et un cratère acide de la Désolation. Elle garde des souvenirs : avec Draconiros, le héros descend dans le puits des Songes Infinis pour retrouver un à un ses douze songes."))
S.append(P("Crocoburio s'est réincarné, mais où ? La piste mène à une famille de bûcherons, puis à trois orphelins, et enfin à une petite fille, Léane, cachée loin de tout. Mériana révèle alors le plan du dragon noir : pour retrouver son fils tel qu'il était, il compte sacrifier Léane, en mêlant son énergie vitale au feu noir de l'Ébène. Pour l'éviter, il faut enfermer l'âme de Crocoburio dans un réceptacle, préparé dans le creuset de Mériana. Le rituel a lieu près de l'endroit où Crocoburio est mort, dans une caverne née des larmes acides de son père, sous les remparts de Bonta ; Mériana sépare leurs âmes, et Léane est sauvée."))
S.append(P("Le héros rejoint Grougalorasalar au-delà du royaume des Nimbos de Frigost et de la Jungle Dévorante, dans un temple où le dragon l'attend. Dans le temple de la Mère Écailleuse, Crocahualpa désigne le réceptacle idéal pour l'âme de Crocoburio : le dernier œuf de Crocabulia, la mère des crocodailles, confié au temple d'Osamodas, puis déposé à la banque d'Amakna, où les Smisse l'ont volé. La piste mène à Srambad, la cité des voleurs, d'où le héros rapporte l'œuf."))
S.append(P("Avec maître Yakasi des Aigles Célestes, il fait passer l'âme de l'épée dans l'œuf, le protège jusqu'à l'éclosion, et escorte le petit Crocoburio jusqu'à son père. Grougalorasalar tient parole : le héros devient le gardien du Dofus Ébène."))
S.append(pov("Grougalorasalar", "Le dragon noir ne veut pas d'un gardien : il veut son fils. Qu'il accepte de céder l'Ébène, son bien le plus précieux, dit ce que valait pour lui le retour de Crocoburio."))
S.append(P("Le Dofus Ivoire : Dardondakal, Hyrkul et la reine des morts", H2))
S.append(P("L'Ivoire est l'œuf de Dardondakal, le dragon blanc, surnommé le Sage. Sa description dans le jeu dit que son éclat vient de Dardondakal, qui polit la coquille en soufflant dessus chaque matin, un vieux truc du Grand Dragon. Le livre que le jeu lui consacre cite ceux qui l'ont possédé : Jahash, Welsh et Léorictus."))
S.append(P("Dardondakal le Sage était l'un des trois dragons blancs primordiaux, proche de la ville de Bonta. Il s'est fait berner par un mortel, le roi Léorictus, qui à force de compliments a enchaîné le Dofus Ivoire, et avec lui le dragon. Un porteur de Dofus a brisé ces chaînes. À la fin de la guerre des cités, il fut tué par Hyrkul, le champion de Brâkmar, que possédait un dragon noir. Sa dépouille est exposée comme un trophée à Brâkmar."))
S.append(P("Son grand ennemi est Hyrkul. Un livre du jeu raconte sa naissance. Lukryh Leuk était un jeune berger féca, devenu un chasseur célèbre, qui rêvait d'entrer dans l'ordre du Cœur Vaillant de Ménalt. Parti chercher un trophée, il rencontra un fantôme pareil à un dragon noir, « Celui dont on tait le nom », qui lui offrit la puissance : « Lukryh était mort. Hyrkul était né. » Devenu le champion de Brâkmar et le plus fervent serviteur de Djaul, Hyrkul a mené l'Aurore Pourpre contre Bonta, cette nuit qui ne finissait plus, et tué Ménalt. Terrassé par Ulgrude, il fut maintenu en vie par le Feu Noir du dragon, et devint une liche."))
S.append(P("Selon Mériana, Dardondakal est prêt à confier son œuf à un Douzien. Les rumeurs le disent caché sur Pandala ou avalé par la Baleine de Frigost ; Joris, à Bonta, en sait plus. Kerubim Crépin ouvre au héros le chemin d'Ecaflipus : après avoir battu le Chalœil, il entre dans la salle ivoirine, où le dragon l'attend, las de la mort après plus de cinq siècles."))
S.append(P("Dardondakal veut se réincarner, mais Thanatena, la reine d'Externam, le retient au pays des morts : il a, dit-elle, « mis en péril le futur du Monde des Douze ». Il faut qu'un mortel aille plaider sa cause. Le roi Beldarion connaît un passage, la Blessure d'Erazal, gardée par la championne Ilyzaelle, mais seule une âme marquée par le trépas peut la franchir : un masque mortuaire, une urne et de la poussière d'âme de douze peuples y pourvoient. Le héros traverse le Pont des Derniers Soupirs jusqu'à la Citadelle d'Externam. Thanatena le reçoit enfin, mais refuse de libérer le dragon, qui semble s'y résigner."))
S.append(P("Le héros, lui, ne se résigne pas. Dans la caverne des Nordes, les trois sœurs qui tissent la tapisserie le mettent au défi. Il cherche ceux qui ont défié le destin avant lui, de Hem le Maudit jusqu'aux déesses Maewin et Galaethiel, obtient l'accord de Clothurde, Lachandi et Atroskulda, et place le fil de Dardondakal sur le métier à tisser. Au retour, Hyrkul l'attaque. Pour le renvoyer dans sa tombe, il faut Agonie, une nécromancienne d'Externam : le héros détruit le phylactère d'Hyrkul et terrasse la liche."))
S.append(P("Thanatena apprend que les Nordes ont changé le destin de Dardondakal, et cesse de s'opposer à sa réincarnation. Le dragon renaît sous les yeux du héros et lui remet son Dofus : il a les six."))
S.append(pov("Dardondakal", "Après des siècles de mort, il ne demande qu'à revivre, et c'est un mortel qui plaide pour lui devant la reine des morts. Le Sage qui s'était laissé enchaîner par des compliments doit cette fois sa liberté à quelqu'un qui n'attendait rien de lui."))
S.append(P("La Source : le Lac originel et les Bellaphones", H2))
S.append(P("Au sud du Monde des Douze, une île longtemps coupée du monde abrite le Lac originel, où les six dragons primordiaux déposèrent leurs Dofus. Ses gardiennes sont les Bellaphones, un peuple né au fond du lac, dont six sœurs sont les premières des lignées des six dragons. Tiama, l'aînée, de la lignée d'Aguabrial, accuse ses sœurs d'avoir corrompu son gardien Zuhul ; le héros, accueilli par Joris, brise les cinq barrages des sœurs et découvre que Tiama ne lui a pas tout dit. Les dragons le nomment enfin gardien de la Source, avec le Dofus de la Source."))
S.append(PageBreak())

# ---------------- IX (ancien XXVI) Hell Mina ----------------
S.append(P("IX. Le Dofus Ocre : Otomaï, Hell Mina et le mal sous le tumulus", PART))
S.append(P("Le Dofus Ocre", H2))
S.append(P("L'Ocre est l'œuf de Terrakourial, le dragon des forêts, surnommé le Boueux. Le livre que le jeu lui consacre cite ceux qui l'ont possédé : le Kralamoure Géant, Vil Smisse, puis Otomaï. Selon une légende, Terrakourial aurait d'ailleurs été tué par le kralamoure géant, dont un énorme crâne repose dans la tourbière. L'œuf a connu peu de gardiens, car peu de Douziens sont capables de contrôler une force qui peut faire trembler la terre."))
S.append(P("Mériana envoie le héros sur l'île d'Otomaï, auprès du plus célèbre alchimiste du Monde des Douze. Otomaï étudie les Dofus depuis longtemps : leur forme, leur poids, tout ce qui se mesure, sans savoir ce qui distingue un Dofus qui donnera un dragon d'un autre. Le prix de son aide est une collection d'âmes : c'est l'Éternelle Moisson. Son assistante remet au héros une liste de créatures, et il doit capturer l'âme de dizaines de gardiens de donjon, du Bouftou Royal au Minotoror, de Hell Mina au Maître Corbac, jusqu'à celle du Kralamoure."))
S.append(P("Le récit d'Otomaï", H2))
S.append(P("Gardien du Dofus Ocre, Otomaï explique qu'être gardien d'un Dofus, c'est aussi respecter les volontés du dragon qui l'a créé. Le Dofus lui a été confié, dit-il, « dans des circonstances qu'il m'est interdit de révéler ». Terrakourial avait une grande influence sur les forêts, et elle persiste après sa mort. Il y a deux mille ans, il a enfermé un mal ancien sous un tumulus, dans une forêt peuplée d'esprits : la Forêt Maléfique."))
S.append(P("À la mort du dragon, le mal s'est endormi. Les esprits ont quitté la forêt, remplacés par des Bworks et des créatures de la nuit, et le lieu est devenu le fief du Dark Vlad, même si la magie du dragon s'y maintient. Des rumeurs prétendent que les Bworks ont été chassés et que les esprits sont revenus. Otomaï demande au héros de veiller à ce que le mal ne soit jamais libéré."))
S.append(P("Les trois ambres", H2))
S.append(P("La quête du Dofus Ocre passe par trois ambres à purifier, avec un anneau que Terrakourial a créé dans sa jeunesse. L'ambre antédiluvien se trouve dans la Grotte Hesque (quête « Après lui, le déluge »), l'ambre enchanté auprès de l'Abraknyde Ancestral (« Comme un corbac sur sa branche »), et l'ambre spirituel à Plantala (« Rester planté là »)."))
S.append(P("Hell Mina", H2))
S.append(P("Le Bwodigardh révèle la suite : le Dark Vlad voudrait libérer le mal, et sa disciple Hell Mina l'aurait déjà réveillé en brûlant une grosse pierre rouge. Hell Mina règne sur le Tertre du long sommeil ; son âme est l'une de celles que réclame l'arche d'âmes d'Otomaï (quête « L'éternelle moisson »)."))
S.append(P("Elle se trahit elle-même. Elle cherche sa karne, Karnhell, qu'elle veut apprendre à monter pour impressionner Vlad, et répète les ordres reçus : garder le tertre, brûler les intrus et réduire le bloc d'ambre à néant par les flammes. Le sceau est d'ailleurs rongé par un feu spectral, nourri par un esprit boutefeu ; il faut l'aide de Koumiho pour le soumettre (quête « Quand les esprits s'échauffent »)."))
S.append(P("Le jeu laisse entendre qu'Hell Mina a partagé la vie du Dark Vlad : son alliance en garde la trace, et c'est lui qui aurait allumé la flamme de sa pertuisane."))
S.append(P("Le mal endormi est la Reine cornue", H2))
S.append(P("Le jeu l'établit : dans « La bête au bois dormant », le héros doit pénétrer dans le bloc d'ambre caché sous le tumulus pour parler à la Reine cornue. Le mal ancien enterré par Terrakourial, que le Dark Vlad et Hell Mina voulaient libérer, c'est elle. Draconiros précise qu'elle est la sœur d'Helzbeth (voir chapitre V)."))
S.append(P("Le Vieux moussu raconte son histoire. Reine sans royaume, elle errait à l'écart des Dix. Après sa rencontre avec Terrakourial, pour l'impressionner ou par simple cruauté, elle a commis des massacres, et Crâ et un autre dragon, Rathrosk, la Main Grise, l'ont traquée pendant des mois. Dans la forêt, Terrakourial a affronté Rathrosk. Terrakourial serait mort sans l'intervention de la démone, qui a failli dévorer le cœur de Crâ ; il l'en a empêchée. Après un marchandage, la Reine a été emprisonnée à jamais, et la forêt sacrifiée."))
S.append(P("Le serment de l'ambre", H2))
S.append(P("Dès la quête du Dofus Ocre, le héros entre une première fois dans le bloc d'ambre et y change d'apparence. La Reine cornue le prend d'abord pour un allié du Dark Vlad, puis reconnaît en lui « une présence, un souffle ancien ». Furieuse de son silence, elle envoie ses esprits l'attaquer, et le héros renforce le sceau."))
S.append(P("À la fin de « La bête au bois dormant », la libérer romprait le serment et la mènerait au Néant. Terrakourial lui propose une autre issue : le rejoindre dans son rêve, « un automne éternel ». Il prévient aussi le héros que Médoroziam n'appréciera pas qu'on ait empêché la libération de sa sœur. Le Prologue est donc bien la conclusion de ce que la quête du Dofus Ocre avait commencé."))
S.append(pov("Otomaï", "Il sait pourquoi on lui a confié l'Ocre, mais n'a pas le droit de le dire, et il respecte la volonté du dragon. Son arche d'âmes et sa vigilance sur la forêt sont deux façons de garder ce que Terrakourial a laissé derrière lui."))
S.append(PageBreak())

# ---------------- X (ancien XXIII) Goultard ----------------
S.append(P("X. Goultard, Médoroziam et le Dark Vlad", PART))
S.append(P("Goultard apparaît dans le lore comme le guerrier immortel qui reporte de dix à quinze ans son duel contre le Cavalier Guerre. Son histoire relie trois fils : la famille de Rushu, la Forêt Maléfique et la Reine cornue."))
S.append(P("Le demi-dieu de Gisgoul", H2))
S.append(P("Le jeu raconte sa jeunesse dans un livre, « La Jeunesse de Goultard ». Fils de la Iop Cabotine et du dieu Iop, il est immortel et d'une force surhumaine. Il grandit à Gisgoul, un antique village de montagne, dans les landes de Sidimote, encerclé d'une haute palissade pointue, et passe son temps à désobéir à sa mère."))
S.append(P("Un jour qu'il joue à la guerre des bouftons avec ses amis Pluzo et Macide, le monstre Lagoon surgit. Goultard le terrasse. Redoutant la vengeance du père du monstre, l'épouvantable Kriture, le village veut alors lui livrer Goultard et sa mère. Goultard met tout le monde d'accord en triomphant une seconde fois, et les enfants de Gisgoul le prennent pour leur bienfaiteur. Son père lui offre son premier cadeau, une épée ; elle finira brisée, et sa relique est aujourd'hui enfermée dans un bouclier."))
S.append(P("Le temple Iop tient un classement des plus grands guerriers. En tête : « Goultard le Barbare, le plus grand guerrier du Krosmoz »."))
S.append(P("Katar et la possession", H2))
S.append(P("Le même classement cite le Sacrieur Katar, « possédé lui aussi », qui a eu Goultard par surprise. Le jeu n'en dit pas plus."))
S.append(P(FAN + " " + "Dans le court métrage et le manga, Katar, au service de Djaul, porte en lui le démon Médoroziam, qui se nourrit de la colère de son hôte. Pour le transférer, Katar doit réveiller la rage de Goultard : il massacre sa famille. Fou de rage, Goultard le terrasse, et Médoroziam passe dans le corps du demi-dieu. Djaul espérait en faire le remplaçant d'Hyrkul."))
S.append(P("Le Dark Vlad", H2))
S.append(P("Le jeu le dit en toutes lettres : « le Iop sombre et Goultard ne font qu'un »."))
S.append(P(FAN + " " + "Selon ces mêmes récits, c'est possédé par Médoroziam que Goultard devient le Dark Vlad."))
S.append(P("Dans le jeu, le Dark Vlad est un Iop sanguinaire, seigneur de la Forêt Maléfique, entré depuis longtemps dans les brumes de la folie. Face à un intrus qui veut lui parler, il rit : « Tu es fou... J'aime la folie ! » Il garde le Dofus Émeraude, qu'il a fait voler par des chafers tirés de la tombe (chapitre II)."))
S.append(P("Ses crimes ont laissé des traces partout. En 290, il a tué le roi de Bonta, Balbosus Sheran Sharm, et provoqué un incendie qui a ravagé la moitié de la ville ; la famille Hogias, qui tenait les écuries royales, y a tout perdu et le hait encore. Il a tué le maître d'armes Nabur, qui avait réussi à soustraire un Dofus à son influence, et sa seule visite à la tombe de Nabur a suffi à faire sortir le mort de terre. Ceux qui lui avaient dérobé son hochet, il venait les massacrer dans leur sommeil ; l'ordre du Cul Botté, qui lui a volé ses bottes, ne s'en est tiré que par la ruse. Au large de Pandala, sa rage impie a maudit l'île de Grobe (chapitre XI)."))
S.append(P("Il a pourtant une compagne : Hell Mina. Leurs noms sont gravés dans une alliance, « Hell Mina + Dark Vlad = <3 ». Brâkmar a tenté de l'attirer hors de son dédale avec des plans et des élixirs d'orientation (« Il n'est pas très malin quand il fait son Vlad »), dans un but secret : rallier Goultard à la cause de Rushu."))
S.append(P("Hell Mina et la Reine cornue", H2))
S.append(P("Hell Mina garde au fond d'un tumulus un bloc d'ambre dont elle ne doit laisser approcher personne, et le Dark Vlad voudrait libérer ce qu'il contient (quête « Arrête-la si tu peux »). C'est la Reine cornue, sœur de Médoroziam et d'Helzbeth (chapitre V). Terrakourial prévient le héros que Médoroziam verra d'un mauvais œil qu'on ait empêché sa libération (quête « La bête au bois dormant », voir chapitre IX)."))
S.append(P("Tourmenté par des visions, le Dark Vlad écrit à Hell Mina avant de partir chercher ses souvenirs : « C'est le seul moyen pour mettre fin aux visions. » Ce voyage le change profondément, le rend plus fort, et ruine le premier plan de Mériana. La boussole de Mériana permet au héros de suivre sa trace (quête « Retourner voir le Dark Vlad, toujours sans mourir », chapitre VIII). La piste s'achève sur Incarnam, où le Dark Vlad redevient Goultard (voir chapitre II)."))
S.append(P(FAN + " " + "Dans le manga, c'est déjà Mériana qui le libère de sa haine et le rend à Goultard, pendant qu'Oskar Khas et un aventurier le distraient. Plus tard, Médoroziam le quitte pour le corps de Katar, revenu en zombie."))
S.append(P("Le duel avec Guerre", H2))
S.append(P("Le jeu s'attarde sur sa promesse envers Guerre. Le Cavalier cherche un guerrier immortel à affronter, pour ne pas mettre toutes les époques à feu et à sang. Le héros retrouve Goultard à Gisgoul, devant sa propre statue géante. Goultard refuse le titre de héros : « je n'ai semé que mort et destruction sur mon passage », et il lui reste « beaucoup de choses à expier ». Le duel est repoussé de dix à quinze ans. Faute de pouvoir attendre, le héros trouve un autre adversaire : Sigrid d'Astirite, le Chevalier de l'Automne, qui accepte d'affronter Guerre (quêtes « Au-delà de la gloire » et « Voyage au bout de l'Externam »)."))
S.append(P("Les autres démons de Goultard", H2))
S.append(P(FAN + " " + "Goultard a aussi vaincu de nombreux Shushus. Rubilax, l'un des mille Shushus envoyés par Rushu en l'an 24, finit enfermé dans une épée : Goultard le force à fusionner avec son épée maléfique Mashwar, puis l'offre à son disciple Tristepin, qu'il surnomme Pipoune. Rubilax devient ainsi le compagnon de Tristepin dans Wakfu."))
S.append(PageBreak())

# ---------------- XI (ancien XXVII) Sorcières ----------------
S.append(P("XI. Les sorcières de Goultard", PART))
S.append(P("Le jeu parle peu de la vie de famille de Goultard, mais il en parle. La première femme de son histoire est sa mère, Cabotine, qui avait deviné, derrière la terreur, « un cœur tendre qui ne demandait qu'à être aimé ». Sa biographie ajoute, malicieuse : « et plutôt trois fois qu'une ! », puis s'arrête net au moment où les Sœurs Sombres croisent sa route : « Mais ceci est une autre histoire... »"))
S.append(P("Une cape en garde le souvenir : Goultard l'a portée jusqu'à sa rencontre avec les trois sœurs, puis l'a oubliée dans un vieux placard ; le jeu ne dit pas qui sont ces trois sœurs. Le jeu parle bien de ses épouses et de ses enfants, et confirme que toute la famille est morte."))
S.append(P("Ce que racontent le court métrage et le manga", H2))
S.append(P(FAN + " " + "Le court métrage et le manga ne racontent pas la même vie de Goultard. Dans le court métrage, il épouse une seule femme. Dans le tome 6 du manga, il en épouse trois : les Sœurs Sombres, trois jeunes sorcières volant sur leur balai, venues piller son village. Vaincues, elles tombent amoureuses de lui et fondent une famille avec lui."))
S.append(P(FAN + " " + "Le manga les nomme Kiki, Azra et Elvie. Ce sont des sorcières des landes de Sidimote, pas foncièrement mauvaises, qui partagent tout, jusqu'à leurs conquêtes. Avec elles, Goultard a vite de nombreux enfants : trois dans la bande-annonce du court métrage, quatre dans le manga."))
S.append(P(FAN + " " + "Ce bonheur ne dure pas. Katar enlève et tue toute la famille pour réveiller la rage de Goultard, et le démon Médoroziam passe en lui (voir chapitre X)."))
S.append(P(FAN + " " + "Le manga donne aussi à Goultard trois personnalités dans le même corps : Goultard, Vald et le Dark Vlad. Les deux personnalités de substitution n'ont pas conscience d'être Goultard et n'ont donc pas à porter le souvenir des êtres chers disparus. C'est ainsi que l'immortel rend l'éternité supportable."))
S.append(P(FAN + " " + "Dans le hors-série « Les Shushus de Rushu », Goultard, devenu un danger, a été scellé dans une grotte par des chaînes magiques. Une jeune sorcière, Algathe, le libère en échange de son aide : quatre Shushus marchent sur son village. Les Shushus réclament le Dofus de Goultard en échange de la vie d'Algathe ; pour qu'il ne cède pas, les habitants la tuent eux-mêmes, et sa rage fait naître le Dark Vlad. Le jeu raconte autrement comment le Dark Vlad a eu son Dofus : il l'a fait voler par des chafers (chapitre II)."))
S.append(P("Le caveau de Cabotine", H2))
S.append(P("Dans le jeu, la famille de Goultard repose dans un caveau, et Brâkmar s'y intéresse. La Brâkmarienne Léthaline Sigisbul, qui sert la démone Minuit, envoie un aventurier le trouver. Son rituel mêle trois sangs, de vampire, de bouftou et de scorbute ; le vampire sert à ramener les âmes des morts à la vie. Le piège est un collier maudit, à déposer sur la tombe de Cabotine."))
S.append(P("Une fois le collier neutralisé, les occupants de la crypte retrouvent la paix : ils attendent que Goultard vienne se recueillir pour communier avec lui. Quant au collier, il doit être confié au temple de Iop : « Le père de Goultard saura quoi en faire ! »"))
S.append(P("La sorcière noire", H2))
S.append(P("Dans la lettre qu'il laisse à Hell Mina, le Dark Vlad écrit : « J'ai décidé de suivre les conseils de la sorcière noire. » Mériana fait mine de deviner qui elle est, et confie au héros une boussole qui suit les réminiscences que le Dark Vlad laisse derrière lui. À la fin de la quête, elle avoue : c'était elle, déguisée, pour s'assurer qu'il serait là où elle le voulait. Elle ne se plaint que de son déguisement, un manteau à capuche qui lui causait des démangeaisons, et refuse d'en dire plus : « Tu veux fatiguer le lecteur avec un exposé long et fastidieux ? »"))
S.append(P("Les sorcières du jeu", H2))
S.append(P("Le jeu compte bien d'autres sorcières. Quatre Gardiennes protégeaient autrefois Amakna, chacune d'un point cardinal : Mama Ayuto au nord, Badmorva à l'est, Mériana au sud et Furye à l'ouest. Chacune a placé une part de sa magie dans un totem. Celui de Furye, corrompu par Bolgrot, éveille une colère irrépressible chez qui le touche."))
S.append(P("Barda Yaga, la mère de Mériana, est une sorcière Enutrof amoureuse du dieu Enutrof. Le héros la retrouve près du cirque de Cania, aux prises avec une truche. C'est elle qui lui conseille ensuite de faire dissoudre par le dieu Enutrof la confrérie qui traque la phénix Aure (quête « Le silence est d'Aure », voir chapitre XXXI)."))
S.append(P("Sur l'île de Grobe, maudite par le Dark Vlad, la sorcière Hakamori lutte contre la malédiction : « La magie me permet de lutter contre la malédiction du Dark Vlad. » Elle cherche pour cela le grimoire du chaman qui en est à l'origine, Tonam Etamwa, le voleur d'âmes. Hakamori a une jumelle, sorcière elle aussi, Sobomori, dont Chatan, le dieu des chachas noirs, l'a séparée pour toujours."))
S.append(P("Plusieurs sorcières traversent ainsi ce lore : les Sœurs Sombres dans la vie de Goultard, sorcières selon le manga (qui ajoute Algathe), Mériana et sa mère Barda Yaga, les quatre Gardiennes d'Amakna, et les jumelles de Grobe.", NOTE))
S.append(PageBreak())

# ---------------- XII (ancien XXXI) Corbac ----------------
S.append(P("XII. Le Maître Corbac, ancien Trépasseur", PART))
S.append(P("Le Maître Corbac apparaît dans deux arcs éloignés du lore : la quête du Dofus Pourpre et l'Éliocalypse. Le jeu lui donne aussi un passé de Trépasseur."))
S.append(P("Le passeur devenu bibliothécaire", H2))
S.append(P("Maisial, membre des Veilleurs, le dit dans le jeu : le Maître Corbac est un ancien Trépasseur, de ceux qui guident les âmes vers Externam. Le Maître le reconnaît lui-même à demi-mot : il a trompé la Mort, et en a subi la colère. « J'en ai moi-même fait les frais... C'était il y a longtemps. » C'est à cette époque qu'il a écrit l'Opuscule du Crépuscule, dont il ne se souvient plus."))
S.append(P(FAN + " " + "Selon les wikis de fans, il a abandonné cette mission pour se consacrer à sa bibliothèque, au nord de Cania, et a changé la plupart des membres de sa confrérie en corbacs, officiellement pour les protéger d'une folie grandissante. Il tirerait son pouvoir d'un Crâne de Cristal mystique créé par Thanatena : tant que le crâne reste intact, il est immortel. Le jeu n'en dit rien."))
S.append(P("Ses corbacs sont des messagers capables de traverser le voile entre le Monde des Douze et le Pays Gris. Le Maître Corbac a des orbites vides, trouve distrayant que les aventuriers l'attaquent, et estime que devenir corbac leur profiterait : « Ils y gagneraient au change. » Quand il épargne le héros, c'est que son heure n'est pas venue : « Mes corbacs devront attendre avant de se repaître de tes yeux. » Les objets qu'on lui prend en disent autant : sa faux était destinée, à la base, au fauchage du Iop, et voler son os donne l'impression de voler un os à la Mort elle-même."))
S.append(P("La bibliothèque", H2))
S.append(P("Sa bibliothèque, au nord de Cania, était autrefois un vaste labyrinthe ; elle est aujourd'hui plus simple à parcourir et compte seize salles. Trois gardiens protègent sa salle de lecture : Rono le Renarbo, Horace le Corbac Apprivoisé et Kapotie le Buveur. Son portier, Virgil, connaît un passage dérobé vers le Maître, et prévient le visiteur : « ne fais pas trop de bruit, le Maître ne supporte pas ça. » Selon lui, le Maître s'ennuie, parce qu'il a déjà lu tous les ouvrages de sa bibliothèque."))
S.append(P("Il a ses admirateurs et ses ennemis. Le bibliomancien Hiboukin le juge « tout à fait fascinant », malgré son apparence sévère, et un certain Korbax dit disputer avec lui une partie d'échecs. Mériana, elle, s'entendait bien avec lui autrefois, mais Strig, qu'elle a accueillie chez elle, ne supportait pas ses oiseaux ; elle l'appelle désormais le « vieux faucheur ». Et Chatan, le dieu des chachas noirs, a de vieilles affaires à régler avec lui : « nous chavons plusieurs chaffaires en suspens, le Maître et moi. » Le Maître, lui, refuse d'en dire trop sur les chachas noirs, de peur d'attirer la malchance."))
S.append(P("Le Dofus Pourpre", H2))
S.append(P("Le héros le croise d'abord en adversaire. Mériana cherche le Livre des Taures, et un bouquiniste d'Astrub apprend au héros qu'il se trouve chez le Maître Corbac. Mériana lui conseille alors d'aller rendre « une petite visite au vieux faucheur », de le vaincre et de rapporter le livre et un os (quête « Le livre des Taures », chapitre VIII). Cet Os enchanté du Maître Corbac, pointé vers le trône de pierre du labyrinthe du Minotoror, révèle comment obtenir le Dofus."))
S.append(P("D'autres visiteurs", H2))
S.append(P("D'autres quêtes passent par sa bibliothèque. Natacha Manka, qui pratique un rituel de divination, doit consulter ses ouvrages pour comprendre un mauvais augure ; le héros l'escorte entre les rayonnages, et c'est en battant le Maître qu'il obtient son Guide, qui ouvre la porte des Troollistes (quêtes « Oiseau de mauvais augure » et « Voler dans les plumes »). Natacha trouve d'ailleurs que la bibliothèque a changé : « on se croirait dans un musée »."))
S.append(P("La forestière Cornelia Granpa, elle, défend le Maître : sa magie l'a protégée contre une Disciple de la Fonge Noire armée d'un œuf noir, et elle assure qu'il « n'est pas si terrible qu'on le prétend ». À la fin de la traque, la déesse Korria lui confie une relique à lui remettre : « Il saura quoi en faire. » (quête « Les derniers d'entre nous »)"))
S.append(P("L'avis de la Mort", H2))
S.append(P("Dans l'Éliocalypse, le héros revient deux fois. Avec Hiboukin, il consulte l'Opuscule du Crépuscule, où Senga dit que l'endroit où aller est noté (quête « Les quatre volontés »). Puis il a besoin du Maître pour une raison précise : ancien Trépasseur, il connaît, comme les Trépasseurs, le moyen de faire venir Thanatena sous sa forme de Grande Faucheuse. Virgil le laisse passer parce qu'il connaît le bibliomancien, et le héros s'incline devant le Maître dans la salle du trône."))
S.append(P("Il propose d'abord au héros une autre voie : mourir, franchir les portes d'Onékros et espérer que la Dame Grise le remarque, au risque de se perdre parmi les mânes. Le Maître n'aide pas gratuitement. Pour l'un de ses rituels, il exige le Feu Noir, le feu dévoreur qui consume l'âme d'Ilyzaelle, la championne qui s'est sacrifiée pour garder la Blessure d'Erazal : « en échange, je consentirai à t'aider. » Il tient parole, pour donner tort à ceux qui le voient comme une créature d'une fourberie sans limite, et remet le Glas du Maître Corbac, la cloche dont les Trépasseurs se servent pour appeler la Mort. Il ne sert qu'une fois : si la Mort juge le déplacement inutile, elle ne se montre pas et tue l'imprudent."))
S.append(P("Si le héros l'avertit que la guerre de Cania menace sa bibliothèque, il lui donne un dernier conseil, contre 2 kamas : non pas un prix, mais l'obole traditionnelle du passage vers l'au-delà. Son conseil : la Mort déteste être bernée. Les chachas noirs en savent quelque chose, elle leur a donné neuf vies et pas une de plus ; Mériana rappelle qu'on les tenait autrefois pour les messagers de la Mort. Une fois appelée, la Faucheuse reproche d'ailleurs au héros d'avoir utilisé un glas qui ne lui appartenait pas (quête « L'avis de la Mort », voir chapitre VII)."))
S.append(PageBreak())

# ---------------- XIII (ancien III) ----------------
S.append(P("XIII. Quatre sur six : l'Éther et l'Ombre", PART))
S.append(P("Mériana prévient le héros d'une menace. L'Éther est une dimension lointaine où les énergies s'équilibrent. Prosperus Elementor, le premier Huppermage, y a bâti une pyramide pour enfermer une particule de Vide, qui veut ramener la matière au Néant. Une ombre l'a attaqué pendant qu'il l'inspectait ; il s'est sacrifié pour la repousser, mais la victoire n'était que temporaire. Il en existe beaucoup d'autres, toutes reflets d'Ombre, le Multiman, père des Obscuranti, fasciné par le Néant."))
S.append(P("Rimanda, doyenne des Huppermages, Otomaï et Mériana décident de piéger l'âme d'Ombre dans une pierre scellée sur la pyramide. Seule la puissance combinée des quatre Dofus élémentaires peut contenir une telle créature. Rimanda reconnaît le héros : c'était elle, l'inconnue croisée sur Incarnam pendant la quête de l'Émeraude (VIII)."))
S.append(P("Nabrisa et l'Œil de Grougalorasalar", H2))
S.append(P("L'affaire a commencé à Bonta. L'Huppermage Jed Reivrepel cherchait Nabrisa, une jeune éniripsa qui rêvait de devenir Huppermage. Son maître avait été attaqué par une ombre, et elle avait disparu après le vol de l'Œil de Grougalorasalar. Le voleur était Ombre, et cette relique lui servait à créer les Obscuranti. Le héros retrouve Nabrisa sur l'île de Moon, et au palais de Bonta, l'exorcisme de Jed Reivrepel chasse de son corps une Ombre funeste (quête « L'ombre et la proie »)."))
S.append(P("Piéger une ombre", H2))
S.append(P("Le Vide s'est réveillé, et les ombres sont encore très nombreuses. On ne peut pas tuer Ombre, car il n'est pas un être vivant ; depuis la Dimension Obscure, il cherche à détruire la pyramide. La pierre scellée sur la paroi aspirera toute ombre qui s'en approche. C'est le héros qui taille cette pierre d'âme chez Otomaï, avec des artefacts élémentaires pris aux Bworks."))
S.append(P("Le sort de Capture d'âme ne suffit pas pour une telle créature. Le shaman Tonam Etamwa, mort depuis plus de deux siècles et perdu par ses alliances douteuses, avait laissé des écrits sur la capture des âmes ; à Pandala, le héros les consulte, respire un encens ancestral et parle aux esprits élémentaires en se concentrant sur les quatre Dofus devant la statue du réceptacle, une statue-dragon à six mains griffues dont nul ne connaît l'origine, ni ce qu'elle fera des six Dofus. Le sort naît enfin sur l'île de Rok, où Rimanda l'aide à changer des orbes élémentaires en une essence prismatique (quête « Les coûts du sort »)."))
S.append(P("Avant l'assaut, Joris Jurgen prive Ombre de l'Œil, et donc du pouvoir de créer des Obscuranti. Nabrisa tient à venir : la première fois, elle a été sa victime ; cette fois, c'est elle qui ira le débusquer dans son antre, heureuse d'apporter sa pierre à l'héritage de Prosperus. La possession a laissé entre elle et Ombre un lien douloureux, et c'est par lui qu'elle force l'âme du Multiman à quitter son corps. Le héros la capture dans la pierre (quête « Une ombre au tableau »)."))
S.append(P("Kalisthe, l'archère maudite", H2))
S.append(P("À peine la victoire acquise, une archère, Kalisthe, surgit avec ses acolytes Miss Teigne et Miss Tique. Elle chasse dans les ténèbres, son arc ne manque jamais sa cible, et elle a observé tout le combat. Pour elle, le héros n'est pas le gardien légitime des Dofus, et ne le sera jamais. Elle l'aveugle d'une flèche : c'est la malédiction du regard aveugle, qu'elle seule, dit-elle, peut ôter, en échange des œufs. La magie de Mériana ne le guérit que pour un temps."))
S.append(P("Le sang des quatre dragons", H2))
S.append(P("Selon Otomaï, seul Rosal, le Maître des fleurs, peut fabriquer un remède. Il y faut surtout le sang des quatre dragons élémentaires, et chaque dragon a son prix. Aguabrial, qui rappelle que les siens sont chassés pour leur sang, veut « de l'eau qui n'existe pas ». Aerafal veut le feu du ciel, capturé dans une cage à foudre. Ignemikhal s'est autrefois dressé contre le Cornu Mollu, dont les adeptes complotent aujourd'hui le retour : il exige qu'on en purifie les grandes cités."))
S.append(P("Terrakourial semble mort, mais son âme rêve encore. Toungousa ouvre au héros le rêve du dragon. Son gardien Polter réclame d'abord le Dofus Ocre ; de tous les porteurs qui se sont succédé, seul Otomaï avait accepté, et il ne s'en souvient sans doute pas : « C'est dans la nature des rêves d'être oubliés. » Le héros le trompe avec un faux Dofus Ocre fourni par Otomaï. En échange de son sang, Terrakourial veut que sa forêt primordiale renaisse : avec Rosal, le héros plante des arbres dans un désert, une forêt gelée et des terres impies."))
S.append(P("Avec les quatre sangs, le Nectar céleste et un pépin de pomme d'or offert par Kokillette, Rosal prépare la potion qui rend la vue au héros (quête « Un remède draconien »)."))
S.append(P("Le destin de Kalisthe", H2))
S.append(P("C'est seulement après la guérison que Mériana comprend le mobile de l'archère. Kalisthe a été maudite par sa propre mère, la déesse Crâ, pour s'être prétendue meilleure archère qu'elle. Aveuglée par cette malédiction, elle convoite les Dofus pour retrouver les dragons et se soigner avec leur sang."))
S.append(P("Changé en corbac par Kokillette, qui fut une grande amie de Kalisthe, le héros suit le corbac espion resté fidèle à l'archère depuis qu'elle a quitté les forestiers d'Amakna. La déesse Crâ apparaît alors. Kalisthe, dit-elle, a choisi seule de répandre le mal ; le héros ne veut-il pas se venger ? Elle lui offre plutôt de gagner le pardon de sa fille en prenant sa place : s'il détruit l'« œil sombre » qui voile son regard, Kalisthe verra de nouveau, sinon elle restera aveugle pour l'éternité. Le héros vainc la Malédiction de Crâ. La déesse prévient qu'elle gardera un œil sur lui, et qu'il ferait bien de ne pas défier trop souvent les dieux. Kalisthe redécouvre la lumière, dont elle avait oublié jusqu'à l'existence, et part se réconcilier avec Kokillette (quête « Le destin de Kalisthe »)."))
S.append(P("Mériana félicite le héros : « ces vieux lézards » ont de la chance de le compter parmi leurs rares amis, et la mission confiée par le Conseil est accomplie. Rimanda lui offre une soie chatoyante liée aux Dofus élémentaires, de quoi faire tailler la Dofusteuse, une cape de légende. Le héros reçoit le titre « Ami des dragons », et la quête des six Dofus peut reprendre (voir chapitre XIV)."))
S.append(PageBreak())

# ---------------- XV (ancien V) ----------------
S.append(P("XIV. Six sur six : les Nordes et le Feu primordial", PART))
S.append(P("Dans la gueule du dragon", H2))
S.append(P("Porteur des six Dofus, le héros est transporté dans le Destin du Monde. Trois Nordes l'y attendent. Clothurde, la plus petite, choisit les fils et les pelotes, et préfère jouer. Lachandi place les fils sur le métier. Atroskulda, la plus vieille, les coupe impitoyablement. Elles lui demandent de recueillir le souffle des six dragons pour raviver le Feu primordial."))
S.append(P("Chaque dragon réagit à sa façon. Aerafal rappelle que le feu crée autant qu'il détruit. Grougalorasalar n'a aucune envie d'aider, mais accepte de nourrir le Feu : avec un peu de chance, dit-il, il sera même débarrassé du héros. Ignemikhal crache un geyser de feu et s'étonne que le héros l'absorbe. Aguabrial, qui croit au destin, le baigne d'eau primordiale. Terrakourial, mort et visité en songe, se demande si ce ne sont pas les Dofus qui contrôlent leurs gardiens. Dardondakal raconte qu'autrefois ce feu brûlait en chaque être vivant, jusqu'à ce que la naissance du « rejeton d'Aguabrial » l'éteigne."))
S.append(P("Une fois la flamme ravivée, Clothurde félicite le héros comme un enfant : il lui reste à se jeter dans le feu pour avoir « le pouvoir d'un dieu ! Bon, ça durera pas longtemps, et ça risque de faire un peu mal ». Atroskulda est plus claire : c'est la fin, celle du héros et celle du Monde des Douze."))
S.append(P("Trois façons d'échapper au destin", H2))
S.append(P("Rathrosk, petit-fils du Grand Dragon, sauve le héros in extremis. Il n'aime pas le destin et propose plusieurs façons d'y échapper. La sienne passe par la mort et la réincarnation. Mériana, demi-dragonne et fille du dieu Enutrof, conseille de couper les fils de la tapisserie du destin. Rimanda, qui a déjà coupé ses propres fils d'argent, propose une rédemption plutôt qu'une destruction. Mériana prévient aussi que les Kèrdes, « filles contrefaites du destin », traquent le héros ; le souffle des dragons est l'un des seuls à pouvoir les blesser."))
S.append(P("S'armer contre le destin", H2))
S.append(P("Rimanda avait déjà vu le visage du héros dans un miroir de son temple, et la Balance lui avait montré à elle aussi les fils d'argent qui faisaient d'elle une marionnette. Elle lui fait fabriquer un Troisième Œil, pour voir les fils. Chaque ingrédient est une petite quête : le spectre de Badmorva réclame un flocon maudit de Frigost, Maewin veut qu'on rende sa joie au chien Pistou, Galaethiel presse un oignon pour verser une « larme divine », et le Marchand de sable vend son sable 600 reflets."))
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
S.append(P("Pour approcher les dragons de Pandala, le héros doit d'abord être reçu par la Daimya Hikomi, princesse de l'île, et réunir pour cela trois recommandations. Il traverse ensuite l'Éther avec le Grandapan et rejoint les dragons Imagiro et Orukam pour retrouver la patte divine de la déesse Pandawa. Région après région, il récupère les griffes élémentaires de l'île."))
S.append(P("Le Domakuro, Dofus d'encre, a un gardien qui refuse de s'en séparer : le Maître Pandore, seigneur des Pandikazes. Selon Orukam, le Maître a même altéré l'essence de l'œuf. La Daimya fournit au héros une aide clandestine, et le Domakuro finit par lui revenir (quête « Sang d'encre »)."))
S.append(P("Grobe et le Dorigami", H2))
S.append(P("Le Dorigami, Dofus de papier, était confié à la famille Lenald, qui le gardait depuis des siècles. Les Pandawas de Feudala, alliés aux Wabbits, les ont chassés. Ronald le Sage Lenald a alors caché l'œuf sur l'île de Grobe et a pactisé avec la déesse Inali pour qu'un Yokai le protège. Une marque laissée par le Dark Vlad l'empêche aujourd'hui d'y retourner. Les anciens gardiens Lenald sont morts sous ses attaques et errent, maudits, sur l'île."))
S.append(P("Le Shogun Tofugawa, revenu en fantôme avec son Armée de Brume, a confié le Dofus au Yokai Péki Garou, devenu incontrôlable avec le réveil de Pandala. Après la mort du Yokai, Tofugawa renie le marché passé avec le héros et laisse Ronald au bord de la mort. Imagiro punit le Shogun à sa façon : sa douleur sera seulement atténuée, jamais effacée (quête « Requiem pour un Yokai »)."))
S.append(P("Grobe est hantée d'histoires tragiques : celle de Koumiho, la Kitsoune à neuf queues, libérée par un samouraï amoureux d'elle puis sacrifiée par Tofugawa ; celle du samouraï maudit Minamoto Tsuneyoshi ; celle du chaman Tonam Etamwa, à l'origine de la malédiction. Tonam avait caché son grimoire à la bibliothèque, déguisé par enchantement en livre pour enfants, « Le Vilain petit koinkoin ». La sorcière Hakamori en tire un porte-bonheur pour approcher le feu maudit."))
S.append(P("Une fois le Dorigami retrouvé, il est remis à Imagiro, et Ronald propose que le héros en devienne le gardien, ce que le dragon blanc accepte. Mais Imagirorukam, le dragon de Pandala, reste endormi, perdu dans un songe."))
S.append(P("Le Wukin, le Wukang et le Dofus Tacheté", H2))
S.append(P("Le Wukin et le Wukang sont deux dimensions liées aux royaumes d'encre et de papier. La Main de Pandawa est la clé du jardin secret du dragon de Pandala. La déesse explique que les cinq éléments sont ses griffes, que le Wukang danse dans sa paume et que le Wukin tourbillonne entre ses doigts. Elle ajoute que les Dofus d'Imagiro et d'Orukam ne sont plus que des coquilles vides, et que le héros devient leur nouveau gardien. Elle lui demande de rapporter les souffles des dragons d'encre et de papier, Orukam et Imagiro, qui ont tous deux perdu la mémoire."))
S.append(P("Avant d'ouvrir le jardin, Pandawa exige encore que le héros accompagne le moine Zangzang jusqu'à la Pandalousie. Pendant ce voyage, il est traqué par les Shinobis de la Paume du chtigre, une secte de ninjawas, des fanatiques qui croient servir la déesse. L'un d'eux, Keltra Ekazumi, s'oppose au retour du dragon : selon lui, il n'apportera que le malheur aux Pandawas."))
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
S.append(P("Tout commence par des anomalies temporelles. L'Envoyée de Xélor enrôle le héros dans l'enquête, qui mène au Xélorium, à la Fraktale et à Draconiros. Ces anomalies annoncent une catastrophe venue du futur : l'Éliocalypse."))
S.append(P("Un livre du jeu, les prophéties de Senga Egrab, l'avait annoncé. Senga était une disciple qui tentait d'interpréter les visions oniriques de son créateur ; on ignore quand elle a vécu, et ses prédictions, écrites sur des pages translucides, passent souvent pour inexactes. Le Long Descendre, ce mois d'hiver interminable, n'en serait qu'une infime conséquence : la dissonance des Dofus provoquée par Djaul bouleverserait l'ordre du monde, puis un cauchemar hanterait le sommeil des Douziens. Helzbeth, la Mère des Ravageurs, s'en empare. Les Fléaux, eux, ne sont pas nés de ce cauchemar : « Nous existons depuis toujours... mais nous avons été appelés », dit l'un d'eux. La Mère des Ravageurs a permis leur venue et les a guidés jusqu'au cauchemar, qui décuple leur influence sur les mortels. Leur alliance est un pacte."))
S.append(P("Draconiros, Maître des rêves", H2))
S.append(P("Draconiros est le Maître des rêves, qui veille sur le sommeil des Douziens. Il a créé le Puits des Songes Infinis pour que le Rêve continue de se rêver lui-même :"))
S.append(P("« Un puits où les mondes, matériel et onirique, se mélangent, où les rêveurs se confrontent à leurs craintes et à leurs espoirs. » — Draconiros, maître des Songes", QUOTE))
S.append(P("Il a tenté d'empêcher la catastrophe. Il est allé voir les quatre Cavaliers pour leur expliquer que sans les Douziens, ils pourraient disparaître eux-mêmes ; ils n'ont rien voulu entendre. Reparti dans le plan astral pour limiter les dégâts, il a vu son Puits, conçu pour résister au Chaos d'Ogrest, céder sous le déferlement des Fléaux. Les Cavaliers, dit-il, font écho à un rêve perdu, aux pages de verre qui se brisent sous le regard."))
S.append(P(FAN + " " + "Le wiki de fans en fait le fils du dragon Prysmaradoth, vivant dans le Rêve du Dragon, au cœur du plan astral. Persuadé qu'un jour les mortels ne rêveront plus, il aurait créé le Puits en 648, puis enquêté en 649 sur les cauchemars inhabituels des Douziens, ce qui le mène sur la piste de l'Éliocalypse."))
S.append(P("Les quatre Cavaliers", H2))
S.append(P("Guerre, Misère, Corruption et Servitude sont des consciences anciennes, nourries des peurs, des ambitions et de l'égoïsme des Douziens. Guerre règne sur la Blessure de Guerre, Misère sur un désert de privation, Corruption sur un royaume rongé par la décadence, et Servitude sur sa Galère. Selon Draconiros, la pierre tourmentée, que le héros a arrachée au futur, a été vidée de sa substance pour nourrir les Cavaliers avant même qu'ils s'incarnent."))
S.append(P("L'Opuscule du Crépuscule et la cinquième monture", H2))
S.append(P("Maisial, qui veille sur une époque où l'Horloge n'existait pas encore et s'y repère aux pulsations des Dofus, cherche un livre de prophéties, l'Opuscule du Crépuscule, qui pourrait révéler l'issue de l'Éliocalypse. Son auteur est le Maître Corbac, qui l'a écrit du temps où il était un Trépasseur et ne s'en souvient plus. La piste mène à la tour des Chants Pétrifiés, au cœur de la montagne, où les quatre Cavaliers sont réunis. Le héros y voit un avenir possible : devant le puits, le rituel proclame que « le sang de la Matriarche a coulé » et que les Kanigs ont été massacrés jusqu'au dernier. Ce massacre est leur offrande : en échange, Servitude invite Thanatena, reine d'Externam, à devenir le cinquième Cavalier, la Mort. Pour la rallier, les Cavaliers veulent donc déclencher une guerre à Cania."))
S.append(P("Guerre et le chevalier de l'Automne", H2))
S.append(P("Guerre veut embraser toutes les époques pour trouver un guerrier immortel à sa mesure. Dans les Trois-Ruisseaux en flammes, elle tue chaque jour le même homme, Denn Kratz, et commence à s'en lasser. Pour l'arrêter, le héros lui promet un champion. Goultard, le plus puissant guerrier du Krosmoz, accepte de l'affronter… mais dans dix à quinze ans. Le héros découvre alors que le mystérieux chevalier de l'Automne, maître d'armes légendaire d'Astrub, est en réalité une femme, Sigrid d'Astirite. Rathrosk, son ami, suppose qu'elle ne s'est jamais réincarnée pour garder ses souvenirs ; elle attend au Hall des Valeureux, en Externam. Son nom même, selon le bibliothécaire Harry Stote, remonte à une époque antérieure à l'Horloge de Xélor."))
S.append(P("Dans la Blessure de Guerre, les Iyéros aident le héros. Ce sont d'anciens Douziens devenus soldats de Guerre pendant l'Éliocalypse, qui ont commis des crimes sous son emprise avant de se retourner contre elle. Leurs yeux ont changé de couleur ; ils ont peint leurs casques en blanc et voient leur combat comme une pénitence. Grâce à eux, le héros atteint l'Externam. Pour Sigrid, Ralag, un artisan nimbos de la Forgesang, forge un corps sur mesure. Elle accepte de rester combattre Guerre pour canaliser ses pulsions, et Guerre, amusée, limite ses actions sur le Monde des Douze, aussi longtemps que l'ennui ne la guette pas."))
S.append(pov("Guerre", "Elle n'a pas écrasé les Iyéros parce qu'elle apprécie leur façon de faire la guerre : réfléchir plutôt que foncer tête baissée. Elle ne cherche pas la destruction pour elle-même, mais un adversaire digne d'elle ; tant qu'elle s'amuse, elle se tient tranquille."))
S.append(P("Misère et la sacoche d'Allisterine", H2))
S.append(P("Dans le désert de Misère, les ressources sont rares et des collecteurs d'impôts gardent l'oasis. Le héros aide Mazaithe à en sortir et à libérer sa sœur Cozaithe. Misère se dit volée par une étrangère, une « menteuse » à qui elle promet son vautour et les chaînes de Servitude : Allisterine lui a dérobé un sac lumineux qui absorbait sa vie. Un témoin raconte que plus le sac irradiait, plus elle pâlissait, jusqu'à devenir transparente ; elle a disparu dans un éclair, en laissant le sac vide. La relique venait d'Externam. C'est Allisterine que le héros retrouvera plus tard, perdue dans l'océan de poussière."))
S.append(P("Servitude, Draconiros et la boîte à douze faces", H2))
S.append(P("La Galère de Servitude semble vivante : selon un esclave, elle aurait craché le feu comme un dragon sur un village rebelle, et ses nouveaux esclaves sont pris après une nuit de cauchemars collectifs, quand elle arrive au large. Le héros y trouve un « artefact enchaîné » : Draconiros lui-même. Épuisé d'avoir réparé le plan astral et le Puits des Songes, il s'était reposé dans son Dofus ; Servitude en a profité pour l'enchaîner et puiser sa force. Enchaîné, il avait oublié qui il était, et ce sont les rêves des morts qui lui ont rendu la mémoire. Le dragon-forgeron Volkaragnar aide le héros à briser les chaînes. Draconiros révèle alors le vrai dessein de Servitude : asservir les Douze dieux. Il demande aussi au héros, une fois revenu à son époque, de ne rien lui dire de son avenir."))
S.append(P("Pour cela, Servitude veut la boîte à douze faces du « projet Méthée », qui contient la mémoire et une partie du pouvoir de chacun des Douze. Septange l'avait confiée à Pandora avant de quitter les Veilleurs, et Martalo ignorait où elle se trouvait. La plupart des Veilleurs sont morts juste avant le Chaos d'Ogrest ; Joullier, qui a refusé de se sacrifier, y a perdu une partie de ses prérogatives. Grâce à la montre de Martalo, le héros remonte le temps jusqu'à Pandora. Xélor parle par sa bouche, elle seule étant assez puissante pour le supporter ; il refuse qu'on déplace la boîte, et efface de la mémoire de Servitude tout ce qu'il savait d'elle."))
S.append(pov("Servitude", "Draconiros explique que Servitude est une conscience ancienne, incarnée lors de l'Éliocalypse, qui n'a jamais rêvé. Prisonnier de la Galère, le dragon a d'abord tenté de l'effrayer par un cauchemar, en lui montrant la puissance des Douze réunis : c'est ce qui lui a donné l'envie de les dominer. Le rêve qu'il a essayé ensuite n'y a rien changé."))
S.append(P("Corruption et les grands arbres", H2))
S.append(P("Pour Corruption, la piste mène aux grands arbres, et Rathrosk, retrouvé dans le futur, s'inquiète pour eux. De retour à son époque, le héros sollicite le dieu Sadida, qui forge une idole que les cinq mérydes chargent de leur pouvoir, et le héros s'en sert pour détruire les bourgeons parasites. C'est cette même Corruption qui gagnera Silvosse."))
S.append(P("Prise de conscience", H2))
S.append(P("Maisial et Xélor envoient le héros empêcher deux catastrophes : la guerre de Cania et l'alliance de Thanatena, la Mort, avec les Cavaliers. L'ambassadeur kanig Markofiel est mort, tout bleu, à la première bouchée d'un gâteau, au banquet donné en son honneur par le roi Allister, et c'est un boulanger, Hulos Spek, qui est accusé. Tout avait commencé par une diligence : chargé d'une commande du roi de Bonta en personne, Hulos échappe par chance à l'attaque des Kanigs, une chance si anormale qu'il en accuse Ecaflip. Le vrai coupable est Deverar, un ancien Gardien du Kontinuum passé au service de Guerre ; une prophétie l'annonçait d'ailleurs, futur aide de camp de « la terrible Zénoubie » après des années dans le domaine de Guerre. Une fois le banquet réparé, les négociations reprennent. Pour faire venir la Faucheuse, le Maître Corbac exige le feu noir qui consume l'âme d'Ilyzaelle."))
S.append(P("Le héros découvre le pacte des Cavaliers, le rôle de Pandora et la clé du rituel. Les Fléaux ont rarement fait cause commune, explique Xélor, et leur pacte puise dans toutes les vies de la planète ; ils tiennent l'esprit du monde sous leur emprise. Au cœur du monde, ils préviennent que les détruire, ce serait détruire les Douziens eux-mêmes : ils sont l'héritage que les mortels ont légué. Le héros affronte les Cavaliers et le Tourment éliocalyptique, puis réveille l'esprit du Monde des Douze. Martalo prévient pourtant : les Cavaliers reviendront, car ils sont immortels."))
S.append(P("Le futur qu'il a vu dit ce qui était en jeu. Lors de la dernière Aurore Pourpre, le roi de Bonta et le prince de Brâkmar s'y sont entretués, l'Arbre de Vie est corrompu et les zaaps sont contaminés."))
S.append(P("Le Pandamonium et Helzbeth", H2))
S.append(P("Draconiros envoie le héros vérifier les prophéties, qui relient l'Éliocalypse à Djaul et aux Ravageurs. Kabahal, qui tourmente l'âme de la baleine Bakujikera, envoie le héros vers Helzbeth et lui donne une étoile de corail. C'est cette baleine qui porte le héros à travers l'Océan Gris jusqu'à l'archipel des Ravageurs. Sur le navire d'Helzbeth, il n'y a pas de chef, seulement « la démoncratie » ; qui travaille mal passe par-dessus bord. Pour entrer dans le cauchemar sans descendre les 770 marches du sommeil, il faut jeter un rêve d'harmonie, pris dans les Songes Infinis, au puits du Pandamonium."))
S.append(P("Helzbeth l'éprouve dans le combat des Peurs et veut se réincarner en le possédant. Elle se défend d'être un monstre : son seul crime serait de vouloir libérer les mortels du joug des Puissances, et elle veut un monde qui bouillonne de vie, ni désert ni océan de larmes. Elle raille Draconiros, qui aurait pris goût à la captivité, et l'accuse d'être l'esclave de sa sœur Nihile. Le cauchemar, lui, appelle le héros « notre créateur » : il est né de ses peurs inconscientes, avant que la Mère ne l'intègre aux Ravageurs, puis offre son essence aux Cavaliers. Il garde des souvenirs plus anciens : « Nous avons leurré le grand ver turquoise », un Dofus fut conçu, un dragon brûlant de haine en est né, et ce fut la fin de l'Harmonie. Le récit rappelle la naissance de Bolgrot. Au cœur du cauchemar, « la cité blanche et la cité sombre ne font qu'un » : seule compte la discorde."))
S.append(P("Un héritage tourmenté", H2))
S.append(P("Le Dofus de Kabahal vient d'un rituel de Dissonance, « et non un miracle accompli par un dragon », dit Draconiros. Pour le maîtriser, il faut lui opposer l'Harmonie. Rimanda, le démonologue Kro'Li et le grimoire de Rewona fournissent le sortilège. Rewona était une sorcière de premier ordre, avant de ployer sous sa mégalomanie ; Kro'Li accepte d'aider sans contrat, contre une faveur à venir. Une fois tracée, la rune de l'Harmonie s'efface de la mémoire du héros, car son dessin mènerait à la folie. Entropix combat à ses côtés contre les quatre Cavaliers."))
S.append(P("Il faut aussi le Totem de l'équilibre, que sculpte Maïmane. Il exige six émotions arrachées à des êtres redoutables : la joie, la tristesse, la peur, la colère, la surprise et le dégoût. Maïmane, qui répugne à la violence, prévient qu'avec le totem il ne faut pas trembler, sous peine de perdre plus que sa main ; il avait autrefois enfoui des émotions dans des totems, que Terra Cogita a fait ressurgir en les déterrant. À la source du cauchemar, les Cavaliers affirment que le Dofus est hors d'atteinte et que la pierre est à eux. À la fin, le héros reçoit un Dofus fait de l'essence de son propre cauchemar, dont il doit désormais veiller le songe, et ramène Entropix au temps du rêve."))
S.append(P("Entretemps, une renaissance", H2))
S.append(P("La baleine de Grobe entend une voix qui appelle le héros depuis l'océan de poussière : celle d'Allisterine, membre disparue du conseil du Dernier Espoir. La déesse Féca refuse d'abord de bénir le médaillon de Fallanster, car elle entend Allisterine dériver dans l'Entretemps. Le héros guide Allisterine hors de ces eaux grâce au médaillon, puis affronte les quatre Cavaliers. C'est dans cette quête qu'Allisterine lui révèle sa vraie nature : un chapitre lui est entièrement consacré."))
S.append(P("Selon Septange, l'Ère du Wakfu s'est achevée avec l'Éliocalypse."))
S.append(P(FAN + " " + "Le wiki de fans ajoute que le Panthéon chute."))
S.append(PageBreak())

# ---------------- XVII (ancien XXVIII) Cavaliers ----------------
S.append(P("XVII. Les quatre Cavaliers, fiche comparée", PART))
S.append(tbl([
    ["", "Guerre", "Misère", "Servitude", "Corruption"],
    ["Royaume", "Blessure de Guerre", "Désert de Misère, Sentence de la Balance", "Galère de Servitude, Fers de la Tyrannie", "Royaume corrompu, Arbre de mort"],
    ["Ce qu'il veut", "Un guerrier immortel à sa mesure", "Retrouver le sac lumineux volé", "Asservir les Douze grâce à la boîte", "Contrôler tous les arbres via le Grand Arbre"],
    ["Ses victimes", "Les Iyéros, désinhibés", "Les habitants de l'oasis, sous l'impôt", "Les esclaves de la Galère ; Draconiros", "Les Sadidas, faits « élus » ; l'arbre torturé"],
    ["L'allié du héros", "Sigrid, le chevalier de l'Automne", "Mazaithe et Cozaithe", "Draconiros, Volkaragnar, Xélor", "Rathrosk, Dogabah, Kernuros"],
    ["L'issue", "Sigrid reste la combattre ; Guerre se modère", "Il libère Cozaithe ; la relique retourne au Reliquaire", "Xélor efface sa mémoire de la boîte", "Kernuros scelle l'arbre en se sacrifiant"],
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
S.append(P("Ce Néant donne tout son poids à plusieurs scènes du lore. La Reine cornue vit sa dernière réincarnation : si Terrakourial la libérait, elle finirait dans le Néant. Rathrosk, après la mort d'Aure, en sent l'attraction plus que jamais, et seul le souvenir de la phénix le retient (chapitre XXXI). La malédiction de Valonia, enfin, condamne les âmes de ses morts à errer pour l'éternité sans jamais connaître le repos. Et sans la reine d'Externam, qui protège la nécropole contre le Feu Noir, les âmes elles-mêmes seraient détruites et disparaîtraient dans le néant."))
S.append(P("Le pays gris", H2))
S.append(P("Externam a sa géographie : un livre du jeu y place la Mer de Poussière, l'Archipel des Ravageurs, les Dents du Krokmor, la Nécropole, le Pont des Derniers Soupirs et les Marches Funèbres. Il a aussi ses lois, et même son administration, avec ses scribes, ses huissiers, ses magistrats, ses Trépasseurs et ses Faucheurs. L'âme d'un mort est d'abord attirée vers la statue de phénix la plus proche, dont le pouvoir la ramène à la vie si son destin n'est pas encore accompli. Les autres, les Mânes, attendent à la Citadelle, centre de la nécropole et demeure de la reine, que les huissiers les appellent, et une balance pèse chaque âme (quête « Le pays gris »). Pour être reçu par la reine, il faut offrir une relique à la nécropole."))
S.append(P("Pour y entrer vivant, il faut franchir la Blessure d'Erazal, gardée par Ilyzaelle. C'est Oskar Khas, le fantôme d'Incarnam, qui souffle au héros l'idée d'un masque mortuaire (quête « Examen de passage »). Le héros vient plaider la réincarnation du dragon blanc Dardondakal. Thanatena refuse d'abord : le dragon a été trop crédule et s'est fait berner par un Douzien (quête « Casse en Enutrosor »)."))
S.append(P("La Mort a deux visages : la souveraine du Pays Gris, et la Grande Faucheuse, la forme qu'elle prend dans le monde des vivants."))
S.append(P("Les Fléaux", H2))
S.append(P("Dans les quêtes de l'Éliocalypse, les « Fléaux » désignent les quatre Cavaliers. Ils affirment exister depuis que des âmes sont descendues peupler le Krosmoz : seule leur incarnation est récente. Ils disent même au héros qu'il est lui-même leur source, comme tous les Douziens : « Tu es à nous... Tu es nous. » Selon Xélor, les Fléaux influencent les âmes depuis des éons, mais ils ont rarement fait cause commune ; une fois incarnés, ils ont scellé un pacte qui asservit la conscience du monde."))
S.append(P("Les Cavaliers proposent à Thanatena de devenir la cinquième, la Mort, et la tentation est réelle : quitter son trône pour quelques siècles, alors que des dieux ont plus d'influence qu'elle. C'est au héros de l'en dissuader. Il y parvient en semant le doute dans son esprit."))
S.append(P("La Mère des Ravageurs et le Cauchemar", H2))
S.append(P("Une prophétie du jeu annonçait déjà les Ravageurs semant le chaos et préparant l'avènement des Cavaliers. Les Cavaliers le confirment : la Mère des Ravageurs a permis leur venue et les a guidés jusqu'au Cauchemar. Selon Draconiros, c'est elle, la Mère des sept mers, qui guide les Ravageurs et qui a enfanté ce cauchemar. Sa sœur n'est autre que la Reine cornue, échouée en Externam quand Rushu s'est débarrassé de sa famille (chapitre V)."))
S.append(P(FAN + " " + "Les fans voient dans les Fléaux des manifestations des peurs les plus profondes et des actes les plus égoïstes des Douziens. Ils seraient nés du Cauchemar des Ravageurs, le cauchemar du Dieu mort provoqué par la dissonance des Dofus."))
S.append(P("Le jeu donne sa propre version. Le Cauchemar des Ravageurs affirme être né des peurs inconscientes du héros, et lui dit : « Par ta main, j'ai péri... mais par ta volonté, je suis né. » La Mère des Ravageurs a fait un sacrifice pour qu'il rejoigne les Ravageurs, puis l'a offert aux Cavaliers. Si le héros est le Dieu mort, les deux récits se rejoignent (voir chapitre XXV)."))
S.append(PageBreak())

# ---------------- XIX (ancien XXXV) Pierre tourmentée ----------------
S.append(P("XIX. La pierre tourmentée, Entropix et les Ravageurs", PART))
S.append(P("Le Cauchemar des Ravageurs", H2))
S.append(P("Dans le jeu, Draconiros le dit clairement : c'est la Mère des sept mers, la Mère des Ravageurs, qui guide les Ravageurs et « a enfanté le cauchemar ». Il ajoute plus tard que ce cauchemar est né de l'inconscient du héros (voir chapitre XXII)."))
S.append(P(FAN + " " + "Selon les wikis de fans, le Cauchemar est une dimension sans couleur du plan astral, une représentation chaotique de Bonta et de Brâkmar. Il s'ancrerait invisiblement dans les âmes des Bontariens et des Brâkmariens : sans le savoir, chaque génération l'attise. Il aurait influencé Julith et conduit le roi Léorictus à la folie."))
S.append(P("Dans le présent, les Douziens font d'étranges cauchemars. Le héros entre dans ceux de plusieurs rêveurs et rapporte des pierres à Draconiros ; l'une d'elles l'a marqué de son empreinte. Il traque ensuite les Horlemars, les plus redoutables des cauchemars, nés des peurs primitives et des rêveries des immortels : « Ils broient les cœurs, pétrifient les corps et glacent le sang. » Draconiros lui-même en a créé plusieurs il y a des millénaires, et en a perdu la trace. Le héros les capture avec un attrape-cauchemar."))
S.append(P("Le cauchemar a des effets bien visibles : à Bonta et à Brâkmar, des fanatiques lancent des attaques sans l'ordre des pouvoirs en place. Les Huppermages ont tenté de l'atteindre au cénotaphe de l'Aurore Pourpre, et plusieurs y ont laissé la vie ; leur magie peut débusquer le cauchemar ancré dans les âmes, mais ils manquent de soldats pour lui tenir tête. Selon eux, les Ravageurs ne sèment pas seulement la haine : ils protègent leurs intérêts, « un soupçon d'ordre dans le chaos ». Et ils détestent Rushu : ils ne reconnaissent que l'autorité de leur mère."))
S.append(P("L'Aurore Pourpre", H2))
S.append(P("La première grande bataille de la guerre des cités est racontée dans un livre du jeu, « L'Aurore Pourpre ». Elle commence à l'aube du 12 Septange de l'an 26. Hyrkul y tue Ménalt, commandeur de l'Ordre du Cœur Vaillant, avec le Feu Noir, et l'aube rouge donne son nom à la bataille. Raval relève alors les chevaliers morts, une « marée blanche » qui submerge les Brâkmariens. Vaincu, Hyrkul fuit avec une certitude : Bonta n'abritait aucun Dofus."))
S.append(P("Le héros la revisite dans la quête « Aux frontières du réel », où des Xélors, les Enfants de Many, veulent purifier le monde et provoquent pour cela une distorsion temporelle, au prix d'un sacrifice. La mercenaire Théa d'Anada apprend de son père qu'un pacte familial avec un démon a causé la mort de nombre d'Astrubiens à l'Aurore Pourpre."))
S.append(P("La pierre tourmentée", H2))
S.append(P("La pierre tourmentée n'est pas l'origine du Cauchemar : elle vient après, et d'un endroit inattendu. C'est le héros lui-même qui l'a rapportée du futur. Draconiros explique que son essence se mêle à celle du démon. Vidée de sa substance, elle a nourri les Cavaliers avant qu'ils ne s'incarnent. Les quatre Fléaux s'en servent pour asservir la conscience du Monde des Douze. Le Monde des Douze en souffrira, dit Draconiros, mais pour renaître, grâce au héros."))
S.append(P("Pandora avait atteint le moment où le pacte venait d'être scellé, mais les Cavaliers l'ont rattrapée avant qu'elle n'en trouve la clé. Le héros la cherche grâce au lien qu'il a noué au cœur du monde, avec la conscience asservie : une partie du Feu primordial brûle en lui. Pour briser le pacte, aidé de Septange et de sa fille Pandora, il sème la discorde entre les Cavaliers dans la caverne de la conscience, puis bat le Tourment Éliocalyptique (quête « Prise de conscience »). Le Veilleur Martalo prévient pourtant que neutraliser les Cavaliers n'empêchera pas l'Éliocalypse ; cela peut seulement changer le futur."))
S.append(P("Entropix, l'enfant du paradoxe", H2))
S.append(P("Le héros assiste à sa naissance. Au Mégalithe du Xélorium, Fraktale touche un « pixel perpétuel », et un petit chronomorphe apparaît, qui se met à le suivre (quête « Chaque chose en son temps »). Entropix ne parle pas : il affiche des mots ou des symboles sur ses pixels, et n'arrête pas d'y écrire le nom du héros. Grâce à lui, le héros remonte le temps et libère Martalo d'une boucle temporelle. Le Veilleur reconnaît dans son énergie celle qui l'avait lui-même guidé, et voit en lui « une singularité douée de conscience » (quête « Ce sera mieux avant »)."))
S.append(P("Pour enquêter sur les paradoxes, Martalo avait fait cacher les zaaps pendant un an par le Grand Chronomaître, et son enquête désigne l'origine du désordre : « Le futur ! C'est là que tout a commencé. » Entropix permet ensuite de relier un portail du sanctuaire à l'Âge des Dofus, et sauve in extremis le héros et le Veilleur Joullier des Cavaliers."))
S.append(P("Draconiros révèle d'où il vient. Quand la pierre est confiée aux Fléaux, elle crée un paradoxe : un morceau de temps se détache d'un songe de Senga Egrab, passe par le Xélorium et arrive dans le Monde des Douze. S'il reste, les prophéties s'effaceront des mémoires, et les Cavaliers pourront revenir sans que personne y soit préparé."))
S.append(P("Pour que tout ne recommence pas, il doit disparaître : le héros s'excuse, Entropix, apeuré, puise dans le Dofus, et le héros doit l'affronter devant une faille temporelle. Il en reste un fragment, le Pixel d'Entropix, que l'Envoyée de Xélor remet au héros et qui ouvre des anomalies cachées. Après « Un héritage tourmenté », Entropix réapparaît pourtant, transformé, pour orienter le héros vers Allisterine."))
S.append(pov("Entropix", "Né par accident, il aide ceux qui doivent le détruire. C'est l'un des personnages les plus tragiques de l'Éliocalypse : un fragment de rêve qui n'a jamais demandé à exister."))
S.append(PageBreak())

# ---------------- XX (ancien XXII) Veilleurs ----------------
S.append(P("XX. Les Veilleurs, les Voyageurs et la Fratrie des Oubliés", PART))
S.append(P("La boîte à douze faces que Servitude convoite a une histoire plus ancienne, racontée dans les quêtes du Dofus des Veilleurs."))
S.append(P("L'Explorancienne et la Fratrie", H2))
S.append(P("L'Ordre des Voyageurs explore les dimensions divines. Tout commence par une disparition : l'archéologue Vardo, que son amie Tatine cherche, est retrouvé prisonnier sous l'océan, derrière des portes de pierre. Il croyait servir le savoir : l'Explorancienne, chef de l'Ordre, lui avait donné les moyens de trouver le sanctuaire d'un peuple disparu. Prisonnier, il a parlé d'une ancienne source d'énergie, puis sa mémoire s'est brouillée, « comme si une partie de ma mémoire avait été effacée ». Il révèle que l'Explorancienne s'appelle en réalité Écho, et qu'elle dirige une guilde mystérieuse (quête « Le disparu de Sufokia »)."))
S.append(P("Un messager attire ensuite le héros au temple Sram, où l'attend Gein le Silencieux. Gein ne parle que par bouts de papier. Un autre nomme la guilde : Écho est le chef de la Fratrie des Oubliés, « un groupe d'immortels emplis de haine envers les dieux ». Ses membres sont tous des rejetons divins, et leur avantage est la durée : « ils ont tout leur temps ». Gein n'est pas désintéressé : Écho menace son père, le dieu Sram, et Gein a déjà tenté de tuer Écho, ce qui lui vaut d'être recherché par les Voyageurs."))
S.append(P("L'enquête mène en Enutrosor. L'agente Bloude y montre le trafic : la Fratrie vole de l'orichor raffiné, dont il faut énormément de brut pour obtenir très peu. Le journal de Bloude ajoute qu'Écho a falsifié un rapport au Major Qiu et envoyé les chercheurs en missions périlleuses ; des disparus travaillaient pourtant sur un générateur de portails auxiliaire aux essais très réussis, officiellement abandonné."))
S.append(P("En Srambad, un imposteur déguisé en Gein a retiré avant le héros le colis qui l'attendait. De la prison aux Catacombres, le héros récupère les rapports d'espionnage : des agents du « Clan » surveillent les officiers pour Écho, ont distrait le Major Qiu en lui faisant découvrir « par hasard » des théories farfelues, et proposent d'éliminer les bavards : « Un accident est si vite arrivé... » (quête « S'emparer des commandes »)."))
S.append(P("La légende de Méthée", H2))
S.append(P("L'histoire de la boîte est contée dans l'Historibus Compendium, au Xélorium. Méthée, une magicienne, grava les runes du « Dodécariam » et sculpta la boîte aux douze faces, capable de contenir la mémoire et une partie du pouvoir de chacun des Douze. Selon le livre, elle fut dénoncée avant d'y enfermer les dieux et, par la volonté de Xélor, enchaînée à un rocher pour l'éternité. La page suivante a été avalée par un Hordémon qui rôdait dans le musée."))
S.append(P("En cherchant la page manquante, le héros suit la Voyageuse Olivie Frange, hantée par des visions du Dodécariam, jusqu'à un mégalithe où Méthée est toujours enchaînée ; pour l'atteindre, il faut sacrifier du temps. Olivie récite la page, comme absente. Secouée, elle quitte les Voyageurs pour chercher des réponses (quête « C'est dans la boîte »). Gein en tire la conclusion : Écho veut prendre le pouvoir de tous les Dieux."))
S.append(P("Crise d'identité", H2))
S.append(P("Devant les officiers des Voyageurs, le héros dévoile la véritable identité de l'Explorancienne. Démasquée, Écho ensorcelle l'assemblée : « Vous n'êtes que des pions que je peux manœuvrer à ma guise. » Le héros et Gein la combattent. L'officière Gladis se sent trahie : l'idéal de l'Ordre n'a jamais été d'égaler les dieux. Puis la guide des Veilleurs, Septange, suspend le temps : « Le vol du temps est suspendu momentanément... » Elle révèle qu'elle-même n'est autre qu'Olivie Frange. Les Veilleurs, explique-t-elle, sont des Égarés qui ont retrouvé leur chemin."))
S.append(P("Sur ordre de Xélor, Septange efface les mémoires : Écho doit rester à la tête de l'Ordre, et la boîte doit être fabriquée, car Xélor la récupérera en temps voulu. Elle remet au héros le Dofus des Veilleurs, qui scelle le souvenir de la scène : « Tu seras le seul à te souvenir de ce moment... » (quête « Crise d'identité »)."))
S.append(P(FAN + " " + "Selon les biographies de fans, le vrai chef de la Fratrie serait Oropo, l'amant d'Écho, qui en serait la stratège."))
S.append(P("Khelebragon et le Dofus Nébuleux", H2))
S.append(P("Le Dofus des Veilleurs ouvre une dernière quête. Khelebragon, un dragon hanté par Méthée, avait supplié Xélor de lui accorder l'oubli. Le héros lui montre son Dofus et combat l'Oiseau du Temps pour le libérer. Il revoit ensuite Méthée, qui dément la légende : « Je suis une prêtresse de Xélor. Les chaînes qui m'entravent sont ma force. » Elle a librement consenti à lier son âme à la pierre du Dodécariam, et confirme que Khelebragon l'a aimée, autrefois."))
S.append(P("Le dieu Xélor apparaît enfin. Septange avait promis que la boîte ouvrirait une voie nouvelle, et Xélor le confirme : « Sans le sacrifice de Méthée, il n'y aurait pas d'échappatoire. » La mémoire est la clé de l'avenir, et les Veilleurs en sont les gardiens. Khelebragon réconcilié avec son passé, Xélor lui rend ce qu'il lui avait confié : le Dofus Nébuleux, « témoignage de son amour pour Méthée » (quête « La quête de l'oiseau du temps »)."))
S.append(P("Le fil jusqu'à l'Éliocalypse", H2))
S.append(P("Bien plus tard, dans le Sanctuaire du dernier espoir, Martalo apprend au héros que Septange avait la garde de la boîte et qu'elle a disparu ; ce serait une catastrophe qu'elle tombe entre les mains des Cavaliers. Le jeu révèle aussi que Septange est la mère de Pandora (quête « Prise de conscience »). Le héros remonte le temps jusqu'à Pandora, que Xélor possède pour effacer la boîte de la mémoire de Servitude."))
S.append(P("Draconiros explique pourquoi le Cavalier la convoite : Servitude n'avait jamais rêvé, et c'est grâce à lui qu'elle a rêvé d'asservir les Douze. Pour l'approcher, le héros l'attire en prétendant que son chien Bavdur est blessé, puis lui rend le chien une fois sa mémoire effacée (quête « Une boîte pour les asservir tous »). Deux fois, Xélor protège la boîte en effaçant des souvenirs : celui des Voyageurs, puis celui d'un Cavalier. Après l'Éliocalypse, il reprend Septange, qui l'avait quitté, sans lui tenir rigueur de sa désaffection."))
S.append(pov("Xélor", "Il laisse une conspiratrice fabriquer une boîte capable de contenir le pouvoir de ses pairs, parce que la mémoire est pour lui la clé de l'avenir. Le jeu en donne le principe, l'échappatoire ouverte par le sacrifice de Méthée, sans en livrer le plan."))
S.append(PageBreak())

# ---------------- XXI (ancien XXX) Mage Ax ----------------
S.append(P("XXI. Le Mage Ax et l'Arbre des vagabonds", PART))
S.append(P("Le Mage Ax est l'alchimiste d'Astrub ; le jeu en fait aussi un théologien, un professeur de magie et un maître des voyages astraux. On le croise dès les débuts du héros, avec son Almanax, puis bien plus tard, pendant l'Éliocalypse, autour de l'Arbre des vagabonds, un grand kaliptus."))
S.append(P("L'auteur de l'Almanax", H2))
S.append(P("Au début, il voulait seulement retranscrire les récits entendus pendant ses voyages et évoquer les héros du passé... et du futur, car sur le plan astral le temps devient très relatif. C'est la déesse Mahiya qui lui a donné l'idée de tout réunir dans un almanach, et qui lui a parlé des Mérydes, ces petits dieux attachés à chaque jour de l'année ; le sanctuaire de ses volumes, dans la plaine des Porkass, est aussi leur temple. Sa nièce Yacinthe y a travaillé des années avec lui."))
S.append(P("Son frère cadet Théodoran, ancien aventurier, rêvait des Dofus. Il a imploré tous les Mérydes ; une nuit, il est entré dans une caverne dont nul n'avait connaissance et y a découvert une multitude de Dofus. Il en offre un à qui priera les Mérydes chaque jour pendant toute une année : le Dolmanax (quête « L'Almanax du Mage Ax »)."))
S.append(P("Spécialiste de la magie astrale, c'est aussi lui que Mériana appelle pour tisser le voile qui permet d'affronter l'esprit de Bolgrot (VIII)."))
S.append(P("Les racines du mal", H2))
S.append(P("Pendant l'Éliocalypse, la corruption gagne les arbres. Dans la dimension de Corruption, des Sadidas se sont ralliés au « grand Putride ». Ils disent avoir été abandonnés à leur sort : un général crâ, Kleure, est venu à leur rencontre, mais trop tard. Le grand Putride leur a fait croire que, pendant l'ère du Wakfu, ils avaient perturbé l'équilibre en ne vénérant que la vie. L'ermite Dogabah a été exilée pour s'être opposée à leur chef, Orobranche ; les autres l'ont suivi parce qu'ils avaient besoin d'espoir. Elle change le héros en plante pour qu'il entre dans l'Arbre de mort, né d'une bouture de l'arbre de vie (quête « Les racines du mal »)."))
S.append(P("Rathrosk dans le futur", H2))
S.append(P("Le héros se retrouve dans un futur imprévu, devant un arbre malade. Rathrosk le prend d'abord pour un intrus et menace de l'immoler par son souffle. Puis le Dofus Argenté le convainc : il croyait le héros mort depuis le Chaos d'Ogrest, et le trouve plus jeune que dans ses souvenirs. Durant toutes ces années, il a restauré le Grand Arbre avec son amie, avec succès ; après le Chaos, il a cherché le héros, mais n'a retrouvé que son Dofus, et depuis il se tient à l'écart des affaires des mortels. C'est l'une des rares fois où le jeu laisse entrevoir le destin du héros après l'Âge des Dofus."))
S.append(P("Cet arbre de l'Éther est un enfant du Grand Arbre : si rien n'est fait, il sera perdu, et Rathrosk devra le détruire. Selon lui, Corruption veut corrompre le Grand Arbre pour atteindre tous les arbres du Monde des Douze qui lui sont reliés. Il demande au héros de vérifier l'état de l'Arbre des vagabonds et des grands arbres dans son présent ; lui ne peut pas rester, car la voix de Corruption cherche à entrer dans sa tête, alors que le héros semble immunisé. L'Arbre des vagabonds n'est qu'un lieu de passage : le mal vient de la dimension de Corruption."))
S.append(P(FAN + " " + "Rathrosk ne nomme pas l'amie avec qui il a restauré le Grand Arbre. Le lien d'Aure avec cet arbre fait d'elle une candidate, mais rien ne le confirme."))
S.append(P("Un pouvoir mérydique", H2))
S.append(P("Pour atteindre l'arbre du présent, il faut une potion de Bivoak, une potion de foyer à la portée étendue. Un bourgeon parasite y a déjà pris racine ; devant l'échantillon, le Mage Ax sent une puissance comparable à celle d'un dieu, et c'est sa forme astrale qui guide le retour du héros. Ailleurs, la corruption a déjà frappé : un Kimbo, une fois soigné, raconte qu'une voix dans sa tête avait pris le contrôle de son corps, et le Chêne Mou avoue qu'il canalisait sa rage depuis des années grâce à Silvosse, jusqu'à ce qu'elle lui échappe."))
S.append(P("Le dieu Sadida s'étonne qu'un autre ait sur les végétaux un pouvoir égal au sien, et ne peut défaire seul l'œuvre de Corruption, trop proche de sa propre essence. Il forge une idole, en prévenant qu'elle risque de renforcer un temps les ennemis contre lesquels le héros l'utilisera ; des mérydes y versent leur pouvoir. Avec elle, le héros détruit les bourgeons parasites à son époque (quête « Un pouvoir mérydique »)."))
S.append(P("Mort et renouveau", H2))
S.append(P("Au retour, le héros trouve Kernuros, très affaibli, qui se présente comme le dieu du Renouveau ; son culte, s'étonne-t-il, était très important pendant le Chaos d'Ogrest. Le héros arrose ses fleurs et lui amène des fidèles. Kernuros juge que l'Arbre de mort n'est pas foncièrement mauvais, et demande d'abord au héros d'essayer de le raisonner, en touchant l'une de ses racines. Il ne reste ensuite qu'à sceller son influence, au prix de l'identité de Kernuros : il se sacrifie et disparaît en une boule d'énergie, avec laquelle le héros scelle l'arbre (quête « Mort et renouveau »)."))
S.append(P("Le messager de Prosperus", H2))
S.append(P("C'est aussi sous les frondaisons de l'arbre que passe le messager de Prosperus Elementor. Rimanda remet au héros une bague à lui montrer, pour joindre son père, qui monte la garde dans l'Éther, et obtenir la rune originelle contre le Dofus créé par Kabahal dans le cauchemar. Le messager grave le dessin de la rune dans l'esprit du héros ; une fois reproduite, elle s'effacera de sa mémoire, car son tracé finirait par le mener « aux portes de la folie »."))
S.append(P("Le livre « Souvenirs d'entre les mondes » rappelle enfin d'où vient le nom du dragon : avant l'éclosion d'Aure, née d'une florétoile sur une branche du Grand Arbre, il n'était qu'un être sans nom, qu'on appelait déjà le Vagabond. C'est elle qui l'a nommé Rathrosk (XXXI)."))
S.append(pov("Rathrosk, dans le futur", "Il ne reconnaît pas d'abord le héros, puis le Dofus Argenté le convainc qu'il vient d'une autre époque. Celui qui fut le bourreau des Dieux a passé ces années à restaurer le Grand Arbre, et il répugne à détruire l'un de ses enfants, même malade."))
S.append(PageBreak())

# ---------------- XXII (ancien XXXIII) Kabahal ----------------
S.append(P("XXII. Kabahal et le Dofus du Cauchemar", PART))
S.append(P("Les disparus d'Amakna", H2))
S.append(P("Tout commence par une enquête. Une prêtresse d'Amakna donne l'alerte : des disciples des Douze disparaissent par dizaines, sans violence, comme s'ils partaient de leur plein gré. Allister, informé, ne prend aucune mesure, et les diacres qu'elle avait envoyés chez les peuples barbares ne sont jamais revenus. Le héros remonte la piste chez les Bworks, les Gobelins et les Porkass, jusqu'au port des Ravageurs, sur Grobe. Le Bwariok Gruu'z juge les Gobelins trop faibles pour servir d'hôtes et prépare un raid contre eux. Le gobelin Gob'Li'Terr soutient au contraire que les Possédés sont des volontaires, « pas enchaînés, mais libérés » (quête « Toute possession dépossède »)."))
S.append(P("Pour entrer au Pandamonium, il faut porter le signe des Possédés, et les faibles y sont réduits en cendres. Le nécromant qui y règne, Kabahal, est un Pandawa. Le héros échappe à un sacrifice au Ch'Tyx et le trouve dans la carcasse d'une baleine (quête « Le chant du Pandamonium »)."))
S.append(P("Le chaman possédé", H2))
S.append(P("Kabahal se présente lui-même comme « un chaman et un nécromant ». Il s'est installé dans la baleine parce que son esprit est un guide des morts, plus disponible que les Trépasseurs. Il perçoit chez le héros une parenté avec les Ravageurs, « tu es plus proche de nous que tu ne le crois », et écoute une voix que lui seul entend."))
S.append(P("L'esprit de la baleine, Bakujikera, raconte qu'autrefois les peuples de la mer lui déposaient des offrandes pour faciliter leur dernier voyage. Elle a été assassinée il y a plus de six cents ans, quand l'Horloge était encore jeune : tailladée par des griffes noires, lentement vidée d'un sang « destiné à remplir des milliers de calices ». Sa chair a brûlé quand le feu de Grobe a été allumé ; ses os sont restés, « une cage pour mon essence spirituelle », et depuis, la magie de Kabahal torture son âme. Elle reconnaît sur le héros l'empreinte du démon qui l'a tuée : « Tu portes la marque de mon bourreau. »"))
S.append(P(""))
S.append(P("Un Dofus né d'un cauchemar", H2))
S.append(P("À partir du Cauchemar des Ravageurs, Kabahal crée un Dofus par un rituel lié à la dissonance des Dofus. Il le décrit comme « une célébration de la Dissonance », fait de sang, de larmes, de soufre et de sacrifices, sans qu'aucun dragon y ait part, et le tient pour l'une de ses plus grandes réussites. Ce Dofus rend le Cauchemar inaccessible à Draconiros, le Maître des rêves. C'est un renversement complet de la règle du chapitre I : un œuf né non de l'amour d'un dragon, mais de la Dissonance."))
S.append(P("Un livre du jeu l'avait annoncé. La prophétie de Senga Egrab parle de la dissonance des Dofus provoquée par Djaul, d'un cauchemar qui hantera le sommeil, de la guerre des deux cités, puis des Ravageurs qui préparent les Cavaliers. Elle se termine sur les Six, « début de la fin »."))
S.append(P("Trouver le nom du démon", H2))
S.append(P("Interrogé, Djaul ne nie pas la dissonance : « c'est un cadeau que j'ai fait au Monde des Dix », car on s'y ennuyait à mourir. Il nie en revanche fréquenter ces « pouilleux » de Ravageurs, avoue avoir été réveillé par un cauchemar qui ne lui appartenait pas, et renvoie le héros à l'Abecedarius Daemonica, à la lettre X. À Brâkmar, le héros tire des mains de chasseurs de démons le démonologiste Ilaster Kro'Li, qui avait ensorcelé le livre de Triboulis : pour payer sa dette, il lui murmure à l'oreille le nom du démon (quête « Le début de la fin »)."))
S.append(P("La danse de la dissonance", H2))
S.append(P("Sur l'île de Rok, les pyramides prismatiques entrent en dissonance, et la pérennité du sanctuaire des Huppermages est menacée. Les Huppermages ont attaqué le cauchemar au cénotaphe de l'Aurore Pourpre, et plusieurs y sont morts. Leur doyenne, Rimanda, juge l'œuf démoniaque impossible à détruire : il faut lui opposer l'Harmonie. Avec l'aide de Futhark, elle fait tracer au héros une rune tirée du nom du démon : « Les mots interdits ne se dévoilent pas aussi facilement. »"))
S.append(P("Seul son père, Prosperus Elementor, sait graver la rune originelle. Il veille dans l'Éther, et Rimanda envoie le héros le joindre par l'Arbre des vagabonds (voir chapitre XXI), avec une bague patinée par les ans. Son messager grave dans l'esprit du héros le tracé de la rune. Le héros entre ensuite dans le cauchemar, parmi les dormeurs pris dans la guerre des deux cités (quête « La danse de la dissonance »)."))
S.append(P("Reprendre le Dofus", H2))
S.append(P("Kabahal remet au héros une étoile de corail, un chant de marins démons adressé à l'« étoile noire », et la baleine le porte à travers l'Océan Gris, fait de cendres, jusqu'à l'archipel des Ravageurs, où l'attend la Mère (quête « Descendre aux cendres », chapitre XXIII)."))
S.append(P("Il faut encore un sortilège. Kro'Li accepte d'aider sans rien exiger pour l'instant : « tu me devras une faveur ». La formule, impossible à mémoriser, n'est retranscrite que dans un seul ouvrage, le grimoire de la sorcière Rewona, qui a résisté au feu de plusieurs bûchers. Le héros oppose l'Harmonie à la Dissonance du Dofus, et brise la barrière qui tenait Draconiros à l'écart du cauchemar. Sous la mâchoire du cauchemar, il récite le sortilège, puis neutralise les Cavaliers avec l'aide d'Entropix et d'un allié providentiel (quête « Un héritage tourmenté »)."))
S.append(P("La fin de l'Éliocalypse", H2))
S.append(P("Draconiros juge Helzbeth, la Mère des Ravageurs, et la condamne à un sommeil sans rêve (voir chapitre V). Il révèle qu'Entropix est un paradoxe, puis combine la pierre tourmentée au Dofus de Kabahal. Il remet au héros le Dofus né de son propre cauchemar : il devra désormais veiller sur ce songe, sans espérer en faire sa marionnette. Avec le temps, prédit-il, l'esprit redeviendra un simple mauvais rêve."))
S.append(P("« Un héritage tourmenté » clôt le chapitre de l'Éliocalypse et annonce un nouvel arc sur l'identité réelle du héros."))
S.append(pov("Draconiros", "Le Maître des rêves ne tue pas Helzbeth : il la condamne à un sommeil sans rêve. C'est la peine qu'il inflige à la mère des cauchemars ; et c'est un rêve à surveiller qu'il confie au héros."))
S.append(PageBreak())

# ---------------- XXIII (ancien XXXVII) Helzbeth ----------------
S.append(P("XXIII. Helzbeth et le héros, une vieille histoire", PART))
S.append(P("Avant même la révélation d'Allisterine, plusieurs quêtes de l'Éliocalypse avaient préparé le terrain. Relues à la lumière du chapitre XXV, elles changent de sens."))
S.append(P("Au détour d'un rêve perdu", H2))
S.append(P("Le premier indice vient d'un coffret, suivi jusqu'aux ruines des songes perdus. Un Onigori diabolique y lance : « La Mère veille sur toi… Elle protège les siens. » Draconiros reconnaît d'abord dans la douleur du héros une entité proche de la Mère des Douleurs, et prévient que les âmes des Ravageurs sont très anciennes, leurs chemins « bien plus tortueux que tu ne l'imagines ». La déesse Sacrieur fait remonter cette douleur à un Long Descendre ancien, « à la source d'un cauchemar dont on ne s'éveille pas »."))
S.append(P("Sur Grobe, enfin, la Rage de Médoroziam flaire le héros : « Je reconnais l'odeur de ton âme. Tu n'es pas celui que tu prétends être. » Presque amusée, elle se demande s'il ne serait pas l'un des leurs, et présente la Mère des Ravageurs comme l'une de ses sœurs : « Elle brûle de te rencontrer. » Draconiros devine que le héros a déjà visité ces lieux, et parle d'une blessure ancienne. Cette Mère est probablement la Mère des Ravageurs, dit-il, « mais le doute est permis » (quête « Au détour d'un rêve perdu »)."))
S.append(P("Le début de la fin", H2))
S.append(P("Draconiros pose la main sur le front du héros pour voir le cauchemar : il l'influence encore, et leur lien persiste. Il suit des traces d'âme jusqu'à l'Océan Gris et reconnaît Helzbeth : « Toi qui fus reine… et qui n'es maintenant que poussière. » C'est la Mère des sept mers qui a créé ce cauchemar et guide les Ravageurs. Devant la pierre tourmentée rapportée du futur, il constate que son essence se mêle à celle du démon : c'est elle qui a permis aux Cavaliers d'asservir la conscience du Monde des Douze. Il compare la Mère à une joueuse d'échecs qui mène sa partie depuis longtemps, hors d'atteinte : « La défier seul serait une folie. »"))
S.append(P("Descendre aux cendres", H2))
S.append(P("Kabahal la présente comme une libératrice, « celle qui te libérera de tes chaînes. Notre Mère à tous », et juge qu'il est temps que le héros la rencontre. Bakujikera, qui avait reconnu sur lui la marque de son bourreau (XXII), s'étonne qu'il soit mandé par une reine-démone et fait une exception à la règle ; elle ne cherche ni vengeance ni justice, seulement la paix. Avec une étoile de corail, elle lui fait traverser l'Océan Gris."))
S.append(P("Sur l'archipel des Ravageurs, l'équipage n'ose pas déranger la Mère : « Elle se montrera quand elle le voudra. » Un Démoloch devenu timonier invoque Helzbeth par la prière."))
S.append(P("Ce que dit la Mère des Ravageurs", H2))
S.extend(B([
    "Elle connaît le héros, et se moque de l'apparence sous laquelle il se présente : « Tu ne sembles pas toi-même, toutefois. » Pour s'assurer qu'elle ne fait pas erreur, elle l'éprouve en lui faisant affronter ses anciennes peurs.",
    "Elle sent en lui un feu capable de détruire des mondes. Avoir retrouvé les six Dofus n'est, pour elle, qu'une étape vers sa vraie nature.",
    "Son frère Rushu a éradiqué sa propre famille, et elle en a fait les frais (voir chapitre V) : « On ne choisit pas sa famille. » Le tour de Rushu, promet-elle, viendra tôt ou tard.",
    "L'arrivée des Ravageurs au large de Grobe n'a rien d'un hasard : ils attendaient leur heure depuis des siècles, et le réveil d'Imagirorukam a tout précipité. Elle justifie le cauchemar : en attisant le conflit éternel, il empêche les mortels de devenir esclaves de forces qui les dépassent.",
    "Elle reconnaît que le cauchemar ne vient pas entièrement d'elle. « Prends ma main » : elle emmène le héros au Plan Astral, en voguant sur les anneaux du Ch'Tyx. Là, dans le froid du Long Descendre, où le cauchemar encore jeune s'est lié à certaines puissances, le Cauchemar des Ravageurs se vante d'avoir abattu Solar et pris Javian, et révèle qu'il est né des peurs inconscientes du héros, qui en est donc le véritable créateur : « Par ta main, j'ai péri… mais par ta volonté, je suis né. »",
    "Elle dit connaître le héros depuis bien plus longtemps qu'il ne le pense. Il l'a déjà trahie autrefois, dans un passé dont il ne se souvient pas, et sa confiance en lui reste donc « toute relative ».",
    "Elle ne peut s'éloigner durablement d'Externam, et veut se réincarner en le possédant, deux consciences partageant un même corps. Ce ne serait pas une première : « nous avons déjà expérimenté ce genre de partenariat, bien que tu ne t'en souviennes pas ». En échange, elle propose des indices sur son identité.",
]))
S.append(P("Draconiros rassure ensuite le héros : ce qu'il vient d'entendre « ne remet en cause ni ce que tu es, ni ce que tu as été ». Les Cavaliers eux-mêmes croient pourtant l'avoir déjà affronté : « Ton âme... elle résonne comme l'écho d'un autre temps. »"))
S.append(P("Les Cavaliers neutralisés, la Mère, prête à chercher ailleurs, veut se débarrasser du héros. Vaincue, elle lui lance encore que détruire ce qu'il a créé est présomptueux : « tu n'étais pas seul dans l'histoire ». Draconiros la retrouve alors : « C'est donc ici que tu te caches, Helzbeth. » Elle a enfreint toutes les règles. Il ne lui en veut pas, c'est sa nature, mais il doit la punir : « Dors… pour que les Douziens se réveillent. » Il prévient pourtant le héros : « Tu n'en as pas fini avec la Mère des Ravageurs. »"))
S.append(P("Relire l'Éliocalypse", H2))
S.append(P("Tout se répond. Le Dieu mort fait un cauchemar ; Helzbeth s'en empare et y lâche ses Ravageurs ; les Fléaux, appelés jusqu'à ce cauchemar, y décuplent leur influence ; le héros qui les combat serait ce dieu, et la démone, qui l'accuse de l'avoir trahie autrefois, veut maintenant habiter son corps. Quand Draconiros la condamne à un sommeil sans rêve, la mère des cauchemars perd ce qui faisait sa force."))
S.append(PageBreak())

# ---------------- XXIV (ancien XXXVIII) Dernier Espoir ----------------
S.append(P("XXIV. Le conseil du Dernier Espoir", PART))
S.append(P("Dans le futur où l'Éliocalypse a eu lieu, une poignée de dirigeants a tenté d'arrêter les Cavaliers. Le jeu raconte leur histoire dans les livres du Sanctuaire du dernier espoir."))
S.append(P("Huit dirigeants", H2))
S.append(P("Le « Registre du sanctuaire » est écrit par Pandora, l'Explorancienne de cette époque, qui guide un ordre presque éteint et détient un savoir secret. Bonta et Brâkmar ont été rayées de la carte, et la reine Dayatsu a été assassinée. Le lieu, dont le zaap semble épargné par les anomalies temporelles, devient le Sanctuaire du dernier espoir, et ils ne sont plus que huit. Frida Mofette de Sufokia et le duc d'Amakna représentent leurs nations. Astrub a envoyé Allisterine, la descendante de Fallanster. Denn Kratz, Krâ Kleure et Krysaor commandent les armées des Sacrieurs, des Crâs et des Iops. Un seul dragon a répondu à l'appel, et il y a Pandora elle-même."))
S.append(P("Le plan était de prendre Guerre en tenaille : Denn Kratz et Krysaor sur les flancs, le duc face à lui. C'est un désastre. Des soldats se retournent les uns contre les autres, et le duc meurt parmi ses troupes. Krysaor défie Guerre pour que Denn Kratz puisse organiser la retraite, et Kratz voit la hache du Cavalier traverser son compagnon d'armes. Les morts serviront à la forge de Guerre, et les survivants deviennent esclaves de Servitude."))
S.append(P("À quatre voix contre une, le conseil décide d'explorer les domaines des Cavaliers. Frida et le dragon rapportent l'orichor des portails. Allisterine prend le désert de Misère, convaincue que l'objet cherché se trouve dans l'Oasis. Frida part pour le monde de Guerre, où le village des Trois-Ruisseaux brûle toujours. Kleure, à contrecœur, prend le domaine de Corruption, l'ancien Royaume Verdoyant de Sheran Sharm, qu'il connaît. Le dragon, capable de changer de forme pour se fondre parmi les esclaves, prend la galère de Servitude. Un « Historique des exécutions » aligne ensuite, date après date, la mort de Denn Kratz : il est en réalité pris dans une boucle, dont il cherche en vain à s'échapper."))
S.append(P("Pandora laisse aussi des notes plus intimes. Allisterine, âgée, a perdu tous ses proches et contemple souvent son médaillon, son seul lien avec le monde d'avant. Pandora, à qui Xélor a épargné le passage des ans, a succédé à Septange comme Maître des Veilleurs. Le portail vers la création du pacte fonctionne grâce à Otomaï, aux six Dofus et à Joullier, un Veilleur que Pandora ne pardonne pas d'avoir trahi Xélor. Le premier prototype n'a pas résisté aux paradoxes. Au dernier départ, le conseil a perdu la moitié de ses membres et sait que cette tentative « sera probablement la dernière » ; le dragon se parle à lui-même, et Pandora craint qu'il ne les abandonne."))
S.append(P("Ce que le jeu en montre", H2))
S.extend(B([
    "Joullier, qui a aidé Pandora à construire le portail, raconte la fin : le conseil a été intercepté par les Cavaliers, et « seule Pandora est arrivée à destination », avant d'être rattrapée à son tour. Mortellement blessée, elle s'est échappée de la caverne et s'est éteinte dans la bibliothèque ; sa mère, Septange, a remonté le temps pour la ramener.",
    "Après la mort de Krâ Kleure et de Frida, un dernier membre a plongé dans le tunnel pour remonter le cours du temps ; Pandora ignore s'il en est sorti, « à moins qu'il n'ait regagné le plan astral » dont il était issu. Le dragon enchaîné sur la Galère de Servitude, Draconiros, est selon toute vraisemblance celui du conseil.",
    "Au présent, le héros délivre Joullier, prisonnier sur la galère (quête « Veilleur sous surveillance »). Retrouvé chez les Kannibouls, Joullier raconte avoir été capturé par Servitude après avoir assisté à la défaite du conseil : le Cavalier avait repéré son Chronoglob et suivi sa trace à travers le temps. Avec lui, dans la caverne de la source, le héros découvre que le pouvoir des Cavaliers vient des Douziens eux-mêmes (quête « La source de tous les maux »).",
    "Thanatena révèle que le conseil voulait se servir d'une arme dont il ne comprenait pas la nature.",
    "Le héros finit le travail du conseil : Septange vient avec sa fille Pandora, obtient grâce à lui un fragment de l'Esprit du Monde, puis il dresse les quatre Cavaliers les uns contre les autres pour fragiliser le pacte (quête « Prise de conscience »).",
    "Krâ Kleure est le général venu trop tard aider les Sadidas du Royaume corrompu, qui l'ont laissé repartir sain et sauf (chapitre XVII).",
    "Dans le désert, Allisterine se fait passer pour la descendante d'une famille de marchands. Elle a volé à Misère la relique du Dieu mort et, en fuite, épuisée, menace de tuer quiconque s'en approche ; c'est elle qui révèle au héros sa nature (chapitre XXV).",
]))
S.append(P("Le grand débordement", H2))
S.append(P("Dans un récit officiel publié en 2020, le Veilleur Martalo, réfugié au Sanctuaire du dernier espoir, voit apparaître les silhouettes des membres du conseil, qu'il reconnaît grâce aux prophéties. Une seule manque : Allisterine. Ce récit prépare sa réapparition dans l'océan de poussière."))
S.append(P("Une famille unie", H2))
S.append(P("Pour sauver Allisterine, perdue dans l'entretemps, le héros va chercher son médaillon, béni dans la chapelle Féca et gardé par un Bélier divin. Le médaillon brille à l'entrée d'Externam comme un phare et la guide hors de l'océan de poussière. À la fin d'« Entretemps, une renaissance », Allisterine demande qu'on le remette à sa grand-mère, Allisteria. Fille de Fallanster, Allisteria n'a jamais connu sa mère. Le héros le lui porte à Astrub : c'est à elle qu'il était destiné à l'origine."))
S.append(P("Une famille se trouve ainsi réunie à travers les époques, au moment même où le héros apprend qu'il a, lui, oublié qui il est."))
S.append(PageBreak())

# ---------------- PARTIE 4 ----------------
S.append(Spacer(1, 6*cm))
S.append(P("Quatrième partie", SUB))
S.append(P("Le Prologue : le Dieu mort et la Reine cornue", TITLE))
S.append(PageBreak())
# ---------------- XXV (ancien XXXIV) Le héros ----------------
S.append(P("XXV. Qui est le héros ? Le Dieu mort", PART))
S.append(P("Deux quêtes de la chaîne du Sylvestre ne parlent plus des Dofus : elles parlent du héros lui-même. « Au détour d'un rêve perdu » ouvre la voie à « Entretemps, une renaissance », qui mène, avec « Le serment de l'ambre », à « La bête au bois dormant ». Ce chapitre en est le cœur."))
S.append(P("Au détour d'un rêve perdu : la marque de l'enfer", H2))
S.append(P("Devant le réceptacle des Dofus, Draconiros demande si les six Dofus réunis et leur gardien pourraient arrêter une invasion démoniaque. Selon lui, ils peuvent accomplir presque tous les miracles, à condition de le vouloir vraiment : « Mais le désires-tu vraiment ? »"))
S.append(P("Selon la voie choisie, c'est Mériana, Rathrosk, Djaul, Lachandi, Septange ou Rimanda qui a guidé la destinée du héros. Ce personnage lui confie un coffret que lui seul pourra ouvrir, au bon moment, et qui ne s'ouvre qu'après plusieurs essais. Chaque voie ramène pourtant à Xélor : Djaul y reconnaît un rouage doré, Rathrosk le tient du Grand Chronomaître, Mériana d'Amine, le maître du temple de Xélor, et Draconiros confirme que le dieu joue un rôle dans l'affaire. Dans la voie de Rathrosk, le dragon a rêvé d'un temps sans Dofus, où les Dix marchaient parmi les peuples, et s'est réveillé le coffret à la main. Dans celle des dieux, le guide va jusqu'à lui faire miroiter un siège en Ingloriom : les Douze seraient disposés à lui accorder une place parmi eux."))
S.append(P("Draconiros explique ce que sont les songes perdus : des palais oubliés dont les piliers demeurent, comme un défi au temps et à la mort. Le héros est lié à celui ou celle qui les a créés. Il le prévient aussi : apprendre son histoire coûtera cher, et il n'y aura pas de retour en arrière."))
S.append(P("La Douleur persistante, née durant le Long Descendre, tente de lui arracher ses Dofus. La déesse Sacrieur perçoit ensuite dans son aura une part sombre, la marque de l'enfer. Elle voit en lui un feu aux flammes glacées, semblables à celles qui brûlent au sommet de la cime maudite de Grobe, et se demande s'il n'a libéré Goultard que pour l'asservir : « Sais-tu seulement qui tu es ? » Son allégeance de façade à Rushu, dit-elle, importe peu : il reste avant tout un disciple des Douze. Elle l'envoie au brasier maudit éprouver sa nature, car le monde a besoin de héros, pas d'un nouvel adversaire."))
S.append(P("Un Onigori diabolique révèle que « la Mère » veille sur lui, car il fait partie des siens. Sur la cime de Grobe, le Dark Vlad réclame le Dofus Émeraude et lève les morts contre le héros. Puis la Rage de Médoroziam se montre : le démon a pris le corps du barbare. Même les Dofus, dit-elle, ne peuvent éteindre le feu qui domine Grobe, et son « cher frère » l'a déjà tuée. Elle affirme que le héros pourrait être un démon lui aussi, mais refuse d'en dire plus : trop de regards se posent sur lui. La Mère des Ravageurs, dit-elle, brûle de le rencontrer."))
S.append(P("Entretemps, une renaissance : la révélation", H2))
S.append(P("La baleine de Grobe, Bakujikera, entend une voix qui appelle le héros, une voix qui, selon Draconiros, n'aurait jamais dû se faire entendre : celle d'une personne qui n'existe pas encore. C'est Allisterine, membre du conseil du Dernier Espoir, perdue dans l'océan gris de l'entretemps. La déesse Féca retarde exprès sa bénédiction du médaillon, car elle entend Allisterine dériver. Ce qui la retient n'est pas son médaillon, explique-t-elle, mais une relique très ancienne. Allisterine est donc la voleuse du sac lumineux de Misère."))
S.append(P("En Externam, Allisterine parle au héros comme à un dieu. Il n'a pas besoin des Dofus pour être l'égal d'un dieu, dit-elle, car il en est un : le dieu mort. Elle reconnaît le coffret, qui « rayonne du même feu » que sa relique, un os de forme étrange qui l'a protégée dans les tourbillons du temps. Quand elle lui fait toucher la relique du Dieu mort, sa véritable apparence se révèle. Le coffret contient un os identique. Le héros comprend qu'il possédait depuis le début une relique de lui-même, datant de l'époque où il était un dieu ; selon la description du coffret, ce n'est qu'une relique parmi beaucoup d'autres. Grâce à ce pouvoir, il affronte les quatre Cavaliers, avec l'aide d'Entropix."))
S.append(P("Avant de partir, Allisterine lui demande de ne pas laisser gagner les Fléaux, au nom du conseil qui a tout sacrifié. Elle espère que la balance des archontes d'Externam lui sera plus favorable que celle de Misère, et part sans regrets, heureuse d'avoir rencontré « le dieu oublié ». Draconiros, lui, refuse de trancher : Allisterine a livré son intime conviction, et le héros n'est pas le seul acteur de son histoire. Les immortels vont s'en mêler, prévient-il : le dieu Ouginak a déjà dû flairer quelque chose, car l'un des os du héros trône dans son temple."))
S.append(P("Ce que cela change", H2))
S.append(P("Les Cavaliers. Le jeu dit que le cauchemar est né de l'inconscient du héros (chapitre XVIII). S'il est le Dieu mort, le cauchemar qui décuple l'influence des Fléaux est le sien, et le Dofus qu'il reçoit à la fin de l'Éliocalypse prend un sens littéral."))
S.append(P("Misère. Le sac lumineux qui absorbait sa vie contenait une relique du Dieu mort : un fragment du héros."))
S.append(P(FAN + " " + "Helzbeth. Selon le wiki de fans, bloquée en Externam, elle veut se réincarner en prenant possession de la réincarnation du Dieu mort. Le jeu montre qu'elle veut se réincarner en possédant le héros : les deux affirmations désignent la même personne."))
S.append(P("L'os d'Ouginak. Une légende racontée dans le jeu parle d'un os venu de la carcasse d'un dieu mort « bien avant l'aube des temps ». Un puissant démon l'aurait enterré loin de la convoitise des autres démons, avant de périr des mains de son propre frère. Le dieu Ouginak l'aurait ensuite brisé entre ses mâchoires, et les premiers Ouginaks seraient nés de ses fragments. D'après Draconiros, c'est l'un des os du héros."))
S.append(P(FAN + " " + "Les fans reconnaissent dans ce démon Médoroziam, tué par son frère Rushu ; le jeu ne le nomme pas."))
S.append(pov("Allisterine", "Elle a volé une relique à Misère, s'est perdue entre les époques, et n'a tenu que pour rendre au héros ce qu'il avait oublié. Pour elle, le porteur des Dofus n'a jamais été un simple mortel."))
S.append(PageBreak())

# ---------------- XXVI (ancien VII) ----------------
S.append(P("XXVI. L'ambre de Terrakourial et le Prologue", PART))
S.append(P("Il y a plus de deux mille ans, le dragon ocre a enterré un mal très ancien sous un tumulus de pierre et de racines, dans un bois hanté par des esprits. À la disparition de Terrakourial, ce mal s'est endormi ; les Bworks, les créatures de la nuit puis le Dark Vlad ont occupé la forêt, devenue la Forêt Maléfique, mais la magie du dragon tient toujours."))
S.append(P("Le sceau menacé", H2))
S.append(P("L'ambre a été pétrifié par le souffle du dragon, un souffle qui met des siècles à se dissiper. Pour refaire le sceau, il faut trois ambres : l'antédiluvien, l'enchanté des Abraknydes et le spirituel de Plantala, « force, volonté et intuition ». L'Anneau Ocre, qui permet d'entrer dans l'ambre, a été créé par Terrakourial quand il était encore jeune. L'alerte dépasse le héros : Hécate est nerveuse, et les Forestiers renforcent leurs patrouilles à la demande des prêtres de Crâ."))
S.append(P("Hell Mina, gardienne du tertre, a juré au Dark Vlad de réduire le bloc d'ambre à néant par les bûchers. Un feu se déclare, puis des flammes glaciales alimentées par l'Esprit boutefeu, qui parle en comptines et nargue le héros. Koumiho refuse qu'un Yokai s'allie au mal et demande à la déesse Inali d'intervenir, contre du tofu frit pour ses Kitsous ; avec l'aide de Surivitna, le héros finit par éteindre le feu. Otomaï, gardien du Dofus Ocre, devrait faire respecter le serment de Terrakourial, mais il n'ose pas quitter son île : c'est lui que les ennemis du dragon attendent, pas le héros. Grâce à l'Anneau Ocre d'Otomaï, le héros fusionne ensuite avec le bloc d'ambre et découvre ce qu'il retient : la Reine cornue, une démone. Prisonnière, elle ordonne qu'on la libère et sent sur le héros un souffle ancien. La prison tient."))
S.append(P("Qui est la Reine cornue ?", H2))
S.append(P("La Reine cornue est la sœur d'Helzbeth et de Rushu. Quand Rushu décida d'éliminer toute sa famille, elle fut envoyée en Externam, comme sa sœur. Mais contrairement à Helzbeth, elle se réincarna dans le monde, bien avant la création de l'Horloge. Exilée sortie d'Externam, souveraine sans royaume, elle évitait d'attirer l'attention des Dix et chassait discrètement dans la forêt de Terrakourial."))
S.append(P("Le rêve du dragon", H2))
S.append(P("Terrakourial ne se souvient plus pourquoi il l'a scellée, et trouve ce choix paradoxal : elle ne lui avait fait aucun tort. Depuis peu, un songe le visite, celui d'une époque où la Main Grise écrasait ceux qui s'opposaient aux Dix ; il ne lui appartient pas, dit-il : il vient d'un temps où les dieux attendaient un miracle. Une reine revenue d'entre les morts chassait dans sa forêt ; il la menaçait, elle l'ignorait. Il aurait pu l'affronter, et sans doute la vaincre, mais il n'en fit rien : « Son outrance rompt mon ennui. » Elle mettait fin à sa solitude, et lui rappelait une sauvagerie primitive qu'il avait oubliée. Ils ont vécu ainsi des années, immortels, sans compter le temps. Il sait qu'il renaîtra de son Dofus, mais que son monde, lui, est perdu."))
S.append(P("La traque", H2))
S.append(P("Le Vieux moussu, un champignon géant qui prend d'abord le héros pour le dragon, est né quand le domaine de Terrakourial se morcelait et que les adeptes des dieux se multipliaient. Selon lui, la rencontre avec le dragon donna de l'assurance à la Reine, qui commit des massacres, pour l'impressionner ou par pure cruauté. Crâ et Rathrosk la traquèrent pendant des mois. Les deux dragons s'affrontèrent, et Terrakourial aurait rejoint ses ancêtres si la démone ne s'en était pas mêlée. Elle prit tous les risques et faillit dévorer le cœur de Crâ, mais Terrakourial l'en empêcha : il ne voulait pas la mort de la déesse. De longues négociations suivirent, avec la vie de la démone en jeu. Leur issue, selon le Vieux moussu : « une Reine emprisonnée à jamais, une forêt sacrifiée »."))
S.append(P("Au temple de Crâ, le héros doit d'abord vaincre l'épreuve d'un champion avant que la déesse lui parle. Selon Crâ, la Main Grise avait marqué la Reine du signe des archontes pour avoir enfreint la plupart des lois de Thanatena ; sa réincarnation était la dernière. Crâ ne l'épargne que parce qu'elle a promis à Terrakourial de ne pas la tuer tant que la démone reste dans la forêt. Elle approuve que le serment soit respecté, mais aurait préféré en finir : « mais je serai patiente ». Elle voit aussi sur le héros l'empreinte d'un mal, et lui conseille de rester loin des querelles d'immortels. Sram, lui, aurait aidé la Reine à échapper à sa sentence pendant des siècles, avant de la trahir."))
S.append(P("Le second sceau", H2))
S.append(P("Le héros empêche le Dark Vlad et Hell Mina de libérer la Reine. Dans l'ambre, elle le hait et lui promet des supplices ; au nom de Terrakourial, elle se crispe, car elle avait reconnu son souffle, et ne peut détacher son regard du dragon ocre. Terrakourial l'a enfermée deux fois, la seconde grâce au sceau renouvelé par le héros. Le dragon dit n'avoir aucun regret, mais reconnaît une dette envers elle. La libérer romprait sa promesse et la condamnerait au Néant. Il lui offre donc de rejoindre son rêve, au parfum d'automne éternel : « Je n'ai pu te donner ce que tu voulais. » Il a aussi protégé la forêt, au cas où Crâ changerait d'avis. Dans le rêve, la Reine menace encore le héros, coupable d'avoir une bonne influence sur le dragon."))
S.append(P("En adieu, Terrakourial parle au héros comme à quelqu'un désormais conscient de sa nature (chapitre XXV), et le met en garde contre Médoroziam, qui verra mal qu'on ait empêché la libération de sa sœur. Draconiros, lui, se dit simple spectateur de « cette divine comédie »."))
S.append(pov("Terrakourial", "Il a choisi l'enfermement plutôt que la mort pour celle qui avait brisé sa solitude. Il ne regrette rien, mais il sait qu'il lui doit la vie : le rêve qu'il lui offre est sa seule façon de tenir à la fois sa promesse à Crâ et sa dette envers elle."))
S.append(P("C'est sur cette histoire d'amour scellée dans l'ambre que s'ouvre le Prologue des Dofus, « La bête au bois dormant », porte d'entrée vers l'histoire du Dom de Pin."))
S.append(PageBreak())

# ---------------- PARTIE 5 ----------------
S.append(Spacer(1, 6*cm))
S.append(P("Cinquième partie", SUB))
S.append(P("Valonia et le Dofus Sylvestre", TITLE))
S.append(PageBreak())
# ---------------- XXVIII (ancien VIII) ----------------
S.append(P("XXVIII. Valonia : la lance, le roi et l'arbre", PART))
S.append(P("Le roi Arthodan et la Main Grise", H2))
S.append(P("Il y a longtemps, Valonia était une seule île, gouvernée par le roi Arthodan. Selon la légende que le jeu rapporte, il s'imposa par son charisme : seul face à douze chevaliers lors d'une joute, il les désarçonna tous avec la lance Heimër, puis les nomma à la tête de sa garde. Heimër avait été forgée une nuit d'orage par un ancien aventurier devenu forgeron ; l'épée qu'Arthodan avait tirée d'une enclume, il la délaissait. Monté sur le trône à dix-huit ans, juste et aimé, il se détourna des Dieux : ils ne protégeaient pas son peuple lors des mauvaises récoltes, alors que leurs prêtres vivaient dans l'abondance. Il décida d'affranchir son peuple de la croyance divine."))
S.append(P("Un dragon terrorisait Valonia ; Arthodan le combattit sept jours et sept nuits, armé d'Heimër, et le vainquit, ce qui fit de lui l'ennemi des Dieux. Ses derniers mots appellent un peuple libre, libre aussi de s'incarner dans des corps qui reflètent ses convictions : « Mon héritage perdurera dans le cœur des Valoniens. » Rathrosk, appelé la Main Grise, se présenta alors comme l'exécuteur de la sentence divine. Le dragon tué par Arthodan était son ami, et la destruction des temples lui donna le prétexte qu'il attendait pour le venger. Il réduisit en poussière le roi et ses douze gardes, puis maudit l'île : les âmes qui y meurent y errent sans repos. Selon Karon, la Grande Faucheuse a vu d'un très mauvais œil l'excès de zèle de son fils, et le roi est mort sans trembler. Rathrosk, amnésique, retrouve ce souvenir sur Ereboria, avec une pointe de regret : « Les choses éphémères sont précieuses. »"))
S.append(P("En s'écrasant sur Valonia, la lance Heimër l'a brisée en trois îles : Albuera, Ereboria et Ephedrya. Nascherite situe l'apparition de la Lance il y a plus de mille ans, alors que Rathrosk parle d'une malédiction vieille de deux millénaires : le jeu ne les accorde pas."))
S.append(P("Les sept Forgelances", H2))
S.append(P("Un livre du jeu, « Sept lances pour une destinée », raconte la suite. Des émissaires douziens débarquent sur l'île brisée, au bout d'une tempête. Plusieurs meurent en chemin ; onze entament l'ascension du mont d'Albuera, l'un se jette dans le vide, trois dévots rebroussent chemin. Restent sept, de peuples différents, dont une Nimbos, « fille du Forgeur ». Au sommet, où une lance immense est plantée dans la roche, elle capture sept feux dans les rayons de l'aube, frappe le sol d'un marteau d'airain et invite ses compagnons à faire de même. Chaque coup forge une Lance du Serment, chacune avec sa valeur : Noa l'indépendance et l'abnégation, Sigel l'autorité et la fraternité, Jormun l'ordre et le chaos, Elding la flamme sage et passionnée, Ydra la tradition et le changement, Muspel l'espoir et la fatalité, Mani l'imagination et le secret."))
S.append(P("Nascherite le confirme : c'est elle qui a créé Mani et aidé ses six compagnons à forger leur lance, en extrayant pour chacune un fragment du pouvoir de la Lance Originelle. Elle est la seule encore en vie. Les sept redescendent Forgelances, liés au serment de transmettre la prophétie et de s'affranchir des Dieux. Mais la Lance Originelle, façonnée par les souvenirs des anciens Valoniens, s'affaiblit : les Forgelances d'aujourd'hui, de plus en plus nombreux, ont dénaturé ces souvenirs."))
S.append(P("La colonie, la forêt et la corruption", H2))
S.append(P("Sur Albuera, la colonie de la Nouvelle Albuera exploite la forêt. Sa fondatrice, la Jarl Gidrud, donne la parole à chacun à la hutte du Ginth. Les animaux, menés par le Rakoopeur, maître de la Futaie enneigée, s'organisent en rebelles pour défendre la forêt. La guerre vient d'un malentendu : le Rakoopeur croit que le Refuge, le grand arbre, a été abattu sans le moindre motif, et les Albuerans sont accusés d'avoir empoisonné l'eau. Gidrud, elle, voit dans les animaux des victimes : l'ennemi commun est la corruption de la forêt."))
S.append(P("Sur Ephedrya, la sorcière exilée Belladone enlève des enfants et les enferme dans des livres menant à l'Imaginarium ; certains, restés là-bas une quinzaine d'années, en reviennent vieillis. Nascherite, née Boutefeu, fut reine des Blanchebière, un clan nimbo d'Ereboria ; elle a délaissé ses devoirs pour la cause des Forgelances, et les galeries de l'île sont aujourd'hui habitées par les Marteaux-Aigris. Épouse du roi Skori, elle a été bannie de sa cour pour avoir choisi les Forgelances, et tous deux se sont évités pendant des siècles. Skori avait refusé de prendre parti dans les affaires des Douziens ; il est mort empoisonné avec son entourage, enfants compris, dont ceux qu'il avait eus avec Nascherite. Après le deuil, la reine autoproclamée Éphèdre a pillé le trésor des clans nimbos, et a plus tard donné son nom à Ephedrya. Les Marteaux-Aigris restent depuis des siècles sur Ereboria pour le reprendre à Cire Momore, une armure animée qui vole les vies. Pour que les âmes nimbos puissent enfin rejoindre l'Externam avec Karon le Trépasseur, elle doit inhumer Skori avec toutes ses armes, dont sa lance Gnugnir, retrouvée dans le trésor que garde Cire Momore. « Adieu mon roi, adieu mon amour », lui dit-elle."))
S.append(P("Des années plus tôt, le Forgelance Magni, alors Chevalier de la Montagne et porteur de la lance Muspel, vint, à la demande de Nascherite, éradiquer une menace dans la forêt : des envoyés de Corruption rongeaient le Grand Arbre. Thorbjarn, qui n'avait que quinze ans, le suivit et le gêna ; Magni dut choisir entre sauver l'enfant et sauver le Grand Arbre de la corruption. Il trancha le tronc du Refuge, qui s'élevait là depuis plus de mille ans, puis veilla toute la nuit et garda le secret pour porter seul la faute. Mourant, il légua Muspel à Gidrud. Thorbjarn s'en sent encore responsable."))
S.append(P("Le Serment renouvelé", H2))
S.append(P("Nascherite décide qu'il est temps de rassembler les sept porteurs des Lances du Serment, et c'est le héros qui va les chercher. Les deux derniers sont Namuna, qui reforge Jormun dans la Forge astrale du Wukin et du Wukang, et Ilyzaelle, gardienne de la Blessure d'Erazal, qui avait reçu Noa de la Centorore Khironi au sommet du mont : le roi Beldarion la remplace à son poste. Lors de la cérémonie, Nascherite propose un nouveau serment, coopérer avec les dieux plutôt que les affronter, et chacun pose la main sur la Lance. Dans la conscience d'Heimër, le héros repousse l'Avatar du Reliquaire, qui voulait ramener la Lance en Externam. La Lance n'est plus menacée."))
S.append(P("Le Dom de Pin", H2))
S.append(P("Sur Albuera vit Gobdepin, un gobelin collectionneur de Dofus. Après la rencontre avec Grunob, directeur d'école, et son ancien élève, le scribe Gobalden, Gobdepin reconnaît dans le héros « le gardien des Dofus » et, par peur des rebelles du Rakoopeur, lui confie l'un de ses trésors : une pomme de pin qu'un gobelin prétend être un œuf de dragon. C'est le Dom de Pin."))
S.append(P("Silvosse en dira plus tard l'origine (chapitre XXIX) : le Dom de Pin est le fruit de son amitié avec un arbre ancien, le père des pins d'Albuera. Ce n'est pas un véritable œuf de dragon, mais son énergie dépend de l'harmonie créée par les Primordiaux. Au fil du temps, il a perdu une grande partie de sa magie et changé plusieurs fois de mains."))
S.append(PageBreak())

# ---------------- XXIX (ancien IX) ----------------
S.append(P("XXIX. Silvosse et la naissance du Sylvestre", PART))
S.append(P("Les signes", H2))
S.append(P("Tout commence par un enfant perdu : Simple, le fils de Saule, caché dans le Bois des Arak-haï, que le héros ramène au temple Sadida. Saule, lui, est mort en tentant de protéger son fils, quand une énorme arakne a fait son nid chez eux. Les Arak-haï se multiplient, et leur reine Nyée a été transformée par accident : elle a interrompu un rituel de l'Abraknyde Ancestral, dont la malédiction l'a atteinte. Cette simple arakne travaillait pour lui avant d'avoir la folie des grandeurs et de prendre les bois alentour ; loin de la forêt, le sortilège faiblirait et elle redeviendrait une bête. Silvosse évite alors une guerre : il tiendra les Arak-haï loin du village si le roi Allister n'envoie pas ses troupes dans la forêt. Silvosse, protecteur du mois de Flovor, n'arrive plus à se faire comprendre des plantes de la Forêt Sombre. Il apprend au héros « la langue de bois » en lui touchant le front, et le héros les interroge à sa place. Les plantes accusent Silvosse d'avoir passé un accord avec les Bontariens pour piller la forêt, et le Chêne Mou se méfie de lui, influencé par une poupée qu'on dit envoyée par le Dieu Feuillu. Silvosse, lui, est formel : « Le Chêne Mou a été dupé. » Quelqu'un d'autre tire les ficelles."))
S.append(P("Le livre des Protecteurs le décrit comme le Maître des boutures, rude et délicat à la fois : il veille l'hiver sur les âmes des végétaux, déteste les bûcherons, et le Chêne Mou est son ami. Un autre livre raconte qu'il a corrigé Djaul, marteau massif en main, parce que le démon abîmait ses arbres gelés."))
S.append(P("Cornelia Granpa, prisonnière des ronces, mène le héros vers un œuf noir, pondu par un corbac, qui hâte la décrépitude de tout ce qui l'entoure ; l'Abraknyde Ancestral comptait s'en servir contre le Chêne Mou, puis s'en est débarrassé. Son adepte, une fanatique de la Fonge Noire, invoque la divinité-champignon Kordispec, née de la Forêt Mystifiée abandonnée : ses dieux, oubliés, sont partis ou morts, et Kordispec n'est que l'esclave de puissances plus grandes. La secte est démasquée, la fanatique vaincue, et l'œuf remis au Maître Corbac (chapitre XII)."))
S.append(P("La trahison", H2))
S.append(P("Au château d'Amakna, la conseillère Nansgriz s'alarme : des champs pourrissent, des ronces poussent, des paysans disparaissent, parfois changés en Abraknydes. Simple, devenu disciple sadida, a appris le chant des champs et bénit les cultures ; il a, dit Epuop Tik, un véritable don de guérisseur. Il tente de protéger les champs avec des grigris et un terreau magique venu de Grobe. Un esprit malfaisant se révèle, puis Silvosse en personne. Le héros l'accuse d'être lié au Cavalier Corruption, mais Silvosse prend la défense du Cavalier : pour lui, les Douziens sont la plus grande menace qui pèse sur le monde, et les maladies des céréales sont une arme contre eux."))
S.append(P("Simple le supplie de ne pas sacrifier les gens et les pousses « à une cause injuste ». Silvosse le fixe avec un sourire amer : « La mort est la finalité de la vie. » Il tue l'enfant, laisse tomber la tige noircie d'une fleur, et disparaît."))
S.append(pov("Silvosse", "Il oppose aux Douziens des siècles de nature outragée, et pour lui, l'adversaire, c'est le héros. Guéri, il retrouvera la voix des arbres, et le souvenir de l'enfant qu'il a tué : « Il restera gravé dans l'écorce de ma mémoire. »"))
S.append(P("Qui nous protège du Protecteur ?", H2))
S.append(P("Au temple Sadida, Epuop Tik doute encore que le Cavalier Corruption existe vraiment, et envoie le héros vers maître Amine. Au temple Xélor, Amine révèle comment appeler les Protecteurs des mois. Maïmane apparaît : les Protecteurs ne veulent pas affronter Silvosse eux-mêmes, de peur de réveiller entre eux de vieilles rancœurs ; il faut l'aide des Dieux pour l'arrêter, et reforger le Ménologium, un bouclier qui protège de la corruption. Autrefois, le Gardien de javian l'avait porté pour protéger un disciple de Mahiya, entré dans l'Horloge divine, contre les larves démoniaques de Rushu."))
S.append(P("Le héros rassemble les sigils des onze Protecteurs, de Jiva à Djaul, et celui de Maïmane. Chacun pose ses conditions. Silvosse ne donnera pas le sien, mais la mère des Gnauls peut le faire pousser. Djaul prend pour garant Solar, qu'il a assassiné : « La mort, c'est mauvais pour la mémoire. » Jiva demande qu'on allège le fardeau d'Ilyzaelle en renvoyant des Brûlâmes en Externam. Les douze morceaux du Ménologium réunis dans l'Horloge de Xélor, le bouclier reforgé reçoit la bénédiction des quatre saisons."))
S.append(P("Flovoraison : le réceptacle", H2))
S.append(P("Au temple Eniripsa, Elya Wood explique qu'il faut un réceptacle pour soigner Silvosse : le Dom de Pin (XXVIII). Dans la sylve céleste, la déesse Eniripsa et le dieu Sadida expliquent le rituel. Le sacrifice du grand pin d'Albuera, dit Eniripsa, n'a fait que retarder l'inévitable ; il faut unir ses mots, les rites de Sadida et les Dofus du héros. Celui-ci retrouve, avec les vents de l'Émeraude, quatre graines du grand arbre dispersées sur Albuera, renoue l'ancien pacte avec les champignons de Valonia et dompte les esprits sauvages de la ronceraie. Il dépose le Dom de Pin et les graines dans la grande fleur de la sylve. Le Dom de Pin se régénère en Dofus Sylvestre, puis devient le Dofus Verdoyant."))
S.append(P("Le soin et la graine", H2))
S.append(P("Maïmane enterre des totems qui ouvrent un passage vers le plan astral, pour que Corruption ne puisse pas s'enfuir. Le héros affronte Silvosse, non pour le vaincre mais pour le libérer. Le fantôme de Simple, l'enfant qu'il a tué, demande qu'on lui donne le Dofus Verdoyant, et lui pardonne : « Maître des boutures... Je te pardonne. » Puis son âme s'élève. Silvosse, soigné, se libère de la corruption et entend de nouveau les arbres ; son Abraknyde reste à ses côtés. Il prévient que Corruption guette toujours, dans l'ombre, et Draconiros le confirme : le Cavalier prospérera tant que les Douziens seront gouvernés par l'envie et la soif de pouvoir."))
S.append(P("Silvosse a porté le Dofus Sylvestre avant de devenir Protecteur de Flovor, puis guide de l'Œil Attentif, un ordre d'espions bontarien. Il l'offre au héros et lui demande de planter une graine, avec l'aide des six Dofus primordiaux, à l'endroit où Magni avait abattu le Grand Arbre d'Albuera. Un petit pin y apparaît, et les pins malades de l'île guérissent. Sur la tombe de l'enfant, on lit : « Ici repose Simple, trop tôt disparu ; il a sauvé les printemps à venir. » Saule, son père, reste enraciné à ce monde par la peur et la colère."))
S.append(P("L'histoire se referme ainsi sur elle-même : l'arbre que Magni dut abattre pour arrêter la corruption repousse grâce au gardien des six Dofus, et le protecteur de la nature, corrompu, est sauvé par l'enfant qu'il avait tué.", QUOTE))
S.append(PageBreak())

# ---------------- PARTIE 6 ----------------
S.append(Spacer(1, 6*cm))
S.append(P("Sixième partie", SUB))
S.append(P("Portraits et repères", TITLE))
S.append(PageBreak())
# ---------------- XXX (ancien XIV) Rathrosk ----------------
S.append(P("XXX. Rathrosk, le dragon paradoxal", PART))
S.append(P("Rathrosk traverse une grande partie du lore, et il y joue des rôles opposés : tour à tour le bourreau et le sauveur, le chasseur et le protecteur. Ce chapitre rassemble ses visages."))
S.append(tbl([
    ["Visage", "Ce qu'il fait", "Arc"],
    ["Fils de la Mort", "Né en Externam, fils de Thanatena et petit-fils du Grand Dragon ; il entend la voix des morts.", "I, XXVIII"],
    ["Ami d'Aure", "Sans nom, il est nommé par la phénix Aure ; à sa mort, il crée l'œuf qui la ramène à la vie (le Dofus Argenté ; leurs retrouvailles donneront un second Dofus, l'Argenté Scintillant).", "I"],
    ["Bourreau des Dieux", "Parti en Ingloriom pour devenir un dieu, il devient la Main Grise ; Aure désapprouve et ils se séparent.", "XXVIII"],
    ["Chasseur", "Avec Crâ, il traque la Reine cornue et manque de tuer Terrakourial.", "XXVI"],
    ["Exterminateur", "Il fait tomber Valonia et Arthodan ; une malédiction condamne les âmes de l'île à errer.", "XXVIII"],
    ["Sauveur", "Il arrache le héros aux Nordes et lui propose de s'affranchir du destin.", "XIV"],
    ["Protecteur", "Protecteur d'Astrub, dragon qui n'est pas l'ennemi des Nimbos ; il a veillé sur Astrub plus de deux siècles.", "I, XVI"],
], [3.2*cm, 11.2*cm, 2.6*cm]))
S.append(P("Le Vagabond devenu la Main Grise", H2))
S.append(P("Avant Aure, on l'appelait le Vagabond. Les « Souvenirs d'entre les mondes » racontent que « Rathrosk » fut le premier mot prononcé par la phénix, née d'une florétoile. À sa mort, il erre, tenté par l'oubli que promet le Néant ; il parcourt le Pays Gris malgré sa mère, menace les dieux et implore les Nordes, qui refusent. Pendant cette errance, il crée l'œuf d'où Aure revit ; tous deux voyagent encore, passent par Externam et découvrent le Monde des Dix. C'est ensuite qu'Enutrof lui vante la divinité et l'informe qu'Osamodas cherche un représentant pour infliger les punitions : ainsi naît la Main Grise. Comme bourreau, il exécute même un petit dieu traître, sachant que les immortels peuvent mourir. Enutrof lui en veut encore d'avoir quitté ce rôle : « Il s'est détourné des Douze en abandonnant tous ses privilèges. » Face à la confrérie qui menace Aure, Rathrosk répond qu'il n'est plus la Main Grise, et qu'il peut pardonner (chapitre XXXI)."))
S.append(P("Le protecteur d'Astrub", H2))
S.append(P("Un livre du jeu raconte la légende d'Astrub : pendant une épidémie, le chevalier de l'automne défie les dieux ; Rathrosk, venu le condamner, est impressionné par son courage, et il décide de l'épargner, lui et toute la ville. Il a ensuite veillé sur Astrub pendant plus de deux siècles. À la bataille d'Astrub, le chevalier et le dragon finissent étendus au milieu des troupes, l'empereur ayant tué le champion de ses propres mains ; le chevalier revient en fantôme arrêter le coup porté à la reine nimbo Tressa, puis Rathrosk revient lui aussi honorer son serment. Son souffle anéantit l'empire crocodaille en moins d'une journée, et il maudit jusqu'aux femelles, aux enfants et aux œufs : la Main Grise ne faisait pas de prisonniers."))
S.append(P("Dans les quêtes d'Astrub, on le découvre pourtant prisonnier des Sidoas, amnésique, forcé de souffler son feu pour leur machine ; il se change en écureuil (quête « Ça sent le gaz »)."))
S.append(P("Rathrosk et les siens", H2))
S.append(P("Sa mère, Thanatena, a créé l'Externam à la demande des Nordes, qui lui ont permis en échange de ne pas quitter son frère Prysmaradoth ; Rathrosk, lui, ne partage pas son respect pour elles. Elle dit seulement : « Les choix de mon fils lui appartiennent. » Karon s'en souvient très bien : quand Rathrosk a anéanti le peuple de Valonia, la Grande Faucheuse a vu d'un très mauvais œil l'excès de zèle de son fils, qui arrachait tant d'âmes au cycle des réincarnations. Karon le traite de vagabond ingrat, mais c'est un vieil ami, peut-être le premier guide d'Externam, dont Rathrosk appréciait les conversations."))
S.append(P("Dans un futur lointain que visite le héros, la corruption tente d'entrer dans la tête de Rathrosk depuis le Grand Arbre, et le dragon craint de tomber sous son emprise. Après le chaos d'Ogrest, il a cherché le héros et n'a retrouvé que son Dofus ; avec son amie, il a restauré le Grand Arbre (chapitre XXI)."))
S.append(pov("Rathrosk", "Il propose au héros de mourir pour s'affranchir du destin, mais l'épreuve est un combat contre lui-même : « Défends-toi, ami. Si tu gagnes, Rathrosk saura que tu peux l'emporter contre les Nordes. » Pour lui, la liberté vaut plus que la vie : c'est le choix qu'il a fait lui-même en quittant le service des dieux."))
S.append(pov("chevalier de l'automne", "Il attend au Hall des Valeureux. Sans corps pour recevoir son âme, il ne serait guère plus qu'un spectre errant ; il tient à garder son savoir martial et le souvenir de Rathrosk, puis accepte un nouveau corps. L'enquête d'Aisling l'identifie : c'est Sigrid d'Astirite, dont la fonction a fini par effacer le nom."))
S.append(PageBreak())

# ---------------- XXXI (ancien XVII) Aure ----------------
S.append(P("XXXI. Aure, la phénix et le fils de la Mort", PART))
S.append(P("Le premier Dofus de Rathrosk, le Dofus Argenté, est né d'un deuil ; le Dofus Argenté Scintillant, lui, naît de ses retrouvailles avec Aure. Le jeu raconte l'histoire dans deux livres, les « Souvenirs d'entre les mondes »."))
S.append(P("La florétoile", H2))
S.append(P("Aure, la première des phénix, guide les âmes des défunts. Elle naît d'une florétoile sur une branche du Grand Arbre. Rathrosk, le fils de Thanatena, métamorphosé en écureuil, a attendu son éclosion. Il n'était alors qu'un être sans nom, qu'on appelait déjà le Vagabond, et c'est le premier mot d'Aure qui lui donne son nom. Ensemble, ils voyagent à travers le Krosmoz : ils voient les palais d'Ingloriom, la Shukrute, l'Éther et les royaumes des dragons astraux, et assistent au sacre de l'empereur des Aigles, au dernier ballet des Lumes et à la destruction des vaisseaux d'Osamodas."))
S.append(P("À la mort d'Aure, Rathrosk parcourt le Pays Gris, menace les dieux et supplie les Nordes, qui restent inflexibles ; Atroskulda, elle, souriait. Tenté de se laisser engloutir par le Vide, il n'est retenu que par le souvenir d'Aure. Le dragon crée alors un œuf d'argent d'où elle revient à la vie, et depuis, la phénix meurt et renaît de ses cendres. Par son chant, elle lui apprend la compassion : il pleure pour la première fois."))
S.append(P("Aure n'aimait pas Externam, un monde sans couleurs, mais elle y a suivi son compagnon et s'est longuement entretenue avec Thanatena. Elle demande à la reine des morts d'aider les âmes errantes. Thanatena érige des statues à l'image de la phénix, qui ressuscitent ceux dont l'heure n'est pas venue : ce sont les statues de phénix que les joueurs connaissent."))
S.append(P("La séparation", H2))
S.append(P("C'est Enutrof qui vante à Rathrosk le statut de dieu. Le dragon part pour l'Ingloriom et devient le bourreau des Dix, sous le nom de Main Grise. Aure le voit heureux, et même fier de sa décision ; elle garde ses doutes pour elle. Ses premiers actes sont presque bénins."))
S.append(P("La rupture vient un siècle après sa nomination, quand Rathrosk exécute un dieu mineur. Aure tente de le raisonner, en vain : vouée à sauver les âmes, elle se sépare de lui. L'ami qui l'a ramenée de la mort s'est mis à donner la mort au nom des Dieux."))
S.append(P("La sorcière et l'oiseau de feu", H2))
S.append(P("Un récit vieux de près de mille ans raconte qu'une sorcière Enutrof, amoureuse du dieu Enutrof, ne pouvait lui offrir une étoile, et que sa mélancolie empoisonnait son amour. Une phénix, prenant forme de femme, lui apporta une gemme donnée par un astre mourant : d'une mort devait naître une vie. Cette sorcière est Barda Yaga, et Mériana le dit elle-même : « elle est aussi celle qui m'a donné la vie »."))
S.append(P("Dans « Le silence est d'Aure », Rathrosk veut retrouver la phénix ; il l'a vue pour la dernière fois là où il a rencontré le chevalier de l'Automne. Le héros remonte la piste. Maître Yakasi, un aigle retraité, rappelle que les Aigles Célestes sont les cousins des phénix, nés comme eux de la poussière krosmique, et croit avoir croisé Aure à Incarnam quand il était aiglon. Barda Yaga, qui admire la malédiction que Rathrosk jeta autrefois aux Crocodailles, a vu Aure guider récemment un esprit vers Externam, obligée de se cacher : une confrérie de chasseurs d'étoiles, les Enutrofors, veut capturer une phénix pour extraire des pierres solaires à la source. Ces pierres, dira Aure, sont les cœurs de soleils encore vivants, et seules les phénix bravent leur feu."))
S.append(P("Les retrouvailles", H2))
S.append(P("En Externam, Thanatena vient de condamner un chasseur, Lhadr, venu débaucher des mânes, à des siècles de méditation. Elle avoue avoir été contrariée quand son fils a ramené Aure ; elle l'a pourtant exemptée, avec les phénix, d'une loi qu'elle avait instaurée, et rappelle qu'Aure est restée fidèle à son engagement envers Externam malgré la séparation, qui l'a attristée. Elle accepte d'aider à les réunir et transforme le héros en fantôme. Les chasseurs d'étoiles engagent ce faux fantôme pour hanter la statue de phénix d'Astrub et attirer Aure ; le héros les y affronte."))
S.append(P("Reste la confrérie. Le dieu Enutrof refuse d'abord d'aider le dragon qui a été la Main Grise, et qui s'est détourné des Douze en abandonnant ses privilèges. Une fois convaincu, il dissout la confrérie au nom de l'équilibre."))
S.append(P("Sous forme humaine, Aure doute que Rathrosk ait changé, mais accepte de le revoir. Elle lui rappelle qu'elle a nommé un être sans nom, et qu'elle a aimé ce vagabond sans attaches, sauf envers elle ; elle lui reproche d'avoir couru après la reconnaissance des dieux, dont le Krosmoz n'a que faire. Il réplique qu'il peut changer sans se trahir, et lui demande si elle a jamais essayé d'être autre chose qu'une phénix. Il raconte avoir rêvé dans son Dofus et cherché la florétoile sans la trouver, puis s'être réveillé quand ses songes se sont arrêtés."))
S.append(P("Le chef des chasseurs se met soudain à étouffer : c'est l'œuvre de Rathrosk. Aure ne conteste pas sa nature d'enfant de la mort, mais lui rappelle qu'il peut aussi épargner, qu'il n'est « ni un juge, ni un bourreau ». Le jeu prévoit deux issues : Rathrosk dissipe la malédiction (« Il n'est plus la Main Grise. Il peut pardonner. »), ou il envoie l'Enutrofor « chasser les étoiles en Externam ». Il veut de nouveau rire, pleurer, rêver et voler avec elle. Il fait alors apparaître au creux de sa paume un œuf d'argent brillant, un second Dofus, et en confie la garde au héros : le Dofus Argenté Scintillant, qui brille désormais « comme un amour perdu dont la flamme brûlerait à nouveau »."))
S.append(pov("Aure", "Elle ne conteste pas ce qu'est Rathrosk, l'enfant de la mort ; elle lui demande seulement de se souvenir qu'il peut aussi épargner. Le pardon qu'elle exige pour un ennemi est la preuve qu'elle attendait."))
S.append(P("Ce que cela change pour la suite", H2))
S.append(P("Rathrosk reparaît dans « L'avis de la Mort » : c'est lui qui rappelle au héros l'importance d'Externam pour Thanatena, qui l'a créée pour les trois Nordes. Le héros convainc ensuite Thanatena de ne pas devenir le cinquième Cavalier (voir chapitre VII). Quant au chevalier de l'Automne, Rathrosk ignore s'il ne peut pas ou ne veut pas se réincarner, mais il en est sûr : son ami est toujours en Externam."))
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
S.append(P("Les six Dofus diffusent l'Harmonie depuis leur naissance. Quand Djaul brise cette harmonie, la l'ordre du monde bascule : un cauchemar hante le sommeil des Douziens, puis viennent les Ravageurs, qui préparent l'avènement des Cavaliers. Il faut à nouveau opposer l'Harmonie à la "
           "Dissonance pour maîtriser le Dofus cauchemardesque. Le Totem de l'équilibre de Maïmane et l'équilibre du Wukin et du "
           "Wukang reprennent la même idée."))
S.append(P("La Corruption", H2))
S.append(P("La corruption ronge les grands arbres du monde et gagne le Protecteur Silvosse lui-même, qui s'en prend alors aux champs d'Amakna. "
           "Elle est l'œuvre du Cavalier Corruption. Sur Valonia, elle a déjà frappé le Grand Arbre d'Albuera. Le Sylvestre est la "
           "réponse : un Dofus né d'un lien entre un Protecteur et un arbre, régénéré par les Dieux de la vie, qui sert à guérir "
           "plutôt qu'à combattre."))
S.append(P("Les dragons, la mort et la réincarnation", H2))
S.append(P("Plusieurs dragons reviennent de la mort : Grougalorasalar se réincarne dans son Dofus, Dardondakal renaît une fois son "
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
    ['Furye', "Fille de Mériana, ancienne Gardienne de l'Ouest d'Amakna", 'Sorcière manipulée par Bolgrot ; libérée par le héros', 'VIII'],
    ['Rimanda', 'Doyenne des Huppermages, Dame de Rok', "A coupé ses fils d'argent ; montre comment couper ceux du héros", 'XIII, XIV, XVI, XXV, XXXII'],
    ['Otomaï', "Alchimiste de l'arbre Hakam", "Gardien de l'Ocre ; confie l'Anneau Ocre", 'I, VIII, IX, XIII, XXVI'],
    ['Rathrosk', 'Petit-fils du Grand Dragon ; « la Main Grise »', 'A exécuté Arthodan ; sauve le héros des Nordes ; lié au Dofus Argenté', 'I, IV, VI, VII, XIV, XVI, XVII, XXI, XXV …'],
    ['Draconiros', 'Maître des rêves', "Guide l'enquête de l'Éliocalypse", 'I, IV, XVI, XVII, XIX, XXI, XXII, XXIII, XXIV …'],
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
    ['Nascherite', "Ancienne reine nimbo des Blanchebière", 'Doit inhumer le roi Skori avec toutes ses armes', 'XXVIII'],
    ['Gobdepin', 'Gobelin collectionneur', 'Confie le Dom de Pin au héros', 'XXVIII'],
    ['Kalisthe', 'Archère maudite par Crâ', 'Aveugle le héros ; retrouve la vue quand le héros prend sa place', 'VI, XIII'],
    ['Terrakourial', "Dragon de la Terre, créateur de l'Ocre", "Scelle la Reine cornue dans l'ambre ; lui ouvre son rêve", 'I, III, IV, V, VI, VII, VIII, IX, XIII …'],
    ['Reine cornue', "Démone primordiale, sœur de Rushu et d'Helzbeth", 'Scellée sous le tumulus de la Forêt Maléfique', 'V, VI, VII, VIII, IX, X, XVIII, XXVI, XXX …'],
    ['Aure', 'Phénix, guide des âmes', "Nomme Rathrosk ; renaît grâce au Dofus Argenté", 'I, VI, XXX, XXXI'],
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
                           ("An 10", "Djaul trompe Aguabrial ; la dissonance des Dofus commence", "I, XVI"),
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
    ["Il y a plus de cinq siècles", "Croulaklakoss tue Grougalorasalar devant les murs de Bonta, après une guerre entre Amaknéens et Crocodailles", "Livre du jeu (Dofus Ébène)"],
    ["Il y a mille à deux mille ans", "Arthodan et Heimër ; Rathrosk maudit l'île ; Valonia se brise en trois", "Nascherite (plus de mille ans) ; Rathrosk (deux millénaires)"],
    ["Il y a des années", "Magni abat le Grand Arbre d'Albuera corrompu", "Quête « Par l'héritage qui vous lie »"],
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
    ["Cauchemar des Ravageurs", "Dimension née des peurs inconscientes du héros, dont Helzbeth s'est emparée (voir chapitre XXV)."],
    ["Pierre tourmentée", "Artefact confié par Helzbeth aux Cavaliers."],
    ["Dofus cauchemardesque", "Dofus créé par Kabahal à partir du Cauchemar des Ravageurs."],
    ["Wukin / Wukang", "Deux souffles contraires et complémentaires, nés de deux dragons jumeaux ; aussi les royaumes d'encre et de papier liés au dragon de Pandala."],
    ["Externam", "Le monde des morts, où les âmes doivent se rendre."],
    ["Mânes et Brûlâmes", "Les Mânes sont les âmes qui attendent leur jugement à la Citadelle d'Externam ; les Brûlâmes le refusent et veulent posséder des vivants."],
    ["Trépasseurs", "Ceux qui guident les âmes des morts vers l'Externam ; Karon est le plus vieux."],
    ["Reliquaire", "La banque d'Externam, où les reliques doivent un jour retourner."],
    ["Blessure d'Erazal", "Passage vers l'Externam né d'un rituel de nécromancien interrompu, gardé par Ilyzaelle."],
    ["Néant", "Là où part l'âme qui a fini son cycle de réincarnations."],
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
    ("forêt", "Bois des Arak-haï", "Bois pris par les Arak-haï de la reine Nyée, où le héros retrouve Simple.", "XXIX"),
    ("cité", "Astrub", "Cité protégée par Rathrosk ; patrie du chevalier de l'Automne.", "I, XVI, XXX"),
    ("cité", "Brâkmar", "Cité démoniaque élevée en une nuit par Djaul et Rushu.", "V"),
    ("cité", "Champs d'Amakna", "Où les récoltes pourrissent et où Silvosse tue Simple.", "XXIX"),
    ("montagne", "Tour des Chants Pétrifiés", "Où les Cavaliers appellent Thanatena.", "XVI"),
    ("île", "Valonia", "Île maudite par Rathrosk ; terre des Forgelances.", "XXVIII"),
    ("île", "Pandala et Grobe", "Royaume du Domakuro, île du Dorigami.", "XV"),
    ("désert", "Désert de Misère", "Oasis gardée par les collecteurs d'impôts.", "XVI"),
    ("dimension", "Externam", "Royaume des morts de Thanatena ; Hall des Valeureux, Reliquaire.", "XVI, XXXI"),
    ("dimension", "Plan astral", "Rêve du Dragon et Puits des Songes de Draconiros.", "XVI"),
    ("dimension", "Galère de Servitude", "Navire où Draconiros est enchaîné.", "XVI"),
    ("dimension", "Blessure de Guerre", "Champ de bataille de Guerre et des Iyéros.", "XVI"),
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
           "et que Xélor la récupérera en temps voulu : « Elle servira une cause noble »."))
S.append(P(f"{FAN} Selon le wiki de fans, l'idée revient à Méthée, et la Fratrie des Oubliés compte s'en servir pour rivaliser avec les "
           "dieux. Mais la boîte exigerait d'énormes quantités d'Orichor raffiné ; d'où la création, dans l'ombre, des Voyageurs "
           "dimensionnels chargés d'en collecter.", NOTE))
S.append(P("Septange, gardienne de la boîte", H2))
S.append(P("Septange, la guide des Veilleurs, le dit elle-même au héros : « Tu m'as autrefois connue sous un autre nom… "
           "celui d'Olivie Frange. » Elle était membre des Voyageurs dimensionnels. Sur ordre de Xélor, elle efface la mémoire "
           "de l'Ordre des Voyageurs. Elle avait la garde de la boîte ; elle l'a confiée à Pandora avant de quitter les Veilleurs."))
S.append(P(f"{FAN} Selon le wiki de fans, elle avait été atteinte du mal dimensionnel avant de recouvrer la raison."))
S.append(P("Le sac lumineux de Misère", H2))
S.append(P("Allisterine avait volé à Misère un sac lumineux qui absorbait sa vie. À la fin de "
           "« L'avis de la Mort », la relique retourne au Reliquaire d'Externam. « Entretemps, une renaissance » révèle ensuite qu'il s'agit d'une relique du "
           "Dieu mort (chapitre XXV)."))
S.append(P("Ce qu'a fait Sram", H2))
S.append(P("Selon Crâ, Sram a permis à la Reine cornue d'échapper pendant des siècles à la sentence de Thanatena, puis l'a trahie ; Terrakourial ne s'en étonne pas : « Qui n'a-t-il pas déjà trahi ? » Le jeu ne dit ni pourquoi il l'a protégée ni en quoi il l'a trahie."))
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
    ["−211 à 789", "Âge des Dofus", "Toutes les quêtes du lore partent de cette époque."],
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
S.append(P(f"Tout ce qui vient de wikis ou de chronologies de fans est signalé, par la pastille {FAN}, une mention dans la phrase ou la colonne « Source » : dates absolues, généalogies "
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
