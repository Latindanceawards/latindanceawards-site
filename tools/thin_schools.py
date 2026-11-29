#!/usr/bin/env python3
"""Thin school profiles: a profile whose three manual criteria (years, beginner offer, events) are all 0 has no data of its own
beyond Google/Instagram numbers (Google reports 'crawled - currently not indexed' for them). Such pages get noindex,follow and leave
sitemap.xml and llms.txt. They become indexable again as soon as the school confirms any of the three. Idempotent, both directions.
Run LAST (after add_cta.py)."""
import glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRS = ['schools','en/schools','es/escuelas','fr/ecoles','it/scuole','uk/schools','pl/szkoly','nl/scholen','pt/escolas',
        'at/schools','ch/schools','be/schools','ie/schools','ee/schools','em/schools','nd/schools']
IDX = '<meta name="robots" content="index,follow,max-image-preview:large">'
NOI = '<meta name="robots" content="noindex,follow">'
thin, back = [], []
for d in DIRS:
    for f in sorted(glob.glob(os.path.join(ROOT, d, '*.html'))):
        s = open(f, encoding='utf-8').read()
        rows = re.findall(r'<div class="sp-row"><b>.*?</b> · ([\d,]+) / 10', s)[:3]
        if len(rows) < 3: continue
        zero = all(float(x.replace(',', '.')) == 0 for x in rows)
        rel = os.path.relpath(f, ROOT)
        if zero and IDX in s:
            open(f, 'w', encoding='utf-8').write(s.replace(IDX, NOI, 1)); thin.append(rel)
        elif zero and NOI in s: thin.append(rel)
        elif not zero and NOI in s and 'noindex' in s[:3000]:
            open(f, 'w', encoding='utf-8').write(s.replace(NOI, IDX, 1)); back.append(rel)
def loc(rel): return 'https://latindanceawards.com/' + rel[:-5]
p = os.path.join(ROOT, 'sitemap.xml'); sm = open(p, encoding='utf-8').read()
for rel in thin:
    sm = re.sub(r'  <url>\n? *<loc>%s</loc>.*?</url>\n' % re.escape(loc(rel)), '', sm, flags=re.S)
open(p, 'w', encoding='utf-8').write(sm)
p = os.path.join(ROOT, 'llms.txt'); L = open(p, encoding='utf-8').read().split('\n')
gone = {loc(r) for r in thin}
L = [l for l in L if not any(l.endswith('(%s)' % g) for g in gone)]
open(p, 'w', encoding='utf-8').write('\n'.join(L))
print('noindex school pages:', len(thin), '| back to index:', len(back), '| sitemap urls:', sm.count('<loc>'))
