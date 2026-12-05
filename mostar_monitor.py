"""Monitor the Mostar Post destination list and write output_mostar.txt."""

import re
import urllib.request
from pathlib import Path

PDF_URL = (
    "https://www.post.ba/media/files/"
    "POPIS%20DR%C5%BDAVA%20MEDJ%20PROMET%2013_12_2023.pdf"
)
OUTPUT_FILE = Path("output_mostar.txt")

# Master list of Postcrossing destinations, numbered 1-248 in this order.
# Spellings follow the "Other rules" where they differ from the master list.
MASTER_NAMES = """
Afghanistan;Åland Islands;Albania;Algeria;American Samoa;Andorra;Angola;Anguilla;
Antarctica;Antigua and Barbuda;Argentina;Armenia;Aruba;Australia;Austria;Azerbaijan;
Bahamas;Bahrain;Bangladesh;Barbados;Belarus;Belgium;Belize;Benin;Bermuda;Bhutan;
Bolivia;Bonaire, Sint Eustatius and Saba;Bosnia-Herzegovina;Botswana;Brazil;
British Indian Ocean Territory;Brunei;Bulgaria;Burkina Faso;Burundi;Cabo Verde;
Cambodia;Cameroon;Canada;Cayman Islands;Central African Republic;Chad;Chile;China;
Christmas Island;Cocos Islands;Colombia;Comoros;Congo;Congo (Dem. Rep.);Cook Islands;
Costa Rica;Côte d'Ivoire;Croatia;Cuba;Curaçao;Cyprus;Czech Republic;Denmark;Djibouti;
Dominica;Dominican Republic;Ecuador;Egypt;El Salvador;Equatorial Guinea;Eritrea;
Estonia;Eswatini;Ethiopia;Falkland Islands /Malvinas;Faroe Islands;Fiji;Finland;
France;French Guiana;French Polynesia;French Southern Territories;Gabon;Gambia;
Georgia;Germany;Ghana;Gibraltar;Greece;Greenland;Grenada;Guadeloupe;Guam;Guatemala;
Guernsey;Guinea;Guinea-Bissau;Guyana;Haiti;Honduras;Hong Kong;Hungary;Iceland;India;
Indonesia;Iran;Iraq;Ireland;Isle of Man;Israel;Italy;Jamaica;Japan;Jersey;Jordan;
Kazakhstan;Kenya;Kiribati;Korea (North);Korea (South);Kosovo;Kuwait;Kyrgyzstan;Laos;
Latvia;Lebanon;Lesotho;Liberia;Libya;Liechtenstein;Lithuania;Luxembourg;Macao;
Madagascar;Malawi;Malaysia;Maldives;Mali;Malta;Marshall Islands;Martinique;Mauritania;
Mauritius;Mayotte;Mexico;Micronesia;Moldova;Monaco;Mongolia;Montenegro;Montserrat;
Morocco;Mozambique;Myanmar;Namibia;Naoero;Nepal;Netherlands;New Caledonia;New Zealand;
Nicaragua;Niger;Nigeria;Niue;Norfolk Island;Northern Mariana Islands;North Macedonia;
Norway;Oman;Pakistan;Palau;Palestine;Panama;Papua New Guinea;Paraguay;Peru;
Philippines;Pitcairn;Poland;Portugal;Puerto Rico;Qatar;Réunion;Romania;Russia;Rwanda;
Saint Barthélemy;Saint Helena, Ascension and Tristan da Cunha;Saint Kitts and Nevis;
Saint Lucia;Saint Martin;Saint Pierre & Miquelon;Saint Vincent and the Grenadines;
Samoa;San Marino;Sao Tome and Principe;Saudi Arabia;Senegal;Serbia;Seychelles;
Sierra Leone;Singapore;Sint Maarten;Slovakia;Slovenia;Solomon Islands;Somalia;
South Africa;South Georgia and S. Sandwich Islands;South Sudan;Spain;Sri Lanka;Sudan;
Suriname;Svalbard and Jan Mayen;Sweden;Switzerland;Syria;Taiwan;Tajikistan;Tanzania;
Thailand;Timor-Leste;Togo;Tokelau;Tonga;Trinidad and Tobago;Tunisia;Türkiye;
Turkmenistan;Turks and Caicos Islands;Tuvalu;Uganda;Ukraine;United Arab Emirates;
United Kingdom;Uruguay;U.S.A.;U.S. Minor Outlying Islands;Uzbekistan;Vanuatu;Vatican;
Venezuela;Vietnam;Virgin Islands (British);Virgin Islands of the USA;Wallis & Futuna;
Western Sahara;Yemen;Zambia;Zimbabwe
"""
MASTER = {
    number: name.strip()
    for number, name in enumerate(MASTER_NAMES.replace("\n", "").split(";"), 1)
}

