#!/usr/bin/env python3
"""Write the tour finder into /tours/ in the 4 languages.

Tags every tour card with its departure city and length (data-from, data-days),
both read from the card's link, and puts the filter above the cards. Run it again
after adding a tour card. --check only reports pages that are out of date.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = 1  # raise when public/tour-finder.css or .js changes
CITIES = ['marrakech', 'casablanca', 'fes', 'rabat', 'tangier', 'errachidia', 'ouarzazate', 'agadir']
RANGES = ['2-3', '4-5', '6-8', '10-14', '15-20']
SPECIAL = {  # tours whose address does not say the length
    'family-marrakech-to-merzouga-desert-tour': ('marrakech', '4 5'),
    'honeymoon-marrakech-to-merzouga-desert-tour': ('marrakech', '3 4'),
}
TEXT = {
    '': dict(
        names=['Marrakech', 'Casablanca', 'Fes', 'Rabat', 'Tangier', 'Errachidia', 'Ouarzazate', 'Agadir'],
        label='Find your tour', city='Where do you start?', days='How many days do you have?',
        any_city='Any city', any_days='Any length', unit='{r} days', sep=' to ',
        one='1 tour', many='{n} tours', clear='Clear filters',
        none='We have no set route with this combination, but we can plan it for you. Send us a message and we will reply with a free quote.',
        ask='Ask on WhatsApp',
        text='Hello, I am looking for a Morocco tour. Start: {city}. Length: {days}. Can you send me a quote?'),
    'es/': dict(
        names=['Marrakech', 'Casablanca', 'Fez', 'Rabat', 'Tánger', 'Errachidia', 'Ouarzazate', 'Agadir'],
        label='Encuentra tu tour', city='¿Desde dónde sales?', days='¿Cuántos días tienes?',
        any_city='Cualquier ciudad', any_days='Cualquier duración', unit='{r} días', sep=' a ',
        one='1 tour', many='{n} tours', clear='Quitar filtros',
        none='No tenemos una ruta fija con esta combinación, pero podemos prepararla para ti. Escríbenos y te enviamos un presupuesto gratis.',
        ask='Preguntar por WhatsApp',
        text='Hola, busco un tour por Marruecos. Salida: {city}. Duración: {days}. ¿Me podéis enviar un presupuesto?'),
    'pt/': dict(
        names=['Marrakech', 'Casablanca', 'Fez', 'Rabat', 'Tânger', 'Errachidia', 'Ouarzazate', 'Agadir'],
        label='Encontre o seu tour', city='De onde parte?', days='Quantos dias tem?',
        any_city='Qualquer cidade', any_days='Qualquer duração', unit='{r} dias', sep=' a ',
        one='1 tour', many='{n} tours', clear='Limpar filtros',
        none='Não temos uma rota fixa com esta combinação, mas podemos prepará-la para si. Escreva-nos e enviamos um orçamento gratuito.',
        ask='Perguntar por WhatsApp',
        text='Olá, procuro um tour por Marrocos. Partida: {city}. Duração: {days}. Podem enviar-me um orçamento?'),
    'it/': dict(
        names=['Marrakech', 'Casablanca', 'Fès', 'Rabat', 'Tangeri', 'Errachidia', 'Ouarzazate', 'Agadir'],
        label='Trova il tuo tour', city='Da dove parti?', days='Quanti giorni hai?',
        any_city='Qualsiasi città', any_days='Qualsiasi durata', unit='da {r} giorni', sep=' a ',
        one='1 tour', many='{n} tour', clear='Rimuovi filtri',
        none='Non abbiamo un itinerario fisso con questa combinazione, ma possiamo prepararlo per te. Scrivici e ti inviamo un preventivo gratuito.',
        ask='Chiedi su WhatsApp',
        text='Ciao, cerco un tour in Marocco. Partenza: {city}. Durata: {days}. Potete inviarmi un preventivo?'),
}
START, END = '<!-- tour-finder -->', '<!-- /tour-finder -->'
GRID = '<div class="mt-14 grid gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">'
CSS = '<link rel="stylesheet" href="/public/tour-finder.css?v=%d" />' % VERSION
JS = '<script src="/public/tour-finder.js?v=%d" defer></script>' % VERSION


def chips(kind, options):
    return ''.join(
        f'<button type="button" class="tf-chip" data-filter="{kind}" data-value="{v}" '
        f'aria-pressed="{"false" if v else "true"}">{label}</button>' for v, label in options)


def finder(t, total):
    cities = [('', t['any_city'])] + list(zip(CITIES, t['names']))
    days = [('', t['any_days'])] + [(r, t['unit'].format(r=r.replace('-', t['sep']))) for r in RANGES]
    return f'''{START}
        <noscript><style>.tf{{display:none}}</style></noscript>
        <div class="tf" id="tour-finder" data-tour-finder role="group" aria-label="{t['label']}">
          <fieldset><legend>{t['city']}</legend><div class="tf-row">{chips('from', cities)}</div></fieldset>
          <fieldset><legend>{t['days']}</legend><div class="tf-row">{chips('days', days)}</div></fieldset>
          <div class="tf-foot"><p class="tf-count" data-count data-one="{t['one']}" data-many="{t['many']}" role="status">{t['many'].format(n=total)}</p><button type="button" class="tf-clear" data-clear hidden>{t['clear']}</button></div>
        </div>
        <div class="tf-none" data-tour-none hidden><p>{t['none']}</p><a href="https://wa.me/212668561321" data-text="{t['text']}" target="_blank" rel="noopener"><i class="fab fa-whatsapp" aria-hidden="true"></i>{t['ask']}</a></div>
        {END}
        '''


def tag_card(m):
    slug = re.search(r'href="[^"]*/tours/([^/"]+)/"', m[0])[1]
    if slug in SPECIAL:
        city, days = SPECIAL[slug]
    else:
        days = re.match(r'(\d+)-day-', slug)[1]
        city = re.search('from-(%s)' % '|'.join(CITIES), slug) or re.search(r'-day-(%s)-to-' % '|'.join(CITIES), slug)
        if not city:
            sys.exit(f'No departure city in {slug}')
        city = city[1]
    head, rest = m[0].split('>', 1)
    head = re.sub(r' data-(from|days)="[^"]*"', '', head)
    return f'{head} data-from="{city}" data-days="{days}">{rest}'


def build(html, t):
    html = re.sub(re.escape(START) + r'.*?' + re.escape(END) + r'\s*', '', html, flags=re.S)
    html = re.sub(r'[ \t]*<link rel="stylesheet" href="/public/tour-finder\.css[^>]*>\n', '', html)
    html = re.sub(r'[ \t]*<script src="/public/tour-finder\.js[^>]*></script>\n', '', html)
    html, total = re.subn(r'<article id="tour-[^"]*" class="tour-card.*?</article>', tag_card, html, flags=re.S)
    for anchor in (GRID, '</head>', '</body>'):
        if html.count(anchor) != 1:
            sys.exit(f'Expected {anchor} once')
    html = html.replace(GRID, finder(t, total) + GRID)
    html = html.replace('</head>', f'  {CSS}\n</head>')
    return html.replace('</body>', f'  {JS}\n</body>')


def main():
    stale = []
    for lang, t in TEXT.items():
        page = ROOT / lang / 'tours/index.html'
        old = page.read_text(encoding='utf-8')
        new = build(old, t)
        if new != old:
            stale.append(str(page.relative_to(ROOT)))
            if '--check' not in sys.argv:
                page.write_text(new, encoding='utf-8')
    print('\n'.join(stale) or 'Up to date')
    if '--check' in sys.argv and stale:
        sys.exit(1)


main()
