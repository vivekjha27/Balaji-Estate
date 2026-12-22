"""Build blog/index.html, one page per article in blog/, the home-page blog strip and sitemap.xml.
Usage (from the repo root):  python scripts/build-blog.py .
Then run scripts/version-assets.py if styles.css or site.js changed."""
import html, json, os, re, sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from posts import POSTS  # noqa: E402
from photos import ALT  # noqa: E402
from business import business  # noqa: E402
from PIL import Image  # noqa: E402

os.chdir(sys.argv[1])
SITE = 'https://balaji-estate.vercel.app/'
TODAY = date.today().isoformat()
PUBLISHED = '2026-12-21T10:00:00+05:30'  # first publication of the current guides (IST)
TODAY_TEXT = date.today().strftime('%-d %B %Y') if os.name != 'nt' else date.today().strftime('%#d %B %Y')
WA = 'https://wa.me/919987502755?text='
ARROW = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 19 19 5M6 5h13v13"/></svg>'

shell = open('properties.html', encoding='utf-8').read()
FONTS = re.search(r'<link rel="preconnect" href="https://fonts.googleapis.com">.*?</noscript>', shell, re.S).group(0)
CSS = re.search(r'href="(styles\.css[^"]*)"', shell).group(1)
JS = re.search(r'src="(site\.js[^"]*)"', shell).group(1)
HEADER = re.search(r'<header.*?</header>', shell, re.S).group(0).replace(' aria-current="page"', '')
FOOTER = re.search(r'<footer.*?<div id="notice"[^>]*></div>', shell, re.S).group(0)

def relink(fragment, prefix='../'):
    def fix(u):
        if re.match(r'(https?:|#|tel:|mailto:|data:|\.\./)', u):
            return u
        if u.startswith('./'):
            u = u[2:]
        u = prefix + u
        if u == '../blog/':
            return './'
        return u.replace('../blog/', '')
    fragment = re.sub(r'(href|src)="([^"]+)"', lambda m: f'{m.group(1)}="{fix(m.group(2))}"', fragment)
    return re.sub(r'srcset="([^"]+)"', lambda m: 'srcset="' + ', '.join(
        fix(p.strip().split()[0]) + ' ' + p.strip().split()[1] for p in m.group(1).split(',')) + '"', fragment)

def srcset(n, a=''):
    w = Image.open(f'photo-{n}.webp').size[0]
    parts = [f'{a}photo-{n}-{v}.webp {v}w' for v in (480, 800) if os.path.exists(f'photo-{n}-{v}.webp')]
    return ', '.join(parts + [f'{a}photo-{n}.webp {w}w'])

def img(n, alt, sizes, eager=False, a=''):
    """a = path prefix for assets ('' at the root, '../' inside blog/)."""
    w, h = Image.open(f'photo-{n}.webp').size
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    alt = ALT.get(n, alt)
    return (f'<img class="lq{n}" src="{a}photo-{n}.webp" alt="{html.escape(alt)}" {load} width="{w}" height="{h}" '
            f'srcset="{srcset(n, a)}" sizes="{sizes}">')

def head(title, desc, url, og_img, kind, ld, prefix='../'):
    return (
        '<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'<title>{html.escape(title)}</title><link rel="canonical" href="{url}"><meta name="description" content="{html.escape(desc)}">'
        f'<meta property="og:type" content="{kind}"><meta property="og:url" content="{url}"><meta property="og:title" content="{html.escape(title)}">'
        f'<meta property="og:description" content="{html.escape(desc)}"><meta property="og:image" content="{SITE}{og_img}">'
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:site_name" content="Balaji Estate">'
        '<meta property="og:locale" content="en_IN"><meta name="twitter:card" content="summary_large_image"><meta name="robots" content="index, follow, max-image-preview:large"><meta name="theme-color" content="#f7f6f2">\n'
        f'<link rel="alternate" type="application/rss+xml" title="Balaji Estate property guides" href="{SITE}blog/feed.xml">'
        f'<link rel="icon" href="{prefix}favicon-48.png" sizes="48x48" type="image/png"><link rel="apple-touch-icon" href="{prefix}apple-touch-icon.png">'
        f'<link rel="stylesheet" href="{prefix}{CSS}">\n{FONTS}\n<script defer src="{prefix}{JS}"></script>'
        + ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
        + '</head>')