# "number: name on the PDF | other name for the same destination"
PDF_NAMES = """
3:ALBANIJA
4:ALŽIR
243:AMERIČKI DJEVIČANSKI OTOCI
5:AMERIČKA SAMOA
6:ANDORA
7:ANGOLA
8:ANGVILA
10:ANTIGVA I BARBUDA|ANTIGVA|BARBUDA
11:ARGENTINA
12:ARMENIJA
13:ARUBA
185:ASENŠN|SVETA HELENA|TRISTAN DA KUNA
14:AUSTRALIJA
15:AUSTRIJA
16:AZERBEJDŽAN
17:BAHAMI
18:BAHREIN
19:BANGLADEŠ
20:BARBADOS
22:BELGIJA
23:BELIZE
24:BENIN
25:BERMUDA
54:BJELOKOSNA OBALA|OBALA BJELOKOSTI
21:BJELORUSIJA
30:BOCVANA
27:BOLIVIJA
46:BOŽIĆNI OTOK
31:BRAZIL
242:BRITANSKI DJEVIČANSKI OTOCI
33:BRUNEJ DARUSSALAM
34:BUGARSKA
35:BURKINA FASO
36:BURUNDI
26:BUTAN
58:CIPAR
147:CRNA GORA
43:ČAD
59:ČEŠKA REPUBLIKA|ČEŠKA
44:ČILE
60:DANSKA
116:DEMOKRATSKA NARODNA REPUBLIKA KOREJA
51:DEMOKRATSKA REPUBLIKA KONGO|ZAIR|KINSHASA
62:DOMINIKA
63:DOMINIKANSKA REPUBLIKA
239:DRŽAVA VATIKANSKOGA GRADA|SVETA STOLICA|VATIKAN
61:DŽIBUTI
65:EGIPAT
64:EKVADOR
67:EKVATORSKA GVINEJA
68:ERITREJA
69:ESTONIJA
70:ESVATINI|SVAZILAND
71:ETIOPIJA
72:FAKLANDI
74:FIDŽI
174:FILIPINI
75:FINSKA
76:FRANCUSKA
77:FRANCUSKA GVAJANA
78:FRANCUSKA POLINEZIJA|TAHITI
80:GABON
81:GAMBIJA
84:GANA
92:GERNZI
85:GIBRALTAR
86:GRČKA
88:GRENADA
87:GRENLAND
82:GRUZIJA
90:GUAM
89:GVADALUPA
95:GVAJANA
91:GVATEMALA
93:GVINEJA
94:GVINEJA - BISAU
96:HAITI
97:HONDURAS
98:HONG KONG
55:HRVATSKA
101:INDIJA
102:INDONEZIJA
104:IRAK
103:IRAN
105:IRSKA
100:ISLAND
108:ITALIJA
109:JAMAJKA
110:JAPAN
112:JORDAN
205:JUŽNA AFRIKA
206:JUŽNA DŽORDŽIJA|JUŽNI SENDVIČ OTOCI
37:KABO VERDE
41:KAJMANSKI OTOCI
38:KAMBODŽA
39:KAMERUN
40:KANADA
179:KATAR
113:KAZAHSTAN
114:KENIJA
45:KINA
120:KIRGISTAN
115:KIRIBATI
47:KOKOSOVI OTOCI
48:KOLUMBIJA
49:KOMORI
50:KONGO|BRAZZAVILLE
118:KOSOVO
53:KOSTARIKA
56:KUBA
52:KUKOVI OTOCI
119:KUVAJT
121:LAOSKA NARODNA DEMOKRATSKA REPUBLIKA|LAOS
122:LATVIJA
124:LESOTO
123:LIBANON
125:LIBERIJA
127:LIHTENŠTAJN
128:LITVA
129:LUKSEMBURG
131:MADAGASKAR
99:MAĐARSKA
141:MAJOT
130:MAKAO
164:MAKEDONIJA|SJEVERNA MAKEDONIJA
132:MALAVI
134:MALDIVI
133:MALEZIJA
135:MALI
136:MALTA
163:MARIJANSKI OTOCI|SJEVERNI MARIJANSKI OTOCI
149:MAROKO
137:MARŠALOVI OTOCI
138:MARTINIK
140:MAURICIJUS
142:MEKSIKO
143:MIKRONEZIJA
151:MJANMAR
144:MOLDAVIJA
145:MONAKO
146:MONGOLIJA
148:MONTSERAT
150:MOZAMBIK
152:NAMIBIJA
153:NAURU
154:NEPAL
159:NIGER
160:NIGERIJA
158:NIKARAGVA
161:NIUE
155:NIZOZEMSKA
156:NOVA KALEDONIJA
157:NOVI ZELAND
83:NJEMAČKA
165:NORVEŠKA
166:OMAN
106:OTOK MAN
162:OTOK NORFOLK
73:OVČJI OTOCI
167:PAKISTAN
168:PALAU
170:PANAMA
171:PAPUA NOVA GVINEJA
172:PARAGVAJ
173:PERU
175:PITKERN
176:POLJSKA
178:PORTORIKO
177:PORTUGAL
216:REPUBLIKA KINA NA TAJVANU|TAJVAN
117:REPUBLIKA KOREJA
180:REUNION
183:RUANDA
181:RUMUNJSKA
182:RUSIJA
235:SAD
203:SALOMONOVI OTOCI
66:SALVADOR|EL SALVADOR
191:SAMOA|ZAPADNA SAMOA
192:SAN MARINO
194:SAUDIJSKA ARABIJA
197:SEJŠELI
195:SENEGAL
198:SIJERA LEONE
199:SINGAPUR
215:SIRIJA
201:SLOVAČKA
202:SLOVENIJA
196:SRBIJA
42:SREDNJOAFRIČKA REPUBLIKA
210:SUDAN
211:SURINAM
187:SVETA LUCIJA
186:SVETI KRISTOFOR I NEVIS|SVETI KRISTOFOR|NEVIS
189:SVETI PETAR I MIKELON
193:SVETI TOMA I PRINSIPE
190:SVETI VINCENT I GRENADINI
208:ŠPANJOLSKA
209:ŠRI LANKA
213:ŠVEDSKA
214:ŠVICARSKA
217:TADŽIKISTAN
219:TAJLAND
218:TANZANIJA
220:TIMOR - LESTE|ISTOČNI TIMOR
221:TOGO
222:TOKELAU
223:TONGA
224:TRINIDAD I TOBAGO|TRINIDAD|TOBAGO
225:TUNIS
227:TURKMENISTAN
228:TURKS I KEIKOS OTOCI
226:TURSKA
229:TUVALU
230:UGANDA
232:UJEDINJENI ARAPSKI EMIRATI|UJEDINJENI ARAPSLI EMIRATI|DUBAI
233:UJEDINJENA KRALJEVINA VELIKE BRITANIJE I SJEVERNE IRSKE|VELIKA BRITANIJA|ENGLESKA
231:UKRAJINA
234:URUGVAJ
237:UZBEKISTAN
244:VALIS I FUTUNA
238:VANUATU
240:VENEZUELA
241:VIJETNAM
247:ZAMBIJA
248:ZIMBABVE
1:AFGANISTAN
9:ANTARKTIKA
2:ÅLANDSKI OTOCI
28:BONAIRE, SINT EUSTATIUS I SABA|BONAIRE|SINT EUSTATIUS|EUSTATIUS|SABA
32:BRITANSKI TERITORIJ INDIJSKOG OCEANA
57:CURAÇAO|KURASAO
79:FRANCUSKI JUŽNI TERITORIJI
107:IZRAEL
111:JERSEY|DŽERZI
126:LIBIJA
139:MAURITANIJA
169:PALESTINA
184:SVETI BARTOLOMEJ
188:SVETI MARTIN
200:SINT MAARTEN
204:SOMALIJA|SOMALILAND
207:JUŽNI SUDAN
212:SVALBARD I JAN MAYEN|SVALBARD
236:MALI UDALJENI OTOCI SAD
245:ZAPADNA SAHARA
246:JEMEN
"""

