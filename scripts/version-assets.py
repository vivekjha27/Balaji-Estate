# Run after editing styles.css or site.js:  python scripts/version-assets.py .
"""Stamp styles.css and site.js links with a content hash so browsers fetch new copies after each deploy."""
import glob, hashlib, os, re, sys
os.chdir(sys.argv[1])
ver = {f: hashlib.md5(open(f, 'rb').read()).hexdigest()[:8] for f in ('styles.css', 'site.js')}
for f in glob.glob('*.html') + glob.glob('blog/*.html'):
    t = open(f, encoding='utf-8').read()
    n = re.sub(r'href="((?:\.\./|/)?)styles\.css(\?v=\w+)?"', lambda m: f'href="{m.group(1)}styles.css?v={ver["styles.css"]}"', t)
    n = re.sub(r'src="((?:\.\./|/)?)site\.js(\?v=\w+)?"', lambda m: f'src="{m.group(1)}site.js?v={ver["site.js"]}"', n)
    if n != t:
        open(f, 'w', encoding='utf-8', newline='\n').write(n)
print(ver)
