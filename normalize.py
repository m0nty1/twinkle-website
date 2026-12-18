#!/usr/bin/env python3
"""Turn raw EasyOrder product JSONs into a compact, bilingual catalogue for the static site.
Usage: python3 normalize.py <raw_dir> <out.json>"""
import json, glob, re, sys, html, os

AR = re.compile(r'[؀-ۿ]')
CAT_MAP = {'women perfumes': 'women', 'men perfumes': 'men', 'unisex': 'unisex', 'oils': 'oils',
           'accessories': 'accessories', 'الأكثر مبيعاً': 'best-sellers'}


def strip(s):
    s = re.sub(r'<span class="ql-ui"[^>]*></span>', '', s or '')
    s = re.sub(r'<br\s*/?>', ' ', s)
    s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def split_lang(desc):
    """English block, then Arabic block starting at the first Arabic <h2>."""
    m = None
    for h in re.finditer(r'<h2[^>]*>(.*?)</h2>', desc, re.S):
        if AR.search(strip(h.group(1))):
            m = h
            break
    if not m:
        return desc, ''
    return desc[:m.start()], desc[m.start():]


def parse_block(b):
    out = {'title': '', 'intro': '', 'sections': []}
    h2 = re.search(r'<h2[^>]*>(.*?)</h2>', b, re.S)
    if h2:
        out['title'] = strip(h2.group(1)).strip('✦ ').strip()
    # first paragraph(s) before first h3
    first_h3 = re.search(r'<h3', b)
    head = b[:first_h3.start()] if first_h3 else b
    paras = [strip(p) for p in re.findall(r'<p[^>]*>(.*?)</p>', head, re.S)]
    out['intro_paras'] = [p for p in paras if p]
    out['intro'] = ' '.join(out['intro_paras'])
    for sec in re.finditer(r'<h3[^>]*>(.*?)</h3>(.*?)(?=<h3|<h2|$)', b, re.S):
        title = strip(sec.group(1)); body = sec.group(2)
        rows = []
        for tr in re.findall(r'<tr>(.*?)</tr>', body, re.S):
            tds = [strip(td) for td in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
            if tds:
                rows.append(tds)
        items = [strip(li) for li in re.findall(r'<li[^>]*>(.*?)</li>', body, re.S)]
        ps = [strip(p) for p in re.findall(r'<p[^>]*>(.*?)</p>', body, re.S) if strip(p)]
        kind = 'list'
        if rows:
            nums = all(len(r) == 2 and re.fullmatch(r'\d+', r[1] or '') for r in rows)
            kind = 'bars' if nums else 'table'
        out['sections'].append({'title': title, 'kind': kind, 'rows': rows, 'items': items, 'paras': ps})
    return out


def main(raw, outp):
    prods = []
    for f in sorted(glob.glob(os.path.join(raw, '*.json'))):
        d = json.load(open(f))
        if d.get('hidden'):
            continue
        cats = []
        for c in d.get('categories') or []:
            k = CAT_MAP.get(c['name'].strip().lower(), CAT_MAP.get(c['name'].strip()))
            if k:
                cats.append(k)
        desc = d.get('description') or ''
        en_b, ar_b = split_lang(desc)
        is_acc = 'accessories' in cats
        p = {'id': d['id'], 'slug': d['slug'], 'name': d['name'].strip(), 'cats': cats,
             'thumb': d.get('thumb'), 'images': [i for i in (d.get('images') or []) if isinstance(i, str)],
             'price': d.get('price'), 'sale_price': d.get('sale_price') or 0,
             'position': d.get('position', 0), 'created': d.get('created_at'), 'updated': d.get('updated_at'),
             'meta': strip(d.get('meta_description') or '')}
        if is_acc:
            ps = [strip(x) for x in re.findall(r'<p[^>]*>(.*?)</p>', desc, re.S)]
            ps = [x for x in ps if x]
            p['name_ar'] = next((x for x in ps if AR.search(x)), '')
            p['en'] = {'title': p['name'], 'intro': ' '.join(x for x in ps[1:] if not AR.search(x)), 'sections': []}
            arps = [x for x in ps if AR.search(x)]
            p['ar'] = {'title': arps[0] if arps else p['name'], 'intro': ' '.join(arps[1:]), 'sections': []}
        else:
            p['en'] = parse_block(en_b)
            p['ar'] = parse_block(ar_b) if ar_b else None
            t = p['en']['title']
            m = re.match(r'Inspired by (.+)', t, re.I)
            p['inspired_en'] = m.group(1).strip() if m else ''
            if p['ar']:
                m2 = re.match(r'مستوحى من (.+)', p['ar']['title'])
                p['inspired_ar'] = m2.group(1).strip() if m2 else ''
        # variants
        vs = []
        for v in d.get('variants') or []:
            props = {x['variation']: x['variation_prop'] for x in v.get('variation_props') or []}
            vs.append({'type': props.get('Type', ''), 'size': props.get('Size', ''), 'bottle': props.get('Bottle', ''),
                       'price': v.get('price'), 'sale': v.get('sale_price') or 0})
        p['variants'] = vs
        # summary prices per (type,size) on Classic bottle (cheapest)
        table = {}
        for v in vs:
            key = (v['type'] or 'Perfume', v['size'])
            pr = v['sale'] or v['price']
            if pr and (key not in table or pr < table[key]):
                table[key] = pr
        p['sizes'] = [{'type': k[0], 'size': k[1], 'price': pr} for k, pr in table.items() if k[1]]
        allp = [s['price'] for s in p['sizes'] if s['type'] == 'Perfume'] or [s['price'] for s in p['sizes']] or [p['sale_price'] or p['price']]
        p['from'] = min(x for x in allp if x) if any(allp) else p['price']
        p['bottles'] = sorted({v['bottle'] for v in vs if v['bottle']})
        prods.append(p)
    json.dump(prods, open(outp, 'w'), ensure_ascii=False)
    print(len(prods), 'products')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