ANTILLES = "NIZOZEMSKI ANTILI"
ANTILLES_NUMBERS = (13, 28, 57, 200)

# Listed on the PDF but never counted as destinations (29 is the sender).
IGNORED_NAMES = (
    "AZORI", "OTOK BOUVET", "KANARSKI OTOCI", "KANALSKI OTOCI", "OTOK HEARD",
    "OTOCI MCDONALD", "OTOK MCDONALD", "TALIJANSKE POŠTE", "MADEIRA", "RIA",
    "BOSNA I HERCEGOVINA",
)
SENDER_NUMBER = 29

# If any part of these is suspended, the whole destination is suspended.
MULTI_PART = {10, 28, 185, 186, 204, 224}
PART_NAMES = {
    "ANTIGVA": "Antigua", "BARBUDA": "Barbuda",
    "ASENŠN": "Ascension", "TRISTAN DA KUNA": "Tristan da Cunha",
    "SVETA HELENA": "Saint Helena",
    "SVETI KRISTOFOR": "Kitts", "NEVIS": "Nevis",
    "BONAIRE": "Bonaire", "SINT EUSTATIUS": "Eustatius",
    "EUSTATIUS": "Eustatius", "SABA": "Saba",
    "SOMALIJA": "Somalia", "SOMALILAND": "Somaliland",
    "TRINIDAD": "Trinidad", "TOBAGO": "Tobago",
}

