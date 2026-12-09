"""Přidá do data/*.json Akt IV „Za humny“ (idempotentní – běží nad čistými daty z Aktu I–III)."""
import json, os, copy
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
def L(n): return json.load(open(os.path.join(R, n), encoding="utf-8"))
def S(n, o): json.dump(o, open(os.path.join(R, n), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
rooms, items, dialogs, voices = L("rooms.json"), L("items.json"), L("dialogs.json"), L("voices.json")
def say(t, who=""): return {"say": t, "who": who} if who else {"say": t}
def hs(id, name, rect, look, use=None, walk_to=None, use_item=None):
    h = {"id": id, "name": name, "rect": rect, "look": look}
    if walk_to: h["walk_to"] = walk_to
    if use: h["use"] = use
    if use_item: h["use_item"] = use_item
    return h

# ---------------------------------------------------------------- předměty
items.update({
 "olejnicka": {"name": "Olejnička", "desc": "Olejnička po strašákovi. Strašák ji držel pevněji než svou pověst. Ke každému vrzání na farmě se hodí."},
 "ryc": {"name": "Rýč", "desc": "Rýč z kůlny. Na venkově jediný nástroj, který dokáže otevřít hrob i diskusi."},
 "klic_sklep": {"name": "Rezavý klíč", "desc": "Těžký klíč s cedulkou „Všechno“. Ludva neměl rád zbytečné klíče. Měl jeden a ten schoval k sobě do hrobu."},
 "poznamka": {"name": "Cyrilův lístek", "desc": "„Sud L: třikrát na bílé, jednou na červené. Neříkej to ženě, ani výboru. – C.“ Pod tím čmáranice, která snad byla recept."},
 "zavet": {"name": "Sedm přikázání", "desc": "Původní přikázání farmy. Na zdi bylo kdysi sedm, teď tři a ta jsou přeškrtaná. Tohle je ten originál. Nejdůležitější přikázání byl poslední řádek: „Všichni na farmě jsou si rovni.“ Někdo za něj dopsal: „…ale někteří jsou rovnější.“"},
 "kniha_jizd": {"name": "Kniha jízd", "desc": "Kniha jízd nákladního vozu. Každou středu: mlýn → hotel. Náklad: mouka, obilí a „pracovní síla“. Zvířata mlela, hotel vařil. Mlýn nikdy nesloužil farmě."},
})

# ---------------------------------------------------------------- místnosti
rooms["rozcesti"] = {
 "name": "Rozcestí za humny", "start": [520, 450], "walk": [20, 335, 940, 462], "bg_img": "rozcesti_bg",
 "hotspots": [
  hs("strasak", "Strašák", [250, 250, 80, 170], [say("Strašák v Ludvově sváteční vestě. Neodhání ptáky, odhání lidi. Z kapsy mu trčí olejnička, kterou drží pevněji než většina zaměstnanců svou funkci.")],
     use=[{"if": "olejnicka_taken", "then": [say("Strašák se tváří, že už nic nemá. Což je u strašáků i u úředníků pravda.")],
           "else": [say("Šáhnu strašákovi do kapsy. Olejnička. Za tu službu mu slibuju aspoň čepici."), {"give": "olejnicka"}, {"set": "olejnicka_taken"}]}], walk_to=[300, 440]),
  hs("rozcestnik", "Rozcestník", [480, 190, 150, 150], [say("Mlýn, kaple, sklípek a „Farma (nechoď)“. Nejpoctivější cedule v celém kraji.")]),
  hs("cesta_mlyn", "Cesta k mlýnu", [640, 330, 190, 60], [say("Cesta k větrnému mlýnu. Stavělo se ho tři roky a pořád není hotový. Jak jinak.")], use=[{"goto": "mlyn", "at": [120, 420]}], walk_to=[680, 400]),
  hs("cesta_kaple", "Cesta ke kapli", [0, 300, 200, 90], [say("Stezka ke kapličce. Tam se chodí modlit, schovávat a občas i kopat.")], use=[{"goto": "kaple", "at": [100, 430]}], walk_to=[100, 420]),
  hs("sklipek", "Sklípek", [790, 288, 66, 92], [say("Dveře do kopce s cedulkou „SKLÍPEK“. Zámek je starý jako hospodský vtip a stejně těžko se otevírá.")],
     use=[{"if": "sklipek_open", "then": [{"goto": "sklipek", "at": [130, 430]}], "else": [say("Zamčeno. Řeknu to nahlas: „Ludvo, otevři.“ Nic. Ludva je ve sklepě na jiném místě a klíč zřejmě taky.")]}],
     walk_to=[820, 410], use_item={"klic_sklep": [{"if": "sklipek_open", "then": [{"goto": "sklipek", "at": [130, 430]}], "else": [say("Klíč zaskřípe a zámek povolí. Tohle se tu otevírá jen jednou za deset let a tentokrát to stálo za to."), {"set": "sklipek_open"}, {"goto": "sklipek", "at": [130, 430]}]}]}),
  hs("zpet_farma", "Zpět na farmu", [380, 440, 260, 30], [say("Zpátky k farmě. Tam, kde všechno vypadá v pořádku.")], use=[{"goto": "dvorek", "at": [760, 420]}], walk_to=[500, 452]),
 ]}

rooms["kaple"] = {
 "name": "Kaplička a hřbitůvek", "start": [100, 430], "walk": [20, 335, 940, 462], "bg_img": "kaple_bg",
 "sprites": [
  {"frames": ["kaple_hrob_dug"], "x": 750, "y": 428, "if": "hrob_dug"},
  {"frames": ["cyril_0", "cyril_1"], "x": 600, "y": 346, "period": 1.4, "if": "kulna_open"},
 ],
 "hotspots": [
  hs("zpet", "Cesta zpět", [0, 340, 60, 130], [say("Cesta zpátky na rozcestí.")], use=[{"goto": "rozcesti", "at": [180, 430]}], walk_to=[70, 430]),
  hs("dvere_kaple", "Dveře kaple", [250, 236, 64, 110], [say("Zavřené dveře kapličky. Zevnitř se ozývá tichý nářek. Asi to jen zpívá holub nebo Ludvův bratr, nevím.")], walk_to=[282, 440]),
  hs("svetlo", "Věčné světlo", [318, 236, 40, 45], [say("Věčné světlo. V téhle kapličce je jediná věc, která tu svítí opravdu věčně, a ta se musí platit z kapesného.")],
     use=[{"if": "poznamka_taken", "then": [say("Víc lístků tam není. Tohle je kaple, ne úřad.")], "else": [say("Pod olověným svícnem je přilepený lístek. „Sud L: třikrát na bílé, jednou na červené. Neříkej to ženě, ani výboru. – C.“ Pevně doufám, že C. jako Cyril."), {"give": "poznamka"}, {"set": "poznamka_taken"}]}], walk_to=[340, 440]),
  hs("hrbitovek", "Zvířecí hřbitůvek", [440, 350, 100, 70], [say("Tři kříže: KUŘE, KRÁVA, OSEL. Pod každým nápis „Zemřel na přemíru spokojenosti.“ To je ta nejoptimističtější úmrtní diagnóza, jakou jsem kdy četl.")]),
  hs("kulna", "Kůlna", [524, 214, 150, 132], [say("Hospodářská kůlna s cedulkou „Vrať do neděle“. Pod ní někdo připsal „Neděle už byla.“ Dveře vrzají tak hlasitě, že by se dalo vyslechnout celé zasedání výboru.")],
     use=[{"if": "kulna_open", "then": [{"if": "ryc_taken", "then": [say("Z kůlny už jsem vzal všechno. Zbyl tu spící Cyril a pavouk, který je v téhle dohodě druhá strana.")], "else": [say("Cyril chrápe. Rýč stojí hned u dveří. Zdvihám ho opatrně, abych nikoho nevzbudil."), {"give": "ryc"}, {"set": "ryc_taken"}]}], "else": [say("Zkusím vzít za kliku. Dveře zavrzají tak, že se vrána na stromě probudí a odletí do jiného kraje. Žádný rýč. Chce to něco na to vrzání.")]}],
     walk_to=[600, 440], use_item={"olejnicka": [say("Kápnu pár kapek do pantů. Dveře se otevřou tiše jako úředník v pátek v poledne."), {"set": "kulna_open"}]}),
  hs("cyril", "Cyril", [550, 270, 100, 76], [say("Cyril, hrobník a zvoník, spí s hlavou na stole. Na sobě kožich, na hlavě slamák a v ruce hrnek, který nikdy nebyl prázdný.")], use=[{"if": "kulna_open", "then": [{"dialog": "cyril"}], "else": [say("Dveře jsou zavřené. Cyril je za nimi.")]}], walk_to=[600, 440]),
  hs("hrob", "Ludvův hrob", [690, 330, 160, 110], [say("„ZDE ODPOČÍVÁ LUDVA (údajně).“ Údajně. Tohle slovo se na náhrobku nevidí často. Hlína je čerstvá, ale jen shora.")],
     use=[{"if": "hrob_dug", "then": [say("Hrob je otevřený. Uvnitř je sleď v papíru, pravděpodobně jako symbolická hrobová výbava. Po klíči už nic.")], "else": [say("Do hlíny jen tak rukou nepůjdu. Jsem státní úředník, ne hrobník.")]}],
     walk_to=[730, 450], use_item={"ryc": [{"if": "hrob_dug", "then": [say("Už je vykopáno. Víc hloubky mi nezaplatí ani Dr. Kalous.")], "else": [say("Kopu. Po dvou lopatách narazím na dřevo. Pod prknem zahlédnu sleď v novinách a rezavý klíč s cedulkou „Všechno“. Ludva neměl rád zbytečné pohřby, ale nechal tu pojistku."), {"give": "klic_sklep"}, {"set": "hrob_dug"}]}]}),
 ]}

rooms["sklipek"] = {
 "name": "Ludvův sklípek", "start": [130, 430], "walk": [30, 342, 930, 462], "bg_img": "sklipek_bg",
 "hotspots": [
  hs("schody", "Ven", [0, 70, 80, 270], [say("Schody ven na denní světlo. Dole je dobře, ale nahoře je legálněji.")], use=[{"goto": "rozcesti", "at": [820, 430]}], walk_to=[110, 410]),
  hs("tabule_krida", "Nápis křídou", [130, 160, 150, 76], [say("„Co se ve sklípku řekne, ve sklípku zůstane. Ráno tak jako tak nevíš.“ Poctivý návod k použití.")]),
  hs("sudy_tri", "Tři sudy", [320, 236, 300, 110], [say("Bílé, růžové, červené. Pořadí v mé hlavě je jasné: červené první, bílé na dobrou noc. Pořadí na lístku je ale jiné.")]),
  hs("stul", "Stůl a hrnek", [110, 358, 230, 80], [say("Hrnek, na kterém je zaschlá hubička. Nějaký Ludvův bratr tu byl dlouho a nepřišel o rozum, jen o ostatní věci.")]),
  hs("sud_ludva", "Ludvův sud", [670, 226, 150, 170], [say("Veliký tmavý sud s cedulkou „LUDVA – ročník ?“. Dno vypadá o něco míň dřevěně, než by mělo. Třikrát na bílé, jednou na červené – tak nějak to stálo na lístku.")],
     use=[{"if": "zavet_taken", "then": [say("Dno je prázdné. Zbytek je dobré víno, které nechám věčnosti.")], "else": [say("Zkusím klepat naslepo. Z toho se vyklube jenom bolest hlavy. Chci mít návod.")]}],
     walk_to=[700, 440], use_item={"poznamka": [{"if": "zavet_taken", "then": [say("Už je otevřeno.")], "else": [say("Klepu třikrát na bílé, jednou na červené. Sud tichounce cvakne a falešné dno se zvedne. Pod ním leží papír, který by se hodil každému výboru. Sedm přikázání. Původní."), {"give": "zavet"}, {"set": "zavet_taken"}]}]}),
  hs("prazdny_sud", "Prázdný sud", [850, 330, 70, 100], [say("Prázdný sud. Nálepka „PRÁZDNÝ“ je naprosto poctivá, což je u sudů raritní.")]),
 ]}

rooms["mlyn"] = {
 "name": "Větrný mlýn", "start": [120, 420], "walk": [20, 335, 940, 462], "bg_img": "mlyn_bg",
 "hotspots": [
  hs("dvere_mlyn", "Dveře mlýna", [240, 308, 60, 92], [say("Dveře mlýna jsou zavřené, na nich visací zámek velký jako pěst. Ludva prý říkal, že „mlýn se zamyká jen před lidmi, kteří něco pochopí.“")],
     walk_to=[270, 440], use=[{"if": "mlyn_open", "then": [{"goto": "mlynv", "at": [90, 440]}], "else": [say("Zamčeno. Když se podívám zblízka, zámek má stejný tvar jako na sklípku. Každý zámek na téhle farmě se otvírá jedním klíčem. Zabezpečení jako z výboru.")]}],
     use_item={"klic_sklep": [{"set": "mlyn_open"}, say("Zámek povolí hned. Klíč „Všechno“ opravdu otevírá všechno, včetně lidského rozumu."), {"goto": "mlynv", "at": [90, 440]}]}),
  hs("mlyn_vrtule", "Lopatky mlýna", [30, 0, 480, 270], [say("Stavělo se to tři roky a zvířata pracovala dvanáct hodin denně. Po prvním větru ho prý vítr strhl. Tak ho postavili znovu. Znovu a znovu. Pokaždé větší. Teď prý už zbývá jen dodělat mouku.")]),
  hs("cedule", "Cedule", [596, 240, 124, 82], [say("„VĚTRNÝ MLÝN – Stavba století. Otevření: letos.“ A rukou dopsáno: „(vloni, předloni)“. Pod tím: „Odpracovala zvířata. Poděkování: výbor.“ Tak to znám.")]),
  hs("bedny", "Bedny HOTEL", [770, 330, 140, 120], [say("Bedny s nápisem HOTEL. Voní to po mouce a zklamání. Zvířata mlela, hotel rostl.")]),
  hs("kameny", "Kameny", [540, 420, 120, 40], [say("Hromada kamenů. Každý z nich stál nějaké zvíře kus zdraví.")]),
  hs("zpet", "Zpět na rozcestí", [0, 340, 60, 130], [say("Cesta zpátky na rozcestí.")], use=[{"goto": "rozcesti", "at": [700, 430]}], walk_to=[70, 430]),
 ]}

rooms["mlynv"] = {
 "name": "Uvnitř mlýna", "start": [90, 440], "walk": [20, 340, 940, 462], "bg_img": "mlynv_bg",
 "sprites": [
  {"frames": ["mlynv_kamen"], "x": 470, "y": 440, "if": "!kamen_moved"},
  {"frames": ["mlynv_kamen2"], "x": 470, "y": 440, "if": "kamen_moved"},
 ],
 "hotspots": [
  hs("ven", "Ven", [2, 300, 40, 100], [say("Dveře ven. Ven je svobodnější, ale studenější.")], use=[{"goto": "mlyn", "at": [270, 440]}], walk_to=[80, 440]),
  hs("soukoli", "Ozubená kola", [90, 100, 300, 230], [say("Obrovská ozubená kola. Zuby jsou vydrhnuté lesklé, žádný mlýnek se takhle neopotřebí. Tohle se opravdu nepoužívalo na mouku.")]),
  hs("naspka", "Násypka", [520, 60, 160, 130], [say("Násypka s mlýnským kamenem. Žádné zrno uvnitř. Jen několik zaprášených bonbónů a lístek „Až bude hotovo.“")]),
  hs("paka", "Páka brzdy", [570, 180, 60, 160], [say("Páka brzdy. Je celá zrezivělá a vrže jako člověk, který se mezi dvěma výbory rozhoduje, komu věřit.")],
     walk_to=[620, 440], use=[{"if": "paka_ok", "then": [say("Páka už chodí hladce. Za to jí patří díky, ne odměna.")], "else": [say("Zkouším na páku zatlačit. Nic. Zasekla se. Potřebuju olej.")]}],
     use_item={"olejnicka": [{"if": "paka_ok", "then": [say("Už je nakapáno.")], "else": [say("Kápnu olej do čepu. Páka povolí a mlýnské kolo se pootočí. Kámen na podlaze se kousek uvolní."), {"set": "paka_ok"}]}]}),
  hs("kamen", "Těžký kámen", [380, 380, 180, 60], [say("Velký kámen uprostřed podlahy. Pod ním je dutina. Kdo ho tam dal, nechtěl, aby se tam někdo díval.")],
     walk_to=[470, 462], use=[{"if": "kamen_moved", "then": [{"if": "jizd_taken", "then": [say("V díře už nic není, jen studený průvan a stopa po účetní.")], "else": [say("V poklopu leží kniha v červených deskách. Kniha jízd. Mlýn nikdy nemlel pro nás. Mlel pro hotel."), {"give": "kniha_jizd"}, {"set": "jizd_taken"}]}], "else": [say("Zkusím kámen odsunout holýma rukama. Ten se ani nehne. Je to kámen. Potřebuju páku a něco na zvednutí.")]}],
     use_item={"ryc": [{"if": "!paka_ok", "then": [say("Páka je zaseklá, kámen se nehne. Napřed musím povolit brzdu.")], "else": [{"if": "kamen_moved", "then": [say("Kámen už stojí stranou.")], "else": [say("Zapřu rýč do spáry a zaberu. Kámen se pomalu odsune. Dole je poklop a v něm kniha."), {"set": "kamen_moved"}]}]}]}),
  hs("bedny", "Bedny HOTEL", [40, 340, 150, 110], [say("Bedny uvnitř mlýna. Skladiště hotelu uprostřed farmářského pomníku. Pracovitost zvířat nemá na světě konkurenci.")]),
  hs("okenko", "Okénko", [770, 70, 70, 90], [say("Okénko, kudy dopadá paprsek slunce. Jediné místo, kde je ve mlýně vidět pravda.")]),
 ]}

# dvůr: nový východ za humna
dv = rooms["dvorek"]
if not any(h["id"] == "pole" for h in dv["hotspots"]):
    dv["hotspots"].append(hs("pole", "Polní cesta", [700, 310, 130, 45],
      [say("Polní cesta za humna. Tam se chodí tehdy, když se někdo nechce potkat.")],
      use=[{"if": "ludva_vypis", "then": [{"goto": "rozcesti", "at": [500, 440]}], "else": [say("Zatím nemám důvod chodit za humna. Nejdřív pořádně vyslechnout, co se děje na farmě.")]}],
      walk_to=[760, 400]))

# finále: další důkazy
def walk(a):
    if isinstance(a, list):
        for x in a: walk(x)
    elif isinstance(a, dict):
        if a.get("if") == "svedectvi" and "then" in a and not a.get("_p"):
            inner = a["then"]
            a["then"] = [{"if": "zavet_taken", "then": [{"if": "jizd_taken", "then": inner}]}]
            a["_p"] = 1
        for v in list(a.values()): walk(v)
walk(dv["on_enter"])
def clean(a):
    if isinstance(a, list):
        for x in a: clean(x)
    elif isinstance(a, dict):
        a.pop("_p", None)
        for v in a.values(): clean(v)
clean(dv["on_enter"])

# Vrána: rady k Aktu IV (v poslední větvi)
def patch_vrana(a):
    if isinstance(a, list):
        for x in a: patch_vrana(x)
    elif isinstance(a, dict):
        if a.get("if") == "!svedectvi" and "else" in a:
            fin = a["else"]
            a["else"] = [{"if": "!olejnicka_taken", "then": [say("Kra. Máš všechno ze stodoly, ale papír z farmy nestačí. Za humny, na rozcestí, stojí strašák. Ten něco drží.", "Vrána")],
              "else": [{"if": "!hrob_dug", "then": [say("Kra. Olej a lopata. V kapličce je kůlna, a hřbitůvek v ní ukrývá víc než kosti. Ludva ve skutečnosti neleží tam, kde je napsáno, ale něco tam leží.", "Vrána")],
              "else": [{"if": "!zavet_taken", "then": [say("Kra. Klíč „Všechno“. Zkus sklípek. Tam je Ludvův sud. A Cyril rád píše lístky.", "Vrána")],
              "else": [{"if": "!jizd_taken", "then": [say("Kra. Mlýn. Postavili ho zvířata a bere z něj hotel. Dole pod kamenem je kniha.", "Vrána")], "else": fin}]}]}]}]
            return
        for v in a.values(): patch_vrana(v)
patch_vrana(dialogs["vrana"]["nodes"]["start"]["choices"][0]["do"])

# Cyril
dialogs["cyril"] = {"npc": "Cyril", "start": "start", "nodes": {
 "start": {"text": "Hmm? Kdo tam? Aha, úředník. Já jsem Cyril. Zvoním, kopu, spím. V tomhle pořadí, když je ráno.",
  "choices": [
   {"text": "Znal jste Ludvu?", "next": "ludva"},
   {"text": "Co je to za hrob?", "next": "hrob"},
   {"text": "Kdo postavil ten mlýn?", "next": "mlyn"},
   {"text": "Nerušil jsem. Dobrou.", "next": "end"}]},
 "ludva": {"text": "Ludva? Šak ten je na dovolené. Aspoň to říkají. Já jsem ho naposled viděl, jak mi dával lístek a klíč. A klíč jsem mu zahrabal. Za odměnu jsem dostal slivovici. Slivovici jsem vypil. Kdo dělá nezákonnosti, ať dělá pořádně.",
  "choices": [{"text": "Co s tím klíčem?", "next": "klic"}, {"text": "Dobře. Díky.", "next": "start"}]},
 "klic": {"text": "Hrob je prázdný, mladej. Bez těla. Ale co jsem tam dal, tak tam leží. Kopej rýčem. A hlavně neříkej nikomu, že jsem to řek. Já jsem spal.",
  "choices": [{"text": "Rozumím.", "next": "start"}]},
 "hrob": {"text": "Normální hrob. Údajný. Ludva ho koupil dopředu. Prý aby nemusel trávit zbytek života tím, že bude muset někam patřit.",
  "choices": [{"text": "A vy ho nevykopáváte?", "next": "hrob2"}, {"text": "Dobře.", "next": "start"}]},
 "hrob2": {"text": "Já jsem hrobník, ne vykopávač. Vykopávky dělají archeologové a ti nemají klíč. Já ano. Ale dvakrát nezvoním.",
  "choices": [{"text": "Aha.", "next": "start"}]},
 "mlyn": {"text": "Mlýn stavěla zvířata. Dřela třikrát víc než farmářka. A když jsme chtěli mouku, přijel kamion a vzal ji do hotelu. Chleba jsme dostali jednou. Z mouky, co spadla. Tak se to ve vsi říká: kdo mele, ten nejí.",
  "choices": [{"text": "Dole prý je skrýš.", "next": "mlyn2"}, {"text": "Zajímavé.", "next": "start"}]},
 "mlyn2": {"text": "To bys měl vědět, že pod kamenem ve mlýně je dutina. Jestli se tam podíváš, dozvíš se, kam šly všechny ty dny dřiny. Chce to jen rýč a zasekanou páku rozmazat. Nikdo nemá rád věci, které se zasekávají.",
  "choices": [{"text": "Díky, Cyrile.", "next": "start"}]},
}}

# Sněm: další důkazy
sn = dialogs["snem"]["nodes"]
c = sn["d2c"]["choices"]
for ch in c:
    if ch.get("next") == "d3": ch["next"] = "d2d"
sn["d2d"] = {"text": "Smlouvy, účty… to by každý uměl. A co původní zákony farmy? Ta zvířata je určitě dobře znají.",
 "choices": [{"text": "Sedm přikázání z Ludvova sudu. Originál, bez přepisů.", "next": "d2e",
   "do": [say("Pročpak by někdo přepisoval přikázání?", "Ovce"), say("Ti, kdo jsou rovnější, mladý muži. Ti.", "Zdeněk"), say("To je… historický dokument. Neplatný.", "Šeptal")]},
  {"text": "Radši to nechám být.", "next": "start"}]}
sn["d2e"] = {"text": "Dobrá. A kdo vám řekl, že mlýn není pro zvířata?",
 "choices": [{"text": "Kniha jízd: každou středu mlýn → hotel. Zvířata mlela, hotel hodoval.", "next": "d3",
   "do": [say("Celá léta jsme tam makali! Dvanáct hodin denně!", "Karla"), say("Jestli to takhle bylo, tak jsme jedli prach a hostům se říkalo „vzácný host“.", "Zdeněk"), say("Mlýn byl vždycky… ehm… plánovaný.", "Bonifác")]},
  {"text": "Radši to nechám být.", "next": "start"}]}

# hlas pro Cyrila
if "Cyril" not in voices:
    v = copy.deepcopy(voices.get("Venda", voices[""])); v["edge"] = dict(v["edge"], voice="cs-CZ-AntoninNeural", pitch="-12Hz", rate="-12%")
    v["pitch"] = .88; v["rate"] = .88; voices["Cyril"] = v

for n, o in (("rooms.json", rooms), ("items.json", items), ("dialogs.json", dialogs), ("voices.json", voices)): S(n, o)
print("Akt IV OK:", len(rooms), "místností,", len(items), "předmětů")
