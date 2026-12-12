"""Akt V: nové hádanky (vzduchovka, klíč od klece, kuličky), úprava finále (útěk prasat + minihra) a outro.
Idempotentní: opakované spuštění nic nezdvojí. Spuštění: python3 tools/content/akt5_finale.py"""
import json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data')
def load(n): return json.load(open(f'{D}/{n}', encoding='utf-8'))
def save(n, o): json.dump(o, open(f'{D}/{n}', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
rooms_raw = load('rooms.json'); R = rooms_raw.get('rooms', rooms_raw)
items = load('items.json'); dl_raw = load('dialogs.json'); DL = dl_raw.get('dialogs', dl_raw)
hints = load('hints.json'); outro = load('outro.json')
def hs(room, i):
    for h in R[room]['hotspots']:
        if h['id'] == i: return h
    raise KeyError((room, i))
def S(t, who=None):
    d = {'say': t}
    if who: d['who'] = who
    return d

# ---------------------------------------------------------------- předměty
items['vidle'] = {'name': 'Vidle', 'desc': 'Vidle ze stodoly. Pět hrotů, nula výmluv. Na vsi nástroj, který se hodí k seně, ke sporům i k rozhovorům s rozhodčími.'}
comb = lambda other: {other: [S('Nabíjím vzduchovku kuličkami z mlýna. Ludva na vrány, já na něco většího, co má zelený kabát a medaile.'), {'take_away': 'vzduchovka'}, {'take_away': 'kulicky'}, {'give': 'vzduchovka_nabita'}]}
items['vzduchovka'] = {'name': 'Ludvova vzduchovka', 'desc': 'Stará vzduchovka na vrány. Bez munice je to jen dlouhá hůl s ambicemi.', 'combine': comb('kulicky')}
items['kulicky'] = {'name': 'Ocelové kuličky', 'desc': 'Ocelové kuličky z ložiska mlýnského soukolí. Mlýn je nikdy nepotřeboval, mlýn nebyl pro mouku.', 'combine': comb('vzduchovka')}
items['vzduchovka_nabita'] = {'name': 'Nabitá vzduchovka', 'desc': 'Ludvova vzduchovka, nabitá kuličkami z mlýna. Mířit se naštěstí dá i s vyčerpaným svědomím.'}
items['klic_klec'] = {'name': 'Klíč od klece', 'desc': 'Klíč z podšívky Šeptalovy buřinky. Šeptal schoval klíč tam, kam by ho dal každý poctivý byrokrat: do klobouku.'}

# ---------------------------------------------------------------- stodola: vidle + seno
h = hs('stodola', 'vidle')
h['use'] = [{'if': 'vidle_taken', 'then': [S('Vidle už mám. Víc se jich nevejde ani do kapsy, ani do alibi.')],
             'else': [S('Vezmu vidle. Venkovský nástroj, ke kterému patří výraz „to je po vidlích“.'), {'give': 'vidle'}, {'set': 'vidle_taken'}]}]
h = hs('stodola', 'seno')
h['use'] = [{'if': 'seno_found', 'then': [S('Seno prohrabané. Zbyl jen hmyz a pocit marnosti.')],
             'else': [S('Balíky sena. Rukama se do nich hrabat nebudu, naposled jsem svědil dva dny.')]}]
h['use_item'] = {'vidle': [{'if': 'seno_found', 'then': [S('Prohrabáno. Víc tu už není než hmyz.')],
    'else': [{'if': 'vzduchovka_tip', 'then': [S('Zapíchnu vidle do sena a páčím. Cosi tvrdého, zabalené v pytlovině: Ludvova vzduchovka. Sedm let schovávaná před výborem.'), {'give': 'vzduchovka'}, {'set': 'seno_found'}],
                          'else': [S('Proč bych hrabal v seně? Nemám důvod. A důvod je to, co sbírám.')]}]}]}

# ---------------------------------------------------------------- mlýn: kuličky ze soukolí
h = hs('mlynv', 'soukoli')
h['use'] = [{'if': 'kulicky_taken', 'then': [S('Soukolí se točí hladce. Víc kuliček z něj nevypadne.')],
             'else': [{'if': 'paka_ok', 'then': [S('Po namazání brzdy se soukolí rozjelo a z ložiska vypadlo několik ocelových kuliček. Mlýnu zbytečné, mně se hodí.'), {'give': 'kulicky'}, {'set': 'kulicky_taken'}],
                       'else': [S('Soukolí je zaseknuté. Zuby jsou vydrhnuté, jako by se nikdy nepoužívaly. Napřed musím povolit brzdu u násypky.')]}]}]

# ---------------------------------------------------------------- kancelář: věšák (klíč od klece)
h = hs('kancelar', 'vesak')
h['use'] = [{'if': 'vesak_done', 'then': [S('Věšák je prázdný. Chybí buřinka i svědomí.')],
             'else': [S('Šeptalova buřinka visí vysoko. Rukou ani s pomocí židle nedosáhnu. Potřebuju něco s dlouhým držadlem.')]}]
h['use_item'] = {'hrabe': [{'if': 'vesak_done', 'then': [S('Už jsem ji sundal.')],
    'else': [S('Zachytím hráběmi buřinku a stáhnu ji dolů. Z podšívky cinkne klíč. Šeptal ho schoval do klobouku, kam by ho schoval každý správný byrokrat.'), {'give': 'klic_klec'}, {'set': 'vesak_done'}]}]}

# ---------------------------------------------------------------- sklep: klec a Ludva
free = [S('Klíč zapadl. Klec se otevřela s vrzáním, které znělo jako výčitka.'), S('Venco... klíč v buřince. To je Šeptal jak vyšitý.', 'Ludva'),
        S('Na sněm dorazím sám, nejdřív se potřebuju vydýchat. A podívat se, kdo mi přemaloval hesla.', 'Ludva'), {'if': '!ludva_vypis', 'then': [S('A vezmi si tohle: výpis z katastru. Dokazuje, že farma je moje, ne výboru. Mám ho v botě od zimy.', 'Ludva'), {'give': 'vypis'}, {'set': 'ludva_vypis'}]},
        {'take_away': 'klic_klec'}, {'set': 'ludva_free'}]
for hid in ('zamek', 'mriz'):
    h = hs('sklep', hid)
    h['use'] = [{'if': 'ludva_free', 'then': [S('Klec je otevřená. Prázdná klec je v tomhle kraji vzácnější než pravda.')],
                 'else': [S('Zamknuto. Klíč nenosí Bonifác. Takové věci schovává Šeptal tam, kde je nikdo nehledá: do podšívky něčeho, co vypadá nevinně.')]}]
    h['use_item'] = {'klic_klec': [{'if': 'ludva_free', 'then': [S('Už je otevřeno.')], 'else': free}]}
# Ludva sedí v kleci jen dokud není osvobozen (po osvobození odchází; jediný sprite)
R['sklep']['sprites'] = [x for x in R['sklep']['sprites'] if x.get('if') not in ('ludva_free', '!ludva_free') or x['frames'][0] != 'ludva_0'][:]
for x in R['sklep']['sprites']:
    pass
R['sklep']['sprites'].insert(0, {'frames': ['ludva_0', 'ludva_h', 'ludva_1', 'ludva_h'], 'x': 733, 'y': 326, 'period': 0.45, 'if': '!ludva_free'})
# Ludva v dialogu
L = DL['ludva']['nodes']
for c in L['start']['choices']:
    if c['next'] == 'ven': c['if'] = '!ludva_free'
if not any(c['next'] == 'volny' for c in L['start']['choices']):
    L['start']['choices'].insert(2, {'text': 'Jak se držíte, Ludvo?', 'next': 'volny', 'if': 'ludva_free'})
L['volny'] = {'text': 'Venco, držím se. Hlavně té klece, ale z druhé strany. Jdi, v sobotu v poledne budu ve stodole. Dokud je Bonifác ještě tak sebevědomý, bude to zábava.',
              'choices': [{'text': 'Ve stodole. V sobotu.', 'next': 'end'}]}

# ---------------------------------------------------------------- Zdeněk (spojenec): tip na vzduchovku
DL['zdenek']['nodes'] = {k: v for k, v in DL['zdenek']['nodes'].items() if k != 'vzduchovka'}
DL['zdenek']['nodes']['start']['choices'] = [c for c in DL['zdenek']['nodes']['start']['choices'] if c['next'] != 'vzduchovka']
DL['zdenek2'] = {'npc': 'Zdeněk', 'start': 'start', 'nodes': {
    'start': {'text': 'Mám volno. Divné. Kam s rukama? S kopyty. Kam s kopyty?', 'choices': [
        {'text': 'Nevíte, kde farmář schovával vzduchovku?', 'next': 'vzduchovka'},
        {'text': 'Jen jsem se stavil. Odpočívejte.', 'next': 'end'}]},
    'vzduchovka': {'text': 'Vzduchovka? Ta Ludvova na vrány? Je zastrčená v seně u vrat, kde se dobrovolně nehrabe nikdo. Bude chtít vidle. A kuličky Ludva ztratil v soukolí mlýna, ještě za Bonifáce. Mlýn byl zvláštní, co?',
                   'choices': [{'text': 'Díky, Zdeňku.', 'next': 'end', 'do': [{'set': 'vzduchovka_tip'}]}]}}}
hs('stodola', 'zdenek')['use'] = [{'if': 'zdenek_ally', 'then': [{'dialog': 'zdenek2'}], 'else': [{'dialog': 'zdenek'}]}]

# ---------------------------------------------------------------- finále na dvoře: další podmínky
def wrap(lst):
    for i, a in enumerate(lst):
        if isinstance(a, dict):
            if a.get('if') == '!finale_done':
                lst[i] = {'if': 'ludva_free', 'then': [{'if': 'item:vzduchovka_nabita', 'then': [a]}]}; return True
            for k in ('then', 'else'):
                if k in a and wrap(a[k]): return True
    return False
if 'item:vzduchovka_nabita' not in json.dumps(R['dvorek']['on_enter']): assert wrap(R['dvorek']['on_enter'])

# ---------------------------------------------------------------- sněm: Ludva přichází, Bonifác prchá
N = DL['snem']['nodes']
N['d2e']['choices'][0]['next'] = 'd2f'
N['d2f'] = {'text': 'Papíry, kuřata, mlýn. Dobrá. Ale kdo to všechno potvrdí? Farmář? Ten je přece na dovolené. Nebo v hrobě. Podle toho, co kdo napsal.',
            'choices': [
                {'text': 'Farmář je tady.', 'next': 'd3', 'if': 'ludva_free', 'do': [
                    {'set': 'ludva_na_snemu'},
                    S('Dobrý den, zvířata. Přišel jsem se zeptat, kdo mi přemaloval hesla.', 'Ludva'),
                    S('Farmář! Mé! Je to on!', 'Karla'),
                    S('Ludvo! Ludvíku! Hasí hlad, dej nám zase kopřivy!', 'Zdeněk'),
                    S('To... to je přece... přeludy z přepracování. Šeptale, plán B.', 'Bonifác')]},
                {'text': 'Farmář je ve sklepě. Bez klíče ho nevyvedu.', 'next': 'start', 'if': '!ludva_free', 'do': [S('Slova, slova. Bez farmáře se nehlasuje. Přijďte, až budete mít víc než kecy.', 'Bonifác')]},
                {'text': 'Radši to nechám být.', 'next': 'start'}]}
tail = N['d3']['choices'][0]['do']
tail[:] = [x for x in tail if 'end' not in x]
if not any('minigame' in x for x in tail):
    tail += [S('Tajné hlasování? Hlasujte si, jak chcete. Já zatím zkontroluju traktor. Šeptale! Bedny! Hotel čeká!', 'Bonifác'),
             S('Už nesu! Šest beden, přesně podle plánu B!', 'Šeptal'),
             S('Ticho! Kdo se hne, ten...! Dobrá, tohle už jenom Ludvova vzduchovka vyřeší. Do vzduchu, Venco!', 'Ludva'),
             S('Prase se nevzdá. Prase uteče. Ale Venda má vzduchovku, kuličky a poslední špatný pocit.', ''),
             {'minigame': 'honicka'},
             {'if': 'tractor_stopped',
              'then': [{'cutscene': 'chycen'},
                       {'end': 'KONEC – Pravda. Traktor zakašlal a zastavil v řepce. Bonifác vystoupil s důstojností prasete, které se neumí vzdát: „Tohle je jen dočasné zastavení.“ Šeptal byl dopaden s formulářem v ruce, Kalous s aktovkou plnou ničeho. Ludva se vrátil na farmu a farma zůstala farmou. Venda napsal do hlášení: „V pořádku. Tentokrát doopravdy.“', 'ending': 'pravda'}],
              'else': [{'cutscene': 'utek'},
                       {'end': 'KONEC – Pravda, ale s útěkem. Hlasování bylo tajné a farma zůstala farmou. Bonifác s Šeptalem ujeli traktorem za kopec a od té doby posílají pohlednice z různých okresů. Venda napsal do hlášení: „V pořádku. Až na dvě prasata.“', 'ending': 'pravda_utek'}]}]

# ---------------------------------------------------------------- outro
outro['pravda'] = {'title': 'PRAVDA', 'pages': [
    'Hlasování bylo tajné. Ovce zamečely „Pro farmu!“ a bylo vymalováno.',
    'Bonifác nasedl na traktor s šesti bednami HOTEL a vyrazil k silnici.\nVenda zamířil, vydechl a řekl si, že špatný pocit je nejlepší mířidlo.',
    'Traktor zakašlal, zaškytal a zastavil v řepce.\nBonifác vystoupil s důstojností prasete, které se nikdy nevzdalo: „Tohle je jen dočasné zastavení.“',
    'Ludva vylezl ze sklepa, přivřel oči a první, co řekl, bylo:\n„Dyť sem měl bejt jen tejden na dovolený.“',
    'Výbor se přejmenoval na zahrádkářský kroužek.\nVyšetřování bylo uzavřeno, protože se nikdo nechtěl přiznat, že ho vedl.',
    'Venda napsal do hlášení: „V pořádku.“\nPoprvé v životě to byla pravda.']}
outro['pravda_utek'] = {'title': 'PRAVDA (SKORO)', 'pages': [
    'Hlasování bylo tajné. Ovce zamečely „Pro farmu!“ a bylo vymalováno.',
    'Bonifác s Šeptalem ujeli traktorem za kopec.\nZa nimi se táhlo mračno prachu, formulářů a nehorázných výmluv.',
    'Zastavila je až rakouská hranice. Chyběla jim razítka.\nTo je u prasat jediná slabina, kterou nikdo nenapsal do zákona.',
    'Ludva se vrátil na farmu, hesla přemaloval dehtem a dokonce vymyslel osmé: „Kdo utíká, ten nechtěl hlasovat.“',
    'Venda napsal do hlášení: „V pořádku. Až na dvě prasata.“\nA poprvé se mu zdálo, že dvě prasata jsou rozumná cena.']}

# ---------------------------------------------------------------- nápovědy
def addhint(cond, text, before='!finale_done'):
    if any(h['text'] == text for h in hints): return
    i = next(i for i, h in enumerate(hints) if h['if'] == before)
    hints.insert(i, {'if': cond, 'text': text})
addhint('!vesak_done', 'Nápověda: Šeptalova buřinka na věšáku v kanceláři visí příliš vysoko. Potřebuješ něco s dlouhým držadlem, třeba hrábě.')
addhint('!ludva_free', 'Nápověda: Klíč od Ludvovy klece je v podšívce Šeptalovy buřinky. Odemkni klec ve sklepě.')
addhint('!vzduchovka_tip', 'Nápověda: Zdeněk ví, kam Ludva schoval vzduchovku na vrány.')
addhint('!seno_found', 'Nápověda: Vzduchovka je zastrčená v seně u vrat stodoly. Seno se prohrabe vidlemi.')
addhint('!kulicky_taken', 'Nápověda: Do vzduchovky potřebuješ kuličky. Ve mlýně se uvolní z ložiska, až namažeš brzdu.')
addhint('!item:vzduchovka_nabita', 'Nápověda: Vzduchovku a kuličky spoj v inventáři: klikni na jednu a pak na druhou.')
for h in hints:
    if h['if'] == '!finale_done': h['text'] = 'Nápověda: Máš všechno, včetně nabité vzduchovky a volného Ludvy. Vrať se na dvůr, Bonifác už čeká.'
save('rooms.json', rooms_raw); save('items.json', items); save('dialogs.json', dl_raw); save('hints.json', hints); save('outro.json', outro)
print('Akt V hotov')