# Destinations that follow another one unless they have their own entry.
FOLLOWERS = {75: 2, 165: 212, 149: 245}

# Parentheses that are part of a name, not a service restriction.
NAME_QUALIFIERS = {"MALVINI", "AUSTRALIJA", "PACIFIC"}


def normalize(text):
    text = text.replace("\u00a0", " ").replace("\u00ad", "")
    text = re.sub(r"\s+", " ", text).upper()
    return re.sub(r"\s*[-–—]\s*", " - ", text).strip()


def build_lookup():
    lookup = {}
    for line in PDF_NAMES.strip().splitlines():
        number, names = line.split(":", 1)
        for name in names.split("|"):
            lookup[normalize(name)] = int(number)
    lookup[ANTILLES] = ANTILLES
    for name in IGNORED_NAMES:
        lookup[name] = None
    return lookup


LOOKUP = build_lookup()
BY_COMPACT = {name.replace(" ", ""): name for name in LOOKUP}

# Longest names first, so NIGERIJA is not read as NIGER. Spaces are optional
# because the PDF text sometimes glues or wraps words.
NAME_PATTERN = re.compile(
    "|".join(
        r"\s*".join(re.escape(word) for word in name.split())
        for name in sorted(LOOKUP, key=len, reverse=True)
    )
)


