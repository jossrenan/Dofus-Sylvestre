import subprocess, re, sys
pdf="Dofus_Sylvestre_le_lore.pdf"
n=int(re.search(r"Pages:\s+(\d+)",subprocess.run(["pdfinfo",pdf],capture_output=True,text=True).stdout).group(1))
pages={}
for i in range(1,n+1):
    t=subprocess.run(["pdftotext","-f",str(i),"-l",str(i),"-layout",pdf,"-"],capture_output=True,text=True).stdout
    pages[i]=re.sub(r"-\n\s*","",t).replace("\n"," ")
canon=[i for i in pages if "Canon et sources de fans" in pages[i]][-1]
names=["Aguabrial","Aerafal","Albuera","Allisterine","Arthodan","Atroskulda","Aure","Barda Yaga","Belladone","Bolgrot","Clothurde","Crâ",
"Dardondakal","Dark Vlad","Djaul","Draconiros","Écho","Eniripsa","Enutrof","Externam","Forgelance","Gein","Goultard","Grand Dragon","Guerre",
"Helzbeth","Hell Mina","Hyrkul","Ignemikhal","Imagiro","Kalisthe","Katar","Lachandi","Magni","Maisial","Martalo","Médoroziam","Mériana",
"Misère","Nordes","Ogrest","Osamodas","Otomaï","Pandora","Prysmaradoth","Rathrosk","Reine cornue","Rimanda","Rubilax","Rushu","Rykke Errel",
"Sadida","Septange","Servitude","Sigrid","Silvosse","Simple","Sram","Terrakourial","Thanatena","Valkyr","Valonia","Volkaragnar","Mage Ax","Maître Corbac","Incarnam","Spiritia","Kabahal","Entropix","Allisterine","Ouronigride","Hélioboros","Dieu mort","Senga Egrab","Akeranzu","Allisteria","Fallanster","Bakujikera","Kro'Li","Kernuros","Otomaï","Hell Mina","Néant","Mazaithe","Xélor","Corruption","Grougalorasalar"]
names=list(dict.fromkeys(names)); rows=[]
for nm in sorted(names,key=lambda x:x.lower().replace("é","e").replace("â","a")):
    ps=[i for i in range(2,canon) if re.search(r"(?<!\w)"+re.escape(nm),pages[i])]
    if ps: rows.append((nm,", ".join(map(str,ps))))
print(canon,len(rows),file=sys.stderr)
s=open("make_lore.py").read()
s=re.sub(r"INDEX_ROWS = .*\n","INDEX_ROWS = "+repr(rows)+"\n",s)
open("make_lore.py","w").write(s)
