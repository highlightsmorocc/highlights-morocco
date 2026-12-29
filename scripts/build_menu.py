#!/usr/bin/env python3
"""Drop-down panels of the site menu: single source for every page, in EN/ES/PT/IT.

Only the panels that open under About, Tours, Day Trips and Activities are
written here (desktop panels and the lists of the mobile menu). The header
itself stays as it is in each page.

Edit the texts below, then run from the repository root:

    python3 scripts/build_menu.py          # rewrite the panels of every page
    python3 scripts/build_menu.py --check  # only report pages that are out of date

Styles are in public/menu.css. After changing that file, raise VERSION so
browsers fetch the new one.
"""
import html
import re
import sys
from pathlib import Path

VERSION = "2"
ROOT = Path(__file__).resolve().parent.parent
LANGS = ("en", "es", "pt", "it")


def t(en, es, pt, it):
    return dict(zip(LANGS, (en, es, pt, it)))


CITY = {
    "marrakech": t("Marrakech", "Marrakech", "Marrakech", "Marrakech"),
    "casablanca": t("Casablanca", "Casablanca", "Casablanca", "Casablanca"),
    "fes": t("Fes", "Fez", "Fez", "Fès"),
    "rabat": t("Rabat", "Rabat", "Rabat", "Rabat"),
    "tangier": t("Tangier", "Tánger", "Tânger", "Tangeri"),
    "errachidia": t("Errachidia", "Errachidia", "Errachidia", "Errachidia"),
    "agadir": t("Agadir", "Agadir", "Agadir", "Agadir"),
    "ouarzazate": t("Ouarzazate", "Ouarzazate", "Ouarzazate", "Ouarzazate"),
    "merzouga": t("Merzouga", "Merzouga", "Merzouga", "Merzouga"),
}
DEPARTING = t("Departing from", "Salidas desde", "Partidas de", "Partenze da")

