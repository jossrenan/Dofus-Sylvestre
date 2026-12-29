// Prononciation des voix du site (page des voix et lecture du lore) : l'outil qui découpe le texte en sons
// lit certains mots à l'anglaise (« dos » comme DOS, Prysmaradoth, Wabbit…) ; ils sont réécrits ici pour être dits en français.
// Liste tirée des mots du lore et des répliques du jeu (~45 000 mots passés à l'outil), chaque réécriture vérifiée
// (plus aucun son anglais). Mots étirés pour l'effet (« prootéger ») ramenés à leur forme (« protéger »).
(function () {
  const MOTS = {"Uk'Not'Allag": "Ouk-Notte-Allag", "Hell": "Hèl", "Hess": "Hèss", "Erf": "Erfe", "erf": "erfe", "Akess": "Akèss", "Alea": "Aléa", "BONK": "BONNQUE", "bonk": "bonnque", "Briefing": "Brifinngue", "Bwormage": "Bouormage", "bworkasse": "bouorkasse", "Ding": "Dinng", "ding": "dinng", "Dremoan": "Drémoane", "Groor": "Grôr", "Gurk": "Gurque", "Kondratiev": "Kondratiève", "MROOARR": "MROUAR", "Maow": "Maou", "maow": "maou", "Niark": "Gniarque", "Number": "Neumbeur", "Ooo": "Ôh", "Ow": "Aou", "Pawfait": "Pôfait", "Snrifl": "Snrifle", "Thierry": "Tiéri", "WUF": "OUF", "wuf": "ouf", "Wanchiao": "Ouanntchiao", "Whooaauuu": "Ouhoaou", "Wohaaa": "Ouoha", "Youloud": "Youloude", "Yrehn": "Yrène", "amboat": "ambôte", "bambouske": "bambousque", "breed": "brid", "coud": "cou", "draegnerys": "draégnérisse", "kaonucleair": "kaonucléère", "moort": "mort", "pioustone": "pioustonne", "reel": "réel", "scott": "squotte", "sroness": "sronesse", "Tofu": "Tofou", "Tofus": "Tofous", "tofu": "tofou", "tofus": "tofous", "Tofulailler": "Tofoulailler", "Tofumanchou": "Tofoumanchou", "tofumanchou": "tofoumanchou", "tofubine": "tofoubine", "tofubines": "tofoubines", "Tofuldebeu": "Tofouldebeu", "Batofu": "Batofou", "Nascherite": "Nachérite", "Elconom": "Elkonomme", "Cogita": "Koguita", "Atroskulda": "Atroskoulda", "Harusame": "Harousamé", "Tanukang": "Tanoukang", "Tanuki": "Tanouki", "Tanukis": "Tanoukis", "Tanu": "Tanou", "Ginju": "Guinnjou", "Kian": "Kiane", "Zhi": "Dji", "Jei": "Djeï", "Helioboros": "Hélioboross", "Daemonica": "Démonica", "Kallishindri": "Kalichinndri", "Sheran": "Chéran", "Démoloch": "Démolok", "Démolochs": "Démolok", "Verak": "Vérak", "Tikoltenak": "Tikolténak", "Bruce": "Brousse", "Eidnas": "Eïdnasse", "Inkola": "Innkola", "Shukrute": "Choukroute", "Gisgoul": "Guisgoul", "Lagoon": "Lagoune", "Nurarihyon": "Nourari-yon", "Zuhul": "Zouhoul", "Ninartu": "Ninartou", "Usumgallu": "Oussoumgallou", "tantu": "tantou", "sarrum": "sarroum", "Utu": "Outou", "Ninma": "Ninnma", "Ignemikhal": "Iguenémikal", "Melkewel": "Melkéwel", "Heimër": "Aillemeur", "Muspel": "Meuspel", "Sigel": "Siguel", "Ginth": "Guinnte", "Nihile": "Ni-yile", "DuCiel": "Duciel", "Forgesang": "Forge sang", "Orukam": "Oroukam", "Imagirorukam": "Imagiroroukam", "Domakuro": "Domakouro", "Tofugawa": "Tofougawa", "Ekazumi": "Ékazoumi", "Tsuneyoshi": "Tsounéyoshi", "Dayatsu": "Daïatsou", "Many": "Mani", "Algathe": "Algate", "Lesurviven": "Léssurvivan", "Mashwar": "Machouar", "Zena": "Zéna", "Lenald": "Lénald", "Lenalds": "Lénalds", "Menalt": "Ménalt", "Allisterine": "Allistérine", "Qu'Tan": "Koutan", "Wukin": "Woukine", "Oukine": "Woukine", "Amayiro": "Ama-yiro", "Daimya": "Daïmya", "Bolgrot": "Bolgrotte", "Ayuto": "A-youto", "Gidrud": "Guidrud", "Jormun": "Jormoune", "Edfrit": "Edfritte", "Kyper": "Kypère", "Favarez": "Favarèz", "Grut": "Grutte", "Grüt": "Grutte", "Gesser": "Gessère", "Brutas": "Brutass", "Ruevas": "Ruevass", "Léodas": "Léodass", "Talas": "Talass", "Jember": "Jembère", "Shun": "Choune", "Narber": "Narbère", "Sylfaen": "Sylfaène", "Inquizit": "Inquizitte", "Keuter": "Keutère", "Clynt": "Klinnte", "Eramas": "Eramass", "Métarias": "Métariass", "Milidès": "Milidèss", "Shushu": "Chouchou", "Shushus": "Chouchous", "Qiu": "Tchiou", "Khelebragon": "Kélébragon", "Tynril": "Tinnril", "Lokhaan": "Lokhane", "Capsaaloocke": "Capsalock", "Tinctorias": "Tinctoriass", "Hogias": "Hogiass", "Kimbo": "Kimmbo", "krokilles": "krokiles", "Krokilles": "Krokiles", "Nosilla": "Nozila", "Fhenris": "Fénriss", "Gein": "Gayne", "Gholein": "Golayne", "Astrub": "Astrube", "Nimbos": "Nimboss", "Srambad": "Sram-bad", "Srambadiens": "Sram-badiens", "Rushu": "Rouchou", "Aguabrial": "Agouabrial", "Allister": "Alistère", "Kerubim": "Kérubim", "Kerubims": "Kérubims", "Gargandyas": "Gargandiass", "Groocse": "Groukse", "Gwoocse": "Gwoukse", "Porcos": "Porcoss", "Gobanos": "Gobanoss", "Sinistros": "Sinistross", "Lyéros": "Lyéross", "Iyéros": "Iyéross", "Lorkos": "Lorkoss", "Falistos": "Falistoss", "Onékros": "Onékross", "Hulos": "Huloss", "Ezimuos": "Ezimuoss", "Bléros": "Bléro", "Rinos": "Rinoss", "Nikos": "Nikoss", "Mahandos": "Mahandoss", "Binos": "Binoss", "Ganos": "Ganoss", "Olos": "Oloss", "Mycos": "Mycoss", "Sparos": "Spaross", "Tivelos": "Tivelo", "Destinos": "Destinoss", "Ouatnos": "Ouatnoss", "Ouroboulos": "Ourobouloss", "Snifalos": "Snifaloss", "Muldos": "Muldo", "Marthos": "Marthoss", "Saharach": "Saharache", "qu'les": "klé", "ch'est": "ché", "Ch'est": "Ché", "ch'en": "chan", "tell'ment": "tèlman", "ct'heure": "steure", "C't'un": "stun", "c't'un": "stun", "Sang'Tin'Hell": "Sangtinèle", "ye": "yeu", "Ye": "Yeu", "K'Norr'Ys": "Knorice", "Ylk'Enny": "Ilkéni", "Met'Haches": "Mètaches", "Bworks": "Bouorques", "Nowel": "Noël", "Bwork": "Bouorque", "bwork": "bouorque", "Trooll": "Troul", "Danathor": "Danator", "Bwörk": "Bouorque", "Pelsantery": "Pelsanteri", "bworks": "bouorques", "Ush": "Ouche", "Aisling": "Aislinge", "Larry": "Lari", "Krûnsh": "Kroûnche", "trooll": "troul", "notle": "notre", "boufbowl": "boufboule", "Bworker": "Bouorqueur", "boufmouths": "boufmousses", "boufmouth": "boufmousse", "Shushess": "Chuchesse", "wiki": "ouiki", "Galesh": "Galèche", "Marlyze": "Marlise", "Bworknroll": "Bouorquenrol", "Brokke": "Broque", "William": "Ouiliam", "Sebsokk": "Sebsok", "Kroketh": "Kroket", "Jabeurwookie": "Jabeurouki", "Dike": "Dique", "troolls": "troul", "Walter": "Oualtère", "Tyzerion": "Tizèrïôn", "Oneuil": "Onneuil", "Kankreblath": "Kankreblatte", "Dethoama": "Detoama", "Aisk": "Aisque", "wikis": "ouikis", "wabbit": "ouabbit", "ring": "ringe", "luth": "lute", "alows": "alôw", "Zoth": "Zotte", "Willy": "Ouili", "Wasaru": "Ouazarou", "Wanakotoba": "Ouanakotoba", "Sekismeth": "Sekismette", "Magikow": "Magikoou", "Herdegrize": "Herdegrise", "Gladiatrool": "Gladiatroul", "Bworkette": "Bouorquette", "waddicts": "ouaddicts", "trool": "trol", "stress": "stresse", "planning": "planingue", "filtounga": "filtoun-ga", "boomerang": "boumerangue", "Zoths": "Zottes", "Wood": "Woude", "Wish": "Ouiche", "Will": "Ouile", "Tiny": "Tini", "Theomak": "Teomak", "Sirea": "Siréa", "Pinke": "Pinque", "Mystigrize": "Mistigrise", "Kull": "Kul", "Gridoo": "Gridou", "Fafred": "Fafrède", "Erty": "Erti", "Brikke": "Brique", "wappowt": "ouappôw", "wamens": "ouamens", "wabbits": "ouabbits", "tewwe": "tèwe", "steak": "stèque", "poubell": "poubel", "poorbz": "porbz", "multygely": "multigeli", "gratrooll": "gratroul", "curry": "curri", "Waddicts": "Ouaddicts", "Toxoliath": "Toxoliatte", "Tholank": "Tolanque", "Sings": "Singse", "Silverbwork": "Silverbouorque", "Seyroth": "Seyrotte", "Montrakwartz": "Montrakouartz", "Killson": "Killsone", "Icleen": "Iclin", "Guidys": "Guidis", "Girle": "Gueurle", "Boufbowl": "Boufboule", "Assieds-toi": "Assié-toi", "Anulideven": "Anulidévène", "wechewches": "ouechèwches", "wazhi": "ouazhi", "wapin": "ouapin", "trools": "trols", "string": "stringue", "sied": "siede", "kalisthe": "kaliste", "déémoons": "démons", "cake": "kèque", "bounga": "boun-ga", "Wogew": "Ouogeou", "Wilscot": "Ouilscot", "Tress": "Tresse", "Rexpress": "Rexpresse", "Pandawayang": "Pandaouayang", "Mort-au-Kwoan": "Mort-au-Kouoane", "Misdup": "Misdupe", "Manoush": "Manouch", "Malléfisk": "Malléfisque", "Maelstrooll": "Maelstroul", "Lavy": "Lavi", "Embruns": "Embrun", "Bobby": "Bobi", "Bipup": "Bipupe", "Bill": "Bil", "Annbonny": "Annbonni", "Alows": "Alôw", "évitew": "évité", "étudiew": "étudié", "wamassée": "ouamassée", "votle": "votre", "utilisew": "utilisé", "sewvice": "sèwvice", "read": "ride", "puzzle": "peuzeule", "pawchemins": "pâwchemins", "papy": "papi", "molosks": "molosque", "mewci": "mèwci", "look": "louk", "jury": "juri", "insipidité": "insi-pidité", "insipide": "insi-pide", "cowps": "côw", "coorreespoond": "correspond", "briefing": "briefinge", "boomerangs": "boumerangues", "bling": "blinge", "assieds-toi": "assié-toi", "assied": "assié", "apothicaires": "apoticaires", "allew": "allé", "Wujinsha": "Ouujincha", "Wapin": "Ouapin", "Wanglong": "Ouanglong", "Walterbychop": "Oualterbichop", "Sterding": "Sterdinge", "Seth": "Sète", "Rikoo": "Rikou", "Power": "Paoueur", "Porkzebuth": "Porkzébutte", "Osh": "Och", "Oooh": "Oh", "Nufrank": "Nufranque", "Ling": "Linge", "Kaoly": "Kaoli", "Ikoan": "Ikoane", "Gratrooll": "Gratroul", "Flouky": "Flouki", "Cybworks": "Cibouorques", "Bworkestre": "Bouorkestre", "Bworkcelhaine": "Bouorkcelhaine", "Boufmouths": "Boufmousses", "wosée": "ouosée", "wiwe": "ouiou", "wendwe": "ouendwe", "wapins": "ouapins", "wanchiaos": "ouanchiaos", "waddict": "ouaddict", "vécut": "vécute", "viewges": "vieouges", "twavaillew": "touavaillé", "twansfowmew": "twansfowmé", "travazlbz": "travazlbze", "tombew": "tombé", "tabassew": "tabassé", "suppowtew": "suppowté", "stotuettes": "stotwettes", "steaks": "stèques", "soutewwains": "soutèwains", "smilomouths": "smi-lomousses", "seentinelles": "sentinelles", "sauvew": "sauvé", "rozberk": "rozberque", "return": "returne", "reespeectent": "respectent", "pâtissiew": "pâtissieou", "pwépawew": "pwépawé", "pwouerk": "pououerque", "pworks": "pouorques", "prootocoole": "protocole", "pluch": "plouch", "pawtiw": "pâwti", "pawticipé": "pâwticipé", "ow": "ôw", "meentiir": "mentir", "maltwaitew": "maltwaité", "léthargie": "létargie", "kuntekston": "kuntekstôn", "jouew": "joué", "in-extremis": "ine-extrémisse", "imposew": "imposé", "imaginew": "imaginé", "hot-dog": "otte-dogue", "gwave": "gouave", "gronk": "gronque", "grill": "gril", "gowelans": "goouelans", "gniark": "gniarque", "game": "guéme", "fowt": "fôw", "explowew": "explowé", "embruns": "embrun", "dzing": "dzinge", "design": "dizaïne", "cuisinew": "cuisiné", "crowneille": "croouneille", "commencew": "commencé", "chwourkanistroufblisk": "chouourkanistroufblisque", "bworkettes": "bouorquettes", "bworkball": "bouorquebal", "brââkmaarieen": "brâkmarien", "bouftonmouths": "bouftonmousses", "bistrooll": "bistroul", "bathyscaphes": "batiscafes", "attwapew": "attwapé", "athanor": "atanor", "amusew": "amusé", "Wow": "Waou", "Wos": "Ouos", "Woah": "Woa", "Willfrey": "Ouilfrey", "Wich": "Ouich", "Wayonnant": "Ouayonnant", "Waldo": "Oualdo", "Vonbartroth": "Vonbartrotte", "Vewybad": "Veouybad", "Valling": "Vallinge", "Troolligarks": "Troulligarque", "Tramsandy": "Tramsandi", "Thoof": "Touf", "Rykke-Errel": "Ricke-Errel", "Riorraw": "Riorraou", "Porkzebuths": "Porkzébuttes", "Othnas": "Otnas", "Nordoth": "Nordotte", "Nith": "Nitte", "Nealin": "Néalin", "Médibworks": "Médibouorques", "Molly": "Moli", "Maxy": "Maxi", "Lired": "Lirède", "Lerty": "Lerti", "Lelievwe": "Lelïevoue", "Krow": "Kroou", "Kroobes": "Kroubes", "Kootol": "Koutol", "Kalfath": "Kalfatte", "Kady": "Kadi", "Jun": "June", "Jonathan": "Jonatan", "Gâtrooll": "Gâtroul", "Gâtrool": "Gâtroul", "Grothor": "Grotor", "Gregory": "Grégori", "Gnaughra": "Gnora", "Filtounga": "Filtoun-ga", "Elmouth": "Elmousse", "Drawde": "Draoude", "Diabworktik": "Diabouorktik", "Chiwhan": "Chiouhan", "Chemdilth": "Chemdilt", "Charlize": "Charlise", "Bworkemada": "Bouorkemada", "Bworkdrift": "Bouorkdrift", "Bworkcine": "Bouorkcine", "Bworkball": "Bouorquebal", "Bushitake": "Buchitaque", "Buldalazred": "Buldalazrède", "Brank": "Branque", "Boufmouth": "Boufmousse", "Bouflouth": "Boufloutte", "Boll": "Bol", "Bitolder": "Bitoldère", "Billy": "Bili", "Bicelk": "Bicelque", "Berk": "Berque", "Amy": "Émi", "Abely": "Abeli", "êêtees": "êtes", "éétuudiieer": "étudier", "étwangew": "étwangé", "éduquew": "éduqué", "écumouth": "écumousse", "échappew": "échappé", "éceerveléés": "écervelés", "Ôbelcork": "Ôbelcorque", "wévélées": "ouévélées", "wépwimandes": "ouépouimandes", "wépandwe": "ouépandwe", "wégulièwement": "ouégulièwement", "wégiment": "ouégiment", "wéfugiés": "ouéfugiés", "wécupéwé": "ouécupéwé", "wushus": "ouuchus", "wuhiski": "ouuhiski", "worlds": "ouorldse", "woche": "ouoche", "wisques": "ouisques", "wisque": "ouisque", "window": "ouindo", "wevigowant": "ouevigoouant", "wetwouvés": "ouetououvés", "wetwouvé": "ouetououvé", "wetouwnew": "ouetou-wné", "weteniw": "oueteni", "wesponsabilité": "ouesponsabilité", "wepéwew": "ouepéwé", "wepwésentent": "ouepouésentent", "wepwésentant": "ouepouésentant", "wencontwé": "ouencontwé", "wencontwew": "ouencontwé", "wempliw": "ouempliw", "wemettwe": "oûemettwe", "wembouwsé": "ouembouwsé", "welative": "ouelative", "wattwapew": "wattwapé", "wassasié": "ouassasié", "wappowts": "ouappoouts", "wappowtew": "ouappowté", "wappowtes": "ouappowtes", "wappelew": "ouappelé", "wapishikami": "ouapichikami", "wapetissew": "ouapetisseou", "wapelle": "ouapelle", "want": "ouant", "wanchiao": "ouanchiao", "wamènes": "ouamènes", "wamen": "ouamen", "waison": "ouaison", "voyagew": "voyagé", "vouuleez": "voulez", "vootree": "votre", "vitesh": "vitech", "visitesh": "visitech", "twavailleuws": "touavailleuws", "twavail": "touavail", "troud": "troude", "troolera": "trolera", "touwnew": "tou-wné", "toujoursh": "toujourch", "tootale": "totale", "toorturée": "torturée", "toish": "toich", "tlavelsons": "travelssons", "title": "titeule", "tircsnarter": "tircsnartère", "thunes": "tunnes", "thewmiques": "teoumiques", "tewwible": "tèwible", "tewmine": "tèwmine", "tapew": "tapé", "strings": "stringue", "stotuette": "stotwette", "stabilizer": "stabilizèr", "sowt": "sôw", "smilomouth": "smi-lomousse", "shushettes": "chuchettes", "sewviw": "sèwvi", "sewvices": "sèwvices", "sewons": "seouons", "sewingue": "seouingue", "sewait": "seouait", "sewais": "seouais", "serveush": "serveuch", "seentiineelles": "sentinelles", "secouew": "secoué", "rôtish": "rôtich", "réécoommpeenseer": "récommpenser", "réseerves": "réserves", "round": "rou-nde", "rollback": "rollbak", "roll": "rol", "ribsh": "ribch", "reevoois": "revois", "reeveeneez": "revenez", "reeste": "reste", "reespeectueeuux": "respectueux", "ranyé": "ranié", "quittew": "quitté", "pwélevew": "pwélevé", "pwomenew": "pwomené", "pwogwessew": "pwogwessé", "punch": "ponche", "pudding": "puddinge", "prééeseent": "présent", "prootéger": "protéger", "proopooser": "proposer", "pratiker": "pratiké", "powt": "pôw", "pouuveez": "pouvez", "pourriesh": "pourriech", "pourrieez": "pourriez", "plétendle": "prétendre", "plainesh": "plainech", "piètle": "piètre", "pewsonne": "pèwsonne", "pereat": "péréatte", "peetiit": "petit", "payersh": "payerch", "pawticuliew": "pâwticulié", "pawticipew": "pâwticipé", "pawtagé": "pâwtagé", "pawtagew": "pâwtagé", "pawfaitement": "pâwfaitement", "partoush": "partouch", "pardish": "pardich", "owné": "oouné", "owichow": "ôwichôw", "owganisew": "owganisé", "open": "opène", "one-shot": "onè-chôt", "officiew": "officié", "occupew": "occupé", "occupersh": "occuperch", "obsewvew": "obsèwvé", "null": "nul", "nowelistes": "noouelistes", "noush": "nouch", "notew": "noté", "noorrzrbz": "norrzrbz", "nomoon": "nomon", "naviguew": "navigué", "nathoth": "natotte", "méthane": "métane", "mroarr": "mroarre", "mroargrr": "mroargrre", "mraow": "mraoou", "mowts": "moouts", "mowds": "moouds", "moorts": "morts", "monawque": "monâwque", "molosk": "molosque", "moindle": "moindleu", "moarrgr": "moarrgre", "mercirk": "mercirque", "mawmonne": "mâwmonne", "mangew": "mangé", "mamie-sitting": "mamie-sittinge", "majow": "majôw", "maitwisew": "maitouiseou", "maintenantsh": "maintenantch", "mail": "maile", "léthargique": "létargique", "luths": "lutes", "lows": "lôws", "lejoindle": "lejoindleu", "karabworké": "karabouorké", "justiciew": "justicié", "jawdinew": "jaoudineou", "jawdin": "jâwdin", "is": "ise", "invewse": "invèwse", "innooceents": "innocents", "inculquew": "inculqueou", "ideentiifieer": "identifier", "icish": "icich", "icirk": "icirque", "héwitiews": "héwitiés", "hot": "hote", "high": "haï", "hewmite": "heoumite", "hawmonieuses": "haoumonieuses", "hawmonie": "hâwmonie", "gâtrooll": "gâtroul", "gâtrool": "gâtrol", "gwignotew": "gwignoté", "gwavé": "gouavé", "gwaissew": "gwaissé", "gumizes": "gumizès", "guewwe": "guèwe", "groarr": "groarre", "groar": "groare", "grash": "grach", "grargh": "grargue", "gowelan": "goouelan", "gladiatrool": "gladiatrol", "gathep": "gatep", "fun": "fune", "fraancheemeent": "franchement", "fouwniw": "fou-wni", "forye": "forie", "football": "foutbal", "fold": "folde", "fixew": "fixé", "fiicheez": "fichez", "fight": "faïte", "fewtile": "fèwtile", "fewmenté": "fèwmenté", "feeraai": "ferai", "fabwiquew": "fabwiqué", "explosew": "explosé", "essayew": "essayé", "espliker": "espliké", "engagew": "engagé", "empwuntew": "empwunté", "emprunts": "emprunt", "employew": "employé", "eextra-large": "extra-large", "eeux": "eux", "ecumouths": "ecumousses", "dééteeste": "déteste", "dévowew": "dévowé", "dévootion": "dévotion", "dévooreurs": "dévoreurs", "désoldle": "désoldleu", "dénichew": "déniché", "démawwew": "démawé", "démawche": "démâwche", "délogew": "délogé", "défiew": "défié", "découvewte": "découvèwte", "découvewt": "découvèwt", "décodew": "décodeou", "déchiffwew": "déchiffwé", "doud": "doude", "doossieers": "dossiers", "donnew": "donné", "diispooseer": "disposer", "dessewts": "desseouts", "demoisellesh": "demoisellech", "demandew": "demandé", "dehows": "dehôws", "célébwew": "célébwé", "cybworks": "cibouorque", "cybwork": "cibouorque", "cwoquew": "cwoqué", "crunch": "kreunche", "croish": "croich", "couchew": "couché", "copinesh": "copinech", "continuew": "continué", "conduish": "conduich", "combattle": "combatteule", "coach": "coâch", "cloolooth": "clouloutte", "chosh": "choch", "chooses": "choses", "chewches": "chèwches", "chauffew": "chauffé", "chapewonnew": "chapeouonneou", "cawweau": "caweau", "cawnassièwe": "caounassièoue", "cavalantesh": "cavalantech", "camping": "campinge", "cakes": "kèques", "bworkounette": "bouorkounette", "bworkoniaise": "bouorkoniaise", "bworkognaise": "bouorkognaise", "bworkette": "bouorkette", "bworker": "bouorké", "bwave": "bouave", "bwariok": "bouariok", "bunker": "bounkère", "bruns": "brun", "brizera": "brisera", "boys": "boyse", "bouftonmouth": "bouftonmousse", "boucliew": "bouclié", "bouchews": "bouchés", "book": "bok", "bizawwes": "bizawes", "bizawwement": "bizawement", "bipède": "bipaide", "bied": "biede", "bcboepoof": "bcboepof", "barbecuesh": "barbecuech", "badabing": "badabinge", "awwivé": "awivé", "awwivew": "awivé", "awwivent": "awivent", "awwivait": "awivait", "awtistique": "âwtistique", "awdoise": "âwdoise", "awchipel": "âwchipel", "awchevêque": "âwchevêque", "awbwes": "âwbwes", "aujould": "aujoulde", "attaquew": "attaqué", "attaker": "attaké", "atroocement": "atrocement", "assuwew": "assuwé", "archishushess": "archichuchesse", "appowtew": "appowté", "apothicaire": "apoticaire", "ancieens": "anciens", "aloors": "alors", "ajoutew": "ajouté", "aimesh": "aimech", "aidew": "aidé", "affroont": "affront", "abusew": "abusé", "Zothoth": "Zototte", "Ylk": "Ilque", "Wukirigi": "Woukirigi", "Wolvero": "Ouolvero", "Wokènrôl": "Ouokènrôl", "With": "Ouit", "Wiss": "Ouiss", "Winette": "Ouinette", "Windsor": "Ouindsor", "Wil": "Ouile", "Wikipédia": "Ouiki-pédia", "Wid": "Ouid", "Whoah": "Ouhoâh", "Weeslay": "Ouislay", "Warko": "Ouarko", "Waltewbychop": "Oualteoubichop", "Waldos": "Oualdos", "Troollback": "Troullbak", "Travazlbz": "Travazlbze", "Toby": "Tobi", "Toabz": "Toabze", "Tink": "Tinque", "Timeo": "Timéo", "Timeline": "Taïmlaïne", "Thelma": "Telma", "THO": "THO", "Susbewl": "Susbeoul", "Stonthur": "Stontur", "Stone": "Stône", "Snirk": "Snirque", "Smilomouth": "Smi-lomousse", "Simgood": "Simgoud", "Shushub-Niggrath": "Chuchub-Niggratte", "Shupinette": "Chupinette", "Shokkoth": "Chokotte", "Shinotake": "Chinotaque", "Shea": "Chéa", "Sfkothg": "Sfkotg", "Sered": "Sérède", "Seith": "Seitte", "Scott": "Scôtt", "Scmiill": "Scmiil", "Ruth": "Rut", "Rooh": "Rouh", "Robill": "Robil", "Rhoo": "Rhou", "Pétank": "Pétanque", "Puiske": "Puisque", "Pourquoish": "Pourquoich", "Poubell": "Poubel", "Poorbz": "Pourbz", "Planday": "Plandai", "Pike": "Pique", "Piggy": "Piggi", "Percy": "Perci", "Pake": "Paque", "Ougaould": "Ougaoulde", "Otho": "Oto", "Open": "Opène", "Ooktapoodas": "Oktapodass", "Olgoths": "Olgots", "Notle": "Noteule", "Noazeth": "Noazet", "Mégabwork": "Mégabouorque", "Médibwork": "Médibouorque", "Mystheur": "Misteur", "Munchter": "Meunchteur", "Multygely": "Multigeli", "Mtynwrgbtn": "Mtinourgbtn", "Mory": "Mori", "Montle-la": "Monteule-la", "Mology": "Mologi", "Moew": "Moeou", "Miaw": "Miaou", "Miaow": "Miaoou", "Mewci": "Mèwci", "Meow": "Meoou", "Meercii": "Merci", "Lévy": "Lévi", "Lysargh": "Lisargue", "Lows": "Lôws", "Lothar": "Lotar", "Loth": "Lotte", "Liymenske": "Liymensque", "Layke": "Layque", "Kwoan": "Kouoane", "Kwaker": "Kouakère", "Krike": "Krique", "Krazybwork": "Krazibouorque", "Kraken": "Krakène", "Kizoth": "Kizotte", "Kirke": "Kirque", "Kibrill": "Kibril", "Kathy": "Kati", "Johny": "Djoni", "John": "Djone", "Jhess": "Jhesse", "Jerry": "Jerri", "Jamy": "Jami", "Jake": "Jaque", "Issering": "Isseringe", "Irk": "Irque", "Ingloorioom": "Ingloriom", "Ingball": "Ingbal", "Howard": "Hoouard", "Holash": "Holach", "His": "Hise", "Heuway": "Heuouay", "Hegreth": "Hegrette", "Harrys": "Harris", "Gromoth": "Gromotte", "Groliath": "Groliatte", "Groar": "Groare", "Grinness": "Grinnesse", "Grimpill": "Grimpil", "Grath": "Gratte", "Goth": "Got", "Gniark": "Gniarque", "Gipye": "Gipie", "Gary": "Gari", "Galilea": "Galiléa", "Freddy-les-doigts-de-farfafée": "Freddi-les-doigts-de-farfafée", "Frank": "Franque", "Faufoll": "Faufol", "Express": "Expresse", "Expliquez-moish": "Expliquez-moich", "Etsith": "Etsitte", "Enutwosow": "Énutwosôw", "Enether": "Énétère", "Eladed": "Eladède", "Effeectiiveement": "Effectivement", "Ecumouth": "Ecumousse", "Durithur": "Duritur", "Doby": "Dobi", "Descendle": "Descendleu", "Dathu": "Datu", "DOS": "DOS", "Cybwork": "Cibouorque", "Crow": "Croou", "Clikea": "Clikéa", "City": "Citi", "Charcaroth": "Charcarotte", "Chafew": "Chafé", "Cerenlaw": "Cerenlaou", "Caspacloke": "Caspacloque", "Capasacolke": "Capasacolque", "Bworky": "Bouorki", "Bworklonel": "Bouorklonel", "Bworkidais": "Bouorkidais", "Bworkettes": "Bouorkettes", "Bulbybell": "Bulbibel", "Brookite": "Broukite", "Boostaches": "Boustaches", "Boontaarieen": "Bontarien", "Bontargh": "Bontargue", "Boiwbenaw": "Boioubenaou", "Bizarbworks": "Bizarbouorque", "Bish": "Bich", "Berthazien": "Bertazien", "Barbétoals": "Barbétoale", "Athan": "Atan", "Assied-toi": "Assié-toi", "Aowr": "Aoour", "Aow": "Aoou", "Alleez-voous": "Allez-vous", "Agatha": "Agata", "dos": "dô", "Dos": "Dô", "Éther": "Étère", "éther": "étère", "atoll": "atolle", "Atoll": "Atolle", "Prysmaradoth": "Prismaradote", "Thanatena": "Tanaténa", "Rathrosk": "Rattrosque", "Helzbeth": "Helzbète", "Lizbeth": "Lizbète", "Bethel": "Bétel", "Cozaithe": "Kozaïte", "Mazaithe": "Mazaïte", "Kalisthe": "Kaliste", "Clothurde": "Klotturde", "Draconthropy": "Drakontropie", "Draegnerys": "Dréguenérisse", "Elding": "Eldingue", "Eresh": "Érèche", "Firefoux": "Faïrfou", "Furye": "Furie", "Futhark": "Foutarque", "Ganymède": "Ganimède", "Harry": "Arri", "Hitoo": "Itou", "Koriolys": "Koriolisse", "Lady": "Lédi", "Lily": "Lili", "Rahys": "Raïsse", "Rakoopeur": "Rakoupeur", "Rewona": "Révona", "Rish": "Riche", "Royalmouth": "Roïalmousse", "Rykke": "Ricke", "Sroness": "Sronesse", "Stote": "Staute", "Sylargh": "Silargue", "Thorbjarn": "Torbiarne", "Toungousa": "Toune-goussa", "Trool": "Troule", "Troolls": "Troules", "Trools": "Troules", "Wabbit": "Ouabite", "Wabbits": "Ouabites", "Wally": "Ouali", "Wapishikami": "Ouapichikami", "Waven": "Ouavène", "Bivoak": "Bivoaque", "Breakflip": "Brèkflipe", "Bwariok": "Bouariok", "Bwarioks": "Bouarioks", "grithril": "gritrile", "Grithril": "Gritrile", "paw": "pâw", "pawt": "pâw", "twouvew": "twouvé", "vews": "vèws", "diwe": "di", "wetwouvew": "ouetououvé", "devwait": "devouait", "gawde": "gâwde", "wegawdew": "ouegâwdé", "offwiw": "offwi", "couwageux": "couw-ageux", "pouwwait": "pouwait", "liwe": "li", "pawfois": "pâwfois", "wechewche": "ouechèwche", "plantew": "planté", "chewchew": "chèwché", "sewa": "seoua", "pouwwons": "pouwons", "plaisiw": "plaisi", "awwête": "awête", "entwew": "entwé", "Pwenez": "Pouenez", "wentwew": "ouentwé", "Albewt": "Albèwt", "Dwagons": "Douagons", "pouwwa": "pouwa", "pawtie": "pâwtie", "wetawd": "ouetâw", "devwais": "devouais", "hiew": "hièw", "wepas": "ouepas", "wecettes": "ouecettes", "pewdue": "pèwdue", "aventuwew": "aventuwé", "tewwiew": "tèwié", "Wassuwe-toi": "Ouassuwe-toi", "secwet": "secouet", "wepawti": "ouepâwti", "twaduiwe": "twadui", "retwaite": "retouaite", "pwemiews": "pwemiés", "ouvwage": "ouvouage", "couvewtuwe": "couvèwtuwe", "pawmi": "pâwmi", "Gawde": "Gâwde", "fewveuw": "fèwveuw", "pawents": "pawants", "howwible": "howible", "veniw": "veni", "paw-dessus": "pâw-dessus", "sewas": "seouas", "wenvewsew": "ouenvèwsé", "wepos": "ouepos", "tywan": "tyouan", "vewsion": "vèwsion", "westes": "ouestes", "Pewsonnellement": "Pèwsonnellement", "bwûlew": "bwûlé", "Wevenons": "Ouevenons", "awdeuw": "âwdeuw", "pwenez": "pouenez", "caw": "câw", "waccompagnew": "ouaccompagné", "fwappew": "fwappé", "awme": "âwme", "wegawd": "ouegâw", "Givwefoux": "Givouefoux", "wang": "ouang", "hasawds": "hasâw", "wefuse": "ouefuse", "twavaux": "touavaux", "annoncew": "annoncé", "Ewazal": "Éwazal", "wevenus": "ouevenus", "pawti": "pâwti", "westew": "ouesté", "couwwoux": "couwoux", "ouvewtuwe": "ouvèwtuwe", "pewdu": "pèwdu", "lawmes": "lâwmes", "concentwew": "concentwé", "westent": "ouestent", "Dwagon": "Douagon", "ingwédients": "ingwédiants", "dwagœufs": "douagœufs", "comptew": "compté", "wejoindwe": "ouejoindwe", "awwêt": "awêt", "bazaw": "bazâw", "guéwiw": "guéwi", "empiwe": "empiou", "coupew": "coupé", "tawte": "tâwte", "testew": "testé", "dewniews": "dèouniés", "wecwues": "ouecouues", "wejoint": "ouejoint", "collectew": "collecté", "sewgent": "sèwgean", "wesponsable": "ouesponsable", "pwenez-en": "pouenez-en", "ewweuw": "èweuw", "towt": "tôw", "wessembles": "ouessembles", "Wegawde": "Ouegâwde", "fêtew": "fêté", "cueilliw": "cueilli", "ingwédient": "ingwédiant", "vewt": "vèwt", "concewnant": "concèounant", "mawche": "mâwche", "Pewle": "Pèwle", "chawgew": "châwgé", "dewwièwe": "dèwièwe", "ouvwiews": "ouvwiés", "piwe": "piou", "empêchew": "empêché", "cweusew": "cweusé", "teniw": "teni", "compawew": "compawé", "vexew": "vexé", "saisiw": "saisi", "fwelaté": "fouelaté", "awwange": "awange", "Weviens": "Oueviens", "souveniw": "souveni", "pewsonnel": "pèwsonnel", "tentew": "tenté", "pewcew": "pèwcé", "Dwagodindes": "Douagodindes", "Dwagodinde": "Douagodinde", "poour": "pour", "Aaah": "Ah", "boo": "bo", "nôôtres": "nôtres", "auutres": "autres", "duur": "dur", "figuure": "figure", "Aah": "Ah", "OooOooOOh": "Oh", "EnutroOoof": "Énutrof", "Ouaah": "Ouah", "Chii": "Chi", "proovooqué": "provoqué", "coolère": "colère", "ressoortir": "ressortir", "reprooduisent": "reproduisent", "renfoorce": "renforce", "mauuvais": "mauvais", "coorps": "corps", "exceptioonnelle": "exceptionnelle", "foolie": "folie", "reprooduise": "reproduise", "Loorsque": "Lorsque", "sauuver": "sauver", "ignoorais": "ignorais", "Raah": "Râh", "absoolument": "absolument", "habiits": "habits", "valeuur": "valeur", "moode": "mode", "moonde": "monde", "Fuuyez": "Fuyez", "Ooh": "Oh", "uune": "une", "Pipiipiik": "Pipipik", "diicter": "dicter", "conduuiite": "conduite", "Piiko": "Piko", "yy": "y", "luuii": "lui", "tuu": "tu", "coutuumes": "coutumes", "diit": "dit", "ambiitiions": "ambitions", "pluus": "plus", "diiffiiciile": "difficile", "Piik": "Pik", "piik": "pik", "Voilàà": "Voilà", "Piikak": "Pikak", "Grouiik": "Grouik", "liignes": "lignes", "Piikkiikiik": "Pikkikik", "suuiite": "suite", "Tuu": "Tu", "appétiissant": "appétissant", "puuiis": "puis", "famiine": "famine", "duu": "du", "diirectement": "directement", "essentiiel": "essentiel", "consuume": "consume", "liieu": "lieu", "incendiie": "incendie", "Pluus": "Plus", "buut": "but", "quii": "qui", "bandiits": "bandits", "devenuus": "devenus", "méfiiants": "méfiants", "évoluué": "évolué", "habiiles": "habiles", "associiant": "associant", "buutiin": "butin", "AA": "A", "loongtemps": "longtemps", "maagnifique": "magnifique", "exaactement": "exactement", "Hélaas": "Hélas", "Appoortez-moi": "Apportez-moi", "chaaque": "chaque", "Waa": "Ouâ", "Euuh": "Euh", "cléé": "clé", "InglorioOom": "Ingloriom", "Grouuk": "Grouk", "encoore": "encore", "soorti": "sorti", "transpoorté": "transporté", "moortel": "mortel", "Voouus": "Vous", "toombeez": "tombez", "bieen": "bien", "paaraait": "parait", "quee": "que", "vouus": "vous", "lee": "le", "attaaquéé": "attaqué", "Brââkmaar": "Brâkmar", "Jee": "Je", "prééfèère": "préfère", "uun": "un", "déémon": "démon", "fraanc": "franc", "aassuume": "assume", "laa": "la", "défaaite": "défaite", "sees": "ses", "lees": "les", "huii": "hui", "Voous": "Vous", "eest": "est", "étraange": "étrange", "ceelaa": "cela", "paas": "pas", "aaveec": "avec", "infoormaations": "informations", "paar": "par", "ooseez": "osez", "deevaant": "devant", "triibunaal": "tribunal", "aai": "ai", "faaire": "faire", "dees": "des", "nee": "ne", "aalleez-voous": "allez-vous", "een": "en", "téémooignaagees": "témoignages", "poouur": "pour", "aaide": "aide", "Teneez": "Tenez", "cee": "ce", "vootre": "votre", "vaaleuur": "valeur", "déémooniaaque": "démoniaque", "voouus": "vous", "moii": "moi", "troiis": "trois", "meuurent": "meurent", "voois": "vois", "paarmii": "parmi", "cees": "ces", "jeuunes": "jeunes", "saans": "sans", "ceerveelle": "cervelle", "jaamaais": "jamais", "coommee": "comme", "Sii": "Si", "jee": "je", "paayeer": "payer", "ceet": "cet", "Lee": "Le", "cooupaablee": "coupable", "suuis": "suis", "sûûr": "sûr", "voous": "vous", "saaveez": "savez", "mooi": "moi", "Nee": "Ne", "mee": "me", "dééraangeez": "dérangez", "suuiis": "suis", "traaiin": "train", "dééliicaats": "délicats", "Aargh": "Argue", "loorsque": "lorsque", "concentréée": "concentrée", "Mooâ": "Moâ", "wouaah": "wouah", "grouiik": "grouik", "do": "dô", "do-donne": "dô-donne", "Dark": "Darque", "dark": "darque", "Moon": "Moune", "Steamers": "Stimeurs", "steamers": "stimeurs", "Steamer": "Stimeur", "steamer": "stimeur", "Wukang": "Woukang", "Wakfu": "Ouakfou", "Dees": "Dise", "Wulan": "Woulan", "Skeunk": "Skeunque", "Kountar": "Koûntar", "Hall": "Hôl", "hall": "hôl", "halls": "hôls", "Gaw": "Gâw", "Sabloon": "Sabloune", "Jarl": "Yarle", "Valy": "Vali", "Starky": "Starki", "be": "beu", "Tajonoo": "Tajonou", "Kosuke": "Kossouké", "Bûnty": "Boûnti", "Argh": "Argue", "dispar-argh": "dispar-argue", "cool": "coule", "kool": "coule", "Was": "Ouas", "was": "ouas", "of": "ofe", "Of": "Ofe", "Peter": "Pitère", "Pandjeet": "Pandjite", "Moomoo": "Moumou", "Meash": "Miche", "Marke": "Marque", "ke": "keu", "Ke": "Keu", "gloots": "gloutes", "Gloots": "Gloutes", "Yaloop": "Yaloupe", "Mawy": "Mâwi", "Leanor": "Léanor", "Karnhell": "Karnèle", "Dooznbz": "Douznbz", "Cooleuvre": "Couleuvre", "cooleuvre": "couleuvre", "etork": "étorque", "Etork": "Étorque", "boorzzbz": "bourzzbz", "Boorzzbz": "Bourzzbz", "toochzrbz": "touchzrbz", "Koorzbz": "Kourzbz", "Toorbz": "Tourbz", "poodrzbz": "poûdrzbz", "toojoorzbz": "toujourzbz", "soofflzbz": "soufflzbz", "Rztoornzrbz": "Rztournzrbz", "moogrs": "mougrs", "Noon": "Noune", "Neptoon": "Neptoune", "tohnan": "tonane", "tohnam": "tonam", "in": "ine", "autle": "ôtleu", "tlansmettle": "tlansmètleu", "attliste": "atlisse", "Parker": "Parkeur", "Noobs": "Noubes", "Lucy": "Lucie", "Karl": "Karle", "Henual": "Énuale", "Beurk": "Beurque", "Beurky": "Beurki", "Baweurk": "Bâweurque", "Arty": "Arti", "saumoon": "saumon", "not'": "note", "Weskarre": "Ouèskare", "Sup": "Supe", "Nevark": "Névarque", "Nelween": "Nelouine", "Marty": "Marti", "Marshall": "Marchal", "Koode": "Koude", "koode": "koude", "Kall": "Kal", "Jaws": "Djôze", "Gardienne-Party": "Gardienne-Parti", "wègnewa": "ouègnèwa", "wudesse": "ouudesse", "vouloar": "vouloare", "veush": "veuche", "venuesh": "venuche", "mortesh": "mortèche", "conditionsh": "conditionche", "biensh": "bienche", "tweet": "touite", "tease": "tise", "souffelt": "souffèlt", "couvelt": "couvèlt", "she": "cheu", "scoop": "scoupe", "quelqu'part": "kèlkepar", "mawkis": "mâwkis", "leader": "lideur", "gwaviews": "gwâviés", "glorlg": "glorlgue", "feature": "fitcheur", "fast-food": "faste-foude", "ewsatz": "èwsatz", "evets": "évè", "doomer": "doumeur", "bwar": "bouar", "boostache": "boustache", "Boostache": "Boustache", "booden": "bouden", "Booden": "Bouden", "bluurk": "blurque", "Bluurk": "Blurque", "Whouah": "Ouah", "Walker": "Ouolkeur", "Unkn": "Oûnkène", "Sharky": "Charki", "Shampoo": "Champou", "Pewlant": "Pèwlant", "Pawd": "Pâwd", "Moosty": "Mousti", "Laly": "Lali", "Kourk": "Kourque", "Keke": "Kéké", "Karly": "Karli", "Goo": "Gou", "Gadoo": "Gadou", "Feel": "Fil", "Deumy": "Deumi", "Dark-Knight-Wolf-Blood-of-the-Death": "Darque-Naïte-Ouolf-Bleude-ofe-ze-Dèsse", "Cwevawd": "Couèvâwd", "Ceangal": "Kéangal", "Aw": "Âw", "che": "cheu", "Che": "Cheu", "ches": "chè", "Ches": "Chè", "zes": "zè", "bes": "bè", "gue": "gueu", "Gue": "Gueu", "gne": "gneu", "Gne": "Gneu", "Ccce": "Ce", "Dyw": "Diou", "spiwes": "spious", "sbiwes": "sbious", "ktes": "kté", "kdes": "kdé", "skje": "skeuje", "quil": "kil", "Pouere": "Pouère", "guil": "guile", "uppermage": "upèrmage", "Uppermage": "Upèrmage", "Wiki": "Ouiki", "The": "Ze", "Background": "Bakgraoun-de", "Jed": "Jède", "Jahash": "Jahache", "Hum": "Heum", "hum": "heum", "Chut": "Chutt", "chut": "chutt", "Hmpf": "Heumpf", "Mhh": "Heum", "Mh": "Heum", "Mmmhh": "Heum", "Mmh": "Heum", "Mrr": "Mreuh", "mrr": "mreuh", "grrmf": "greumf", "rrmf": "reumf", "Grmbl": "Greumbl", "Grmph": "Greumf", "crrk": "creuk", "crr": "creu", "Crr": "Creu", "ll": "il", "Sarakech": "Sarakèche", "Enutrof": "Énutrof", "Enutrofs": "Énutrofs", "enutrof": "énutrof", "enutrofs": "énutrofs", "Enutrosor": "Énutrosor", "Enutrofor": "Énutrofor", "Enutrofors": "Énutrofors", "Eniripsa": "Éniripsa", "Eniripsas": "Éniripsas", "eniripsa": "éniripsa", "eniripsas": "éniripsas", "Enaibi": "Énaibi", "Enileda": "Énileda", "Ouginak": "Ouguinak", "Ouginaks": "Ouguinaks", "ouginak": "ouguinak", "ouginaks": "ouguinaks", "Dofus": "Dofuss", "dofus": "dofuss", "Ecaflipus": "Ecaflipuss", "Osamodas": "Osamodass", "osamodas": "osamodass", "Oktapodas": "Oktapodass", "Draconiros": "Draconiross", "Riktus": "Riktuss", "Kaliptus": "Kaliptuss", "kaliptus": "kaliptuss", "Lateralus": "Lateraluss", "Scytus": "Scytuss", "Vegessus": "Vegessuss", "Hélioboros": "Hélioboross", "Kernuros": "Kernuross", "Striknos": "Striknoss", "Joris": "Joriss", "Vulbis": "Vulbiss", "Stasis": "Stasiss", "Elvis": "Elviss", "Chaknoris": "Chaknoriss", "Chalcas": "Chalcass", "respect": "respè", "respects": "respè", "Respect": "Respè", "aspect": "aspè", "aspects": "aspè", "Aspect": "Aspè", "suspect": "suspè", "suspects": "suspè", "circonspect": "circonspè", "consomment": "consomme", "nomment": "nomme", "surnomment": "surnomme", "assomment": "assomme", "émanent": "émane", "barrent": "barre", "germent": "germe", "imposent": "impose", "récupérent": "récupèrent", "cédent": "cèdent", "zaap": "zap", "zaaps": "zaps", "Zaap": "Zap", "Zaaps": "Zaps", "Pandazaap": "Pandazap", "zaapis": "zapis", "zaapi": "zapi", "Zaapi": "Zapi", "poolay": "poulet", "poolays": "poulets", "moomouche": "moumouche", "moomouches": "moumouches", "Troollistes": "Troulistes", "Troolgrodytes": "Troulgrodytes", "Raaga": "Raga", "Whaska": "Ouaska", "Wanald": "Ouanald", "Grozilla": "Grozila", "Kadillak": "Kadilak", "Ephedrya": "Ephédrya", "Moonies": "Mounies", "Chafer": "Chafère", "Chafers": "Chafères", "chafer": "chafère", "chafers": "chafères", "Captain": "Captaine", "Shogun": "Shogoune", "shoguns": "shogounes", "Chagun": "Chagoune", "Albuera": "Albuéra", "Albuerans": "Albuérans", "Albueran": "Albuéran", "albueran": "albuéran", "Albuerane": "Albuérane", "Kantil": "Kantile", "Vivargent": "Vivarjan", "ZolTAN": "Zoltan", "Crocahualpa": "Crocaoualpa", "hips": "hic", "Nan": "Nhan", "nan": "nhan", "Nidas": "Nidass", "Degolas": "Degolass", "Morris": "Morisse", "Mercédès": "Mercédèss", "Dolores": "Dolorèss", "Osamandyas": "Osamandyass", "Carpeausanias": "Carpeausaniass", "Kalkanéus": "Kalkanéuss", "Nikodeus": "Nikodéuss", "Lazarus": "Lazaruss", "Mobilus": "Mobiluss", "Balbosus": "Balbosuss", "Bellus": "Belluss", "Pilserpus": "Pilserpuss", "Dapyus": "Dapyuss", "Hibuspokus": "Hibuspokuss", "Gladis": "Gladiss", "Lars": "Larss", "Chester": "Chestère", "Chesterr": "Chestère", "Poller": "Pollère", "Aster": "Astère", "Ilaster": "Ilastère", "Hogmeiser": "Hogmeisère", "Hips": "Hic", "erdegrize": "erdegrise", "Upb": "Oupb", "upb": "oupb", "wfoesf": "ouefsf", "ejy": "édjy", "ejlujpoobjsf": "éjlujpobjsf", "gely": "djèli", "Billfer": "Bilfère", "Groschinder": "Groschinndère", "Grroschinder": "Grroschinndère", "Ster": "Stère", "Unter": "Untère", "Polter": "Poltère", "Mister": "Mistère", "Malter": "Maltère", "Crasper": "Craspère", "Jamahder": "Jamahdère", "Prosper": "Prospère", "Pier": "Pierre", "Pyer": "Pierre", "Sylvester": "Sylvestère", "Starbender": "Starbènndère", "Gobvious": "Gobviousse", "Stanis": "Staniss", "Alakos": "Alako", "Faramis": "Faramiss", "Tolgnas": "Tolgnass", "Redfis": "Redfiss", "Kocksis": "Kocksiss", "Moris": "Moriss", "Aris": "Ariss", "Krisegis": "Kriségiss", "Jycêdus": "Jycêduss", "Chanus": "Chanuss", "Glupperkut": "Glupperkutte", "Hellmut": "Hellmutte", "Zrüt": "Zrutte", "Bolglot": "Bolglotte", "Akronit": "Akronitte", "Zinit": "Zinitte", "Davut": "Davutte", "Lovenrut": "Lovenrutte", "Malcean": "Malcéane", "Pandneken": "Pandnékène", "Snuffles": "Sneuffeuls", "Geisha": "Guécha", "Getteppo": "Guetteppo", "Migi": "Migui", "Yinagi": "Yinagui", "wgahnagl": "ouganagle", "Phnglui": "Feunnglui", "mglwnafh": "meglounafe", "segnarted": "segnartède", "ooOOom": "ôôôm", "OoOoom": "Ôôôm", "Eni": "Éni", "Enutrofettes": "Énutrofettes", "Eniirriipsa": "Éniirriipsa", "Eninferno": "Éninferno", "energie": "énergie", "enumérer": "énumérer", "Rah": "Râh", "rah": "râh", "raah": "râh", "Millenium": "Millénium", "maningances": "manigances", "quetes": "quêtes", "Luis": "Louisse", "Skentus": "Skèntu", "Sigrun": "Sigroune", "Rynwi": "Rinnwi", "Maewin": "Maéwine", "Dralett": "Dralette", "Tifis": "Tifiss", "Kebesto": "Kébesto", "Abecedarius": "Abécédarius", "Wa": "Ouâ", "fervent": "fervant", "fervents": "fervants", "onguent": "onguant", "onguents": "onguants", "relents": "relants", "ningrédient": "ningrédiant", "ningrédients": "ningrédiants", "tempérament": "tempéramant", "indulgent": "indulgeant", "indulgents": "indulgeants", "succulent": "succulant", "succulents": "succulants", "dissidents": "dissidants", "goulûment": "goulûmant", "goulument": "goulumant", "dûment": "dûmant", "blanchiment": "blanchimant", "polyvalent": "polyvalant", "décadent": "décadant", "ventripotent": "ventripotant", "ventripotents": "ventripotants", "chiendent": "chiendant", "chienchiendent": "chienchiendant", "repent": "repant", "Graillevent": "Graillevant", "flemmard": "flèmmard", "flemmards": "flèmmards", "shampooing": "shampoing", "transhumance": "tranzumance", "dépaysement": "dépéysement", "psyché": "psyké", "interêt": "intérêt", "ressens": "ressans", "Ressens": "Ressans", "consens": "consans", "Consens": "Consans", "pressens": "pressans", "Pressens": "Pressans", "plessens": "plessans", "sens-tu": "sans-tu", "Sens-tu": "Sans-tu", "ressens-tu": "ressans-tu", "Ressens-tu": "Ressans-tu", "Repens-toi": "Repans-toi", "suspens": "suspans", "lichens": "likènes", "haleine": "aleine", "hallucinations": "allucinations", "hallucination": "allucination", "Hallucinations": "Allucinations", "homologue": "omologue", "homologues": "omologues", "homogénéité": "omogénéité", "honorer": "onorer", "honorons": "onorons", "honorerons": "onorerons", "honoraires": "onoraires", "haruspice": "aruspice", "haruspices": "aruspices", "Sumens": "Sumènss", "Tai-Lee": "Taï-Li", "YeCh'Ti": "Yechti", "Hans": "Hanse", "Aida": "Aïda", "Aitor": "Aïtor", "Rincedent": "Rincedant", "Rikikiktus": "Rikikiktuss", "Hades": "Adèss", "Amaryllis": "Amarylliss", "Gobbit": "Gobitte", "Genghis": "Jingisse", "McBurne": "Mac Burne", "Gepehes": "Gépéhèss", "Tairmy": "Tèrmi", "Lear": "Lir", "Leark": "Léarc", "Emmie": "Émi", "Kain": "Kaïn", "Ayiri": "A-yiri", "Ayamaru": "A-yamaru", "Keiko": "Keïko", "Légodas": "Légodass", "Magnus": "Mag-nuss", "Clustus": "Clustuss", "Hapyus": "Hapyuss", "Scalptaras": "Scalptarass", "Eriaxis": "Eriaxiss", "Avdis": "Avdiss", "Bupastis": "Bupastiss", "Survistasis": "Survistasiss", "Khas": "Kass", "Malters": "Maltères", "Venders": "Vandèrss", "Descemer": "Dessemère", "Rojers": "Rojèrss", "Elmer": "Elmère", "Homer": "Homère", "Bouliver": "Boulivère", "Chopenfer": "Chopenfère", "Zuber": "Zubère", "Tyler": "Taïlère", "Kender": "Kendère", "Kiefer": "Kifère", "Cheber": "Chébère", "Ilmister": "Ilmistère", "Olger": "Olguère", "Casper": "Caspère", "Kasper": "Kaspère", "Tannhäuser": "Tannoïzère", "Alit": "Alitte", "Karat": "Karatte", "Jonat": "Jonatte", "Kat": "Katte", "Tot": "Totte", "Poup": "Poupe", "Hemyt": "Hémitte", "Zym": "Zime", "Zirokym": "Zirokime", "Ynniw": "Inniou", "Enstein": "Ènnstein", "Welesa": "Vélèssa", "shushu": "chouchou", "shushus": "chouchous", "nimbos": "nimboss", "porcos": "porcoss", "gobanos": "gobanoss", "draconiros": "draconiross", "ecaflipus": "ecaflipuss", "rushu": "rouchou", "khelebragon": "kélébragon", "saharach": "saharache", "astrub": "astrube", "srambad": "sram-bad", "thanatena": "tanaténa", "kimbo": "kimmbo", "onékros": "onékross", "ouroboulos": "ourobouloss", "DOFUS": "Dofuss", "Dofus-portals": "Dofuss-portals", "mh": "heum", "Humm": "Heum", "Rrmf": "Reumf", "Grrmf": "Greumf", "krokille": "krokile", "kwokilles": "kwokiles", "wespect": "wè-spè", "Swambad": "Swam-bad", "Kerrubim": "Kérrubim", "lichen": "likène", "Hurledent": "Hurledant", "Hurledents": "Hurledants", "hurledent": "hurledant", "hurledents": "hurledants", "Hordémon": "Ordémon", "Hordémons": "Ordémons", "hordémon": "ordémon", "hordémons": "ordémons", "honoré": "onoré", "honorée": "onorée", "honorés": "onorés", "honorées": "onorées", "honorable": "onorable", "honorables": "onorables", "holodateur": "olodateur", "Hormonde": "Ormonde", "sourcil": "sourci", "sourcils": "sourcis", "Sourcil": "Sourci", "Sourcils": "Sourcis", "porc": "pore", "porcs": "pores", "Porc": "Pore", "Porcs": "Pores", "compagnie": "compagni", "Compagnie": "Compagni", "compagnies": "compagnis", "Yokai": "Yokaï", "yokai": "yokaï", "Yokais": "Yokaï", "Dikoyokai": "Diko-yokaï", "Shigekax": "Chiguékax", "shigekax": "chiguékax", "Shigekakax": "Chiguékakax", "Fwetar": "Fouétar", "laps": "lapsse", "chips": "chipse", "Oups": "Oupse", "oups": "oupse", "Gloups": "Gloupse", "ichor": "ikor", "akwagane": "akouagane", "subaquatiques": "subakouatiques", "doublemment": "doublement", "seulemment": "seulement", "Tylezia": "Tylézia", "tylezia": "tylézia", "Aurelia": "Aurélia", "Anemo": "Anémo", "Nomekop": "Nomékop", "Takeza": "Takéza", "Kitsounebi": "Kitsounébi", "Kanojedo": "Kanojédo", "Bakujikera": "Bakoujikéra", "Akeranzu": "Akéranzou", "Tonego": "Tonégo", "Nileza": "Niléza", "Ninefi": "Ninéfi", "Osebo": "Osébo", "Jibejan": "Jibéjan", "Jihelair": "Jihélair", "Abrazelon": "Abrazélon", "Galeryl": "Galéryl", "Anerice": "Anérice", "Hönger": "Heunguère", "hönger": "heunguère", "önger": "eunguère", "Merer": "Mérère", "Éner": "Énère", "Hyurianger": "Hyuriangère", "Troille": "Troye", "Mops": "Mopss", "mops": "mopss", "Tiama": "Tïama", "Prosperus": "Prospérus", "Cornelia": "Cornélia", "Grasmera": "Grasméra", "Meno": "Méno", "Bere": "Bère", "Sekitan": "Sékitan", "Jibakurei": "Jibakouréï", "Ixchelonia": "Ixchélonia", "ixchelonia": "ixchélonia", "Jerhyn": "Jérinne", "Volkaragnar": "Volkarag-nar", "Ragnar": "Rag-nar", "Magni": "Mag-ni", "Leprechaun": "Léprechaune", "Leprechauns": "Léprechaunes", "Leprechou": "Léprechou", "applendle": "applendleu", "lendle": "lendleu", "complendle": "complendleu", "plendle": "plendleu", "êtle": "êtleu", "mettle": "mètleu", "quatle": "katleu", "ventle": "vantleu", "parrle": "parle", "parrler": "parler", "tere": "terre", "Cerveles": "Cervelles", "bronzer": "bronzé", "tchatcher": "tchatché", "Arf": "Arfe", "arf": "arfe", "gnarf": "gnarfe", "Rrr": "Rreu", "krr": "kreu", "Hmf": "Heumf", "mpf": "meumpf", "Mph": "Meumf", "Gnf": "Gneuf", "Grnf": "Greunf", "Gnmm": "Gneumm", "Brp": "Beurp", "prrt": "preutt", "Pkt": "Peukt", "Rrrff": "Reuff", "Rrrmmbl": "Reumbl", "Twit": "Touitte", "Twiit": "Touitte", "Fiat": "Fiatte", "mundus": "mondusse", "nunc": "nonque", "Shere": "Chère", "Finche": "Finnche", "Nehr": "Nère", "Cacteres": "Cactères", "Kofus": "Kofuss", "Araknas": "Araknass", "Markaris": "Markariss", "Nomis": "Nomiss", "Circus": "Circuss", "Yokus": "Yokuss", "Atlas": "Atlass", "Katrepat": "Katrepatte", "Ketzakwet": "Ketzakwette", "Meyer": "Meyère", "Snyler": "Snylère", "Fallanchter": "Fallanchtère", "Boufbowlers": "Boufbouleurs", "Mendelia": "Mendélia", "Dulcenia": "Dulcénia", "Angela": "Angéla", "Tehego": "Téhégo", "Deverar": "Dévérar", "Malzerbego": "Malzerbégo", "notabbent": "notabban", "perzoddellebent": "perzoddelleban", "édernellebent": "édernelleban", "zuffizabent": "zuffizaban", "écoulebent": "écouleban", "complètebent": "complèteban", "cobbent": "cobban", "exchellent": "exchellant", "ayents": "ayants", "vêtment": "vêtemant", "Heureusment": "Heureuzemant", "extremis": "extrémisse", "cumulonimbus": "cumulonimbusse", "gratis": "gratisse", "tournevis": "tournevisse", "tourne-vis": "tourne-visse", "tétanos": "tétanoss", "jadis": "jadisse", "Jadis": "Jadisse", "mundis": "mondisse", "brevis": "brévisse", "Kozaru": "Kozarou", "Imaguni": "Imagouni", "Pandawushu": "Pandawouchou", "Pandawushus": "Pandawouchou", "Pandawushuka": "Pandawouchouka", "Pandawushukas": "Pandawouchoukas", "Rokubi": "Rokoubi", "Tsukumogami": "Tsoukoumogami", "Kitetsu": "Kitetsou", "Arumichi": "Aroumitchi", "Musamune": "Mousamouné", "Musha": "Moucha", "Saketsu": "Saketsou", "Tilapiatsu": "Tilapiatsou", "Shumu": "Choumou", "Nasumara": "Nasoumara", "Sumowa": "Soumowa", "Rikku": "Rikou", "Retzu": "Retzou", "Pashushu": "Pachouchou", "Tanuwang": "Tanouwang", "Oyukipoca": "O-youkipoca", "coulent": "coule", "dissimulent": "dissimule", "raffolent": "raffole", "cambriolent": "cambriole", "pullulent": "pullule", "renferment": "renferme", "décident": "décide", "amer": "amère", "amers": "amères", "Whooaau": "Ouhoaou", "Woha": "Ouoha", "Whou": "Ouh", "Boom": "Boum", "boom": "boum", "Roar": "Roare", "timer": "taillemeur", "Meeww": "Méou", "wukang": "woukang", "wemewcie": "ouèmèwci", "mrooarr": "mrouarre", "Vooloarbz": "Vouloarbze", "hhesh": "hèche", "Hm": "Heum", "Hmm": "Heum", "hm": "heum", "hmm": "heum", "Kuri": "Kouri", "Skentu": "Skèntu", "Bakas": "Baka", "Troolligark": "Troulligarque", "Bizarbwork": "Bizarbouorque", "Barbétoal": "Barbétoale", "Dragoeufs": "Dragoeufe", "dragoeufs": "dragoeufe", "Salbatroces": "Salbatrosse", "salbatroces": "salbatrosse", "Taures": "Tore", "taures": "tore", "Eliotropes": "Eliotroppe", "eliotropes": "eliotroppe", "Troolgrodyte": "Troulgrodite", "lailait": "lailè", "Lailait": "Lailè"};
  // Mots courants que l'outil lit mal, trouvés le 29/12 en comparant les 34 800 mots du jeu à quatre dictionnaires de
  // prononciation (Lexique 3.83, ipa-dict, WikiPron, MFA) ; chaque écriture est contrôlée contre eux. Majuscule et pluriel ajoutés ici.
  const COURANTS = "chienchien:chiinchiin prophétie:prophécie cobaye:cobaille cheville:cheviille machiavélique:makiavélique solennel:solanel solennelle:solanelle solennité:solanité enneigé:en-neigé enneigée:en-neigée ring:rinegue rings:rinegue pizza:pidza knout:knoute ineptie:inepcie idiotie:idiossie calvitie:calvicie facétie:facécie acrobatie:acrobacie satiété:saciété décatie:décacie écosystème:éccossistème testament:testamant ressurgir:reçurgir ressurgi:reçurgi ressurgit:reçurgit ressurgissent:reçurgissent planning:planinegue plannings:planinegue string:strinegue strings:strinegue briefing:brifinegue briefings:brifinegue camping:campinegue campings:campinegue pudding:poudinegue puddings:poudinegue fungus:fongusse doigté:doité succion:sussion recroqueville:recroqueviille dilemme:dilème apaisement:apèzement sied:sié fiente:fiante fienter:fianter faciès:faciesse ubiquité:ubi-cuité pentacle:pintacle millet:miillet laid:lait instiller:instiler cocktail:coctel alias:aliasse vécut:vécu transgressé:trance-gressé sushi:souchi matos:matosse gratos:gratosse geignement:gègne-ment geignard:gègnard gameplay:guèmeplè game:guèïme envient:envie enhardir:an-ardir enhardi:an-ardi edelweiss:édelvaille-ce cognitif:cog-nitif choléra:koléra baroud:baroude asynchrone:assinchrone susucre:sussucre capillaire:capilaire déficiente:déficiante farniente:farniennté asymétrique:assimétrique anorexique:anorecsique indomptée:indontée indompté:indonté domptant:dontant exempté:exanté coach:cotche céleri:sèlri jacuzzi:jakuzi book:bouk asocial:associal mycélium:micéliome pemmican:pémican gentleman:djèntlemane transgression:trance-gression contrecoup:contrecou bunker:beunnqueur designer:dizaïneur geyser:gézère équarrisseur:ékarisseur atlas:atlasse clebs:clepse entrelacs:entrelas convaincs:convain sangsue:sansue hautbois:aubois biceps:bicepse menhir:ménir nounours:nounourse fayots:faillots nimbus:nimbusse tutus:tutu triumvirat:triomvirat incipit:incipite zigzaguant:zigzagant prout:proute occiput:occipute coccyx:coxisse roleplay:rolplè chantilly:chantiillie psyché:pciché supporters:supportères bolos:bolosse zicos:zicosse shaman:chamane cognitive:cog-nitive boy:boïe";
  for (const paire of COURANTS.split(" ")) {
    const [m, v] = paire.split(":"), maj = w => w[0].toUpperCase() + w.slice(1);
    for (const [a, b] of /[sx]$/.test(m) ? [[m, v]] : [[m, v], [m + "s", v + "s"]]) { MOTS[a] = b; MOTS[maj(a)] = maj(b); }
  }
  const re = new RegExp("(^|[^\\p{L}])(" + Object.keys(MOTS).sort((x, y) => y.length - x.length).join("|") + ")(?![\\p{L}-])", "gu");
  // Apostrophes : l'outil qui découpe le texte en sons passe à l'anglais quand une apostrophe n'est pas une élision du
  // français (« p'tit », « v'là », « r'venu », « Uk'Not'Allag »), quand elle précède deux consonnes (« j'crois », « c'truc »)
  // ou quand un mot en a deux (« d'aujourd'hui », « j't'emmène ») ; il épelle les mots en capitales (« N'A » : « N apostrophe A »).
  // Seule la première apostrophe est gardée, si c'est une élision devant voyelle, h, ou consonne + voyelle (« l'ami », « j'te »,
  // « d'la ») ; les autres sont recollées : « ptit », « vlà », « jcrois », « struc », « ktu », « j'temmène », « c'tistoire »,
  // « d'aujourdhui », « Uknotallag », « n'a ».
  const ELISION = /^(?:[cdjlmnstyz]|qu|jusqu|lorsqu|puisqu|quoiqu|presqu|quelqu|entr|aujourd|prud)$/i;
  const VOY = /^[aeiouyhàâäéèêëîïôöùûüœæ]/i, CV = /^[^aeiouyhàâäéèêëîïôöùûüœæ][aeiouyàâäéèêëîïôöùûüœæ]/i;
  const coller = (a, b) => {
    if (!VOY.test(b)) { if (/^c$/i.test(a)) a = "s"; else if (/^qu$/i.test(a)) a = "k"; }
    else if (/^h/i.test(b) && /^[^aeiouyàâäéèêëîïôöùûüœæ]$/i.test(a)) b = b.slice(1);   // « t'histoire » : h muet
    return a + b.charAt(0).toLowerCase() + b.slice(1);
  };
  const recoller = tok => {
    if (tok === tok.toUpperCase()) tok = tok.toLowerCase();
    const p = tok.split("'");
    let reste = p[1];
    for (let i = 2; i < p.length; i++) reste = coller(reste, p[i]);
    return ELISION.test(p[0]) && (VOY.test(reste) || (CV.test(reste) && !/^qu$/i.test(p[0]))) ? p[0] + "'" + reste : coller(p[0], reste);
  };
  // Mots en capitales (texte crié des dieux : « TU AS choisi D'honorer LES douze ») : les mots de 4 lettres et plus sont déjà
  // remis en minuscules par la page ; ceux de 2-3 lettres sont épelés par l'outil (« TU » : « té u », « QUE » : « ku u e »,
  // « UN » : « u ène ») et un accent est lu en toutes lettres (« ÉTÉ », « LÀ », « ÂME » : « … accent aigu, accent grave »).
  // Remis en minuscules, sauf les sigles (lus lettre par lettre, c'est voulu) et les chiffres romains (règle suivante).
  const SIGLES = new Set(["AB", "CD", "DA", "FBA", "JOL", "PSI", "QI", "RUR", "THO", "TOH", "PA", "PM", "PO", "PV", "PE", "PI", "PS", "UE", "IA", "UI", "PNJ", "SOS"]);
  const crie = w => (/[AEIOUYÀÂÄÉÈÊËÎÏÔÖÙÛÜŒ]/.test(w) && !/^(?:XL|X{0,3})(?:IX|IV|V?I{0,3})$/.test(w) && !SIGLES.has(w) ? w.toLowerCase() : w);
  // Chiffres romains restés seuls (sommaire du lore « chapitre XVI », « XI, XIV ») : l'outil les lit « seize romain ».
  // Écrits en chiffres, ils sont lus « seize ». « XL » seul reste une taille (« un plat XL »), sauf dans une liste.
  const ROM = { I: 1, V: 5, X: 10, L: 50 };
  const romain = r => { let n = 0; for (let i = 0; i < r.length; i++) { const v = ROM[r[i]], w = ROM[r[i + 1]] || 0; n += v < w ? -v : v; } return n; };
  // Bégaiement (« p-pousses », « G-Glourséleste », « tr-trop ») : la lettre seule est épelée (« pé-pousses », « jé-Glour… »).
  // Écrite consonne + « eu » (« peu-pousses », « gueu-Glourséleste », « treu-trop »), elle s'entend comme un bégaiement.
  const BEGUE = { c: ["k", "s"], g: ["gu", "j"], q: ["k", "k"], ç: ["s", "s"] };
  const begue = (m, cs, mot) => {
    if (mot.slice(0, cs.length).toLowerCase() !== cs.toLowerCase()) return m;
    const der = cs.slice(-1), b = BEGUE[der.toLowerCase()], doux = /^[eiyéèêëîï]/i.test(mot.charAt(cs.length));
    let son = b ? b[doux ? 1 : 0] : der.toLowerCase();
    if (der === der.toUpperCase() && cs.length === 1) son = son.charAt(0).toUpperCase() + son.slice(1);
    return cs.slice(0, -1) + son + "eu-" + mot;
  };
  // Noms au singulier à consonne finale muette (« le bois », « le nez », « un bras », « ce palais », « le chaos ») : devant
  // une voyelle, l'outil faisait une liaison de pluriel (« le boiz est », « ton nez-z-en tout », « un chaoz »), interdite au
  // singulier. Écrits sans la consonne muette (« boi », « né », « bra », « palè »), ils gardent leur son, sans liaison.
  // Seulement après un déterminant singulier (le, un, ce, du, son…), suivi au plus d'un adjectif court (« un vieux puits »).
  // « au cas où » n'y est pas : « caz où » est l'usage.
  // « don », « ton » (le nom : « d'un ton assuré », « hausser le ton et ») : la consonne n'est pas muette mais nasale ;
  // l'outil la liait (« un don-n-accordé », « un ton-n-aigu ») : écrits « donh », « tonh » (comme « ponh »), ils gardent
  // leur [ɔ̃] sans liaison.
  const MUETS = {"bois": "boi", "puits": "pui", "bras": "bra", "palais": "palè", "pont": "ponh", "nez": "né", "poids": "poi", "front": "fron", "chaos": "kao", "discours": "discour", "repos": "repo", "rendez-vous": "rendez-vou", "repas": "repa", "surplus": "surplu", "affront": "affron", "concours": "concour", "matelas": "matela", "défaut": "défau", "sommet": "sommè", "parcours": "parcour", "maquis": "maqui", "contentieux": "contentieu", "tas": "ta", "souhait": "souhè", "lait": "lè", "différend": "différan", "courroux": "courrou", "univers": "univèr", "enclos": "enclo", "propos": "propo", "villageois": "villageoi", "époux": "épou", "glas": "gla", "fracas": "fraca", "don": "donh", "ton": "tonh"};
  const reMuets = new RegExp("(?<![\\p{L}'-])((?:[dl]')?(?:le|un|ce|du|au|son|mon|ton|notre|votre|quel|chaque|aucun|cet) " +
    "(?:(?:petit|grand|gros|vieux|nouveau|bon|même|seul|second|premier|dernier|beau) )?)(" + Object.keys(MUETS).join("|") + ")(?= [aàâeéèêiîoôuùœ])", "giu");
  const muet = (m, d, n) => { const r = MUETS[n.toLowerCase()]; return d + (n[0] === n[0].toUpperCase() ? r[0].toUpperCase() + r.slice(1) : r); };
  // « os » au pluriel (voir la règle plus bas) : mots qui peuvent le précéder, chacun avec ou sans capitale initiale
  // (titres de quête : « Mes Vieux Os »). Les adjectifs sont ceux qui se placent devant le nom, seuls admis entre le
  // déterminant et « os » (« ces êtres sans os » ne bouge pas) ; « tout », « si », « très »… seulement devant l'un d'eux.
  const liste = s => "(?:" + s.split(" ").map(w => "[" + w[0].toUpperCase() + w[0] + "]" + w.slice(1)).join("|") + ")";
  const NOMBRES_OS = "deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize vingt vingts trente quarante cinquante soixante cent cents mille";
  const DET_OS = liste("les lees des dees mes tes ses ces nos vos leurs aux lesdits desdits auxdits quels quelques plusieurs certains divers différents maints");
  const ADJ_OS = `(?:${liste("tout si bien trop très plus moins aussi assez")} )?` + liste("vieux gros grands petits beaux jolis " +
    "jeunes nouveaux bons mauvais longs hauts courts larges fins épais autres mêmes propres pauvres sacrés satanés fichus maudits " +
    "derniers premiers seuls nombreux menus énormes immenses gigantesques minuscules étranges anciens simples vulgaires vrais faux " +
    "rares innombrables meilleurs principaux fameux précieux tels curieux superbes magnifiques splendides horribles affreux " +
    "sinistres misérables maigres frêles fragiles solides " + NOMBRES_OS);
  const FIN_OS = "(?![\\p{L}]|-(?!(?:là|ci)(?![\\p{L}-])))";   // « os », « os-là », « os-ci » ; pas « os-de-… »
  // Un nombre peut suivre un trait d'union (« vingt-six os », « quatre-vingts os ») ; un déterminant non (« Mange-les os »).
  const reOs = new RegExp(`((?:(?<![\\p{L}-])${DET_OS}|(?<!\\p{L})${liste(NOMBRES_OS)})(?: ${ADJ_OS}){0,3}|(?<![\\p{L}-])(?:[Dd]e |[Dd]')${ADJ_OS}(?: ${ADJ_OS}){0,2}) (["“«]\\s?)?[Oo]s${FIN_OS}`, "gu");
  // Devant un mot qui commence par le son [o] ou [ɔ] (au, aux, eau, haut, hors, homme, or…), « os » garde son [ɔs] :
  // « les os au pied » se dit « lé zoss o pié » (choix du propriétaire, 24/12), « lé zo o pié » fondrait les deux [o].
  const O_SUIT = /^\s*[»"”]?\s+(?:h?(?:au|eau|[oôòó](?![iuyeœ]|[nm](?![nmaeiouyéèêëîïôh]))))/iu;
  // [o] seulement après une liaison en z, quand le mot d'avant finit par s, x ou z (« les », « vieux », « deux »,
  // « d'autres ») : « lé zo ». Après « cent » et « vingt », la liaison en t garde [ɔs] : « san toss », « vin toss » (choix
  // du propriétaire, 24/12 ; l'outil ne liait pas « cent os »), comme « huit os », « sept os » (« ui toss », « sè toss »).
  // Sans liaison (« quatre os », « mille os »), « os » garde son [ɔs].
  const osPluriel = (m, a, g, i, s) => /(?<!\p{L})(?:[Cc]ent|[Vv]ingt)$/u.test(a) ? a + " " + (g || "") + "toss" :
    !/[sxzSXZ]$/.test(a) || O_SUIT.test(s.slice(i + m.length)) ? m : a + " " + (g || "") + "zeau";
  // Bruits sans voyelle (« Sss… », « Psst ! », « Crrk… », « ZZ… », « Hm ? ») : l'outil les épelait (« èss èss èss », « pé èss
  // èss té », « cé èr èr ka », « zèd zèd », « ache èm »). Mesuré sur les 32 621 messages du jeu : 304 mots dans 233 bulles,
  // lettres épelées 751 -> 132 (sons vérifiés un par un avec l'outil de la page). Comme les entrées du dictionnaire
  // (« crrk » -> « creuk », « Grmbl » -> « Greumbl »), mais pour toutes les graphies : lettres doublées ramenées à une, une
  // voyelle neutre (« eu ») après la première consonne ou le r, ou une consonne seule que l'outil dit sans voyelle (« Sse » :
  // [s], « Chhe » : [ʃ], « Pste » : [pst], « Bzze » : [bzz]). Ne bougent pas : lettres seules (« plan B », « a-t-il »),
  // sigles en capitales (« CD », « MC », « KC », « FMR » ; « ZZ », « GRR », « HSS » sont des cris : lettre continue doublée),
  // unités, chiffres romains, textes codés (w, q, j, x) et langue gobeline (« Fzzvrzbz »), où l'outil passait à l'anglais.
  const VOY_B = /[aeiouyàâäéèêëîïôöùûüÿœæ]/i;
  const GARDE_B = new Set(["mr", "dr", "st", "sr", "km", "kg", "cm", "mm", "ml", "nb", "cf", "vs", "pv", "pm", "pnj", "hdv", "xp", "pts", "btn", "gd", "bd", "mc", "cd", "kc", "fmr", "crs", "hs", "cc", "ccc", "tv", "pc", "sms", "rdv", "ps", "gps"]);
  // Fin du mot après la voyelle ajoutée : une consonne (ou consonne + l/r) puis « e » muet ; plus, l'outil passait à l'anglais (« teusk »).
  const queueB = f => { f = f.replace(/sh/g, "ch").replace(/(?<!c)h/g, ""); return f.length > 1 ? (/^k/.test(f) ? "k" : (/^.[lr]/.test(f) ? f.slice(0, 2) : /^ch/.test(f) ? "ch" : f[0]) + "e") : f; };
  const bruit = w => {
    if (w.length < 2 || VOY_B.test(w) || GARDE_B.has(w.toLowerCase())) return w;
    if (w === w.toUpperCase() && !/([SZRHMNF])\1/.test(w)) return w;
    if (/^(?:C{0,3}(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3}))$/.test(w)) return w;
    if (/º/.test(w) || /[wqjx]/i.test(w) || /z.*z/i.test(w) && !/^b?z+t?$/i.test(w)) return w;
    const maj = /^\p{Lu}/u.test(w), l = w.toLowerCase().replace(/(\p{L})\1+/gu, "$1");
    let r;
    if (/^h+$/.test(l)) r = "ha";                                         // souffle « Hhh… »
    else if (/^h?m+h?$/.test(l) || /^m+h$/.test(l)) r = "heum";           // « Hm », « mmhh » (comme « Hum »)
    else if (/^[hk]?s+h?$/.test(l) || /^sh$/.test(l)) r = /h$/.test(l) && l !== "hs" ? "cheuh" : "seuh";   // « Sss », « Hss » ; « Sssh », « Shh »
    else if (/^ts+k?$/.test(l)) r = "tseuh";                               // « Tsk », « Tss »
    else if (/^f+s*h*$/.test(l) && l !== "f") r = "feuh";                 // « Fffsshh »
    else if (/^ps+t?$/.test(l)) r = "psitt";                               // « Psst »
    else if (l === "ch") r = "cheu";                                      // « Ch… » : mot coupé, comme « ch… » plus haut
    else if (/^ch+t*$/.test(l)) r = "cheuh";                               // « Chtt »
    else if (/^b?z+t?$/.test(l)) r = l.startsWith("b") ? "bzeuh" : "zeuh";  // « Bzz », « bzzt », « ZZ »
    else if (/^gn$/.test(l)) r = "gneu";
    else if (/r/.test(l)) { const i = l.indexOf("r"); r = l.slice(0, i + 1).replace(/^h/, "") + "eu" + queueB(l.slice(i + 1)); }   // « Crrk » -> creuk
    else r = l.charAt(0) + "eu" + queueB(l.slice(1));
    return maj ? r.charAt(0).toUpperCase() + r.slice(1) : r;
  };
  // Liaisons en z : l'outil lie en z tout mot fini par s, x ou z devant une voyelle (« pas-z-à », « je suis-z-un »,
  // « mais-z-il », « des kamas-z-et », « liés-z-à »), environ 42 000 fois dans les répliques. Retirées en deux étapes,
  // appelées en dernier par prononcer (window.sansLiaisonZ ; la repasser ne change rien).
  // 1. Nom au pluriel après les, des, ces… devant un mot qui n'est sûrement ni un nom ni un adjectif (règle du 25/12) :
  //    verbe conjugué (-ent, -ont, -ait, -a…), petit mot (est, à, et, en, ici, aussi…), ou après un nom de créature ou
  //    de peuple (majuscule). Le s (ou x) est retiré quand le mot finit alors par une voyelle ou un e (« les Bouftou
  //    ont », « les monstre attaquent », « les galerie aujourd'hui ») ; fini par une consonne, le mot la ferait entendre
  //    (« les don-n-au temple », « des pont-t-entre ») : l'étape 2 s'en charge. Lettre jamais retirée (l'étape 2
  //    décide) : adjectifs et quantités connus (« les petits enfants ») ; mots dont le s ou le x se dit (Dofus, fils,
  //    os, ours, albatros, six, phénix, sphinx…) ; mots qui sonnent autrement sans s (œufs, gens, temps, messieurs,
  //    chose, marais, paix, sens…) ou qui prendraient une liaison en t ou en n (faits, assauts, traits, mets, biens,
  //    riens, attends, prends…) ; « les » complément (« je les vois arriver », « toi qui les connais aussi »).
  const RE_PLURIEL_Z = /(?<![\p{L}'-])(?<!(?<![\p{L}'-])(?:[Jj]e|[Tt]u|[Ii]l|[Ee]lle|[Oo]n|[Nn]ous|[Vv]ous|[Ii]ls|[Ee]lles|[Nn]e|[Mm]e|[Tt]e|[Ss]e|[Qq]ui|[Jj]'|[Nn]') )((?:[LlDdCcMmTtSs]es|[Nn]os|[Vv]os|[Ll]eurs|[Aa]ux) )(\p{L}+?)(s|x)(?= ([aàâeéèêiîoôuùœy][\p{L}'’-]*))/gu;
  const plurielZ = (m, det, mot, fin, suiv) => /[^aeiouyàâäéèêëîïôöùûüœæ]$/i.test(mot) ||
    /^(?:autre|petit|petite|grand|grande|bon|bonne|beau|belle|bô|vieu|vieille|nouveau|nouvelle|premier|première|dernier|dernière|même|ancien|ancienne|jeune|gro|grosse|long|longue|mauvai|mauvaise|vrai|vraie|fau|fausse|haut|haute|meilleur|meilleure|pire|brave|cher|chère|saint|sainte|différent|différente|diver|diverse|nombreu|nombreuse|quelque|plusieur|certain|certaine|seul|seule|prochain|prochaine|rare|fameu|fameuse|simple|pauvre|drôle|propre|joli|jolie|gentil|gentille|dou|jalou|vaste|puissant|puissante|étrange|célèbre|second|seconde|sombre|terrible|immense|innombrable|sacré|sacrée|tou|toute|deu|troi|cent|vingt|mille|moin|trè|assé|plu|une|un|uns|fil|o|bu|our|a|li|mai|maï|vi|iri|sen|mœur|virus|ca|albatro|rhinocéro|atla|oasi|cosmo|bicep|tricep|forcep|si|di|Dofu|Dofus)$/i.test(mot) ||
        /^(?:gen|temp|printemp|contretemp|corp|pay|gar|samouraï|leur|véritable|messieur|mesdame|mademoiselle|fai|pai|sen|men|vœu|art|bien|rien|met|attend|entend|prend|apprend|comprend|reprend|surprend|rend|vend|défend|descend)$/i.test(mot) ||
        /(?:s|ai|ait|aut|œuf|oeuf|ose|ille)$/i.test(mot) || (fin === "s" && /[^oea]u$/i.test(mot)) || (fin === "x" && !/(?:eu|au|ou)$/i.test(mot)) || mot.length < 2 ||
        !(/^\p{Lu}/u.test(mot) || /^(?:est|es|ont|a|as|ai|avait|avaient|aura|auront|aurait|auraient|étaient|était|êtes|à|au|aux|avec|après|avant|autour|auprès|alors|ainsi|aussi|assez|en|entre|envers|encore|enfin|ensemble|ensuite|et|ou|où|ici|il|ils|elle|elles|on|y|eux|afin|aujourd'hui|aujourd’hui|ailleurs|autrefois|également|aucun|aucune|une|un)$/i.test(suiv) ||
          /(?:ent|ont|aient|ait|èrent|irent|urent|era|eront|erait|eraient|iront|iraient|ez)$/i.test(suiv)) ? m : det + mot;
  // 2. Les autres (choix du propriétaire, 26/12). À l'oral, seules celles-ci se font ; elles sont gardées :
  // - déterminant + nom ou adjectif : « les‿amis », « aux‿alentours », « quelques‿instants » ; « les » complément
  //   aussi (« je les‿aime ») ;
  // - pronom devant son verbe, « en » ou « y » : « nous‿avons », « vous‿en », « ils‿y vont », « pour vous‿aider » ;
  // - adjectif placé avant le nom (liste fermée) : « les petits‿enfants », « d'anciens‿écrits », « un mauvais‿œil » ;
  // - nombre + nom ou adjectif : « deux‿ans », « six‿œufs », « trois‿autres » ;
  // - dans, chez, sous, dès, et sans sauf devant un verbe : « dans‿un », « chez‿eux », « sans‿arrêt » (« sans avoir ») ;
  // - très ; plus et moins devant un adjectif ou un adverbe : « très‿en colère », « plus‿important » ;
  // - impératif + y, ou + en pronom : « allez‿y », « allez-vous‿en ! » (mais « pars en chasse », « allez en paix ») ;
  // - locutions : de temps‿en temps, de plus‿en plus, d'ores‿et déjà, nous‿autres, pas‿à pas, au cas‿où, qui plus‿est,
  //   mais‿encore (après « mais », la liaison est rare en conversation, sauf dans « mais encore »)…
  // Toutes les autres sont retirées : après un verbe (« je suis un », « tu as été »), pas, mais, puis, un adverbe
  // (« jamais eu »), une préposition longue (« après avoir »), un pronom après le verbe (« adressez-vous à »), « eux »,
  // un nom (« des kamas et », « des esprits anciens », « le bois et »), un adjectif après le nom (« liés à »), devant
  // et, ou ; et toujours devant un nom en W (« les Ouabites », « les Woukine »), comme devant un h aspiré.
  // Ici, retirer la lettre changerait l'accent des petits mots (« pas » [pa] -> [pˈa], « suis » [syˌi] -> [syˈi]),
  // parfois leur voyelle (« jamai » [ʒame]) ou ferait une liaison en t ou en n : le mot reste écrit tel quel et une
  // apostrophe est mise devant le suivant (« pas 'à », comme le h aspiré des dictionnaires) ; l'outil lit alors les deux
  // mots comme devant une consonne (« six 'et sept » : [sis e sɛt]). Vérifié sur toutes les phrases du jeu et du lore :
  // seuls des z de liaison disparaissent (« six », « dix » retrouvent leur s : « dix 'et onze »).
  const ensZ = s => new Set(s.split(" "));
  const DET_Z = ensZ("les des ces mes tes ses nos vos leurs leuws leuls aux lesdits lesdites desdits desdites auxdits auxdites");
  // déterminants qui sont aussi pronoms : liaison devant un nom (« certains‿aventuriers »), pas devant un verbe
  // ni un petit mot (« certains ont dit », « plusieurs à la fois », « lesquels ils »)
  const DET_PRON_Z = ensZ("quelques plusieurs certains certaines différents différentes divers diverses maints maintes " +
    "quels quelles lesquels lesquelles desquels desquelles auxquels auxquelles");
  const PRON_Z = ensZ("nous vous ils elles");
  const NOMBRES_Z = ensZ("deux trois trwâs twois tlois six dix vingts cents");   // + parler des PNJ
  // adjectifs placés avant le nom (avec les formes des PNJ qui parlent mal : « autwes », « zeunes », « pwemiés ») ;
  // ceux du singulier finissent aussi par s ou x (« un mauvais‿œil », « l'heureux‿élu », « de bas‿étage »)
  const AVANT_Z = ensZ("autres autwes autles autrres nombleux nombleuses fous folles petits petites ptits grands grandes bons bonnes beaux belles bôs " +
    "vieux vieilles vielles gros grosses jeunes zeunes nouveaux nouvelles anciens anciennes premiers premières pwemiés " +
    "derniers dernières mauvais mauvaises meilleurs meilleures pires vrais vraies faux fausses longs longues hauts hautes " +
    "bas basses seuls seules propres simples pauvres pauvwes braves chers chères saints saintes nombreux nombreuses " +
    "nombleux rares mêmes tels telles prochains prochaines fameux fameuses sombres puissants puissantes vastes immenses " +
    "innombrables étranges célèbres terribles sacrés sacrées maudits maudites satanés satanées fichus fichues sales " +
    "drôles joyeux heureux doux douces jolis jolies gentils gentilles affreux affreuses horribles véritables vélitables " +
    "excellents excellentes humbles nobles fiers fières vaillants vaillantes valeureux valeureuses glorieux illustres " +
    "sages précieux précieuses profonds profondes lointains lointaines futurs futures ultimes multiples énormes " +
    "gigantesques minuscules merveilleux merveilleuses magnifiques superbes splendides incroyables redoutables " +
    "mystérieux mystérieuses dangereux dangereuses fidèles farouches courageux courageuses talentueux talentueuses " +
    "sinistres misérables maigres frêles larges fins fines épais épaisses piètres sempiternels éternels éternelles " +
    "éminents éminentes modestes vilains vilaines tristes funestes odieux odieuses fabuleux fabuleuses prestigieux " +
    "récents récentes rézentes éventuels éventuelles principaux principales moindres vulgaires fervents ferventes " +
    "fervants malheureux malheureuses pitoyables charmants charmantes brillants brillantes parfaits parfaites tragiques " +
    "délicats délicates dignes intrépides ambitieux curieux curieuses rudes lourds lourdes graves légers légères " +
    "faibles vagues purs pures cruels cruelles gras frais sérieux délicieux");
  // … seulement après un déterminant, une préposition, un nombre, un adverbe, un autre de ces adjectifs, « et », « ou »,
  // ou en début de proposition (« Vieux‿amis ! »)
  const DET_SG_Z = ensZ("le un ce cet mon ton son notre votre leur du au quel chaque aucun tel");
  const AVANT_CTX_Z = ensZ("de en à par pour sur avec sans entre contre dans sous chez vers très si plus moins bien trop " +
    "assez aussi fort tout tous toutes et ou deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze " +
    "quinze seize vingt vingts trente quarante cinquante soixante cent cents mille");
  // invariables (s ou x au singulier aussi) : après un mot du singulier, le mot en -ent qui suit peut être un nom
  // (« à mauvais‿escient », « un gros‿accident ») ; ailleurs c'est un verbe (« les plus courageux osent »)
  const INVAR_Z = ensZ("mauvais gros vieux faux doux heureux précieux bas gras frais épais curieux fameux joyeux affreux " +
    "merveilleux mystérieux glorieux valeureux courageux malheureux odieux fabuleux sérieux délicieux dangereux");
  // ni nom ni adjectif : après eux, la liaison d'un déterminant-pronom, d'un nombre, d'un adjectif tombe
  const NON_NOM_Z = ensZ("et ou où à au aux en y avec après avant autour auprès alors ainsi aussi autant ailleurs " +
    "également encore enfin ensuite ensemble entre envers environ ici hier un une il ils elle elles on eux aucun aucune " +
    "afin hors outre aujourd'hui autrefois aussitôt assez exactement absolument actuellement apparemment évidemment " +
    "entièrement uniquement immédiatement");
  const VERBES_Z = ensZ("est es ai as a avons avez ont avais avait avions aviez avaient aurai auras aura aurons aurez " +
    "auront aurais aurait aurions auriez auraient aie aies ait ayons ayez aient eu eus eut eurent ayant étant été êtes " +
    "était étais étions étiez étaient être avoir avwâr irai iras ira irons irez iront irais irait iraient allons allez " +
    "aller allait allaient");
  // verbe conjugué après un mot au pluriel (« les autres ont », « certains estiment », « nous deux inspirions »)
  const conjugueZ = b => VERBES_Z.has(b) || /(?:ent|ait|èrent|irent|urent|era|eront|eraient|erait|iront)$/.test(b);
  // infinitif (après sans, plus, moins, et pour « pour vous‿aider ») : en -er ou -ir, sauf ces noms et adjectifs ;
  // en -re ou -oir, seulement ces verbes
  const PAS_INF_Z = ensZ("hiver enfer acier atelier escalier ouvrier officier oreiller olivier épicier écolier archer " +
    "aventurier armurier héritier huissier amer entier altier hospitalier étranger avenir élixir émir hier");
  const INF_RE_Z = ensZ("être avoir attendre entendre étendre apprendre atteindre éteindre entreprendre écrire inscrire " +
    "admettre émettre omettre interrompre abattre apparaître accroître introduire inclure exclure élire apercevoir " +
    "émouvoir entrevoir asseoir");
  const infinitifZ = b => b === "aller" || INF_RE_Z.has(b) || /(?:er|[^o]ir)$/.test(b) && !PAS_INF_Z.has(b);
  // « nous », « vous », « elles » après une préposition : pronom tonique devant un verbe conjugué ou un petit mot
  // (« d'entre nous ont », « l'un de nous est », « avec vous et ») ; « nous », « vous » restent compléments devant un
  // infinitif, « en », « y » (« pour vous‿aider », « de vous‿en parler »)
  const PREP_Z = ensZ("à de entre chez avec pour sans selon vers sur devant derrière parmi envers par après avant sous " +
    "dans malgré hormis sauf");
  const conjugueSeulZ = b => VERBES_Z.has(b) && !/^(?:être|avoir|aller)$/.test(b) || /(?:ons|ez|ent|ait)$/.test(b);
  // impératif en début de proposition, devant le pronom y ou en ; « en » est le pronom quand il finit la proposition ou
  // précède un de ces mots (« Allez-vous‿en ! », « servez-vous‿en pour »), sinon la préposition (« Pars en chasse »)
  const IMPERATIF_Z = ensZ("vas prends mets fais rends sers dis bois vends pars sors viens tiens reviens souviens cours " +
    "crois vois reprends apprends comprends attends entends descends réponds remets permets promets bats sois");
  const EN_PRONOM_Z = ensZ("plusse et ou mais pour aussi donc alors puis vite bien encore maintenant quelques plusieurs autant " +
    "davantage assez beaucoup peu trop plus moins soin");
  const pronomZ = (b2, b3) => b2 === "y" || b2 === "en" && (!b3 || EN_PRONOM_Z.has(b3));
  // noms en W (« Wabbit », réécrit « Ouabite » plus haut, « Ouassingue ») et mots du PNJ qui dit w pour r (« des
  // wechewches », réécrit « ouechèwches ») : jamais de liaison, comme devant une consonne
  const W_Z = new Set(Object.keys(MOTS).filter(k => /^w/i.test(k) && /^ou/i.test(MOTS[k])).map(k => MOTS[k].toLowerCase()));
  const nomWZ = w => /^(?:w|ouabb?it|ouaddict|ouakfou|ouassingue|ouapin|ouanchiao|ouamen|ouiki|ouappoout)/.test(w) || W_Z.has(w);
  const ELISION_Z = /^(?:(?:\p{L}*qu|[cdjlmnst])')+/u;   // « d'autres », « qu'ils », « jusqu'aux », « s'ils »
  const motZ = w => (w || "").replace(/’/g, "'").replace(/^'+/, "").toLowerCase();
  const baseZ = w => w.replace(ELISION_Z, "").split("-")[0];
  const garderZ = (av, w1, w2, w3, debut, question) => {
    const segs = w1.split("-"), seg = segs.pop(), el = (ELISION_Z.exec(seg) || [""])[0], b = seg.slice(el.length);
    const w0 = segs.length ? segs[segs.length - 1] : el ? el.slice(0, -1) : baseZ(av), b2 = baseZ(w2), b3 = baseZ(w3);
    const nom = !NON_NOM_Z.has(b2) && !conjugueZ(b2), propo = debut || /^(?:et|puis|alors|donc|mais|ou)$/.test(av);
    if (nomWZ(w2)) return false;
    if (b === "os" || /ss$/.test(b)) return true;                     // « os » (règle plus haut), s qui se dit
    if ((b === "temps" && (b2 === "en" || b2 === "à") && (b3 === "temps" || b3 === "autre")) ||
        ((b === "plus" || b === "moins" || b === "mieux") && b2 === "en" && b3 === b) ||
        (b === "pas" && b2 === "à" && b3 === "pas") || (b === "bas" && b2 === "en" && b3 === "haut") ||
        (NOMBRES_Z.has(b) && b2 === "à" && b3 === b) || (b === "plus" && b2 === "ou" && b3 === "moins") ||
        (b === "plus" && b2 === "est" && w0 === "qui") || (el === "d'" && b === "ores" && b2 === "et") ||
        ((b === "nous" || b === "vous") && b2 === "autres") || (b === "cas" && (b2 === "où" || b2 === "échéant")) ||
        (b === "uns" && /^(?:aux|après|avec|envers|entre)$/.test(b2) && (b3 === "autres" || b3 === "les")) ||
        (b === "bras" && b2 === "ouverts") || (b === "vis" && b2 === "à") || (b === "états" && b2 === "unis") ||
        (b === "champs" && b2 === "élysées") || (b === "mais" && b2 === "encore") ||
        (/^(?:bons|bonnes|vieux|grands)$/.test(b) && (b2 === "amis" || b2 === "amies"))) return true;   // « restés bons‿amis »
    if (segs.length && (b === "vous" || b === "nous" || b === "les" || b === "ils" || b === "elles" || b === "eux"))
      return b !== "ils" && b !== "elles" && b !== "eux" && propo && !question && pronomZ(b2, b3);   // « Allez-vous‿en ! »
    if (DET_Z.has(b)) return b !== "leurs" || !/^(?:les|des|aux)$/.test(w0);                     // « les leurs ont »
    if (PRON_Z.has(b)) return b !== "ils" && PREP_Z.has(w0) ? b !== "elles" && !conjugueSeulZ(b2) &&
      (b2 === "en" || b2 === "y" ? !conjugueSeulZ(b3) : !NON_NOM_Z.has(b2)) : b2 === "en" || b2 === "y" || !NON_NOM_Z.has(b2);
    if (b === "dans" || b === "chez" || b === "sous" || b === "dès" || b === "très") return true;
    if (b === "sans") return !infinitifZ(b2) && !VERBES_Z.has(b2);
    if (b === "plus" || b === "moins")                                // pas d'exclusion en -ent : « plus‿intelligent »
      return !NON_NOM_Z.has(b2) && !VERBES_Z.has(b2) && !infinitifZ(b2) && !/(?:aient|èrent|eront|eraient|erait|iront)$/.test(b2) &&
        !/^(?:envie|attention|attencion|effet|hommage)$/.test(b2);
    if (NOMBRES_Z.has(b) || DET_PRON_Z.has(b)) return nom;
    if (AVANT_Z.has(b) && (debut || el || DET_Z.has(w0) || DET_SG_Z.has(w0) || DET_PRON_Z.has(w0) || AVANT_CTX_Z.has(w0) ||
        AVANT_Z.has(w0))) return INVAR_Z.has(b) && (el === "l'" || DET_SG_Z.has(w0) || w0 === "à" || w0 === "en") ?
      !NON_NOM_Z.has(b2) && !VERBES_Z.has(b2) : nom;
    if (!el && propo && pronomZ(b2, b3) && (IMPERATIF_Z.has(b) || /(?:ons|ez)$/.test(b) && !/^(?:chez|assez|nez)$/.test(b)))
      return true;                                                    // « Allons‿y », « Prends‿en soin »
    return false;
  };
  const RE_Z = /(?<![\p{L}\p{N}'’-])([\p{L}'’-]*\p{L}[sxzSXZ])(\s+)(?=([aàâäeéèêëiîïoôöuùûüœæyhwAÀÂÄEÉÈÊËIÎÏOÔÖUÙÛÜŒÆYHW][\p{L}'’-]*))/gu;
  const sansLiaisonZ = t => t.replace(RE_PLURIEL_Z, plurielZ).replace(RE_Z, (m, w1, e, w2, i, s) => {
    const av = /([\p{L}'’-]+)\s+$/u.exec(s.slice(Math.max(0, i - 40), i)), ap = s.slice(i + m.length + w2.length, i + m.length + w2.length + 300);
    const w3 = /^\s+([\p{L}'’-]+)/u.exec(ap), fin = /[.!?…]/.exec(ap);
    return garderZ(motZ(av && av[1]), motZ(w1), motZ(w2), motZ(w3 && w3[1]), !av, !!fin && fin[0] === "?") ? m : w1 + e + "'";
  });
  window.sansLiaisonZ = sansLiaisonZ;
  window.prononcer = t => sansLiaisonZ(t
    .replace(/’/g, "'").replace(/(\p{L})‘(?=\p{L})/gu, "$1'")   // « n‘y », « d‘un » : apostrophe ouvrante au lieu de l'apostrophe
    // « Moâ », « toâ », « avoâr », « pouvoâr » (parler de certains PNJ, ~700 mots dans 15 000 répliques) : l'outil lisait
    // deux voyelles, « mo-a » [mɔa]. Écrit « wâ », on entend « moi » allongé (« mwâ ») ; « voâx », « Poâds » : x, ds muets.
    .replace(/(?<=\p{L})(?<![wW])[oO](?=[âÂ])/gu, o => (o === "O" ? "W" : "w")).replace(/(?<=\p{L}[wW][âÂ])(?:x|ds)(?!\p{L})/gu, "")
    // Élision devant un guillemet (« le nom stupide d'« autrement » », « À la fin d'« Entretemps… » ») : la lettre élidée,
    // séparée du mot, était lue comme son nom (« dé autrement »). Le guillemet est retiré pour la recoller au mot.
    .replace(/(?<!\p{L})((?:qu|jusqu|lorsqu|puisqu)|[cdjlmnst])'\s*[«"“]\s*(?=\p{L})/giu, "$1'")
    // Mots coupés ou censurés (« dans la m… », « cette f… », « un gr… », « autre ch… ») : la consonne seule était épelée
    // (« èm », « èf », « gé èr », « cé ache »). Écrite consonne + « eu » (comme le bégaiement), on entend le début du mot.
    // Minuscules seulement : « M… » peut être une initiale.
    .replace(/(?<![\p{L}\d'.-])(c|g|d|f|l|m|p|t|ch|gr|tr)(?=…|\.{3})/gu, (m, c) => (c === "c" ? "queu" : c === "g" ? "gueu" : c + "eu"))
    // Années négatives du lore (« −211 à 789 ») : le signe moins était lu « maïnusse » (anglais) ou sauté (« -211 ») ;
    // intervalles « An 24–26 » lus « vingt-quatre vingt-six » : « 24 à 26 ». (La page du jeu le fait déjà avant les chiffres.)
    .replace(/(?<![\p{L}\d])[−-](?=\d)/gu, "moins ").replace(/(\d)\s*[–—]\s*(?=\d)/g, "$1 à ")
    // « ≈ 1000 ans » était lu en anglais (« approximately ») ; « n° 33 » lu « ène » ; « ch. XXXII » (carte du lore) lu
    // « cé ache » : écrits « environ », « numéro », « chapitre ».
    .replace(/≈\s*/g, "environ ").replace(/(?<!\p{L})[nN][°º]\s*/gu, "numéro ")
    // « Hell Mina + Dark Vlad = <3 » (lore, chapitre de Dark Vlad) : lu « … plus Dark Vlad trois » (« = » muet, « <3 » lu
    // « trois »). « <3 » est un cœur, « = » se dit « égale ».
    .replace(/(?<![\p{L}\d<])<3(?!\d)/gu, "cœur").replace(/ = /g, " égale ")
    .replace(/(?<!\p{L})ch\.(?=\s*(?:[IVXL]+|\d+)(?![\p{L}\d]))/gu, "chapitre")
    // Incises : tirets « – et surtout – », parenthèses « (cesse de fredonner) », « Harmonie / Dissonance » étaient lus
    // d'une traite, sans pause ; écrits avec des virgules, ils ont la pause d'une incise. « (…) » -> « … ».
    // « hache(s) », « Épouse(s) » : la marque du pluriel était épelée (« hache ès ») ; elle est retirée.
    .replace(/(\p{L})\((?:s|e|es|x)\)(?!\p{L})/gu, "$1")
    .replace(/\(\s*(?:…|\.{3})\s*\)/g, "…").replace(/(^|\s+)\(\s*([^()]*?)\s*\)/g, ", $2,")
    // Parenthèse orpheline : la lecture du lore coupe la phrase à « …) » (« composants rares (eau vive, alliage
    // abyssal, pierre alchimique…), trouvé… ») et des répliques ne ferment pas la leur (« (Vu son état, il ne passera
    // pas la semaine. ») : la règle des incises ne s'appliquait pas et l'énumération était lue sans pause.
    // Une « ( » jamais fermée devient une virgule ; une « ) » jamais ouverte, en tête de morceau, est retirée.
    .replace(/\s*\((?=[^()]*$)/g, ", ").replace(/^([^()]*)\)/, "$1")
    .replace(/\s+[–—]\s+|^\s*[–—]\s*/g, ", ").replace(/\s+\/\s+/g, ", ")
    .replace(/^[\s,]+/, "").replace(/,(?:\s*,)+/g, ",").replace(/,\s*(?=[.!?;:]|$)/g, "")
    .replace(/(?<![\p{L}'])\p{Lu}{2,3}(?![\p{L}'])/gu, crie)
    // « XL » est une taille seulement après « plat », « taille »… (« un plat XL » : épelé « X L », l'outil disait
    // « quarante romain ») ; ailleurs c'est un numéro de chapitre (« XL », « XL, XLI ») : « 40 ».
    .replace(/(?<![\p{L}'-])(?=[IVXL]{2,}(?![\p{L}'-]))(?:XL|X{0,3})(?:IX|IV|V?I{0,3})(?![\p{L}'-])/gu, (r, i, s) =>
      (r.length < 2 || romain(r) < 2 ? r : r === "XL" && /(?:plat|taille|format|portion|pizza)s?\s+$/i.test(s.slice(0, i)) ? "X L" : String(romain(r))))
    // Dernier numéro d'une liste de chapitres (« aux chapitres VII, VIII et X ») : VII et VIII deviennent « 7, 8 »,
    // mais le X seul (une lettre, laissé pour « Monsieur X ») restait et était lu « ix ». Seulement juste après un
    // nombre et « , » ou « et ».
    .replace(/(?<=(?<![\p{L}\d])\d{1,2}(?:, | et ))[VX](?![\p{L}\d'’-]|\.[\p{L}\d])/gu, r => (r === "X" ? "10" : "5"))
    .replace(/(?<![\p{L}'-])([b-df-gj-np-tv-zç]{1,2})-(\p{L}+)/giu, begue)
    // Tic de gargouillis de certains PNJ (« escarmoucheglb », « monglb palais ») : lu à l'anglaise d'un bloc.
    // Rendu par un petit bruit de bulle après le mot (« escarmouche gloub ») ; « mglb' » seul -> « gloub ».
    .replace(/(\p{L}*)glbl?(?!\p{L})/gu, (m, w) => (/[aeiouyàâäéèêëîïôöùûüœæ]/iu.test(w) ? w + " gloub" : "gloub"))
    // « qu'honorer », « qu'Herdegrise » : « qu'h » est lu à l'anglaise (« kwh… ») ; le h est muet, il est retiré.
    .replace(/([Qq]u)'[hH](?=\p{L})/gu, "$1'")
    .replace(/\b(les|des|aux|Les|Des|Aux) Dix\b(?!-)/g, "$1 Disse")   // les Dix (les dieux) : « disse », pas « di »
    // « De plus, », « une fois de plus. », « en plus, », « en plus de » : « plus » veut dire « en outre », on dit « pluss »
    // (l'outil dit toujours « plu »). Pas dans « de plus en plus », « en plus grand », « plus de dix » (« plu », juste).
    .replace(/(?<!plus )\b([Dd]e|[Ee]n) plus(?=\s*[,.!?…;:]|\s*$)/g, "$1 plusse").replace(/(?<!plus )\b([Ee]n) plus(?= de\b| d')/g, "$1 plusse")
    // « en savoir plus. », « encore plus ! », « beaucoup plus, », « un peu plus » en fin de groupe : « plus » veut dire
    // « davantage », on dit « pluss » (l'outil dit « plu » même devant la ponctuation). Seulement après ces mots, où ce
    // n'est jamais la négation ; pas « J'en veux plus ! » (ambigu). Dans une phrase négative (« je ne peux pas en dire
    // plus », « je n'en sais pas plus »), on dit « plu » : pas de « ne », « n' » plus tôt dans le même morceau de phrase.
    .replace(/(?<!(?:^|[^\p{L}])[Nn](?:e |')[^.!?…;:,]*)(?<![\p{L}'-])((?:[Uu]n (?:petit )?peu|[Bb]eaucoup|[Vv]oire|[Ee]ncore|[Ee]n (?:savoir|dire|apprendre)(?: un peu)?) )plus(?=\s*(?:[.!?…,;:]|$))/gu, "$1plusse")
    // « à l'est », « vers l'Est » (le point cardinal) : lu « lè » comme le verbe ; écrit « l'este », lu « lèst ».
    // Pas « il l'est », « ne l'est pas » (verbe) : seulement après une préposition.
    .replace(/(?<!\p{L})(à|À|vers|Vers|de|De|par|pour|depuis|Depuis) l'([Ee])st(?![\p{L}-])/gu, "$1 l'$2ste")
    // « En fait, », « était en fait un… », « Au fait, » : on dit « fèt » ; l'outil dit « fè » comme « il en fait trop »
    // (verbe, laissé tel quel : seulement en tête de phrase, après une virgule, un verbe être ou « mais »).
    .replace(/(^|[.!?…«"]\s*|, |(?<!\p{L})(?:était|est|sont|étaient|serait|seraient|mais|Mais|agit|Bah|Hmm|Hum) )([Ee]n|[Aa]u) fait(?![\p{L}-])(?! de(?!\p{L})| d'| qu')/gu, "$1$2 faite")
    // « les fils d'Ecaflip », « fils aîné », « des fils et des filles », « des fils du feu », « les fils de Valdi »,
    // « ses fils capturer » : les enfants, pas les fils à coudre (« fil »). Liste fermée, relue au cas par cas
    // (« les fils du destin » restent des fils : « fil »).
    .replace(/(?<!\p{L})([Ff])ils(?= (?:d'Ecaflips?|d'Ouronigride|du Grand Dragon|de Bworks|aînés?|et des filles|de Valdi|du feu|capturer)(?!\p{L}))/gu, "$1isse")
    // Suivi d'un nom propre ou d'un parent (« fils de Prysmaradoth », « fils de la Mort », « Fils à moâ »), ou dans « un vrai
    // fils », « Premiers fils » : l'enfant aussi. Pas après « couper les » (les fils du destin que l'on coupe).
    .replace(/(?<!coup\p{L}* (?:les|ces|ses|des) )(?<!\p{L})([Ff])ils(?= (?:(?:de |d')\p{Lu}|de la Mort|(?:de|à) m[ow]â|du Grand|illégitime|direct|Goboune)(?!'))/gu, "$1isse")
    .replace(/(?<!\p{L})((?:vrai|[Pp]remiers|sacré de ses) )fils(?!\p{L})/gu, "$1fisse")
    // « Ce jardinier négligent a… » : l'adjectif ; l'outil lisait le verbe (« ils négligent »), impossible devant « a », « est ».
    .replace(/(?<!\p{L})([Nn])égligent(?= (?:a|est|était|avait)(?!\p{L}))/gu, "$1égligeant")
    // « Les pierres roulent », « les années s'écoulent » : après un nom, l'outil lisait « -lan » comme l'adjectif « violent ».
    // Tous les verbes en -olent, -oulent, -ulent ; les 16 adjectifs de Lexique sont laissés, et « ils / elles / qui » (déjà bien lus).
    .replace(/(?<!\p{L})(?<!(?:[Ii]ls|[Ee]lles|[Qq]ui) )(?!(?:non-)?(?:corp|d|flat|féc|ind|ins|op|pur|sanguin|somn|succ|truc|turb|v[iî]|vir|pulvér|bénév|malév)[ou]lent)(\p{L}*[^\P{L}aeiouyéèœ](?:ou|o|u)l)ent(?!\p{L})/giu, "$1e")
    // « tous ceux qui… », « de tous temps » : « tous » déterminant, [tu] ; l'outil disait [tus] comme le pronom (« ils sont tous là »).
    .replace(/(?<!\p{L})([Tt])ous (?=(?:ceux|temps)(?!\p{L}))/gu, "$1ou ")
    // « le premier à », « le dernier à partir » (nom, pas adjectif) : pas de liaison en r (l'outil disait « dernié-r-à »).
    // De même devant et, ou, en, y, avec, un verbe (« ce dernier a », « le premier est », « le premier et le dernier »,
    // « un dernier en stock »). Devant un nom, la liaison reste : « premier‿étage », « dernier‿espoir », « premier‿abord »,
    // et devant un participe pris comme nom, comme à l'oral : « le dernier‿arrivé », « le premier‿averti ».
    .replace(/(?<!\p{L})([Pp]remi|[Dd]erni)er (?=(?:à|au|aux|et|ou|où|en|y|avec|a|avait|aura|aurait|est|était|sera|serait|fut|eut)(?![\p{L}'’-]))/gu, "$1é ")
    .replace(/\b([Ee]mpri)son/g, "$1zzon")   // emprisonner, emprisonné… : le modèle avale le « z », doublé il s'entend
    // « Vas-y ! », « Allons-y, », « Allez-y. » : devant une ponctuation, l'outil épelait le y (« vas i grec »). Écrit « -zi »,
    // la liaison reste. En milieu de phrase (« vas-y voir ») c'était déjà juste : on n'y touche pas.
    .replace(/(?<=\p{L}[sz])-y(?=\s*(?:[.!?,;:…)»"]|$))/giu, "-zi")
    // Ordinaux en « -tième » (« huitième », « centième », « quarantième », « antépénultième ») : l'outil lisait le t comme
    // un s (« ui-sième », « cen-sième »), comme dans « essentiel ». Le t doublé garde le son [t].
    .replace(/(?<=(?:[Cc]en|[Qq]uaran|[Tt]ren|[Cc]inquan|[Ss]oixan|[Pp]énul|[Hh]ui))(?=tièmes?(?!\p{L}))/gu, "t")
    // « dix-neuvième » lu « di-neuvième » : le z de « dix-neuf » tombait ; il est écrit.
    .replace(/([Dd])ix-(?=neuvièmes?(?!\p{L}))/gu, "$1iz-")
    // « os » au pluriel se dit [o] après une liaison en z : « j'ai les os trop lourds », « lé zo tro lourds » ; après une
    // liaison en t ou sans liaison, il garde son [ɔs] : « cent os » (san toss), « un tas d'os », « besoin d'os », « quatre
    // os » (choix du propriétaire, 24/12). L'outil disait toujours [ɔs]. Écrit « zeau » : la consonne de liaison collée au
    // nom s'entend « lé zo », et sans s final rien ne se lie après (« des os à ronger »). Seulement après un déterminant
    // pluriel ou un nombre (avec au plus trois adjectifs de ADJ_OS entre eux), ou après « de » + un de ces adjectifs
    // (« faire de vieux os », « d'autres os ») ; jamais devant le son [o] (O_SUIT : « les os au pied », « lé zoss o pié »).
    // Ne bougent pas : le singulier (« un os », « l'os », « cet os », « le gros os », « de tout os »), « en os », « en chair
    // et en os », « poudre d'os », « tas d'os », « os divinatoires » sans déterminant, « sans os ».
    .replace(reOs, osPluriel)
    // « une vis », « serre la vis » : l'objet se dit [vis] ; l'outil disait « vi » (verbes voir, vivre). « je la vis » ne bouge pas.
    .replace(/(?<!\p{L})([Uu]ne|[Ss]err\p{L}+ la) vis(?![\p{L}-])/gu, "$1 visse")
    // « se fier à », « me fier aux apparences », « s'y fier » : le verbe se dit « fié » ; l'outil disait « fièr », comme
    // l'adjectif (« fier de toi », « un fier service » ne bougent pas : seulement après se, me, te, nous, vous, s'y…).
    .replace(/(?<!\p{L})((?:[SsMmTt]e|[Nn]ous|[Vv]ous|[SsMmTt]'y) )fier(?![\p{L}-])/gu, "$1fié")
    // « Aerafal pressent que… » (pressentir) était lu « presse » comme « ils pressent » ; devant « que » c'est pressentir
    // (« les fauves qui se pressent à l'entrée » ne bouge pas). « les pilleurs affluent dans… » (verbe) était lu comme le
    // nom « un affluent » ; après un mot au pluriel, c'est le verbe : « afflue ».
    .replace(/(?<!\p{L})([Pp]ress)ent(?= qu)/gu, "$1an").replace(/(?<=\p{L}[sx] )affluent(?!\p{L})/gu, "afflue")
    .replace(re, (m, a, w) => a + MOTS[w])
    // Mots à casse mêlée pour l'effet (voix des dieux : « SEUle COMPte LA disCORde », « LA plus TERriBLE des BAtaILLES »,
    // « OooOooOOh ») : l'outil épelait les morceaux en capitales (« S E U le », « C O M P te »). Remis en minuscules
    // (première lettre gardée), après le dictionnaire (« OooOooOOh », « ZolTAN » y sont). Pas les noms en deux morceaux
    // (« DofusDB », « GitHub », « DuGros », « mapJojotora »), les pseudos (« XxRamboPLxX ») ni les siècles (« VIe »).
    .replace(/\p{L}*(?:\p{Ll}\p{Lu}|\p{Lu}{2}\p{Ll})\p{L}*/gu, w =>
      (/^\p{Ll}*(?:\p{Lu}\p{Ll}+)+\p{Lu}*$|^Xx|xX$/u.test(w) || /^[IVXLC]+(?:e|er|ère|ème|es)$/.test(w) ? w
        : /^\p{Lu}/u.test(w) ? w.charAt(0) + w.slice(1).toLowerCase() : w.toLowerCase()))
    // Chant « Om » des Pandawas (« oOom… oooOOOmm… », « Oommmm… ») : après la remise en minuscules, « oom » était lu à
    // l'anglaise [uːm]. Écrit « ôm », on entend [om].
    .replace(/(?<!\p{L})([Oo])[Oo]+[Mm]+(?!\p{L})/gu, (m, o) => (o === "O" ? "Ôm" : "ôm"))
    // « roues », « joues », « jouent », « avouent » : lus sans leur « ou » (« rw », « jw ») ; écrits « oû », ils sont lus [u].
    .replace(/([oO])([uU])(es|ES|ent|ENT)(?!\p{L})/gu, (m, o, u, e) => o + (u === "U" ? "Û" : "û") + e)
    .replace(/([oO][uU])ï/g, "$1i").replace(/([oO][uU])Ï/g, "$1I")   // « ouïe », « inouï » : lus « wj » sans voyelle
    .replace(/\p{L}+(?:'\p{L}+)+/gu, recoller)
    // Seconde passe du dictionnaire : mots nés du recollage (« qu't'es » -> « ktes », lu sans voyelle). Aucune
    // réécriture n'est elle-même une entrée du dictionnaire : un mot n'est jamais réécrit deux fois.
    .replace(re, (m, a, w) => a + MOTS[w])
    // « -tion » au singulier et « -tionn- » (« confectionner », « collectionne », « mentionné », « la potion ») : après
    // « te », « lui », « vous »… l'outil lisait [tj] comme dans « nous portions » (38 mots sur 3 400). Ces mots se disent
    // toujours [sj] : écrits « cion » (« ctionn » : « csionn », « ccion » serait lu [tʃ]). Pas après s ou x (« question »,
    // « bastion »), ni « -tions » (« nous étions »), ni « -ction » au singulier (jamais lu [tj]).
    .replace(/(?<=\p{L})(?<![sSxXcC])t(?=ion(?:n|(?!\p{L})))/gu, "c").replace(/(?<=\p{L}[cC])t(?=ionn)/gu, "s")
    // Onomatopées sans voyelle (« Sssss… », « Rrrr… », « Kss », « GRR », « Ssssh », « Psst ») : l'outil les épelait
    // (« èss èss », « èr èr », « ka èss èss »). Seulement celles qui ont une lettre doublée ou sont faites de s, h, ks :
    // les messages codés (« qbsmfs ») restent épelés. Comme « Grreuh » sur la page : la consonne (et r, l, n, s) +
    // « euh » (« Seuh », « Rreuh », « Kseuh », « Greub ») ; « Psst » -> « Psitt ». « Hm », « Mmh », « mmhh » : « heum »
    // comme « Hum » (le h y était dit à l'anglaise ; les voix v2 n'en apprennent pas). « mm » (unité) ne bouge pas.
    .replace(/(?<![\p{L}'-])\p{L}{2,}(?![\p{L}'-])/gu, w => {
      if (/[aeiouyàâäéèêëîïôöùûüœæ]/iu.test(w) || (w === w.toUpperCase() && !/(RR|ZZ|SS|HH)/.test(w))) return w;
      if (/^[Mm]m+$/.test(w)) return w;   // « mm » : millimètres (« Mmm » est déjà « Hmm » avant d'arriver ici)
      if (/^(?:[Hh][hm]*m[hm]*|[Mm]m*h+)$/.test(w)) return /^\p{Lu}/u.test(w) ? "Heum" : "heum";
      if (!(/(\p{L})\1/iu.test(w) || /^(?:[Pp]s+t|[Ss]+h*|[Ss]h+|[Cc]h+|[Hh]+|[Kk]s+)$/u.test(w))) return w;
      const x = (w.charAt(0) + w.slice(1).toLowerCase()).replace(/(\p{L})\1+/giu, "$1").replace(/(?<=.)h/giu, "");
      if (/^[Pp]st$/.test(x)) return x.charAt(0) + "sitt";
      if (/^[SsCc]+h/.test(w)) return (/^\p{Lu}/u.test(w) ? "C" : "c") + "heuh";   // « Sssh », « Shhh », « Chhh » : chut, [ʃ]
      const m = /^(.[rlns]?)(.?)/iu.exec(x);
      return m[1] + (m[1].length === 1 && /^r/i.test(w) && /rr/i.test(w) ? "r" : "") + "eu" + (m[2] || "h");
    })
    // Liaisons (après le dictionnaire, sur les mots déjà réécrits) :
    // « l'Huppermage », « d'Huppermages » : le jeu traite le h comme muet (jamais « le Huppermage »), l'outil comme aspiré
    // (« les Huppermages » sans liaison, « un Huppermage » sans n). Sans le h, la liaison se fait ; « è » sinon « Upper »
    // est lu à l'anglaise.
    .replace(/(?<!\p{L})([Hh])upper(?=mag)/gu, (m, h) => (h === "H" ? "Upèr" : "upèr"))
    // « le héros est là », « un héros aussi généreux » : l'outil disait « le héroz est », liaison interdite au singulier.
    // Au pluriel (« des héros en herbe ») elle est rare à l'oral : le s est retiré dans les deux cas.
    .replace(/(?<![\p{L}'-])([Hh]éro)s(?= [aàâeéèêiîoôuùœh])/gu, "$1")
    // Nom au pluriel devant une voyelle (« les Bouftous ont », « des monstres attaquent ») : la liaison en z est retirée
    // par sansLiaisonZ (plus haut), appelée en dernier, avec les autres liaisons en z qui ne se font pas à l'oral.
    // « nez à nez » : locution figée, sans liaison (l'outil disait « nez-z-à-nez »).
    .replace(/(?<!\p{L})([Nn])ez à nez(?!\p{L})/gu, "$1é à né")
    .replace(reMuets, muet)
    // « de son ami », « de son‿aide » : après « de », l'outil prenait « son » pour le nom (le son), sans liaison en n
    // (« də sˈɔ̃ amˈi », ~230 fois) ; après « à », « et », « pour »… le possessif se liait déjà (« a sɔ̃n amˈi »). Une
    // espace insécable entre « de » et « son » le fait lire comme ailleurs : « də sɔ̃n amˈi » (h aspiré respecté :
    // « de son héros » reste sans liaison). Pas devant un petit mot (« pas de son ici » : le nom).
    .replace(/(?<![\p{L}'’-])([Dd]e) (?=son [aàâäeéèêëiîïoôöuùûüœæyhAÀÂÄEÉÈÊËIÎÏOÔÖUÙÛÜŒÆYH])(?!son (?:à|au|aux|et|ou|où|en|y|avec|est|a|ici|il|elle|on)(?![\p{L}'’-]))/gu, "$1\u00a0")
    // « chacun a », « chacun est », « chacun y » : pronom, sans liaison (l'outil disait « chacun-n-a »). Écrit « chacunh »
    // (comme « ponh » plus haut), il garde son [œ̃] sans n.
    .replace(/(?<![\p{L}'’-])([Cc]hacun) (?=[aàâäeéèêëiîïoôöuùûüœæyh])/gu, "$1h ")
    // Devant « et » : « tout et n'importe quoi », « le bien et le mal », « rien et », « un bon et un mauvais », « petit
    // et », « haut et fort », « l'un et l'autre » se disent sans liaison (l'outil disait « tout-t-et », « bien-n-et »).
    // Apostrophe devant « et », comme pour les liaisons en z. « vingt et un » garde la sienne.
    .replace(/(?<![\p{L}'’-])((?:[Ll]')?(?:[Tt]out|[Bb]ien|[Rr]ien|[Bb]on|[Pp]etit|[Gg]rand|[Hh]aut|[Uu]n)) (?=et(?![\p{L}'’-]))/gu, "$1 '")
    // « un ancien‿aventurier », « mon ancien‿atelier », « un très ancien‿alphabet » : adjectif devant le nom, liaison en n
    // que l'outil ne faisait pas (il la fait pour « bon », « certain », « prochain », « plein »). Écrit « ancienn » :
    // [ɑ̃sjɛ̃n], comme « bon‿ami » [bɔ̃n]. Seulement après un déterminant ou « très », devant une voyelle (pas devant un
    // h : « un ancien héros ») et pas devant un petit mot ou un verbe (« l'ancien et le nouveau », « l'ancien a dit »).
    .replace(/(?<![\p{L}'’-])((?:[Uu]n|[Dd]'un|[Mm]on|[Tt]on|[Ss]on|[Nn]otre|[Vv]otre|[Ll]eur|[Cc]et|[Qq]uel|[Cc]haque|[Aa]ucun|[Tt]rès) |[LlDd]')([Aa]ncien) (?=[aàâäeéèêëiîïoôöuùûüœæAÀÂÄEÉÈÊËIÎÏOÔÖUÙÛÜŒÆ])(?!(?:à|au|aux|et|ou|où|en|y|avec|est|a|ait|était|avait|sera|il|elle|on|ont|aussi|encore|alors|ici)(?![\p{L}'’-]))/gu, "$1$2n ")
    // « cent ans », « cent âmes » : liaison en t obligatoire, que l'outil ne faisait pas (« cen-an »). Liste fermée de noms :
    // « cent un », « cent onze » se disent sans liaison ; « deux cents ans » est déjà juste (z).
    .replace(/(?<!\p{L})(?<!(?:deux|trois|quatre|cinq|six|sept|huit|neuf) )([Cc])ent (?=(?:ans|âmes|hommes|années)(?!\p{L}))/gu, "$1ent-t-")
    // « vingt heures » : liaison en t manquée (« vingt ans » était déjà juste). Pas après un trait d'union : « quatre-vingt
    // heures » ne se lie pas.
    .replace(/(?<![\p{L}-])([Vv])ingt (?=heures(?!\p{L}))/gu, "$1ingte ")
    // « th » : l'outil de la page (plus ancien que celui de l'entraînement) lisait en anglais les mots qui en ont
    // (« labyrinthe » -> « labirinð », rythme, mythes, menthe, enthousiasme, authentique, psychopathe, Julith…, environ
    // 60 mots des textes, trouvés le 25/12). En français, « th » se dit [t] : écrit « t » (« te » en fin de mot, pour
    // que le t s'entende : « zénite », « Julite »). Gardé devant i + voyelle (« Pythie », où « ti » deviendrait [si]).
    .replace(/(?<=\p{L})([Tt])[Hh](?![iIyY][aeiouyéèêAEIOUYÉ])(\p{L}?)/gu, (m, t, suite) => t + (suite || "e"))
    .replace(/(?<!\p{L})([Tt])[Hh](?=[aeiouyéèêâôœAEIOUYÉÈ])/gu, "$1")
    // Titre entre guillemets après « quête », « livre », « succès », « chapitre », « titre » : les guillemets ne
    // donnent aucun son, le titre se collait au mot (« quête « Une ombre » » -> « kɛt yn ɔ̃bʁ ») et « quête » est le mot
    // courant le plus raté des bancs (29 fois sur 75 : « qu'est »). Une virgule avant et après le titre le détache.
    .replace(/(?<!\p{L})((?:[Qq]u[êe]tes?|[Ll]ivres?|[Ss]uccès|[Cc]hapitres?|[Tt]itres?)) ([«"“]\s?[^«»"“”]{2,80}?\s?[»"”])(?!\s*[,.;:!?…»])/gu, "$1, $2,")
    .replace(/(?<!\p{L})((?:[Qq]u[êe]tes?|[Ll]ivres?|[Ss]uccès|[Cc]hapitres?|[Tt]itres?)) (?=[«"“]\s?[^«»"“”]{2,80}?\s?[»"”])/gu, "$1, ")
    // Textes du jeu sans accents (« capturee », « poussee », « detachees ») : lus en anglais (« kaptʃəɹiː »).
    .replace(/(?<!\p{L})(\p{Ll}{2,})ee(s?)(?!\p{L})/gu, "$1ée$2")
    // Hoquet « hic » (écrit « hips ») : collé aux mots voisins, il se fond dans la phrase (Whisper ne l'entend qu'une
    // fois sur trois). Entouré de virgules, il est détaché par une petite pause.
    .replace(/(\p{L}*)([\p{L}\d,]?)(\s+)([Hh]ic)(?!\p{L})(\s*)(?=(\p{L})?)/gu, (m, avant, c, e, hic, apres, suite) =>
      /^(?:[Uu]n|[Ll]e|[Cc]e|[Dd]u|petit|seul|gros)$/.test(avant + c) ? m   // « un hic » (le nom) : pas de pause
        : avant + c + (avant + c && !(avant + c).endsWith(",") ? ", " : e) + hic + (suite ? ", " : apres))
    .replace(/(?<![\p{L}\d'’-])\p{L}{2,}(?![\p{L}\d'’-])/gu, bruit));   // bruits sans voyelle (voir plus haut) ; liaisons en z en dernier

  // Silences : certaines voix du modèle marquent plus d'une seconde de pause à une virgule (une virgule
  // parlée, c'est ~0,3 s). Tout silence de plus de 0,35 s au milieu de la phrase est ramené à 0,3 s.
  window.resserrer = (pcm, sr) => {
    const win = Math.round(sr * 0.01), nb = Math.floor(pcm.length / win), e = new Float32Array(nb);
    let max = 0;
    for (let k = 0; k < nb; k++) { let s = 0; for (let i = k * win; i < (k + 1) * win; i++) s += pcm[i] * pcm[i]; e[k] = Math.sqrt(s / win); if (e[k] > max) max = e[k]; }
    const seuil = max * 0.03, garde = 30, trop = 35, cuts = [];
    let deb = -1, vu = false;                       // vu : la parole a commencé (on ne touche pas au silence de tête)
    for (let k = 0; k <= nb; k++) {
      const calme = k < nb && e[k] < seuil;
      if (calme && deb < 0) deb = k;
      if (!calme) { if (deb >= 0 && vu && k < nb && k - deb > trop) cuts.push([(deb + garde / 2) * win, (k - garde / 2) * win]); deb = -1; if (k < nb) vu = true; }
    }
    if (!cuts.length) return pcm;
    const out = new Float32Array(pcm.length - cuts.reduce((n, [a, b]) => n + b - a, 0));
    let o = 0, from = 0;
    const joints = [];
    for (const [a, b] of cuts) { out.set(pcm.subarray(from, a), o); o += a - from; from = b; joints.push(o); }
    out.set(pcm.subarray(from), o);
    // Fondu de 5 ms de part et d'autre de chaque coupe (dans le silence) : sans lui, la jointure faisait parfois un
    // petit « tic » (saut de plus de 20 fois la variation normale d'un échantillon : 12 coupes sur 155, mesuré le 26/12).
    const f = Math.round(sr * 0.005);
    for (const j of joints) for (let i = 0; i < f; i++) { if (j - 1 - i >= 0) out[j - 1 - i] *= i / f; if (j + i < out.length) out[j + i] *= i / f; }
    return out;
  };

  // Retouches sur les sons (après espeak, avant le modèle), mesurées le 25/12 sur 15 000 textes du jeu :
  // - « eu » devant v : l'outil disait [ø] (« peuvent » entendu « peut », « neuve », « épreuve ») ; en français, [œ].
  // - t de liaison collé à une consonne (« attendent ici » -> « atɑ̃d-t-ici », « arrivent enfin », « mettent-t ») :
  //   le modèle avale le groupe ; retiré. Gardé quand le groupe existe dans de vrais mots (s-t, k-t, p-t, l-t, r-t :
  //   « juste ici », « acte », « adulte », « porte ») et dans l'inversion (« peuvent-ils », sans blanc).
  // - « rien » dit [ʁjɛ̃], jamais [ʁiɛ̃] (voir plus bas).
  // - Souffle après « ici, », « aussi, », « ainsi, », « merci, » : avant une virgule (ou ; :), le modèle prolongeait
  //   parfois le s à travers le i final (« iciz », ~15 % des lectures). Un blanc entre le i et la virgule le supprime
  //   (0 sur 128 essais, 4 voix), sans changer la montée de la voix ni la pause. Pas en fin de phrase (aucun souffle).
  // Part de hasard dans le son (noise_scale) : remplace celle de la fiche du modèle (0,667), qui est contrôlée par
  // empreinte et gardée par le navigateur. 0,2 : mots ratés 4,6 % -> 3,2 % (120 phrases, 14 voix, 29/12).
  window.HASARD_VOIX = 0.2;

  // - t final après « an », « on », « in » (« plante », « affronte », « présente ») : le modèle l'avale, surtout devant une
  //   voyelle. Doublé : 40 % de mots ratés -> 7 % (12 phrases neuves, 14 voix, 29/12). Pas sur le t de liaison (« ont
  //   avalé », « sont appelés », « vraiment utile »), que le doublement abîme (« on t'a vallé ») : LIAISON_T liste ces
  //   mots par le son. « monte » et « m'ont » se disent pareil : doublé seulement devant un petit mot (« monte à »).
  // - « te » après un mot fini par d ou t (« le Méryde te demande », « le monde te regarde ») : les deux sons se fondaient,
  //   « te » disparaissait. Un e léger entre les deux : 32 % de « te » perdus -> 6 %, puis 43 % -> 18 % sur 6 phrases neuves.
  const LIAISON_T = /(?<!^(?:a|kɔ̃)f)(ʁɔ̃|jɛ̃|[mvdʒ]ɑ̃|əzɑ̃|ənɑ̃)t$|^([smtdlnvfp]?ɔ̃|səɡɔ̃|[tkʁps]?ɑ̃|ɡʁɑ̃|.*pʁɑ̃|.*[tp]ɑ̃tɑ̃|s?ətɑ̃|setɑ̃|[tsmld]?atɑ̃|ɑ̃tɑ̃|depɑ̃|vɛ̃|sɛ̃|kɔ̃sɑ̃)t$/;
  const PETIT_MOT = /^[ˈˌ]?(a|o|ɛ|e|ɑ̃|œ̃n?|yn)$/;
  window.retoucherSons = ph => {
    const V = "[aeiouyɛɔøœəɑɐ]";
    return [...ph.join("")
      .replace(/ø(?=v)/g, "œ")
      .replace(new RegExp("([dvʒzbɡmnʃ])t(?= [ˈˌ]?" + V + ")", "g"), "$1")
      .replace(new RegExp("tt(?= [ˈˌ]?" + V + ")", "g"), "t")
      .replace(/(s[ˈˌ]?iː?)([,;:])/g, "$1 $2")
      // « rien » : en tête de phrase, après une consonne ou « n'ont », l'outil faisait deux syllabes, « ri-in » [ʁiɛ̃]
      // (222 fois sur 636 « rien » des textes du jeu et du lore) ; en français [ʁjɛ̃], une syllabe.
      .replace(/(^|[ -])ʁi(?=[ˈˌ]?ɛ̃)/g, "$1ʁj")
      .replace(/([dt])(?= tə-)/g, "$1ə")
      .replace(/([^ -]*̃)t(?=([ -]*)([^ -]*))(?![a-zɑɔəɛœøʁʃʒɡɲŋɥˈˌ])/g, (m, mot, blanc, suite) => {
        const nu = mot.replace(/[ˈˌ]/g, "") + "t", voyelle = blanc && /^[ˈˌ]?[aeiouyɛɔøœəɑɐ]/.test(suite);
        return voyelle && LIAISON_T.test(nu) && !(nu === "mɔ̃t" && PETIT_MOT.test(suite)) ? m : mot + "tt";
      })
      // z final devant une voyelle (« turquoise immense », « choses en l'état », « les amis ») : le modèle l'avalait.
      // Rattaché au mot suivant, comme on parle : mots en z ratés 21 % -> 3,5 % (79 répliques, 14 voix, 2 tirages, 29/12),
      // liaisons 1,0 % -> 0,8 %. Seulement le z : les autres consonnes y perdent.
      .replace(new RegExp("z(\\s)(?=[ˈˌ]?[aeiouyɛɔøœəɑ])", "g"), "$1z")];
  };

  // Bords d'une phrase : le modèle met 210 à 320 ms de silence au début et à la fin de chaque phrase (mesuré) ;
  // entre deux phrases, ~0,5 s de blanc. On garde debutMs avant la parole et finMs après (fondu de 10 ms : pas de
  // clic) ; pauseFin donne la fin selon la ponctuation : ~550 ms de blanc entre deux phrases avec les 20 ms de début
  // (choisi à l'oreille le 25/12 parmi 120, 180, 270 et 550 ms). Parole : énergie > 3 % du maximum.
  window.rognerBords = (pcm, sr, debutMs, finMs) => {
    const win = Math.round(sr * 0.01), n = Math.floor(pcm.length / win);
    if (n < 3) return pcm;
    const e = new Float32Array(n); let mx = 0;
    for (let i = 0; i < n; i++) { let q = 0; for (let j = i * win; j < (i + 1) * win; j++) q += pcm[j] * pcm[j]; e[i] = Math.sqrt(q / win); if (e[i] > mx) mx = e[i]; }
    let a = 0, b = n - 1; const seuil = mx * 0.03;
    while (a < n && e[a] <= seuil) a++;
    while (b > a && e[b] <= seuil) b--;
    if (a >= b) return pcm;
    // Consonne faible en bord de phrase (« Fais », « Fuyez », « Remets », « -sse » final) : elle reste sous les 3 % et
    // était coupée (jusqu'à 120 ms de « f », mesuré le 26/12). On recule (et on avance) tant que l'énergie reste
    // au-dessus de -48 dB du maximum, sans trou, 120 ms au plus. Un souffle séparé de la parole par un creux reste coupé.
    const bas = mx * 0.004; let a2 = a, b2 = b;
    while (a2 > 0 && a - a2 < 12 && e[a2 - 1] > bas) a2--;
    while (b2 < n - 1 && b2 - b < 12 && e[b2 + 1] > bas) b2++;
    const from = debutMs == null ? 0 : Math.max(0, a2 * win - Math.round(sr * debutMs / 1000));
    // Fin : le modèle ne laisse que ~0,3 s de silence ; au-delà, on complète par du silence.
    // (la fin de la parole est mesurée au seuil de 3 % : le blanc entre deux phrases ne change pas ; seule une fin
    // faible plus longue que finMs, aux coupures de quickStart, est gardée en entier, plus 20 ms)
    const to = finMs == null ? pcm.length : Math.max((b + 1) * win + Math.round(sr * finMs / 1000), (b2 + 1) * win + Math.round(sr * 0.02));
    const out = new Float32Array(to - from); out.set(pcm.subarray(from, Math.min(to, pcm.length)));
    const f = Math.min(Math.round(sr * 0.01), out.length >> 2), bout = Math.min(to, pcm.length) - from;
    if (finMs != null && to <= pcm.length) for (let i = 0; i < f; i++) out[out.length - 1 - i] *= i / f;
    else if (finMs != null) for (let i = 0; i < f && bout - 1 - i >= 0; i++) out[bout - 1 - i] *= i / f;
    if (debutMs != null) for (let i = 0; i < f; i++) out[i] *= i / f;
    return out;
  };
  window.pauseFin = t => {
    const f = String(t).replace(/[\s»"”')\]*]+$/u, "");
    return /(?:…|\.\.\.)$/.test(f) ? 650 : /[?!]$/.test(f) ? 560 : /\.$/.test(f) ? 530 : /[,;:—]$/.test(f) ? 300 : 450;
  };

  // Volume : le modèle ne sort pas toutes les voix au même niveau (javert ~8 dB sous fr-21, mesuré). Chaque phrase
  // est ramenée à ~-19 dBFS sur ses passages parlés, sans dépasser 0,95 en crête ni multiplier par plus de 4.
  window.egaliser = pcm => {
    const win = 512, nb = Math.floor(pcm.length / win);
    let s = 0, n = 0, pic = 0;
    for (let k = 0; k < nb; k++) {
      let e = 0;
      for (let i = k * win; i < (k + 1) * win; i++) e += pcm[i] * pcm[i];
      e /= win; if (e > 1e-4) { s += e; n++; }
    }
    for (let i = 0; i < pcm.length; i++) { const a = Math.abs(pcm[i]); if (a > pic) pic = a; }
    if (!n || !pic) return pcm;
    const g = Math.min(0.112 / Math.sqrt(s / n), 0.95 / pic, 4);
    if (Math.abs(g - 1) < 0.06) return pcm;
    const out = new Float32Array(pcm.length);
    for (let i = 0; i < pcm.length; i++) out[i] = pcm[i] * g;
    return out;
  };
})();
