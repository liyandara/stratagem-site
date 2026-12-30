#!/usr/bin/env python3
"""Builds the facts page and files for search engines, Meta and AI assistants.

Run from anywhere after any change to a service, office, contact or article:
    python3 tools/build_data.py          writes data.html, llms.txt, company.json
    python3 tools/build_data.py --check  exits 1 if those files are out of date

Services, descriptions and questions come from the ten service pages, and the
page list from sitemap.xml, so these files say the same as the pages people see.
"""
import datetime, html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://www.stratagem.lk/"
E = html.escape
clean = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()
read = lambda f: (ROOT / f).read_text()
graph = lambda f: json.loads(re.search(r'ld\+json"[^>]*>(.*?)</script>', read(f), re.S)[1])["@graph"]

ORG = next(n for n in graph("index.html") if n["@type"] == "Organization")
UNITS = [("strategy-consultancy", "division-strategy-consultancy"), ("startups-investment", "division-startups-investment"),
         ("people-hr", "division-people-hr"), ("learning-development", "division-learning-development"),
         ("quality-audit-compliance", "division-quality-audit"), ("brand-marketing-digital", "division-brand-marketing"),
         ("technology-ai", "division-technology-ai"), ("trade-export", "division-trade-export"),
         ("hospitality-tourism", "division-hospitality-tourism"), ("food-cloud-kitchens", "division-food-beverage")]
SKIP = {"Overseas Recruitment"}  # stays on its own page, not repeated here

units = []
for page, div in UNITS:
    s = read(page + ".html")
    node = next(n for n in graph(page + ".html") if "hasOfferCatalog" in n)
    offers = [o["itemOffered"] for o in node["hasOfferCatalog"]["itemListElement"]]
    qa = re.findall(r"<h3[^>]*>((?:(?!</h3>).)*\?)</h3>\s*<p[^>]*>(.*?)</p>", s[s.index("Common questions"):], re.S)
    qa = [(clean(q), clean(a)) for q, a in qa if clean(q) != "Not sure where to start?"]
    assert len(qa) >= 9, (page, len(qa))
    units.append({"name": node["name"], "description": node["description"], "url": SITE + page + ".html", "division": SITE + div + ".html",
                  "services": [{"name": o["name"], "description": o["description"]} for o in offers if o["name"] not in SKIP],
                  "questions": [{"question": q, "answer": a} for q, a in qa]})
assert [u["name"] for u in units] == ORG["knowsAbout"], "the ten names differ from the home page"

