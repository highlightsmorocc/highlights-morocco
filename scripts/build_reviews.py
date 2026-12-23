#!/usr/bin/env python3
"""Google reviews section: single source for every page that shows it, in EN/ES/PT/IT.

The section sits between the GOOGLE REVIEWS markers. To add a review or update
the rating, edit the values below and run from the repository root:

    python3 scripts/build_reviews.py          # rewrite the section of every page
    python3 scripts/build_reviews.py --check  # only report pages that are out of date

Reviews are copied word for word from the Google Business Profile. A long one is
cut with "…" and links to Google. Never paste reviews from another site here.
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "https://share.google/wtjOB1BHPjBErLI3N"
RATING = "5.0"
COUNT = 11
# When RATING and COUNT were read on Google.
CHECKED = dict(en="December 2026", es="diciembre de 2026", pt="dezembro de 2026", it="dicembre 2026")

# (author, year, language, text, was the text cut?)
REVIEWS = [
    ("Alvis Ou", 2026, "en",
     "We are a family we had dream trip 10-day tour with Highlights Morocco Tours, starting in Casablanca and continuing through Rabat, the blue city of Chefchaouen, Fes, the Sahara Desert, Todgha Gorge, Marrakech, and Essaouira. Everything was amazing and perfectly organized.", True),
    ("Vera Martín", 2026, "es",
     "Gracias a Mohamed, nuestro maravilloso guía, nos hemos enamorado por completo de Marruecos. Este país tan increíble nos ha robado el corazón, y gran parte de la culpa la tiene él. Desde el primer momento nos hizo sentir seguros, felices, cómodos y acompañados.", True),
    ("Smail Taghlaoui", 2026, "en",
     "We had an amazing 6-day trip with our guide! Everything was perfectly organized, and the experience exceeded our expectations. Our guide was very friendly, professional, knowledgeable, and always ready to help.", True),
    ("Antonio Gallego Ruiz", 2026, "es",
     "Preciosa experiencia y Moha un guía fantástico, Marruecos es un pais precioso lleno de contrastes .Ir con un guía como Moha te hace descubrir y entender este maravilloso país", False),
    ("Redmond Barry", 2026, "fr",
     "Moha est un super guide et un super chauffeur ! Il est extrêmement gentil, attentionné et professionnel. J'ai passé un excellent séjour avec lui. Je recommande à tout le monde de solliciter ses services", False),
    ("Ana Moraga", 2026, "es",
     "Moha el mejor guía-conductor!!! lo pasamos fantástico, su amabilidad, apoyo y gestión de todos nuestro requerimientos fue excelente!!!", False),
]

TEXT = dict(
    en=dict(kicker="Reviews", title="What travellers say", on="on Google",
            sub="Real reviews from travellers, published on the Google profile of Highlights Morocco Tours.",
            score="{r} out of 5 on Google, {n} reviews", meta="{n} Google reviews", five="5 out of 5",
            new="opens in a new tab", prev="Previous reviews", next="Next reviews", region="Google reviews",
            card="Google review", more="Read more on Google", all="Read all reviews on Google",
            note="A selection of our Google reviews, in the language they were written in. Rating checked in {d}."),
    es=dict(kicker="Reseñas", title="Lo que dicen los viajeros", on="en Google",
            sub="Reseñas reales de viajeros, publicadas en el perfil de Google de Highlights Morocco Tours.",
            score="{r} de 5 en Google, {n} reseñas", meta="{n} reseñas de Google", five="5 de 5",
            new="se abre en una pestaña nueva", prev="Reseñas anteriores", next="Reseñas siguientes", region="Reseñas de Google",
            card="Reseña de Google", more="Leer más en Google", all="Ver todas las reseñas en Google",
            note="Una selección de nuestras reseñas de Google, en el idioma en que se escribieron. Puntuación consultada en {d}."),
    pt=dict(kicker="Avaliações", title="O que dizem os viajantes", on="no Google",
            sub="Avaliações reais de viajantes, publicadas no perfil do Google da Highlights Morocco Tours.",
            score="{r} de 5 no Google, {n} avaliações", meta="{n} avaliações no Google", five="5 de 5",
            new="abre num novo separador", prev="Avaliações anteriores", next="Avaliações seguintes", region="Avaliações do Google",
            card="Avaliação do Google", more="Ler mais no Google", all="Ver todas as avaliações no Google",
            note="Uma seleção das nossas avaliações no Google, no idioma em que foram escritas. Pontuação consultada em {d}."),
    it=dict(kicker="Recensioni", title="Cosa dicono i viaggiatori", on="su Google",
            sub="Recensioni reali di viaggiatori, pubblicate sul profilo Google di Highlights Morocco Tours.",
            score="{r} su 5 su Google, {n} recensioni", meta="{n} recensioni su Google", five="5 su 5",
            new="si apre in una nuova scheda", prev="Recensioni precedenti", next="Recensioni successive", region="Recensioni di Google",
            card="Recensione Google", more="Leggi di più su Google", all="Leggi tutte le recensioni su Google",
            note="Una selezione delle nostre recensioni su Google, nella lingua in cui sono state scritte. Punteggio consultato a {d}."),
)

CSS = """.rv{position:relative;scroll-margin-top:110px;padding:72px 20px;background:#fff;color:#14100a}
.rv--cream{background:#f6f1e8}
.rv-wrap{max-width:1280px;margin:0 auto}
.rv-head{display:flex;flex-direction:column;gap:26px;margin-bottom:34px}
.rv-sub{margin-top:18px;max-width:640px;font-size:16px;line-height:1.75;color:#4b4741}
.rv-score{display:inline-flex;align-items:center;gap:16px;align-self:flex-start;padding:16px 22px;border-radius:18px;border:1px solid rgba(201,154,46,.45);background:rgba(255,255,255,.7);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);box-shadow:0 10px 30px rgba(0,0,0,.08);color:#14100a;text-decoration:none;transition:all .3s ease}
.rv-score:hover{transform:translateY(-2px);border-color:#c99a2e;box-shadow:0 16px 38px rgba(0,0,0,.12)}
.rv-num{font-size:46px;line-height:1;font-weight:600}
.rv-smeta{display:flex;flex-direction:column;gap:5px;font-size:13px;font-weight:500;color:#4b4741}
.rv-ico{width:30px;height:30px;fill:#a87a1c;flex:none}
.rv-stars{display:inline-flex;gap:3px}
.rv-stars i{display:block;width:17px;height:17px;background:linear-gradient(135deg,#e9c96a,#a87a1c);clip-path:polygon(50% 0,61.8% 35.3%,98% 35.3%,68.7% 57.3%,79.4% 91.4%,50% 70.5%,20.6% 91.4%,31.3% 57.3%,2% 35.3%,38.2% 35.3%)}
.rv-stage{position:relative}
.rv-track{display:flex;gap:20px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding:0 4px;padding:10px 4px 28px;margin:0 -4px;scrollbar-width:none;overscroll-behavior-x:contain}
.rv-track::-webkit-scrollbar{display:none}
.rv-track:focus-visible,.rv-btn:focus-visible,.rv-nav:focus-visible,.rv-more:focus-visible,.rv-score:focus-visible{outline:2px solid #c99a2e;outline-offset:4px}
.rv-card{position:relative;flex:0 0 86%;scroll-snap-align:start;display:flex;flex-direction:column;padding:26px 24px 22px;border-radius:20px;border:1px solid rgba(201,154,46,.35);background:linear-gradient(180deg,rgba(255,253,248,.97),rgba(250,245,234,.9));-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);box-shadow:0 10px 30px rgba(0,0,0,.08);transition:all .3s ease}
.rv-card:hover{transform:translateY(-4px);border-color:rgba(201,154,46,.85);box-shadow:0 18px 40px rgba(0,0,0,.12)}
.rv-card:before{content:"\\201C";position:absolute;top:8px;right:22px;font-family:'Playfair Display',Georgia,serif;font-size:90px;line-height:1;color:rgba(201,154,46,.22);pointer-events:none}
.rv-who{display:flex;align-items:center;gap:14px}
.rv-av{display:flex;align-items:center;justify-content:center;width:46px;height:46px;border-radius:50%;background:linear-gradient(135deg,#e9c96a,#a87a1c);color:#1a1305;font-size:19px;font-weight:700;flex:none}
.rv-id{display:flex;flex-direction:column;min-width:0}
.rv-id strong{font-size:16px;font-weight:600;color:#14100a}
.rv-id span{font-size:13px;color:#6b665d}
.rv-rate{margin-top:16px}
.rv-text{flex:1;margin:14px 0 18px;font-size:15.5px;line-height:1.75;color:#3a362f}
.rv-meta{display:flex;flex-direction:column;gap:4px;padding-top:14px;border-top:1px solid rgba(20,16,10,.1);font-size:13px;color:#6b665d}
.rv-meta b{font-weight:600;color:#3a362f}
.rv-more{margin-top:8px;font-weight:600;color:#8a6313;text-decoration:underline;text-underline-offset:3px}
.rv-more:hover{color:#14100a}
.rv-nav{position:absolute;top:50%;margin-top:-38px;z-index:2;display:none;align-items:center;justify-content:center;width:48px;height:48px;padding:0;border-radius:50%;border:1px solid rgba(201,154,46,.65);background:rgba(255,255,255,.94);color:#14100a;cursor:pointer;box-shadow:0 10px 24px rgba(0,0,0,.14);transition:all .3s ease}
.rv-nav svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.rv-nav:hover:not(:disabled){background:linear-gradient(135deg,#e9c96a,#c99a2e);border-color:#c99a2e}
.rv-nav:disabled{opacity:.35;cursor:default}
.rv-prev{left:-8px}.rv-next{right:-8px}
.rv-note{margin-top:2px;text-align:center;font-size:13px;color:#6b665d}
.rv-cta{display:flex;justify-content:center;margin-top:24px}
.rv-btn{display:inline-flex;align-items:center;gap:10px;padding:15px 30px;border-radius:999px;border:1.5px solid transparent;background:linear-gradient(#fff,#fff) padding-box,linear-gradient(135deg,#e9c96a,#a87a1c) border-box;color:#14100a;font-size:13px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;text-decoration:none;box-shadow:0 10px 30px rgba(0,0,0,.08);transition:all .3s ease}
.rv-btn:hover{background:linear-gradient(135deg,#e9c96a,#c99a2e) border-box;transform:translateY(-2px);box-shadow:0 14px 34px rgba(168,122,28,.28)}
.rv-btn .rv-ico{width:20px;height:20px;fill:currentColor}
@media(min-width:640px){.rv-card{flex-basis:calc((100% - 20px)/2)}}
@media(min-width:768px){.rv-on .rv-nav{display:flex}}
@media(min-width:900px){.rv{padding:88px 20px}.rv-head{flex-direction:row;align-items:flex-end;justify-content:space-between}.rv-score{align-self:auto}}
@media(min-width:1024px){.rv-card{flex-basis:calc((100% - 40px)/3)}}
@media(min-width:1360px){.rv-prev{left:-26px}.rv-next{right:-26px}}
@media(prefers-reduced-motion:reduce){.rv *{transition:none!important}.rv-card:hover,.rv-score:hover,.rv-btn:hover{transform:none}}"""
JS = """(function(){var s=document.currentScript.closest('[data-g-reviews]');if(!s)return;var t=s.querySelector('.rv-track'),p=s.querySelector('.rv-prev'),n=s.querySelector('.rv-next');if(!t||!p||!n)return;var rm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;function st(){p.disabled=t.scrollLeft<=6;n.disabled=t.scrollLeft>=t.scrollWidth-t.clientWidth-6}function go(d){var c=t.querySelector('.rv-card'),g=parseFloat(getComputedStyle(t).columnGap)||20,w=c?c.getBoundingClientRect().width+g:t.clientWidth;t.scrollBy({left:d*w,behavior:rm?'auto':'smooth'})}p.addEventListener('click',function(){go(-1)});n.addEventListener('click',function(){go(1)});t.addEventListener('scroll',st,{passive:true});window.addEventListener('resize',st);s.classList.add('rv-on');st()})();"""
G = "M12.48 10.92v3.28h7.84c-.24 1.84-.853 3.187-1.787 4.133-1.147 1.147-2.933 2.4-6.053 2.4-4.827 0-8.6-3.893-8.6-8.72s3.773-8.72 8.6-8.72c2.6 0 4.507 1.027 5.907 2.347l2.307-2.307C18.747 1.44 16.133 0 12.48 0 5.867 0 .307 5.387.307 12s5.56 12 12.173 12c3.573 0 6.267-1.173 8.373-3.36 2.16-2.16 2.84-5.213 2.84-7.667 0-.76-.053-1.467-.173-2.053H12.48z"
STARS = "<i></i>" * 5
SECTION = re.compile(r'<section id="google-reviews" class="rv (rv--\w+) font-jost".*?</section>', re.S)
LANG = re.compile(r'<html[^>]*\blang="(\w+)')


def card(review, x):
    author, year, text_lang, text, cut = review
    more = (f'<a class="rv-more" href="{URL}" target="_blank" rel="noopener">{x["more"]} '
            f'<span class="sr-only">({x["new"]})</span></a>') if cut else ""
    return (f'<article class="rv-card"><header class="rv-who"><span class="rv-av" aria-hidden="true">{author[0]}</span>'
            f'<span class="rv-id"><strong>{html.escape(author)}</strong><span>{x["card"]} · {year}</span></span></header>'
            f'<div class="rv-rate"><span class="rv-stars" role="img" aria-label="{x["five"]}">{STARS}</span></div>'
            f'<blockquote class="rv-text" lang="{text_lang}"><p>{html.escape(text, quote=False)}{" …" if cut else ""}</p></blockquote>'
            + (f'<footer class="rv-meta">{more}</footer>' if more else "") + '</article>')


def section(lang, tone):
    x = TEXT[lang]
    rating = RATING if lang == "en" else RATING.replace(".", ",")
    # Reviews written in the language of the page go first.
    reviews = sorted(REVIEWS, key=lambda r: r[2] != lang)
    cards = "".join(card(r, x) for r in reviews)
    ico = '<svg class="rv-ico" aria-hidden="true" focusable="false"><use href="#rv-g"/></svg>'
    return f"""<section id="google-reviews" class="rv {tone} font-jost" aria-labelledby="rv-title" data-g-reviews>
      <style data-rv>{CSS}</style>
      <svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><symbol id="rv-g" viewBox="0 0 24 24"><path d="{G}"/></symbol></svg>
      <div class="rv-wrap">
        <div class="rv-head">
          <div>
            <p class="mb-5 flex items-center gap-4 text-xs font-semibold uppercase tracking-[0.35em] text-gold-600 sm:text-[13px]"><span class="h-px w-12 bg-gold-500" aria-hidden="true"></span>{x["kicker"]}</p>
            <h2 id="rv-title" class="font-display text-3xl font-semibold leading-tight text-[#14100a] sm:text-5xl">{x["title"]} <span class="italic text-gold-600">{x["on"]}</span></h2>
            <p class="rv-sub">{x["sub"]}</p>
          </div>
          <a class="rv-score" href="{URL}" target="_blank" rel="noopener" aria-label="{x["score"].format(r=rating, n=COUNT)} ({x["new"]})">
            <span class="rv-num font-display" aria-hidden="true">{rating}</span>
            <span class="rv-smeta" aria-hidden="true"><span class="rv-stars">{STARS}</span><span>{x["meta"].format(n=COUNT)}</span></span>
            {ico}
          </a>
        </div>
        <div class="rv-stage">
          <button class="rv-nav rv-prev" type="button" aria-label="{x["prev"]}"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m15 5-7 7 7 7"/></svg></button>
          <div class="rv-track" tabindex="0" role="region" aria-label="{x["region"]}">{cards}</div>
          <button class="rv-nav rv-next" type="button" aria-label="{x["next"]}"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m9 5 7 7-7 7"/></svg></button>
        </div>
        <p class="rv-note">{x["note"].format(d=CHECKED[lang])}</p>
        <div class="rv-cta"><a class="rv-btn" href="{URL}" target="_blank" rel="noopener">{ico}{x["all"]} <span class="sr-only">({x["new"]})</span></a></div>
      </div>
      <script>{JS}</script>
    </section>"""


def main():
    check = "--check" in sys.argv[1:]
    seen = stale = 0
    for path in sorted(ROOT.rglob("*.html")):
        old = path.read_bytes().decode("utf-8")
        match = SECTION.search(old)
        if not match:
            continue
        seen += 1
        new = old[:match.start()] + section(LANG.search(old)[1], match[1]) + old[match.end():]
        if new != old:
            stale += 1
            if check:
                print("out of date:", path.relative_to(ROOT))
            else:
                path.write_bytes(new.encode("utf-8"))
    print(f"{seen} pages with the section, {stale} {'out of date' if check else 'updated'}")
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
