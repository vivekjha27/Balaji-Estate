"""On-page and technical SEO for the root pages (index, properties, listings)."""
import html, json, os, re, sys
sys.path.insert(0, os.path.join(sys.argv[1], 'scripts'))
from photos import ALT  # noqa: E402
os.chdir(sys.argv[1])
SITE = 'https://balaji-estate.vercel.app/'
G = 'blog/'

LISTINGS = {
 'goregaon-private-deck': dict(area='Goregaon West', kind='Apartment', name='3 BHK with Private Deck', price=34000000, sale=True, carpet=1050, beds=3, guide='goregaon-west',
   desc='3 BHK with a private deck in Goregaon West, Mumbai: 1,050 sq ft carpet, 18th floor, ready to move with OC. ₹3.40 Cr. Book a site visit with Balaji Estate.'),
 'malad-sky-residence': dict(area='Malad West', kind='Penthouse', name='4 BHK Sky Residence', price=58500000, sale=True, carpet=1820, beds=4, guide='malad-west',
   desc='4 BHK sky residence penthouse in Malad West, Mumbai: 1,820 sq ft carpet with skyline views. ₹5.85 Cr, exclusive mandate. Book a private viewing.'),
 'bandra-garden-duplex': dict(area='Bandra West', kind='Duplex', name='4 BHK Garden Duplex', price=145000000, sale=True, carpet=2450, beds=4, guide='bandra-west',
   desc='4 BHK garden duplex on Pali Hill, Bandra West: 2,450 sq ft carpet around a planted courtyard. ₹14.50 Cr. Arrange a private visit with Balaji Estate.'),
 'andheri-studio-office': dict(area='Andheri West', kind='Office', name='Studio Office Suite', price=285000, sale=False, carpet=1400, beds=None, guide='andheri-west',
   desc='Studio office suite for lease in Andheri West, Mumbai: 1,400 sq ft carpet with natural light. ₹2.85 lakh a month. Arrange a visit with Balaji Estate.'),
 'kandivali-corner-home': dict(area='Kandivali West', kind='Apartment', name='2 BHK Corner Residence', price=19500000, sale=True, carpet=740, beds=2, guide='kandivali-west',
   desc='2 BHK corner flat in Kandivali West, Mumbai: 740 sq ft carpet, nearing possession. Listed at ₹1.95 Cr. Book a site visit with Balaji Estate.'),
 'juhu-terrace': dict(area='Juhu', kind='Apartment', name='3 BHK Sea-View Terrace', price=92000000, sale=True, carpet=1650, beds=3, guide='juhu',
   desc='3 BHK sea-view flat with a terrace on Juhu Tara Road, Mumbai: 1,650 sq ft carpet. ₹9.20 Cr. Book a private site visit with Balaji Estate.'),
 'andheri-residence': dict(area='Andheri West', kind='Apartment', name='Andheri West Residence', price=46000000, sale=True, carpet=None, beds=None, guide='andheri-west',
   desc='Apartment for sale in Andheri West, Mumbai at ₹4.60 Cr, with a designer kitchen and city views. Ask Balaji Estate for the floor plan and a site visit.'),
}

def alts(t):
    """Alt text describes the photo; gallery buttons name what they enlarge."""
    def fix(m):
        tag, n = m.group(0), int(m.group(1))
        if n == 9:
            return tag
        return re.sub(r'alt="[^"]*"', f'alt="{html.escape(ALT[n])}"', tag, count=1)
    t = re.sub(r'<img [^>]*?src="photo-(\d+)\.webp"[^>]*>', fix, t)
    t = re.sub(r'aria-label="Expand photo \d+"><img ([^>]*?)alt="([^"]*)"',
               lambda m: f'aria-label="View larger: {m.group(2)}"><img {m.group(1)}alt="{m.group(2)}"', t)
    return t

def meta(t, title=None, desc=None):
    if title:
        t = re.sub(r'<title>.*?</title>', f'<title>{html.escape(title)}</title>', t)
        t = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{html.escape(title)}">', t)
    if desc:
        assert len(desc) <= 160, (len(desc), desc)
        t = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(desc)}">', t)
        t = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{html.escape(desc)}">', t)
    if 'name="robots"' not in t:
        t = t.replace('<meta name="theme-color"', '<meta name="robots" content="index, follow, max-image-preview:large"><meta name="theme-color"', 1)
    return t