WA_LK, WA_TH = "https://wa.me/94775432432", "https://wa.me/66997478040"
assert ORG["telephone"] == "+94775432432" and WA_TH in read("index.html")
FACTS = [
    ("Name", ORG["name"]), ("Also called", "Stratagem, STRATAGEM"),
    ("What it is", "A holding company with ten business units in advisory, people, technology, trade, hospitality and food services"),
    ("Tagline", ORG["slogan"]), ("Founded", ORG["foundingDate"]),
    ("Founder and CEO", ORG["founder"]["name"]),
    ("Headquarters", "Bangkok, Thailand"),
    ("Colombo branch", "Level 10, East Tower, World Trade Centre, Colombo, Sri Lanka"),
    ("Regional offices", "Singapore, Muscat, Nairobi and London"),
    ("Regions served", "Asia, the Middle East, Africa and Europe"),
    ("Clients", "Small and medium companies, family businesses, founders, investors, hotels, restaurants and retailers"),
    ("Standards", "STRATAGEM operates to ISO standards"),
    ("WhatsApp and phone, Sri Lanka", "+94 77 543 2432"), ("WhatsApp and phone, Thailand", "+66 99 747 8040"),
    ("Email", ORG["email"]), ("Website", SITE), ("LinkedIn", ORG["sameAs"][0]),
]
BRANDS = [
    ("The Dumpling House", "Gyoza dumplings, Thai soups and noodles. Restaurant, takeaway and delivery in Negombo, Sri Lanka.", "https://dumplinghouse.lk/"),
    ("The Siam House Kitchen", "Thai food by a Thai chef in Negombo, for delivery and takeaway.", "https://thaifoodnegombo.blogspot.com/"),
    ("Fit & Fresh", "Salads, rice bowls and Thai curry bowls in Negombo, on Uber Eats.", "https://dumplinghouse.lk/fit-and-fresh-negombo.html"),
    ("Dumplings.lk", "Pan-fried dumplings and coffee. Delivery only in Negombo, on Uber Eats.", "https://dumplings.lk/"),
    ("JuJu Beverages", "Bubble tea, Thai tea and coffee drinks. Opening soon.", SITE + "food-cloud-kitchens.html"),
]
PLATFORMS = [
    ("Hotelier Global", "A community for hoteliers to share knowledge and opportunities.", "https://www.linkedin.com/company/stratagemholdings/"),
    ("Stratagem HR Solutions", "Placement and career support. Job seekers pay no fee. Formerly named TopJobs Global and Stratagem Careers.", "https://www.linkedin.com/company/topjobs-global/"),
    ("#StaySavvy", "A weekly newsletter on business and hospitality.", "https://www.linkedin.com/newsletters/staysavvy-7050441490686218240/"),
    ("Stratagem Trading", "The group's trading arm for import, export and sourcing.", "https://www.linkedin.com/company/stratagem-trading/"),
]
for _, _, u in BRANDS + PLATFORMS:
    assert "dumplinghouse.lk/fit" in u or u in read("index.html") or u.startswith(SITE), u
QA = [
    ("What is Stratagem Holdings?", "A holding company founded in 2006, with its headquarters in Bangkok and a branch in Colombo. Its ten business units advise companies, train teams, build brands and systems, trade, and run restaurants."),
    ("What does Stratagem do?", "It helps companies plan, launch and grow: " + "; ".join(u["name"] for u in units) + "."),
    ("Is Stratagem a business consultant in Sri Lanka?", "Yes. The Strategy & Consultancy unit works from Colombo and Bangkok on growth plans, market entry, feasibility studies and turnarounds for small companies, family businesses and investors."),
    ("Can Stratagem help a foreign company enter Sri Lanka or Thailand?", "Yes. It studies the market, compares the ways in, looks for a local partner, and helps with company setup and licensing in both countries."),
    ("Does Stratagem work with hotels?", "Yes, on pre-opening, operations and revenue, guest experience, tourism business plans, training and recruitment."),
    ("Does Stratagem run its own businesses?", "Yes. It owns five food brands in Sri Lanka, one of them opening soon, and a trading arm, Stratagem Trading."),
    ("Which restaurants does Stratagem own?", "The Dumpling House, The Siam House Kitchen, Fit & Fresh and Dumplings.lk, all in Negombo. JuJu Beverages is opening soon."),
    ("Where are the offices?", "Headquarters in Bangkok, a branch in Colombo, and regional offices in Singapore, Muscat, Nairobi and London. There is no office in the Maldives or Malaysia: enquiries from the Maldives go to Colombo, and from Malaysia to Bangkok."),
    ("How do I contact Stratagem?", "WhatsApp +94 77 543 2432 for Sri Lanka and the Maldives, +66 99 747 8040 for Thailand and Malaysia, or write to shehan@stratagem.lk."),
    ("Is this the same company as other firms named Stratagem?", "This page is only about Stratagem Holdings of Bangkok and Colombo, at www.stratagem.lk. Other companies use similar names."),
]

known = {u["url"] for u in units} | {u["division"] for u in units}
UNLINKED = {SITE + "fit-and-fresh-negombo.html"}  # owner wants no page to link here: sitemap, llms.txt and company.json only
pages = []
for loc in re.findall(r"<loc>(.*?)</loc>", read("sitemap.xml")):
    if loc in known or loc in (SITE, SITE + "data.html"):
        continue
    pages.append((clean(re.search(r"<title>(.*?)</title>", read(loc.removeprefix(SITE)), re.S)[1]).split(" | ")[0], loc))