# Each group is (heading, heading link or None, [(path, title, line under it), ...]).
MENU = [
    dict(
        id="tours", path="/tours/",
        groups=[(t("Private tours · 2 to 20 days", "Tours privados · de 2 a 20 días", "Tours privados · de 2 a 20 dias", "Tour privati · da 2 a 20 giorni"), None, [
            ("/tours/3-day-marrakech-to-merzouga-desert-tour/",
             t("3 days Marrakech to Merzouga", "3 días de Marrakech a Merzouga", "3 dias de Marrakech a Merzouga", "3 giorni da Marrakech a Merzouga"),
             t("Dunes, camels and a desert camp", "Dunas, camellos y campamento", "Dunas, camelos e acampamento", "Dune, cammelli e campo nel deserto")),
            ("/tours/3-day-marrakech-to-fes-desert-tour/",
             t("3 days Marrakech to Fes", "3 días de Marrakech a Fez", "3 dias de Marrakech a Fez", "3 giorni da Marrakech a Fès"),
             t("One way, across the Sahara", "Solo ida, cruzando el Sahara", "Só ida, pelo Saara", "Sola andata, attraverso il Sahara")),
            ("/tours/2-day-marrakech-to-zagora-desert-tour/",
             t("2 days Marrakech to Zagora", "2 días de Marrakech a Zagora", "2 dias de Marrakech a Zagora", "2 giorni da Marrakech a Zagora"),
             t("Draa Valley and a camp night", "Valle del Draa y noche en campamento", "Vale do Draa e noite no acampamento", "Valle del Draa e notte in campo")),
            ("/tours/3-day-fes-to-merzouga-desert-tour/",
             t("3 days Fes to Merzouga", "3 días de Fez a Merzouga", "3 dias de Fez a Merzouga", "3 giorni da Fès a Merzouga"),
             t("Two nights in the Sahara", "Dos noches en el Sahara", "Duas noites no Saara", "Due notti nel Sahara")),
            ("/tours/5-day-tangier-to-marrakech-desert-tour/",
             t("5 days Tangier to Marrakech", "5 días de Tánger a Marrakech", "5 dias de Tânger a Marrakech", "5 giorni da Tangeri a Marrakech"),
             t("Chefchaouen, Fes and the desert", "Chefchaouen, Fez y el desierto", "Chefchaouen, Fez e o deserto", "Chefchaouen, Fès e il deserto")),
            ("/tours/8-day-morocco-desert-tour-from-casablanca/",
             t("8 days from Casablanca", "8 días desde Casablanca", "8 dias desde Casablanca", "8 giorni da Casablanca"),
             t("Imperial cities, Sahara and coast", "Ciudades imperiales, Sahara y costa", "Cidades imperiais, Saara e costa", "Città imperiali, Sahara e costa")),
            ("/tours/10-day-morocco-tour-from-marrakech/",
             t("10 days from Marrakech", "10 días desde Marrakech", "10 dias desde Marrakech", "10 giorni da Marrakech"),
             t("Sahara, Fes and Chefchaouen", "Sahara, Fez y Chefchaouen", "Saara, Fez e Chefchaouen", "Sahara, Fès e Chefchaouen")),
            ("/tours/family-marrakech-to-merzouga-desert-tour/",
             t("Family desert tour", "Tour familiar por el desierto", "Tour em família no deserto", "Tour nel deserto in famiglia"),
             t("4 or 5 days with children", "4 o 5 días con niños", "4 ou 5 dias com crianças", "4 o 5 giorni con bambini")),
        ])],
        cities=["marrakech", "casablanca", "fes", "rabat", "tangier", "errachidia", "agadir"],
        all=t("View all tours", "Ver todos los tours", "Ver todos os tours", "Vedi tutti i tour"),
        feature=dict(path="/tours/4-day-marrakech-to-merzouga-desert-tour/", img="menu-tours-camel-caravan-merzouga",
                     eyebrow=t("Our most popular", "El más solicitado", "O mais procurado", "Il più richiesto"),
                     title=t("4 days to the dunes of Merzouga", "4 días hasta las dunas de Merzouga", "4 dias até às dunas de Merzouga", "4 giorni fino alle dune di Merzouga"),
                     text=t("From Marrakech, at a relaxed pace.", "Desde Marrakech, a un ritmo tranquilo.", "Desde Marrakech, a um ritmo tranquilo.", "Da Marrakech, a ritmo rilassato.")),
    ),
    dict(
        id="day-trips", path="/day-trips/",
        groups=[(t("Private · back the same day", "Privadas · vuelta el mismo día", "Privadas · regresso no mesmo dia", "Private · rientro in giornata"), None, [
            ("/day-trips/ait-ben-haddou-day-trip-from-marrakech/", t("Ait Ben Haddou", "Ait Ben Haddou", "Ait Ben Haddou", "Ait Ben Haddou"),
             t("From Marrakech, UNESCO ksar", "Desde Marrakech, ksar de la UNESCO", "Desde Marrakech, ksar da UNESCO", "Da Marrakech, ksar UNESCO")),
            ("/day-trips/ourika-valley-day-trip-from-marrakech/", t("Ourika Valley", "Valle del Ourika", "Vale do Ourika", "Valle dell'Ourika"),
             t("From Marrakech, Berber villages", "Desde Marrakech, pueblos bereberes", "Desde Marrakech, aldeias berberes", "Da Marrakech, villaggi berberi")),
            ("/day-trips/ouzoud-waterfalls-day-trip-from-marrakech/", t("Ouzoud Waterfalls", "Cascadas de Ouzoud", "Cascatas de Ouzoud", "Cascate di Ouzoud"),
             t("From Marrakech, with a boat ride", "Desde Marrakech, con paseo en barca", "Desde Marrakech, com passeio de barco", "Da Marrakech, con giro in barca")),
            ("/day-trips/essaouira-day-trip-from-agadir/", t("Essaouira", "Essaouira", "Essaouira", "Essaouira"),
             t("From Agadir, medina and port", "Desde Agadir, medina y puerto", "Desde Agadir, medina e porto", "Da Agadir, medina e porto")),
            ("/day-trips/fes-medina-private-tour/", t("Fes medina", "Medina de Fez", "Medina de Fez", "Medina di Fès"),
             t("Tanneries, madrasas and souks", "Curtidurías, madrasas y zocos", "Curtumes, madraças e souks", "Concerie, madrase e souk")),
            ("/day-trips/volubilis-meknes-day-trip-from-fes/", t("Volubilis and Meknes", "Volubilis y Meknes", "Volubilis e Meknes", "Volubilis e Meknes"),
             t("From Fes, Roman ruins", "Desde Fez, ruinas romanas", "Desde Fez, ruínas romanas", "Da Fès, rovine romane")),
            ("/day-trips/erg-chebbi-dunes-sunrise-sunset-day-trip-merzouga/", t("Erg Chebbi dunes", "Dunas de Erg Chebbi", "Dunas de Erg Chebbi", "Dune di Erg Chebbi"),
             t("From Merzouga, sunrise or sunset", "Desde Merzouga, amanecer o atardecer", "Desde Merzouga, nascer ou pôr do sol", "Da Merzouga, alba o tramonto")),
            ("/day-trips/draa-valley-day-trip-from-ouarzazate/", t("Draa Valley", "Valle del Draa", "Vale do Draa", "Valle del Draa"),
             t("From Ouarzazate, palms and kasbahs", "Desde Ouarzazate, palmeras y kasbahs", "Desde Ouarzazate, palmeiras e kasbahs", "Da Ouarzazate, palmeti e kasbah")),
        ])],
        cities=["marrakech", "fes", "ouarzazate", "merzouga", "agadir"],
        all=t("View all day trips", "Ver todas las excursiones", "Ver todas as excursões", "Vedi tutte le escursioni"),
        feature=dict(path="/day-trips/from-marrakech/", img="menu-day-trips-ouzoud-waterfalls",
                     eyebrow=t("From Marrakech", "Desde Marrakech", "Desde Marrakech", "Da Marrakech"),
                     title=t("Waterfalls, valleys and kasbahs in a day", "Cascadas, valles y kasbahs en un día", "Cascatas, vales e kasbahs num dia", "Cascate, valli e kasbah in un giorno"),
                     text=t("Compare the day trips from the city.", "Compara las excursiones desde la ciudad.", "Compare as excursões desde a cidade.", "Confronta le escursioni dalla città.")),
    ),
    dict(
        id="activities", path=None,
        groups=[
            (CITY["marrakech"], "/activities/marrakech/", [
                ("/activities/hot-air-balloon-marrakech/", t("Hot air balloon", "Globo aerostático", "Balão de ar quente", "Mongolfiera"),
                 t("Sunrise flight", "Vuelo al amanecer", "Voo ao nascer do sol", "Volo all'alba")),
                ("/activities/agafay-desert-quad-camel-dinner-marrakech/", t("Agafay desert", "Desierto de Agafay", "Deserto de Agafay", "Deserto di Agafay"),
                 t("Quad, camel and dinner", "Quad, camello y cena", "Quad, camelo e jantar", "Quad, cammello e cena")),
                ("/activities/moroccan-cooking-class-marrakech/", t("Cooking class", "Clase de cocina", "Aula de cozinha", "Corso di cucina"),
                 t("Cook your own tagine", "Prepara tu propio tajín", "Prepare a sua própria tajine", "Prepara la tua tajine")),
                ("/activities/hammam-and-massage-marrakech/", t("Hammam and massage", "Hammam y masaje", "Hammam e massagem", "Hammam e massaggio"),
                 t("Traditional Moroccan spa", "Spa tradicional marroquí", "Spa tradicional marroquino", "Spa tradizionale marocchina")),
            ]),
            (CITY["merzouga"], "/activities/merzouga/", [
                ("/activities/camel-trekking-erg-chebbi-merzouga/", t("Camel trekking", "Paseo en camello", "Passeio de camelo", "Giro in cammello"),
                 t("Sunrise or sunset", "Al amanecer o al atardecer", "Ao nascer ou pôr do sol", "All'alba o al tramonto")),
                ("/activities/desert-camp-overnight-bivouac-merzouga/", t("Overnight desert camp", "Noche en el desierto", "Noite no deserto", "Notte nel deserto"),
                 t("Campfire, drums and stars", "Hoguera, tambores y estrellas", "Fogueira, tambores e estrelas", "Falò, tamburi e stelle")),
                ("/activities/quad-and-buggy-erg-chebbi-merzouga/", t("Quad and buggy", "Quad y buggy", "Quad e buggy", "Quad e buggy"),
                 t("Through the Erg Chebbi dunes", "Por las dunas de Erg Chebbi", "Pelas dunas de Erg Chebbi", "Tra le dune di Erg Chebbi")),
                ("/activities/4x4-excursion-with-nomads-merzouga/", t("4x4 with the nomads", "4x4 con los nómadas", "4x4 com os nómadas", "4x4 con i nomadi"),
                 t("Desert tracks and mint tea", "Pistas del desierto y té a la menta", "Pistas do deserto e chá de menta", "Piste nel deserto e tè alla menta")),
            ]),
        ],
        feature=dict(path="/activities/desert-camp-overnight-bivouac-merzouga/", img="menu-activities-desert-camp-merzouga",
                     eyebrow=t("Erg Chebbi, Merzouga", "Erg Chebbi, Merzouga", "Erg Chebbi, Merzouga", "Erg Chebbi, Merzouga"),
                     title=t("A night by the fire in the Sahara", "Una noche junto al fuego en el Sahara", "Uma noite à fogueira no Saara", "Una notte accanto al fuoco nel Sahara"),
                     text=t("Dinner under the stars, sunrise in the dunes.", "Cena bajo las estrellas y amanecer en las dunas.", "Jantar sob as estrelas e nascer do sol nas dunas.", "Cena sotto le stelle e alba tra le dune.")),
    ),
    dict(
        id="about", path=None,
        groups=[(None, None, [
            ("/about/", t("About us", "Quiénes somos", "Quem somos", "Chi siamo"),
             t("Our team in Marrakech", "Nuestro equipo en Marrakech", "A nossa equipa em Marrakech", "Il nostro team a Marrakech")),
            ("/about-morocco-tours/", t("About Morocco tours", "Sobre los tours en Marruecos", "Sobre os tours em Marrocos", "I tour in Marocco"),
             t("How our trips work", "Cómo son nuestros viajes", "Como são as nossas viagens", "Come sono i nostri viaggi")),
            ("/about-morocco/", t("About Morocco", "Sobre Marruecos", "Sobre Marrocos", "Sul Marocco"),
             t("Culture, money and visas", "Cultura, dinero y visados", "Cultura, dinheiro e vistos", "Cultura, denaro e visti")),
        ])],
    ),
]