def add_ld(t, *objs):
    t = re.sub(r'<script type="application/ld\+json" data-seo>.*?</script>', '', t, flags=re.S)
    block = ''.join(f'<script type="application/ld+json" data-seo>{json.dumps(o, ensure_ascii=False)}</script>' for o in objs)
    return t.replace('</head>', block + '</head>', 1)

def crumbs(*items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}

def guides_block(d):
    area = d['area']
    links = [
        (f'{G}best-areas-to-buy-flat-western-suburbs-mumbai.html#{d["guide"]}', f'Living in {area}: neighbourhood guide'),
        (f'{G}carpet-area-vs-built-up-area.html', 'Carpet area vs built-up area explained'),
    ]
    if d['sale']:
        links += [(f'{G}stamp-duty-registration-charges-mumbai.html', 'Stamp duty and registration charges in Mumbai'),
                  (f'{G}home-loan-eligibility-on-salary.html', 'How much home loan you can get on your salary')]
    else:
        links += [(f'{G}best-areas-to-buy-flat-western-suburbs-mumbai.html#andheri-west', 'Getting around Andheri West: Metro and roads')]
    return ('<div class="guides"><h2>Before you decide</h2><ul>'
            + ''.join(f'<li><a href="{u}">{a}</a></li>' for u, a in links) + '</ul></div>')

# ---- listing pages
for slug, d in LISTINGS.items():
    f = slug + '.html'
    t = open(f, encoding='utf-8').read()
    t = meta(t, desc=d['desc'])
    # H1 carries the location
    t = re.sub(r'(class="detailtitle"><h1>)(.*?)\.(</em>)?</h1>',
               lambda m: f'{m.group(1)}{m.group(2)}{m.group(3) or ""}<span class="where">{d["area"]}, Mumbai</span></h1>', t, count=1)
    t = alts(t)
    t = t.replace('>WhatsApp</a>', '>WhatsApp Harish</a>')
    t = re.sub(r'<div class="guides">.*?</div>', '', t, flags=re.S)
    t = t.replace('<p class="note">Illustrative listing.', guides_block(d) + '<p class="note">Illustrative listing.', 1)
    gallery = re.search(r'id="gallery".*?</div>', t, re.S).group(0)
    photos = sorted({int(n) for n in re.findall(r'data-full="(\d+)"', gallery)})
    offer = {"@type": "Offer", "priceCurrency": "INR", "price": d['price'], "availability": "https://schema.org/InStock",
             "seller": {"@type": "RealEstateAgent", "name": "Balaji Estate Property Solutions", "url": SITE}}
    if not d['sale']:
        offer["priceSpecification"] = {"@type": "UnitPriceSpecification", "price": d['price'], "priceCurrency": "INR", "unitText": "MONTH"}
        offer["businessFunction"] = "http://purl.org/goodrelations/v1#LeaseOut"
    item = {"@type": "Apartment" if d['kind'] != 'Office' else "Place", "name": d['name'],
            "address": {"@type": "PostalAddress", "addressLocality": d['area'] + ", Mumbai", "addressRegion": "Maharashtra", "addressCountry": "IN"}}
    if d['carpet']:
        item["floorSize"] = {"@type": "QuantitativeValue", "value": d['carpet'], "unitCode": "FTK"}
    if d['beds']:
        item["numberOfBedrooms"] = d['beds']
    listing = {"@context": "https://schema.org", "@type": "RealEstateListing", "name": f'{d["name"]} in {d["area"]}',
               "description": d['desc'], "url": SITE + f, "image": [SITE + f'photo-{n}.webp' for n in photos],
               "offers": offer, "about": item}
    t = add_ld(t, listing, crumbs(('Home', ''), ('Properties', 'properties.html'), (d['name'], f)))
    open(f, 'w', encoding='utf-8', newline='\n').write(t)
    print('listing', f)

# ---- properties page
f = 'properties.html'
t = open(f, encoding='utf-8').read()
t = meta(t, title="Flats and Offices in Mumbai's Western Suburbs | Balaji Estate",
         desc='Browse flats, penthouses, duplexes and offices for sale or lease in Malad, Goregaon, Kandivali, Andheri, Juhu and Bandra. Filter by budget and BHK.')