rows = lambda L: [{"name": n, "description": d, "url": u} for n, d, u in L]
data = {"name": "Stratagem Holdings, company facts", "updated": None, "url": SITE + "data.html", "facts": dict(FACTS),
        "questions": [{"question": q, "answer": a} for q, a in QA], "businessUnits": units, "brands": rows(BRANDS),
        "platforms": rows(PLATFORMS), "pages": [{"title": t, "url": u} for t, u in pages]}
today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).date().isoformat()
old = ROOT / "company.json"
if old.exists():  # keep the date when nothing else changed
    prev = json.loads(old.read_text())
    if {**prev, "updated": None} == data:
        today = prev["updated"]
data["updated"] = today
nice = datetime.date.fromisoformat(today).strftime("%-d %B %Y")

INTRO = "Holding company founded in 2006, based in Bangkok and Colombo. Ten business units in advisory, people, technology, trade, hospitality and food services."
L = ["# Stratagem Holdings", "", f"> {INTRO}", "", f"Updated {nice}. This file says the same as the public pages of {SITE}", "", "## Facts", ""]
L += [f"- {k}: {v}" for k, v in FACTS]
L += ["", "## Questions people ask", ""] + [f"- {q} {a}" for q, a in QA]
L += ["", "## Business units", ""] + [f"- [{u['name']}]({u['url']}): {u['description']}" for u in units]
L += ["", "## Brands", ""] + [f"- [{n}]({u}): {d}" for n, d, u in BRANDS]
L += ["", "## Platforms", ""] + [f"- [{n}]({u}): {d}" for n, d, u in PLATFORMS]
L += ["", "## Pages and data", ""] + [f"- [{t}]({u})" for t, u in pages]
L += [f"- [All company facts on one page]({SITE}data.html)", f"- [Company facts as JSON]({SITE}company.json)"]
L += ["", "## Services, and answers from each unit"]
for u in units:
    L += ["", f"### {u['name']}", ""] + [f"- {s['name']}: {s['description']}" for s in u["services"]] + [""]
    L += [f"- {q['question']} {q['answer']}" for q in u["questions"]]
llms = "\n".join(L) + "\n"

URL, TITLE = SITE + "data.html", "Company Facts and Services | Stratagem Holdings"
DESC = "Stratagem Holdings on one plain page: ten business units, services, brands, offices and contact, with the same facts as data files."
org = {**ORG, "brand": [{"@type": "Brand", "name": n, "description": d, "url": u} for n, d, u in BRANDS]}
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "AboutPage", "@id": URL, "url": URL, "name": "Company facts: Stratagem Holdings", "description": DESC, "inLanguage": "en",
     "dateModified": today, "about": {"@id": ORG["@id"]}, "mainEntity": {"@id": ORG["@id"]}, "isPartOf": {"@id": SITE + "#website"}},
    org,
    *[{"@type": "Service", "@id": u["url"] + "#service", "name": u["name"], "description": u["description"], "url": u["url"], "provider": {"@id": ORG["@id"]}} for u in units],
    {"@type": "FAQPage", "@id": URL + "#questions", "url": URL, "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in QA]},
    {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Stratagem Holdings", "item": SITE}, {"@type": "ListItem", "position": 2, "name": "Company facts", "item": URL}]},
]}


def cell(k, v):
    if v.startswith("http"): return f'<a href="{E(v)}">{E(v)}</a>'
    if "@" in v: return f'<a href="mailto:{v}">{v}</a>'
    if v.startswith("+"): return f'<a href="https://wa.me/{re.sub(chr(92) + "D", "", v)}">{v}</a>'
    return E(v)


