import json
D = '2026-11-28'
def R(name, title, tags, time, mins, serv, note, items, steps, groups=None):
    return dict(slug=f'2026/11/{name}', title=title, published=D, tags=tags, image='', time=time, minutes=mins, servings=serv, note=note,
                groups=groups or [dict(name='', items=items)], steps=steps)
N = [
R('enkel-guacamole','Enkel guacamole',['Meksikansk','Tilbehør'],'10 min',10,'4 personer','Grov guacamole som passer til taco, nachos og quesadillas',
  ['3 modne avokado','1/2 rødløk, finhakket','1 jalapeño, uten frø, finhakket','1 tomat, frøene fjernet og hakket','Saften av 1 lime','1 neve koriander, hakket','1/2 ts salt'],
  ['Del avokadoene, ta ut steinen og skje innmaten over i en bolle.','Mos avokadoen med en gaffel, men la den være litt grov.','Rør inn løk, jalapeño, tomat, koriander, limesaft og salt.','Smak til med mer lime eller salt. Server med en gang, eller legg en plastfilm tett over overflaten så den ikke brunes.']),
R('quesadillas','Quesadillas med kylling og svarte bønner',['Meksikansk','Kylling'],'20 min',20,'2–4 personer','En god måte å bruke opp rester av kylling eller carnitas',
  ['4 store tortillalefser','250 g revet ost (cheddar eller mozzarella)','300 g kokt kylling eller carnitas, strimlet','1 boks svarte bønner (400 g), skylt','1 jalapeño, finhakket','1 ss olje','Til servering: salsa, rømme og lime'],
  ['Bland kylling, bønner og jalapeño i en bolle.','Legg ost og fyll på halve tortillaen, brett den sammen.','Varm en stekepanne på middels varme med litt olje.','Stek hver quesadilla 2–3 minutter på hver side til osten har smeltet og lefsen er gyllen.','Skjær i trekanter og server med salsa, rømme og limebåter.']),
R('mangosalsa','Mangosalsa',['Meksikansk','Tilbehør'],'15 min',15,'4 personer','Søt og syrlig salsa til fisk, kylling og taco',
  ['2 modne mango, i små terninger','1 rød paprika, i små terninger','1/2 rødløk, finhakket','1 jalapeño, finhakket','Saften av 2 lime','1 neve koriander, hakket','Salt'],
  ['Skjær mango og paprika i små terninger og finhakk løk og jalapeño.','Bland alt i en bolle med limesaft og koriander.','Smak til med salt og la den stå 10 minutter så smakene trekker.']),
R('rask-mangosalsa','Rask mangosalsa med agurk og mynte',['Meksikansk','Tilbehør'],'10 min',10,'2 personer','En friskere og raskere variant uten paprika',
  ['1 mango, i terninger','1/2 agurk, i terninger','1/2 rødløk, i tynne skiver','1/2 chili, finhakket','Saften av 1 lime','1 neve mynte, hakket','1 klype salt'],
  ['Skjær mango og agurk i terninger og skiv løken tynt.','Bland alt sammen med limesaft, chili og mynte.','Smak til med salt og server med en gang, gjerne med tortillachips.']),
R('hjemmelaget-tortillalefser','Hjemmelagde tortillalefser',['Meksikansk','brød'],'45 min',45,'8 lefser','Myke lefser som er raske å lage, uten heving',
  ['300 g hvetemel','1 ts salt','1 ts bakepulver','3 ss olje','1,8 dl lunket vann'],
  ['Bland mel, salt og bakepulver i en bolle.','Rør inn olje og vann og elt til en myk, glatt deig. Dekk til og la den hvile i 20–30 minutter.','Del deigen i 8 like deler og kjevle hver ut til en tynn, rund lefse.','Stek i en tørr, varm panne i 30–60 sekunder på hver side til de får brune flekker.','Legg dem i et rent kjøkkenhåndkle så de holder seg myke.']),
R('enkel-tomatsaus','Enkel tomatsaus',['Italiensk','Pasta'],'30 min',30,'4 personer','Grunnsaus til pasta, pizza og kjøttboller',
  ['3 ss olivenolje','1 løk, finhakket','3 fedd hvitløk, hakket','2 bokser hakkede tomater (à 400 g)','1 ts sukker','1 ts salt','1 ts tørket oregano','1 neve fersk basilikum'],
  ['Surr løk i olivenolje på middels varme i 5 minutter til den er myk.','Tilsett hvitløk og surr i ett minutt.','Hell i tomatene, og tilsett sukker, salt og oregano.','La det småkoke uten lokk i 20 minutter, til saucen har tyknet.','Rør inn basilikum rett før servering.']),
R('tomat-mozzarella-salat','Tomat- og mozzarellasalat',['Italiensk','salat'],'10 min',10,'4 personer','Enkel salat der tomatene må være modne',
  ['4 modne tomater','2 kuler mozzarella (à 125 g)','1 neve fersk basilikum','3 ss olivenolje','1 ss balsamicoeddik','Salt og pepper'],
  ['Skjær tomater og mozzarella i skiver.','Legg dem om hverandre på et fat med basilikumblader imellom.','Drypp over olivenolje og balsamico, og smak til med salt og pepper.']),
R('enkel-pastasalat','Enkel pastasalat med feta og oliven',['Italiensk','Pasta','salat'],'25 min',25,'4–6 personer','Fin til buffet, matpakke og piknik',
  ['300 g fusilli','200 g cherrytomater, halvert','1/2 agurk, i terninger','100 g fetaost, i terninger','80 g svarte oliven','1/2 rødløk, tynt skåret','3 ss olivenolje','2 ss rødvinseddik','1 ts tørket oregano','Salt og pepper'],
  ['Kok pastaen etter anvisningen på pakken. Skyll i kaldt vann og la den renne godt av.','Rør sammen olivenolje, eddik, oregano, salt og pepper til dressing.','Bland pasta, tomat, agurk, løk og oliven med dressingen.','Vend inn fetaosten til slutt. Server kald eller romtemperert.']),
R('hjemmelaget-potetmos','Hjemmelaget potetmos',['Hverdag','Tilbehør'],'35 min',35,'4 personer','Kremet mos som er god til både kjøtt og fisk',
  ['1 kg melne poteter, skrelt og delt i biter','100 g smør','1,5 dl varm melk','1 ts salt','Litt muskatnøtt','Gressløk til pynt'],
  ['Kok potetene møre i lettsaltet vann, ca. 20 minutter. Hell av vannet og la dem dampe noen minutter.','Mos potetene med en potetpresse eller stapper mens de er varme.','Rør inn smør og varm melk litt etter litt til moset blir kremet.','Smak til med salt og muskat, og dryss over gressløk.']),
R('klassisk-potetsalat','Klassisk potetsalat',['Hverdag','Tilbehør','salat'],'40 min',40,'6 personer','Passer til grillmat og pølser',
  ['1 kg fast potet','1 rødløk, finhakket','3 ss majones','2 ss rømme','1 ss sennep','2 ss hvitvinseddik','2 sylteagurker, finhakket','Gressløk','Paprikapulver til pynt','Salt og pepper'],
  ['Kok potetene møre med skall, ca. 20 minutter. La dem avkjøles litt og skrell dem.','Skjær potetene i biter og vend dem i hvitvinseddik mens de er lune.','Bland majones, rømme og sennep, og vend inn løk og sylteagurk.','Rør forsiktig sammen med potetene, og smak til med salt og pepper.','Dryss over gressløk og paprikapulver. Smaker best etter en times kjøling.']),
R('grillet-kyllinglar','Grillede kyllinglår med sitron og hvitløk',['Hverdag','Kylling'],'50 min + marinering',110,'4 personer','Kan også stekes i ovnen på 200 °C',
  ['4 kyllinglår med skinn og bein','3 ss olivenolje','Saften og skallet av 1 sitron','4 fedd hvitløk, knust','1 ss paprikapulver','1 ts salt','2 kvister rosmarin eller timian','Sitron til servering'],
  ['Bland olivenolje, sitron, hvitløk, paprika, salt og urter, og vend kyllinglårene i marinaden. La stå minst 1 time i kjøleskapet, gjerne over natten.','Grill lårene med lokk på indirekte varme, skinnsiden opp, i 35–40 minutter. Snu et par ganger mot slutten for å få fin farge.','Kyllingen er ferdig når kjernetemperaturen er 75 °C og saften er klar.','La kjøttet hvile noen minutter og server med sitronbåter.']),
R('ovnsbakt-kylling-pesto','Ovnsbakt kylling med pesto og cherrytomater',['Italiensk','Kylling'],'50 min',50,'4 personer','Alt i én form, så oppvasken blir liten',
  ['6 kyllinglår med skinn','3 ss grønn pesto','400 g små poteter, halvert','250 g cherrytomater','1 hel hvitløk, delt i fedd med skall','2 ss olivenolje','Salt og pepper'],
  ['Skru ovnen til 200 °C.','Vend kyllinglårene i pesto og legg dem i en ildfast form sammen med poteter, tomater og hvitløk.','Drypp over olivenolje og krydre med salt og pepper.','Stek midt i ovnen i 40–45 minutter til kyllingen er gjennomstekt og potetene er møre.','Skjær av et stykke fra et av lårene for å sjekke at kjøttet er gjennomstekt og saften er klar.']),
R('grillede-gronnsaker','Grillede grønnsaker',['Hverdag','Tilbehør'],'25 min',25,'4 personer','Fint tilbehør til alt fra kylling til fisk',
  ['2 squash, i lange skiver','1 aubergine, i skiver','2 paprika, i store biter','1 rødløk, i båter','1 bunt grønn asparges','3 ss olivenolje','Salt og pepper','Sitron til servering'],
  ['Vend grønnsakene i olje, salt og pepper.','Grill på middels høy varme i 3–5 minutter på hver side til de er møre og har fine grillstriper.','Legg på et fat og klem over litt sitron.']),
R('stekte-gronnsaker-ovn','Ovnsstekte grønnsaker',['Hverdag','Tilbehør'],'40 min',40,'4 personer','Bruk det du har av rotgrønnsaker og kål',
  ['3 gulrøtter, i staver','1 brokkoli, delt i buketter','1 squash, i terninger','1 rødløk, i båter','1 rød paprika, i biter','4 fedd hvitløk, med skall','3 ss olivenolje','2 kvister rosmarin','Salt og pepper'],
  ['Skru ovnen til 220 °C.','Vend alle grønnsakene i olje, salt, pepper og rosmarin og fordel dem på et stekebrett.','Stek i 25–30 minutter og rør rundt halvveis, til grønnsakene er møre og har fått farge.']),
R('hvitloksbaguetter','Hvitløksbaguetter',['brød','baguette'],'15 min',15,'4 personer','Smaker godt til pasta og grillmat',
  ['2 baguetter','100 g romtemperert smør','4 fedd hvitløk, finhakket eller revet','1 neve persille, hakket','1/2 ts salt'],
  ['Skru ovnen til 200 °C.','Rør sammen smør, hvitløk, persille og salt.','Skjær baguettene på skrå uten å skjære helt gjennom, og smør hvitløkssmør i snittene.','Stek i ovnen i 8–10 minutter til brødet er sprøtt og smøret har smeltet.']),
R('syltet-rodlog','Syltet rødløk',['Meksikansk','Tilbehør'],'15 min + 1 time',75,'1 glass','Godt på taco, burgere og salater',
  ['2 rødløk, i tynne skiver','1,5 dl eplecidereddik','1 dl vann','1 ss sukker','1 ts salt','1 laurbærblad'],
  ['Pakk løkskivene i et rent glass.','Kok opp eddik, vann, sukker, salt og laurbærblad til sukkeret har løst seg.','Hell laken over løken så den dekkes helt.','La stå i minst 1 time før bruk. Holder seg i kjøleskapet i 2–3 uker.']),
]
SEO = {
'enkel-guacamole':('Enkel guacamole med lime og koriander','Fersk guacamole på modne avokado, lime, koriander og jalapeño. Klar på 10 minutter og perfekt til taco, nachos og quesadillas.'),
'quesadillas':('Quesadillas med kylling og svarte bønner','Sprø quesadillas fylt med kylling, svarte bønner, jalapeño og ost. Klar på 20 minutter og en fin måte å bruke opp rester.'),
'mangosalsa':('Mangosalsa med lime og koriander','Søt og syrlig mangosalsa med paprika, rødløk, jalapeño og lime. Fersk salsa til fisk, kylling og taco, klar på 15 minutter.'),
'rask-mangosalsa':('Rask mangosalsa med agurk og mynte','En frisk og lett mangosalsa med agurk, mynte, chili og lime. Klar på 10 minutter og god til fisk, taco og grillmat.'),
'hjemmelaget-tortillalefser':('Hjemmelagde tortillalefser uten heving','Myke tortillalefser av mel, bakepulver, olje og vann. Ingen heving, bare 45 minutter, og de er mye bedre enn kjøpte.'),
'enkel-tomatsaus':('Enkel tomatsaus til pasta og pizza','Enkel tomatsaus av hakkede tomater, løk, hvitløk og basilikum. Småkoker på 20 minutter og passer til pasta, pizza og kjøttboller.'),
'tomat-mozzarella-salat':('Tomat- og mozzarellasalat med basilikum','Klassisk caprese med modne tomater, mozzarella, basilikum, olivenolje og balsamico. Ferdig på 10 minutter.'),
'enkel-pastasalat':('Enkel pastasalat med feta og oliven','Pastasalat med fusilli, cherrytomater, agurk, fetaost og oliven i en enkel dressing. Fin til buffet, piknik og matpakke.'),
'hjemmelaget-potetmos':('Hjemmelaget potetmos – kremet og luftig','Kremet potetmos med smør, varm melk og muskat. Enkel oppskrift som passer til kjøtt og fisk og er klar på 35 minutter.'),
'klassisk-potetsalat':('Klassisk potetsalat med rødløk og sennep','Kremet potetsalat med rødløk, sennep, sylteagurk og gressløk. Perfekt tilbehør til grillmat og pølser. Lages på 40 minutter.'),
'grillet-kyllinglar':('Grillede kyllinglår med sitron og hvitløk','Saftige grillede kyllinglår marinert i sitron, hvitløk og paprika. Kan også stekes i ovnen. Enkel oppskrift for fire.'),
'ovnsbakt-kylling-pesto':('Ovnsbakt kylling med pesto og cherrytomater','Kyllinglår bakt i ovnen med grønn pesto, poteter, cherrytomater og hvitløk. En enkel form-middag som er ferdig på 50 minutter.'),
'grillede-gronnsaker':('Grillede grønnsaker med squash og asparges','Grillede grønnsaker med squash, aubergine, paprika, rødløk og asparges. Raskt og godt tilbehør til kjøtt og fisk.'),
'stekte-gronnsaker-ovn':('Ovnsstekte grønnsaker med rosmarin','Ovnsstekte grønnsaker med gulrot, brokkoli, squash og hvitløk. Enkelt og smakfullt tilbehør som lages i én form på 40 minutter.'),
'hvitloksbaguetter':('Hvitløksbaguetter med persille','Sprø hvitløksbaguetter med smør, hvitløk og persille. Ferdig på 15 minutter og perfekt til pasta og grillmat.'),
'syltet-rodlog':('Syltet rødløk – rask og enkel','Syltet rødløk av eplecidereddik, sukker og salt. Klar etter en time og god på taco, burgere og salater.'),
}
IMG = {f'2026/11/{n}': n.replace('gronnsaker','gronnsaker') for n in SEO}
IMG['2026/11/grillede-gronnsaker'] = 'grillede-gronnsaker'
IMG['2026/11/stekte-gronnsaker-ovn'] = 'stekte-gronnsaker-ovn'
IMG['2026/11/syltet-rodlog'] = 'syltet-rodlog'
IMG['2026/11/hvitloksbaguetter'] = 'hvitloksbaguetter'
r = json.load(open('data/recipes.json'))
if not any(x['slug'].startswith('2026/') for x in r):
    r += N
    json.dump(r, open('data/recipes.json', 'w'), ensure_ascii=False, indent=1)
s = json.load(open('data/seo.json')); i = json.load(open('data/images.json'))
for k, (t, d) in SEO.items(): s[f'2026/11/{k}'] = {'t': t, 'd': d}
i.update(IMG)
json.dump(s, open('data/seo.json', 'w'), ensure_ascii=False, indent=1); json.dump(i, open('data/images.json', 'w'), indent=1)
for k, (t, d) in SEO.items():
    if len(t) + 11 > 66 or not 100 <= len(d) <= 160: print(len(t) + 11, len(d), k)
