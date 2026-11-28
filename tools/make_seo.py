import json
S = {
'2017/12/dorado-med-tomatsalsa': ('Dorado med tomatsalsa – rask fiskemiddag', 'Stekt dorado med varm salsa av cherrytomater, oliven, koriander og basilikum. Ferdig på 30 minutter og funker med annen hvit fisk.', '2 porsjoner'),
'2017/12/ishavsrye-med-salsa-verde': ('Ishavsrøye med salsa verde', 'Stekt ishavsrøye med en syrlig salsa verde av urter, chili, sitron og eddik. En enkel fiskeoppskrift som er ferdig på 45 minutter.', ''),
'2017/12/laks-med-rdbetesalsa': ('Laks med rødbetesalsa og feta', 'Laksefilet med salsa av rødbeter, fetaost og lime. Tar bare 15 minutter og passer til hverdag og gjester.', '2 porsjoner'),
'2018/01/breiflabb-med-sitronvinaigrette': ('Breiflabb med sitronvinaigrette og estragon', 'Breiflabb krydret med five spice og servert med frisk vinaigrette av grønt eple, sitron, vårløk og estragon. Ferdig på 20 minutter.', ''),
'2018/01/cacciatore': ('Kylling cacciatore – italiensk kyllinggryte', 'Kyllinglår som småkoker i tomat, paprika, løk og hvitløk til de er møre. Italiensk gryterett på rundt 2 timer, god med pasta eller brød.', ''),
'2018/01/steinbit-med-varlk-og-chili': ('Steinbit med vårløk, ingefær og chili', 'Steinbit med en kraftig saus av ingefær, chili, hvitløk, vårløk og soyasaus. Enkel asiatisk fiskerett på 30 minutter.', ''),
'2018/02/kveite-med-squashmix': ('Kveite med squashmix og sitron', 'Stekt kveite med en lett blanding av squash, vårløk og sitron. En rask og lett fiskemiddag på 15 minutter.', '2 porsjoner'),
'2018/02/larb-moo-asiatisk-svinekjtt': ('Larb moo – thailandsk svinekjøttsalat', 'Larb moo er en fersk thailandsk salat med svinekjøttdeig, lime, fishsauce, mynte og chili. Skarp, syrlig og ferdig på 30 minutter.', ''),
'2018/02/pad-kra-pao-spicy-kjttdeig_27': ('Pad kra pao – spicy thai kjøttdeig', 'Pad kra pao med kjøttdeig, mye hvitløk og chili, oystersaus og holy basil. Thailands favoritt hverdagsrett, klar på 30 minutter.', ''),
'2018/02/pico-de-gallo': ('Pico de gallo – fersk tomatsalsa', 'Pico de gallo av hakkede tomater, løk, jalapeño, koriander og lime. Fersk salsa til taco, nachos og grillmat på 5 minutter.', ''),
'2018/02/rask-syltet-kal': ('Rask syltet kål med eplecidereddik', 'Syltet kål med eplecidereddik, hvitløk og chili som er klar etter noen timer. Sprøtt og surt tilbehør til taco og carnitas.', ''),
'2018/02/som-tam-grnn-papayasalat': ('Som tam – grønn papayasalat', 'Thailandsk grønn papayasalat med lime, fishsauce, palmesukker, chili og peanøtter. Kan lages med kål i stedet for papaya. 20 minutter.', ''),
'2018/02/thai-omelett': ('Thai omelett med soyasaus og svinekjøtt', 'Superenkel thai omelett med egg, soyasaus og svinekjøtt. Sprø i kantene og ferdig på 10 minutter. God med ris.', ''),
'2018/03/sei-med-paprika-og-spinat': ('Sei med paprika og spinat', 'Seifilet stekt med paprika, spinat, sjalottløk, sitron og persille. En lett og billig fiskemiddag som er ferdig på 30 minutter.', ''),
'2018/04/rdspette-med-ingefr-og-soya': ('Rødspette med ingefær og soya', 'Rødspette bakt i bakepapir med ingefær, gulrot, soyasaus, sitron og thai basilikum. Delikat asiatisk fiskerett på 40 minutter.', ''),
'2018/04/isgalt-med-gulerotpure-og-sopp': ('Isgalt med gulrotpuré og shiitake', 'Isgalte stekt i smør og servert med silkemyk gulrotpuré, potet og shiitakesopp. En restaurantaktig fiskerett til to på 45 minutter.', ''),
'2018/07/maissalat-til-taco': ('Maissalat til taco – mexicansk majssalat', 'Mexicansk maissalat av grillet mais, lime og majones til taco og grillmat. Enkelt tilbehør til 6–8 personer på 30 minutter.', ''),
'2018/08/pizzadeig': ('Pizzadeig til langpanne – enkel oppskrift', 'Enkel pizzadeig med mel, pizzagjær, olje og lunket vann til én langpanne. Kan stå over natten for ekstra god smak.', ''),
'2018/08/pizzasaus-1-fersk': ('Pizzasaus av ferske tomater', 'Hjemmelaget pizzasaus av cherrytomater, tomat, hvitløk og løk med cumin og chili, surret i panne. Fersk og full av smak.', ''),
'2019/08/pasta-med-reker': ('Pasta med reker, hvitløk og chili', 'Rask pasta med reker, hvitløk, smør, parmesan, chili og sitron. En enkel rett til hverdag eller gjester som er klar på 20 minutter.', ''),
'2021/04/brownied': ('Brownies – seige sjokoladebrownies', 'Seige og saftige brownies med kakaopulver, brunt sukker og smør. Enkel oppskrift på sjokoladekake som er ferdig på 35 minutter.', ''),
'2021/04/carnitas': ('Carnitas – saftig svineknoke til taco', 'Mør carnitas av svineknoke med appelsin, lime, cola og krydder. Lang tilberedning og perfekt i tortilla med salsa.', ''),
'2021/04/deig-som-passer-til-alt-fra-burgerbrd': ('Grunndeig til burgerbrød og pizzaboller', 'En allsidig gjærdeig til hjemmelagde burgerbrød, pizzaboller og pizzasnurrer. Enkel oppskrift som gir luftige og myke brød.', ''),
'2021/04/hjemmelaget-baguette': ('Hjemmelaget baguette – enkel oppskrift', 'Sprø hjemmelaget baguette av bare mel, gjær, salt og vann. Enkel oppskrift som gir tre baguetter på 1 time og 20 minutter.', ''),
'2021/04/hjemmelaget-pasta': ('Hjemmelaget pasta med egg', 'Hjemmelaget ferskpasta av mel, egg og salt. Enkel grunnoppskrift som gir pasta til 4 personer på 40 minutter.', ''),
'2021/04/kanelboller-fungerer-egentlig-for-alle': ('Kanelboller – deig for alle søte boller', 'Myke kanelboller med brunt sukker og smør. Grunndeigen funker til alle søte gjærboller og gir fine, luftige resultater.', ''),
'2021/04/pitabrd': ('Pitabrød – enkel oppskrift med gjær', 'Hjemmelagde pitabrød av mel, gjær og vann som hever seg og blir luftige i lommen. Enkel oppskrift som gir 8 brød på 1 time.', ''),
}
r = json.load(open('data/recipes.json'))
assert set(S) == {x['slug'] for x in r}, set(x['slug'] for x in r) ^ set(S)
out = {k: {'t': v[0], 'd': v[1], **({'y': v[2]} if v[2] else {})} for k, v in S.items()}
for k, v in out.items():
    full = len(v['t']) + 11
    print(full, len(v['d']), k.split('/')[-1]) if full > 62 or not 110 <= len(v['d']) <= 160 else None
json.dump(out, open('data/seo.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'ga_id': '', 'adsense': 'ca-pub-0449379662558622'}, open('data/site.json', 'w'), indent=1)
