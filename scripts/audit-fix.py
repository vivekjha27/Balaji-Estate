import glob, json, os, re, sys
os.chdir(sys.argv[1])
sys.path.insert(0, 'scripts')
from business import business, SITE  # noqa: E402

def ld_blocks(t):
    return list(re.finditer(r'<script type="application/ld\+json"( data-seo)?>(.*?)</script>', t, re.S))

for f in glob.glob('*.html') + glob.glob('blog/*.html'):
    t = open(f, encoding='utf-8').read()
    o = t
    inblog = f.startswith('blog')
    home = '../' if inblog else './'
    # 1. every home link points at the canonical root
    if f == '404.html':
        t = t.replace('href="/index.html', 'href="/')
    else:
        t = re.sub(r'href="(\.\./)?index\.html', lambda m: f'href="{home}', t)
    t = t.replace('href="./"', 'href="./"')
    # 2. structured data: one complete business everywhere it is referenced
    for m in reversed(ld_blocks(t)):
        data = json.loads(m.group(2))
        changed = False
        if data.get('@type') == 'RealEstateAgent':          # old home-page record
            data = business(); changed = True
        if data.get('@type') == 'RealEstateListing':
            data['offers']['seller'] = business(context=False); changed = True
        if data.get('@type') == 'BlogPosting':
            data['publisher'] = business(context=False)
            data['author'] = {**data['author'], "url": SITE + "#about"}
            changed = True
        if data.get('@type') == 'Blog':
            data['publisher'] = business(context=False); changed = True
        if changed:
            new = f'<script type="application/ld+json"{m.group(1) or ""}>{json.dumps(data, ensure_ascii=False)}</script>'
            t = t[:m.start()] + new + t[m.end():]
    if t != o:
        open(f, 'w', encoding='utf-8', newline='\n').write(t)
        print('updated', f)
