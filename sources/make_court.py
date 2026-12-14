from reportlab.lib.pagesizes import A5
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping

base = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Serif", base + "DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("Serif-Bold", base + "DejaVuSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Serif-Italic", base + "DejaVuSerif-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Serif-BoldItalic", base + "DejaVuSerif-BoldItalic.ttf"))
pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-Bold", italic="Serif-Italic", boldItalic="Serif-BoldItalic")

GREEN, BROWN, GOLD = colors.HexColor("#2F5A1E"), colors.HexColor("#5B3A1A"), colors.HexColor("#8A6A2A")
BODY = ParagraphStyle("B", fontName="Serif", fontSize=10, leading=14.5, alignment=TA_JUSTIFY, spaceAfter=6, firstLineIndent=12)
H = ParagraphStyle("H", fontName="Serif-Bold", fontSize=13, leading=17, textColor=GREEN, spaceBefore=8, spaceAfter=6)
T = ParagraphStyle("T", fontName="Serif-Bold", fontSize=20, leading=25, textColor=GREEN, alignment=TA_CENTER, spaceAfter=10)
ST = ParagraphStyle("ST", fontName="Serif-Italic", fontSize=10.5, leading=14, textColor=BROWN, alignment=TA_CENTER)
NOTE = ParagraphStyle("N", fontName="Serif-Italic", fontSize=8.5, leading=11.5, textColor=colors.HexColor("#555555"), alignment=TA_CENTER)

S = []
S += [Spacer(1, 4*cm), Paragraph("Le chemin du Dofus Sylvestre", T),
      Paragraph("Le récit, d'une traite", ST), Spacer(1, 1.5*cm),
      Paragraph("Version courte du livret de lore. Les détails, les sources, les points de vue et ce qui relève des fans "
                "sont dans la version complète.", NOTE), PageBreak()]