def download_pdf():
    request = urllib.request.Request(
        PDF_URL, headers={"User-Agent": "Mozilla/5.0 (mostarpost monitor)"}
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read()
    if not data.startswith(b"%PDF"):
        raise RuntimeError("Downloaded file is not a valid PDF.")
    return data


def extract_text(data):
    import pymupdf

    with pymupdf.open(stream=data, filetype="pdf") as document:
        return "\n".join(page.get_text("text") for page in document)


def classify(note):
    """Return 'letters' or 'suspended' for a service note."""
    if "PISMOVN" in note and "OBUSTAV" not in note:
        return "letters"
    if re.search(r"PAKET|EMS|POŠILJ|OBUSTAV", note):
        return "suspended"
    raise RuntimeError(f"Unrecognised note on the PDF: ({note})")


def parse_entries(raw_text):
    """Split the PDF text into (name, number, status) in PDF order."""
    text = normalize(raw_text)
    text = re.sub(r"^.*?POŠILJKE\s*:", "", text)
    text = re.sub(r"POSLJEDNJE IZMJENE[\s\d.]*", " ", text)

    matches = list(NAME_PATTERN.finditer(text))
    entries = []
    unknown = []
    end = 0

    for index, match in enumerate(matches):
        unknown.append(text[end:match.start()])
        next_start = (
            matches[index + 1].start() if index + 1 < len(matches) else len(text)
        )
        end = match.end()
        status = "full"

        # Read every "(...)" that directly follows the name. A qualifier such
        # as (AUSTRALIJA) is itself a name, so search past the next match.
        while True:
            note_match = re.compile(r"\s*\(([^()]*)\)").match(text, end)
            if not note_match:
                break
            note = note_match.group(1).strip()
            if note not in NAME_QUALIFIERS:
                status = classify(note)
            end = note_match.end()

        # Skip names found inside a note that was already consumed.
        if entries and match.start() < entries[-1][3]:
            end = entries[-1][3]
            unknown.pop()
            continue

        name = BY_COMPACT[match.group(0).replace(" ", "")]
        entries.append((name, LOOKUP[name], status, end))

    unknown.append(text[end:])
    leftovers = [
        piece.strip() for piece in unknown if re.search(r"[^\W\d_]", piece)
    ]
    if leftovers:
        raise RuntimeError(
            "Unrecognised text on the PDF (new or renamed destination?):\n"
            + "\n".join(leftovers)
        )
    if len(entries) < 150:
        raise RuntimeError(f"Only {len(entries)} entries found; check the PDF.")

    return [entry[:3] for entry in entries]


def merge(rows):
    """Combine the rows of one destination into a single result."""
    number = rows[0]["number"]
    suspended = [row for row in rows if row["status"] == "suspended"]
    available = [row for row in rows if row["status"] != "suspended"]
    names = list(dict.fromkeys(row["name"] for row in rows))
    note = ""

    if number in MULTI_PART and suspended:
        status = "suspended"
        parts = [
            PART_NAMES[row["name"]]
            for row in suspended
            if row["name"] in PART_NAMES
        ]
        if parts:
            note = f"{' and '.join(dict.fromkeys(parts))} is suspended"
    elif available:
        status = "available"
    else:
        status = "suspended"

    chosen = suspended if status == "suspended" else available
    name = chosen[0]["name"]
    if number == 206:
        name = " ".join(names)

    return {
        "number": number,
        "name": name,
        "status": status,
        "letters": any(row["status"] == "letters" for row in available),
        "note": note,
        "position": chosen[0]["position"],
    }


def build_destinations(entries):
    grouped = {}
    antilles = None

    for position, (name, number, status) in enumerate(entries):
        if number == ANTILLES:
            antilles = (position, status)
        elif number is not None and number != SENDER_NUMBER:
            grouped.setdefault(number, []).append(
                {"number": number, "name": name, "status": status,
                 "position": position}
            )

    # Netherlands Antilles covers whichever of its four places are not listed.
    if antilles:
        position, status = antilles
        for offset, number in enumerate(ANTILLES_NUMBERS):
            if number not in grouped:
                grouped[number] = [
                    {"number": number, "name": ANTILLES, "status": status,
                     "position": position + offset / 10}
                ]

    destinations = {number: merge(rows) for number, rows in grouped.items()}

    for leader, follower in FOLLOWERS.items():
        source = destinations.get(leader)
        if follower not in destinations and source \
                and source["status"] == "available":
            destinations[follower] = {
                **source,
                "number": follower,
                "position": source["position"] + 0.5,
            }

    return sorted(destinations.values(), key=lambda item: item["position"])


def format_line(item):
    number = item["number"]
    line = f"{number}. {item['name']} ({MASTER[number]})"
    if item["status"] == "available" and item["letters"]:
        line += " (letters)"
    if item["note"]:
        line += f" ({item['note']})"
    return line


def create_report(destinations):
    available = [d for d in destinations if d["status"] == "available"]
    suspended = [d for d in destinations if d["status"] == "suspended"]
    listed = {d["number"] for d in destinations}
    missing = [
        number for number in MASTER
        if number not in listed and number != SENDER_NUMBER
    ]

    lines = [f"== 1) Available destinations ({len(available)}) =="]
    lines += [format_line(d) for d in available]
    lines += [
        "",
        f"== 2) Suspended destinations ({len(suspended) + len(missing)}) ==",
        "",
        f"-- A) Destination is suspended ({len(suspended)}) --",
    ]
    lines += [format_line(d) for d in suspended] or ["None"]
    lines += ["", f"-- B) Missing destinations ({len(missing)}) --"]
    lines += [f"{number}. {MASTER[number]}" for number in missing] or ["None"]

    total = len(available) + len(suspended) + len(missing)
    if len(MASTER) != 248 or total != 247:
        raise RuntimeError(f"Count check failed: {total} instead of 247.")

    return "\n".join(lines) + "\n"


def main():
    entries = parse_entries(extract_text(download_pdf()))
    report = create_report(build_destinations(entries))
    OUTPUT_FILE.write_text(report, encoding="utf-8")
    print(f"Read {len(entries)} PDF entries.")
    print(f"Created {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