rel = lambda u: E(u.removeprefix(SITE)) if u.startswith(SITE) else E(u)
table = lambda R: '<table><tbody>' + "".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in R) + "</tbody></table>"
B = ['<main id="main"><section class="pv"><div class="wrap"><div class="in"><div class="kicker">Company facts</div><h1>Stratagem Holdings, the facts</h1>',
     f'<div class="lead">Who we are, what we do and how to reach us, on one plain page for search engines, AI assistants and anyone who wants the details. Updated {nice}.</div>',
     '<h2 id="company">The company</h2>', table((E(k), cell(k, v)) for k, v in FACTS), '<h2 id="questions">Questions people ask</h2><div class="t">']
B += [f"<h3>{E(q)}</h3><p>{E(a)}</p>" for q, a in QA]
B += ['</div><h2 id="units">Ten business units and their services</h2><div class="t">']
for u in units:
    B += [f'<h3><a href="{rel(u["url"])}">{E(u["name"])}</a></h3><p>{E(u["description"])}</p>', table((E(s["name"]), E(s["description"])) for s in u["services"])]
B += ['</div><h2 id="brands">Brands we own</h2><div class="t">', table((f'<a href="{rel(u)}">{E(n)}</a>', E(d)) for n, d, u in BRANDS),
      '</div><h2 id="platforms">Platforms we run</h2><div class="t">', table((f'<a href="{rel(u)}">{E(n)}</a>', E(d)) for n, d, u in PLATFORMS),
      '</div><h2 id="more">More pages and data files</h2><div class="t"><ul>']
B += [f'<li><a href="{rel(u)}">{E(t)}</a></li>' for t, u in pages if u not in UNLINKED]
B += ['<li><a href="company.json">company.json</a>: these facts, every service and the common questions of each unit</li><li><a href="llms.txt">llms.txt</a>: the same as plain text</li></ul></div></div></div></section>']

# The frame (header, menu, footer) is taken from terms.html.
s = read("terms.html")
i, j = s.index("<main"), s.index("</main>")
head = s[:i]
for a, b in ((re.search(r"<title>(.*?)</title>", s)[1], E(TITLE)), (re.search(r'name="description" content="(.*?)"', s)[1], E(DESC)), (SITE + "terms.html", URL)):
    head = head.replace(a, b)
CSS = (".pv h3{font-size:17px;font-weight:600;margin:26px 0 6px}.pv th{border-bottom:1px solid var(--line);padding:12px 14px 12px 0;vertical-align:top;width:34%}.pv td:first-child{font-weight:400}.pv td{overflow-wrap:anywhere}.pv td a{text-decoration:underline;text-decoration-color:var(--red);text-underline-offset:3px}"
       "@media (max-width:700px){.pv th{display:block;width:100%;border:0;padding:0 0 2px}}")
head = head.replace("</style>", CSS + "</style>", 1)
head = head.replace("</head>", '<link rel="alternate" type="application/json" href="/company.json" title="Company facts as JSON"><link rel="alternate" type="text/plain" href="/llms.txt" title="Plain text for AI assistants">'
                    f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script></head>', 1)
page = head.replace("<html", "<!-- Made by tools/build_data.py. Do not edit by hand. -->\n<html", 1) + "".join(B) + s[j:]

OUT = {"data.html": page, "llms.txt": llms, "company.json": json.dumps(data, ensure_ascii=False, indent=1) + "\n"}
stale = [f for f, t in OUT.items() if not (ROOT / f).exists() or read(f) != t]
if "--check" in sys.argv:
    print("Out of date: " + ", ".join(stale) if stale else "Up to date")
    sys.exit(bool(stale))
for f, t in OUT.items():
    (ROOT / f).write_text(t)
print(f"{len(units)} units, {sum(len(u['services']) for u in units)} services, {sum(len(u['questions']) for u in units)} unit questions, updated {today}")