chapters = [
("I. Des œufs nés de l'amour", [
"Au commencement, deux forces opposées, le Wakfu et la Stasis, donnent naissance au Krosmoz. Le dragon Prysmaradoth porte "
"Incarnam, où les âmes naissent ; sa sœur Thanatena règne sur Externam, où elles finissent. Entre les deux naissent les dragons, "
"et avec eux une règle singulière : un dragon pond un Dofus lorsqu'il aime. Six de ces œufs, nés de six dragons élémentaires, "
"deviendront les Dofus primordiaux. Ensemble, ils font régner une Harmonie que chaque époque tentera de briser.",
"Le démon Djaul est le premier à y parvenir. Il façonne une ondine qui séduit le dragon Aguabrial et lui vole son Dofus. Le "
"dragon Bolgrot naît de cette ruse, avale les six œufs et ravage le monde jusqu'à ce qu'un paysan, Rykke Errel, le terrasse. "
"Dans son ventre, les sages découvrent les six Dofus. Le secret se perd, puis la quête commence."]),
("II. Six œufs, six histoires", [
"Le héros retrouve les six Dofus un à un, et chacun raconte un drame. L'Émeraude est gardé par le Dark Vlad dans la Forêt "
"Maléfique ; le Pourpre est convoité par un Minotot à la parole double ; le Turquoise se perd dans l'histoire de la sorcière "
"Furye ; l'Ocre est confié à l'alchimiste Otomaï, qui réclame des âmes pour son arche ; l'Ivoire est disputé à la reine des morts "
"et au liche Hyrkul ; l'Ébène, enfin, appartient au dragon noir Grougalorasalar, lié au destin de son fils Crocoburio.",
"Partout, la sorcière Mériana guide le héros. Et partout, une ombre plane : le démon que l'on ne nomme pas, qui semble attendre "
"que les six œufs soient réunis entre les mêmes mains."]),
("III. Le destin et ses fileuses", [
"Réunir quatre Dofus, puis six, attire l'attention des Nordes, les trois fileuses du destin : Lachandi le Fuseau, Atroskulda les "
"Ciseaux et Clothurde la Bobine. Elles veulent que le héros recueille le souffle des six dragons pour raviver le Feu primordial. "
"Elles lui promettent une divinité d'une demi-seconde, suivie de la mort.",
"C'est Rathrosk, petit-fils du Grand Dragon et fils de la Mort, qui l'arrache à ce destin. Il lui propose de mourir pour s'en "
"affranchir, puis lui laisse une chance s'il prouve qu'il peut tenir tête aux Nordes. Le héros les affronte et refuse le rôle "
"qu'on lui a écrit."]),
("IV. Pandala et les dragons d'encre", [
"À Pandala, le héros découvre d'autres œufs : le Domakuro, le Dorigami et le Tacheté, liés aux royaumes d'encre et de papier de "
"Wukin et Wukang et au dragon Imagiro. C'est une leçon sur la mémoire : un dragon peut survivre dans un dessin, et un royaume "
"dans une page."]),
("V. L'Éliocalypse", [
"Puis viennent des anomalies temporelles. Elles annoncent un avenir où quatre Cavaliers, Guerre, Misère, Servitude et "
"Corruption, ont ravagé le monde. Ce sont des peurs devenues des êtres, nées dans le cauchemar d'un dieu mort.",
"Le héros les apaise un à un. Il offre à Guerre une adversaire éternelle : Sigrid, le chevalier de l'Automne, qui avait refusé "
"de se réincarner pour ne pas oublier. Il rend à Misère la paix d'une oasis. Il libère le dragon des rêves, Draconiros, enchaîné "
"sur la Galère de Servitude, et laisse Xélor effacer de la mémoire de ce Cavalier la boîte à douze faces qui lui aurait permis "
"d'asservir les dieux. Avec Rathrosk et le petit dieu Kernuros, il empêche Corruption de s'emparer des grands arbres du monde.",
"Les Cavaliers veulent enfin faire de Thanatena, la Mort, le cinquième d'entre eux. Le héros la convainc de refuser. On ne tue "
"pas une peur : on lui retire ce qui la nourrit.",
"Reste la source de tout : le Cauchemar des Ravageurs, où un chaman possédé, Kabahal, a fait naître un Dofus de la peur plutôt "
"que de l'amour. Guidé par Draconiros, le Mage Ax et la rune d'Harmonie, le héros reprend ce Dofus. Draconiros condamne "
"Helzbeth, la mère des cauchemars, à un sommeil sans rêve, et confie au héros le Dofus né de son propre cauchemar : il devra "
"veiller sur son songe."]),
("VI. Le dieu oublié", [
"Une fois les six Dofus réunis, la question change : qui est celui qui les porte ? La déesse Sacrieur voit en lui la marque "
"de l'enfer ; la part d'ombre du Dark Vlad murmure qu'il pourrait être un démon ; la Mère des Ravageurs le cherche. Puis une voix "
"l'appelle depuis l'océan de poussière, celle d'Allisterine, la voleuse qui avait pris à Misère une étrange relique.",
"En Externam, elle lui révèle ce qu'il a oublié : il est le Dieu mort. La relique volée à Misère était un fragment de lui-même, "
"comme l'os caché dans le coffret qu'on lui avait confié. Les Cavaliers étaient nés de son cauchemar ; le Dofus qu'il a reçu "
"était fait de ses propres peurs. D'autres fragments de son corps attendent quelque part dans le monde.",
"Helzbeth, elle, le savait déjà. Elle l'avait connu il y a très longtemps, et trahi. Bloquée chez les morts, elle voulait "
"désormais partager son corps : son passé contre sa liberté. Draconiros l'a condamnée à un sommeil sans rêve."]),
("VII. La Reine dans l'ambre", [
"Dans la Forêt Maléfique, le dragon Terrakourial garde une prisonnière : la Reine cornue, sœur d'Helzbeth et du seigneur des "
"démons Rushu, réincarnée pour la dernière fois. Il ne se souvient plus pourquoi il l'a enfermée. Il se souvient seulement qu'elle "
"avait mis fin à sa solitude, qu'elle lui avait sauvé la vie quand Crâ et Rathrosk la traquaient, et qu'il l'avait arrêtée au "
"moment où elle allait dévorer le cœur d'une déesse.",
"Quand le Dark Vlad et sa disciple Hell Mina tentent de la libérer, le héros les en empêche. Terrakourial refuse de la relâcher, "
"car elle finirait dans le Néant ; il lui ouvre son rêve à la place. Et il prévient : Médoroziam, son frère, ne pardonnera pas."]),
("VIII. Valonia, l'île maudite", [
"Il y a longtemps, le roi Arthodan de Valonia voulut affranchir son peuple des dieux. Rathrosk, alors la Main Grise, bourreau des "
"Dieux, le réduisit en poussière et maudit l'île : ses morts y erreraient sans jamais atteindre le royaume de sa mère. La lance "
"Heimër brisa Valonia, et de ses éclats naquirent les Forgelances.",
"Le héros y rencontre leurs descendants, la colonie d'Albuera, sa forêt corrompue et un gobelin collectionneur qui garde, sans le "
"savoir, une simple pomme de pin : le Dom de Pin. Ce réceptacle éteint est la forme endormie d'un Dofus."]),
("IX. Le Protecteur des forêts", [
"Tout commence par un enfant perdu, Simple, ramené au peuple sadida. Puis les champs pourrissent et les paysans se changent en "
"Abraknydes. Le coupable est Silvosse, le Protecteur des forêts, gagné par la Corruption : pour lui, ce sont les Douziens qui "
"menacent la nature. Quand Simple lui reproche de sacrifier les plantes, Silvosse le tue.",
"Le héros ne tue pas Silvosse : il le soigne. Dans la Sylve céleste, le jardin d'Eniripsa et de Sadida, le Dom de Pin se réveille "
"en Dofus Verdoyant, puis en Dofus Sylvestre. Silvosse est guéri, et un petit pin pousse à "
"Albuera."]),
("X. Ce qui reste", [
"Le Dofus Sylvestre achève un fil commencé avec les premiers dragons : un œuf né de l'amour, perdu, éteint, puis rallumé par la "
"guérison plutôt que par la force. Rathrosk, le bourreau devenu protecteur, a retrouvé Aure, le phénix qu'il avait ramené à la "
"vie ; des siècles plus tard, il restaurera le Grand Arbre « avec son amie ». Et le héros sait désormais qu'il n'est pas "
"un simple mortel. Terrakourial rêve aux côtés de la Reine qu'il a enfermée. Les Cavaliers sont apaisés, pas vaincus.",
"Et l'histoire continue ailleurs. Des siècles plus tard, Ogrest réunira les six Dofus et noiera le monde ; puis l'Éliocalypse "
"frappera vraiment, et il ne restera que des îles. "]),
]
for title, paras in chapters:
    S.append(Paragraph(title, H))
    for t in paras:
        S.append(Paragraph(t, BODY))
    S.append(Spacer(1, 6))

def deco(c, d):
    c.saveState(); c.setStrokeColor(GOLD); c.setLineWidth(0.5)
    c.line(1.5*cm, 1.2*cm, A5[0]-1.5*cm, 1.2*cm)
    c.setFont("Serif-Italic", 7.5); c.setFillColor(colors.HexColor("#777777"))
    c.drawCentredString(A5[0]/2, 0.8*cm, f"Le chemin du Dofus Sylvestre, le récit — {d.page}")
    c.restoreState()

out = "/home/claude/build/Dofus_Sylvestre_le_recit_court.pdf"
SimpleDocTemplate(out, pagesize=A5, leftMargin=1.6*cm, rightMargin=1.6*cm, topMargin=1.5*cm, bottomMargin=1.6*cm,
                  title="Le chemin du Dofus Sylvestre — le récit", author="Claude").build(S, onFirstPage=lambda c, d: None, onLaterPages=deco)
print("OK", out)
