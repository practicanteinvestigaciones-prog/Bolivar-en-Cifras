"""Construcción: compara, en los 33 departamentos, cada gráfica y cada texto del tablero global con el tablero completo (v11).

Diferencias esperadas, y solo esas: frases que decían «abajo» y la gráfica de empleo, que aquí va sin la serie de informalidad.
"""
import sys

from comun import RAIZ, SALIDA, abrir, marco, navegador
from playwright.sync_api import sync_playwright

ORIGINAL = RAIZ / "tableros/para_revision/construccion_completo/construccion_v11.html"
TEXTOS = """()=>{const T=s=>[...document.querySelectorAll(s)].map(e=>e.textContent.replace(/\\s+/g,' ').trim());const o={};
document.querySelectorAll('#tarjetas .tarjeta').forEach((t,n)=>o['tarjeta '+n]=[...t.querySelectorAll('.v,.p,.chip,.eq')].map(e=>e.textContent).join('|'));
for(const s of ['#lead','#k-reloj','#k-peso','#k-lic','#k-obras','#k-ins','#k-costos','#k-fin','#txt-emb','#txt-cas','#t-comp','#c-res','#ficha-mpio','#nota-larga','#nota-canal','#nota-mpio'])o[s]=T(s)[0];return o}"""
SERIES = """()=>Object.fromEntries(Object.entries(charts).map(([k,c])=>[k,(c.getOption()?.series||[]).map(s=>JSON.stringify([s.name,s.type,(s.data||[]).map(d=>d&&typeof d==='object'&&!Array.isArray(d)?d.value:d)]))]))"""
DIBUJA = "()=>['s-reloj','s-peso','s-lic','s-obras','s-ins','s-costos','s-fin'].forEach(k=>DIBUJA[k]())"
ELIGE = "c=>{const s=document.getElementById('f-dep');s.value=c;s.dispatchEvent(new Event('change'))}"
REUBICADOS = ("abajo", "Abajo")
fallas, err = [], []
with sync_playwright() as p:
    b = navegador(p)
    o = abrir(b, ORIGINAL.as_uri(), err)
    o.wait_for_function("()=>document.querySelector('#lead').textContent.trim()")
    g = abrir(b, SALIDA.as_uri() + "#t=Construcción", err)
    f = marco(g, "Construcción")
    deptos = o.evaluate("Object.keys(NOMB)")
    for c in deptos:
        for q in (o, f):
            q.evaluate(ELIGE, c)
        g.wait_for_timeout(250)
        o.evaluate(DIBUJA)
        f.evaluate(DIBUJA)
        g.wait_for_timeout(120)
        for (k, x), y in zip(o.evaluate(TEXTOS).items(), f.evaluate(TEXTOS).values()):
            if x != y and not any(r in (x or "") for r in REUBICADOS):
                fallas.append((c, k, (x or "")[:80], (y or "")[:80]))
        so, sf = o.evaluate(SERIES), f.evaluate(SERIES)
        for k in so:
            if (so[k][:1] if k == "g-emp" else so[k]) != sf.get(k):
                fallas.append((c, "gráfica " + k))
    mapa = f.evaluate("""()=>{const d=[];for(const c of Object.keys(NOMB)){const I=indicadores(c),v=(k,a)=>AZ.T.inds[k].v(c,a),t=(n,x,y)=>{x=x??null;y=y??null;if(x!==y&&!(Math.abs(x-y)<1e-6))d.push([c,n,x,y])};
      t('pib',v('pib',2025),I[0].v);t('ocupados',v('ocu',2025),I[3].v);t('licencias',v('lic',2026),I[6].v);t('cemento',v('cem',2026),I[9].v);t('créditos',v('fiv',2025),I[10].v)}return d}""")
    b.close()
fallas += mapa
print(f"{len(deptos)} departamentos, {len(so)} gráficas. Diferencias no esperadas: {len(fallas)}. Errores: {sorted(set(err))[:5]}")
print(*fallas[:20], sep="\n")
sys.exit(bool(fallas or err))