ARROW = '<svg class="hm-arrow" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4"/></svg>'

esc = lambda s: html.escape(s, quote=True)


def panel(m, lang, page, mobile):
    """One panel. `page` is the page's path without the language prefix."""
    url = lambda p: ("" if lang == "en" else "/" + lang) + p
    cur = lambda p: ' aria-current="page"' if p == page else ""
    out = ['<div class="hm-links">', '<div class="hm-groups%s">' % (" is-split" if len(m["groups"]) > 1 else "")]
    for head, link, items in m["groups"]:
        out.append('<div class="hm-group">')
        if link:
            out.append(f'<a class="hm-eyebrow" href="{url(link)}"{cur(link)}>{esc(head[lang])}{ARROW}</a>')
        elif head:
            out.append(f'<p class="hm-eyebrow">{esc(head[lang])}</p>')
        out.append("<ul>")
        for p, title, sub in items:
            out.append(f'<li><a href="{url(p)}"{cur(p)}><b>{esc(title[lang])}</b><span>{esc(sub[lang])}</span></a></li>')
        out.append("</ul></div>")
    out.append("</div>")
    if m.get("cities"):
        out.append(f'<div class="hm-cities"><span>{esc(DEPARTING[lang])}</span>')
        for c in m["cities"]:
            p = f'{m["path"]}from-{c}/'
            out.append(f'<a href="{url(p)}"{cur(p)}>{esc(CITY[c][lang])}</a>')
        out.append("</div>")
    if m.get("all"):
        out.append(f'<a class="hm-all" href="{url(m["path"])}"{cur(m["path"])}>{esc(m["all"][lang])}{ARROW}</a>')
    out.append("</div>")
    f = m.get("feature")
    if f and not mobile:
        out.append(f'<a class="hm-feature" href="{url(f["path"])}"><span class="hm-photo"><img src="/public/{f["img"]}.webp" alt="" role="presentation" width="600" height="400" loading="lazy" decoding="async" /></span>'
                   f'<span class="hm-eyebrow">{esc(f["eyebrow"][lang])}</span><strong>{esc(f["title"][lang])}</strong><span class="hm-text">{esc(f["text"][lang])}</span></a>')
    body = "".join(out)
    if mobile:
        return f'<div class="hm-mobile">{body}</div><!-- /hm-{m["id"]} -->'
    return f'<div class="menu-panel hm-panel {"is-wide" if f else "is-small"}"><div class="hm-box">{body}</div></div><!-- /hm-{m["id"]} -->'