t = t.replace('<h1>Explore <em>properties.</em></h1>', '<h1>Homes and offices in Mumbai\'s <em>western suburbs.</em></h1>')
if 'Current listings' not in t:
    t = t.replace('<div id="empty" hidden>', '<h2 class="sr-only">Current listings</h2><div id="empty" hidden>', 1)
t = alts(t)
items = [{"@type": "ListItem", "position": i + 1, "url": SITE + s + '.html', "name": f'{d["name"]} in {d["area"]}'} for i, (s, d) in enumerate(LISTINGS.items())]
t = add_ld(t, {"@context": "https://schema.org", "@type": "ItemList", "name": "Properties in Mumbai's western suburbs", "itemListElement": items},
           crumbs(('Home', ''), ('Properties', 'properties.html')))
open(f, 'w', encoding='utf-8', newline='\n').write(t)
print('properties')

# ---- home page
FAQ = [
 ("Which areas of Mumbai does Balaji Estate cover?",
  "Mumbai's western suburbs: Malad West, Goregaon West, Kandivali West, Andheri West, Bangur Nagar, Juhu and Bandra West. Our office has been on Link Road, Malad West, since 2000."),
 ("Is Balaji Estate registered with MahaRERA?",
  "Yes. Our MahaRERA agent registration number is A51800044944. You can look it up on the MahaRERA website."),
 ("Can you help me sell or rent out my flat?",
  "Yes. We value the property, find and screen buyers or tenants, and stay with you through the agreement and registration."),
 ("Do you handle commercial property and office leases?",
  "Yes. We lease and sell offices, retail showrooms and cloud kitchen spaces across Link Road, Malad and Andheri."),
 ("Do you help housing societies with redevelopment?",
  "Yes. We support societies with feasibility analysis, developer selection and tender management."),
 ("How do I book a site visit?",
  "WhatsApp or call Harish Khanna on +91 99875 02755, or fill in the form on this page. The office is open Monday to Saturday, 10 am to 8 pm."),
]
f = 'index.html'
t = open(f, encoding='utf-8').read()
t = meta(t, title='Real Estate Agent in Malad West, Mumbai | Balaji Estate',
         desc='Buy, sell or rent homes and offices in Malad, Goregaon, Kandivali, Andheri, Juhu and Bandra with Harish Khanna. MahaRERA agent A51800044944, since 2000.')
t = t.replace('<p>Helping Mumbai find the right spaces to live, work and invest in for over 25 years.</p>',
              '<p>Real estate advisors in Malad West, helping Mumbai\'s western suburbs buy, sell and rent homes and offices since 2000.</p>')
t = re.sub(r'(href="properties\.html\?intent=All&amp;area=([^"]+)">)Explore Locality',
           lambda m: m.group(1) + 'Homes in ' + m.group(2).replace('%20', ' '), t)
t = t.replace('>WhatsApp</a>', '>WhatsApp Harish</a>')
t = t.replace('>Explore the Blog ', '>Read our property guides ')
t = alts(t)
faq_html = ('<section class="block" id="faq"><div class="wrap"><div class="heading"><div><h2>Questions we hear <em>every week.</em></h2></div></div>'
            '<div class="faq">' + ''.join(f'<details><summary><h3>{q}</h3></summary><p>{a}</p></details>' for q, a in FAQ) + '</div></div></section>')
t = re.sub(r'<section class="block" id="faq">.*?</section>', '', t, flags=re.S)
t = t.replace('<section class="block dark" id="contact">', faq_html + '<section class="block dark" id="contact">', 1)
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
site_ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "Balaji Estate", "url": SITE, "inLanguage": "en-IN"}
t = add_ld(t, site_ld, faq_ld)
# richer business entity
t = t.replace('"openingHours": "Mo-Sa 10:00-20:00"', '"openingHours": "Mo-Sa 10:00-20:00", "identifier": {"@type": "PropertyValue", "name": "MahaRERA agent registration", "value": "A51800044944"}')
open(f, 'w', encoding='utf-8', newline='\n').write(t)
print('index')
