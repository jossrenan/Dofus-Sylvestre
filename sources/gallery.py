import re
s=open("make_lore.py").read()
a=s.index('S.append(P("XXXIII. Galerie des personnages", PART))')
b=s.index('], [3.8*cm, 5.6*cm, 7.6*cm]))',a)
seg=s[a:b]
extra='''    ["Terrakourial", "Dragon de la Terre, créateur de l'Ocre", "Scelle la Reine cornue dans l'ambre ; lui ouvre son rêve"],
    ["Reine cornue", "Démone primordiale, sœur de Rushu et d'Helzbeth", "Scellée sous le tumulus de la Forêt Maléfique"],
    ["Aure", "Phénix, guide des âmes", "Nomme Rathrosk ; renaît grâce à l'Argenté Scintillant"],
    ["Goultard", "Demi-dieu, fils de Iop", "Possédé par Médoroziam, devient le Dark Vlad"],
    ["Médoroziam", "Démon primordial, frère de Rushu", "Habite le Dark Vlad ; frère de la Reine cornue"],
    ["Rushu", "Seigneur des démons", "Tue sa fratrie ; ajoute le mois de Djaul"],
    ["Prysmaradoth", "Dragon arc-en-ciel portant Incarnam", "Ses écailles forment le talisman contre le Dark Vlad"],
    ["Sigrid d'Astirite", "Le chevalier de l'Automne", "Reste combattre Guerre"],
    ["Allisterine", "Membre du conseil du Dernier Espoir", "Vole la relique à Misère ; révèle au héros qu'il est le Dieu mort"],
    ["Entropix", "Chronomorphe né d'un paradoxe", "Combat aux côtés du héros, puis doit disparaître"],
    ["Mage Ax", "Alchimiste d'Astrub", "Conduit le héros à l'Arbre des vagabonds"],
    ["Maître Corbac", "Ancien Trépasseur", "Auteur de l'Opuscule ; remet le Glas pour appeler Thanatena"],
    ["Kernuros", "Petit dieu du Renouveau", "Scelle l'Arbre de mort en se sacrifiant"],
'''
seg=seg+extra
# chapter texts
blocks=re.split(r'(?m)^# ---------------- ', s)
chtext={}
for bl in blocks:
    m=re.search(r'P\("([IVXL]+)\. [^"]+", PART\)', bl)
    if m and m.group(1) not in ("XXXIII","XXXV","XXXVI","XXXVII","XXXIV","XL"):
        chtext[m.group(1)]=bl
order=[]
for bl in blocks:
    m=re.search(r'P\("([IVXL]+)\. [^"]+", PART\)', bl)
    if m: order.append(m.group(1))
def chs(name):
    keys=[k.strip() for k in re.split(r", | / | et ", name) if k.strip()]
    keys=[k.replace("Sigrid d'Astirite","Sigrid") for k in keys]
    res=[r for r in order if r in chtext and any(re.search(r'(?<!\w)'+re.escape(k), chtext[r]) for k in keys)]
    return ", ".join(res[:9])+(" …" if len(res)>9 else "")
rows=re.findall(r'    \["([^"]+)", "([^"]*)", "([^"]*)"\],', seg)
out=['    ["Personnage", "Qui il est", "Rôle dans l\'histoire", "Chapitres"],']
for n,q,r in rows[1:]:
    out.append('    [%r, %r, %r, %r],' % (n,q,r,chs(n)))
newseg='S.append(P("XXXIII. Galerie des personnages", PART))\nS.append(P("La dernière colonne renvoie aux chapitres où le personnage apparaît : c\'est la fiche à suivre pour retrouver toute son histoire.", NOTE))\nS.append(tbl([\n'+"\n".join(out)+"\n"
s=s[:a]+newseg+'], [3.2*cm, 4.4*cm, 5.6*cm, 3.8*cm]))'+s[b+len('], [3.8*cm, 5.6*cm, 7.6*cm]))'):]
open("make_lore.py","w").write(s)
print(len(rows))