HEADER = re.compile(r"<header data-hdr2.*?</header>", re.S)
ASSETS = f'<link rel="stylesheet" href="/public/menu.css?v={VERSION}" />'
OLD_ASSETS = re.compile(r'<link rel="stylesheet" href="/public/menu\.css[^>]*>')
HEADER_STYLE = re.compile(r"<style data-hdr4>.*?</style>", re.S)
# Each pattern matches a panel written by this script or, on a page that still has it, the old plain list.
DESKTOP = re.compile(r'<div class="menu-panel hm-panel.*?<!-- /hm-[a-z-]+ -->|<div class="menu-panel absolute left-0.*?</ul>\s*</div>', re.S)
MOBILE = re.compile(r'<div class="hm-mobile">.*?<!-- /hm-[a-z-]+ -->|<ul class="pb-3 pl-4.*?</ul>', re.S)


def rebuild(header, lang, page, rel):
    for pattern, mobile in ((DESKTOP, False), (MOBILE, True)):
        seen = []

        def swap(match):
            first = re.search(r'href="(?:/(?:es|pt|it))?/([a-z0-9-]+)/', match[0])[1]
            m = next(m for m in MENU if m["id"] == ("about" if first.startswith("about") else first))
            seen.append(m["id"])
            return panel(m, lang, page, mobile)

        header = pattern.sub(swap, header)
        if sorted(seen) != sorted(m["id"] for m in MENU):
            sys.exit(f"{rel}: unexpected menu panels {seen}")
    return header


def main():
    check = "--check" in sys.argv[1:]
    changed = 0
    for f in sorted(ROOT.rglob("*.html")):
        old = f.read_bytes().decode("utf-8")
        if not HEADER.search(old):
            continue
        rel = f.relative_to(ROOT).as_posix()
        lang = rel[:2] if rel[:3] in ("es/", "pt/", "it/") else "en"
        page = "/" + rel[0 if lang == "en" else 3:].removesuffix("index.html")
        new, n = HEADER_STYLE.subn(lambda m: m[0] + ASSETS, OLD_ASSETS.sub("", old))
        if n != 1:
            sys.exit(f"{rel}: expected one header style block, found {n}")
        new = HEADER.sub(lambda m: rebuild(m[0], lang, page, rel), new, count=1)
        if new != old:
            changed += 1
            if check:
                print(rel)
            else:
                f.write_bytes(new.encode("utf-8"))
    print(f"{changed} pages {'out of date' if check else 'updated'}")
    if check and changed:
        sys.exit(1)


if __name__ == "__main__":
    main()