def page(head_html, main, current):
    header = relink(HEADER).replace('<a href="./">Blog</a>', f'<a href="./" aria-current="{current}">Blog</a>')
    return (head_html + '<body id="top"><a class="skip" href="#content">Skip to content</a>' + header
            + '<main id="content" tabindex="-1">' + main + '</main>' + relink(FOOTER) + '</body></html>\n')

PUBLISHER = business(context=False)

def card(p):
    """Post card for pages inside blog/."""
    return (f'<article class="post-card"><a href="{p["slug"]}.html"><div class="crop">'
            + img(p['photo'], p['title'], '(max-width:600px) 100vw, (max-width:930px) 50vw, 33vw', a='../')
            + f'</div><div><small>{p["category"]}</small><h3>{p["title"]}</h3><p>{p["summary"]}</p>'
            f'<span class="post-credit">{p["author"]} · {p["minutes"]} min read</span></div></a></article>')

os.makedirs('blog', exist_ok=True)
for p in POSTS:
    url = f'{SITE}blog/{p["slug"]}.html'
    sections = re.findall(r'<h2 id="([^"]+)">([^<]+)</h2>', p['body'])
    toc = ''.join(f'<a href="#{i}">{t}</a>' for i, t in sections) + '<a href="#faq">Questions</a>'
    faq = ''.join(f'<details><summary><h3>{q}</h3></summary><p>{a}</p></details>' for q, a in p['faq'])
    plain = lambda s: re.sub(r'<[^>]+>', '', s)
    ld = [
        {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p['title'], "description": p['description'],
         "image": f'{SITE}og-{p["photo"]}.jpg', "datePublished": PUBLISHED, "dateModified": f"{TODAY}T10:00:00+05:30", "inLanguage": "en-IN",
         "articleSection": p['category'], "author": {"@type": "Person", "name": p['author'], "url": SITE + "#about"}, "publisher": PUBLISHER,
         "mainEntityOfPage": {"@type": "WebPage", "@id": url}, "url": url},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "blog/"},
            {"@type": "ListItem", "position": 3, "name": p['title'], "item": url}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in p['faq']]},
    ]
    face = '<img src="../photo-9-160.webp" alt="" width="160" height="236">' if p['author'] == 'Harish Khanna' else ''
    others = [q for q in POSTS if q is not p][:3]
    wa = WA + 'Hi%20Harish%2C%20I%20read%20your%20article%20on%20' + p['slug'].replace('-', '%20') + '%20and%20would%20like%20some%20advice.'
    main = (
        '<div class="wrap sub"><article class="story">'
        f'<div class="breadcrumb" role="navigation" aria-label="Breadcrumb"><a href="../">Home</a> / <a href="./">Blog</a> / {p["category"]}</div>'
        f'<h1>{p["h1"]}</h1>'
        f'<div class="byline">{face}<span>{p["author"]} · Updated <time datetime="{TODAY}">{TODAY_TEXT}</time> · {p["minutes"]} min read</span></div>'
        '<div class="cover">' + img(p['photo'], p['title'], '(min-width:1440px) 1344px, 100vw', eager=True, a='../') + '</div>'
        f'<div class="reading"><aside><small>In this article</small>{toc}</aside><div class="copy">'
        f'<div class="answer"><b>Short answer</b><p>{p["answer"]}</p></div>'
        + p['body']
        + f'<h2 id="faq">Questions people ask</h2><div class="faq">{faq}</div>'
        '<div class="emi"><h3>Buying in the western suburbs?</h3><p>Tell Harish your budget and where you commute to; he will send homes that fit.</p>'
        f'<div class="actions"><a class="btn" href="{wa}">WhatsApp Harish {ARROW}</a><a class="btn outline" href="../properties.html">See properties</a></div></div>'
        '<p class="note">General information, not legal, tax or financial advice. Rates and rules change; confirm with the relevant authority or your adviser before you act.</p>'
        '</div></div></article>'
        '<section class="library"><div class="heading"><div><h2>Keep <em>reading.</em></h2></div><a class="btn outline" href="./">All property guides</a></div>'
        '<div class="grid post-grid">' + ''.join(card(q) for q in others) + '</div></section></div>'
    )
    out = page(head(p['seo_title'], p['description'], url, f'og-{p["photo"]}.jpg', 'article', ld), main, 'true')
    open(f'blog/{p["slug"]}.html', 'w', encoding='utf-8', newline='\n').write(out)
    print('wrote', p['slug'])

