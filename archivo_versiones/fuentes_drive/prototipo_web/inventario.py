import json, re, sys, pandas as pd

OLD = r'C:\Users\maguilar\AppData\Local\Temp\claude\C--Users-maguilar\9f219056-a102-4844-b669-0f8d329c0172\scratchpad'
OUT = r'C:\Users\maguilar\AppData\Local\Temp\claude\C--Users-maguilar\fa509e2c-5fec-4b71-b99a-7cc6372eec20\scratchpad'

d = json.load(open(OLD + r'\layout.json', encoding='utf-8'))


def lit(o):
    try:
        return o['expr']['Literal']['Value'].strip("'")
    except Exception:
        return None


def title_of(sv):
    for p in sv.get('vcObjects', {}).get('title', []):
        t = lit(p['properties'].get('text', {}))
        if t:
            return t
    return ''


def fields(sv):
    out = []
    pq = sv.get('prototypeQuery') or {}
    alias = {f['Name']: f['Entity'] for f in pq.get('From', [])}
    for s in pq.get('Select', []):
        for k in ('Column', 'Measure', 'Aggregation', 'HierarchyLevel'):
            if k in s:
                node = s[k]
                if k == 'Aggregation':
                    node = node['Expression']['Column']
                    k = 'Agg'
                try:
                    src = node['Expression']['SourceRef']['Source']
                    out.append(f"{alias.get(src, src)}.{node['Property']}" + ('(M)' if k == 'Measure' else ''))
                except Exception:
                    out.append(s.get('Name', '?'))
                break
    return out


rows = []
for si, s in enumerate(d['sections']):
    for v in s['visualContainers']:
        try:
            c = json.loads(v['config'])
        except Exception:
            continue
        sv = c.get('singleVisual')
        if not sv:
            continue
        vt = sv.get('visualType')
        txt = ''
        if vt in ('textbox',):
            try:
                txt = ' '.join(r.get('textRuns', [{}])[0].get('value', '') for r in sv['objects']['general'][0]['properties']['paragraphs'])
            except Exception:
                pass
        rows.append(dict(pagina_n=si + 1, pagina=s['displayName'], visual=vt, titulo=title_of(sv), campos=' | '.join(fields(sv)),
                         x=round(v['x']), y=round(v['y']), w=round(v['width']), h=round(v['height']), texto=txt[:80]))

df = pd.DataFrame(rows)
df.to_csv(OUT + r'\visuales.csv', index=False, encoding='utf-8-sig')
print(len(df), 'visuales,', df.pagina.nunique(), 'paginas')
print(df.visual.value_counts().to_string())
dec = df[~df.visual.isin(['shape', 'textbox', 'image', 'actionButton', 'basicShape'])]
print('\nvisuales con datos:', len(dec))
print(dec.groupby('pagina_n').agg(pagina=('pagina', 'first'), n=('visual', 'size'), tipos=('visual', lambda x: ','.join(sorted(set(x))))).to_string())