# blog index
first, rest = POSTS[-1], POSTS[:-1]
index_ld = [{"@context": "https://schema.org", "@type": "Blog", "name": "Balaji Estate Mumbai Property Blog", "url": SITE + "blog/",
             "publisher": PUBLISHER, "blogPost": [{"@type": "BlogPosting", "headline": p['title'], "url": f'{SITE}blog/{p["slug"]}.html'} for p in POSTS]}]
feature = (f'<section class="feature"><a href="{first["slug"]}.html"><div class="crop">'
           + img(first['photo'], first['title'], '(max-width:780px) 100vw, 55vw', eager=True, a='../')
           + f'</div><div><small>{first["category"]}</small><h2>{first["title"]}</h2><p>{first["summary"]}</p>'
           f'<span class="post-credit">{first["author"]} · {first["minutes"]} min read</span></div></a></section>')
grid = ''.join(card(p) for p in rest)
main = ('<div class="wrap sub blog"><h1>Mumbai property, <em>explained.</em></h1>'
        '<p class="lede">Straight answers on buying a home in Mumbai\'s western suburbs: costs, paperwork, loans and neighbourhoods. Written by the people who do this every day.</p>'
        + feature + f'<section class="library"><h2>All <em>articles.</em></h2><div class="grid post-grid">{grid}</div></section></div>')
desc = 'Guides to buying a home in Mumbai: stamp duty, MahaRERA checks, resale documents, home loans, carpet area and the best western-suburb neighbourhoods.'
out = page(head('Mumbai Property Guides and Blog | Balaji Estate', desc, SITE + 'blog/',
                f'og-{first["photo"]}.jpg', 'website', index_ld), main, 'page')
open('blog/index.html', 'w', encoding='utf-8', newline='\n').write(out)
print('wrote blog/index.html')

# home page blog strip
home = open('index.html', encoding='utf-8').read()
lead, others = POSTS[-1], POSTS[:3]
strip = (f'<div class="stories"><a href="blog/{lead["slug"]}.html"><div class="crop">'
         + img(lead['photo'], lead['title'], '(max-width:780px) 100vw, 55vw')
         + f'</div><small>{lead["category"]}</small><h3>{lead["title"]} {ARROW}</h3><p>{lead["summary"]}</p></a>'
         + ''.join(f'<a href="blog/{p["slug"]}.html"><small>{p["category"]}</small><h3>{p["title"]} {ARROW}</h3><p>{p["author"]} · {p["minutes"]} min read</p></a>' for p in others)
         + '</div>')
home = re.sub(r'<div class="stories">.*?</a></div>(?=</div></section>)', lambda m: strip, home, count=1, flags=re.S)
open('index.html', 'w', encoding='utf-8', newline='\n').write(home)

# sitemap
pages = ['', 'properties.html'] + sorted(f for f in os.listdir('.') if f.endswith('.html') and f not in ('index.html', 'properties.html', '404.html'))
pages += ['blog/'] + [f'blog/{p["slug"]}.html' for p in POSTS]
xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
xml += ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in pages)
open('sitemap.xml', 'w', encoding='utf-8', newline='\n').write(xml + '</urlset>\n')
print('sitemap', len(pages), 'urls')

# RSS feed for the blog
from email.utils import format_datetime  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
now = format_datetime(datetime.now(timezone.utc))
rss = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0"><channel>',
       '<title>Balaji Estate: Mumbai property guides</title>', f'<link>{SITE}blog/</link>',
       '<description>Guides to buying a home in Mumbai\'s western suburbs.</description>', '<language>en-in</language>', f'<lastBuildDate>{now}</lastBuildDate>']
for p in POSTS:
    u = f'{SITE}blog/{p["slug"]}.html'
    rss.append(f'<item><title>{html.escape(p["title"])}</title><link>{u}</link><guid>{u}</guid><pubDate>{now}</pubDate>'
               f'<description>{html.escape(p["description"])}</description></item>')
rss.append('</channel></rss>')
open('blog/feed.xml', 'w', encoding='utf-8', newline='\n').write('\n'.join(rss) + '\n')
print('wrote blog/feed.xml')
