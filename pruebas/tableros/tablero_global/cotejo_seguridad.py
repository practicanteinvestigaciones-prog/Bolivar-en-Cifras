"""Seguridad: compara tarjetas, textos, gráficas y mapa con el tablero aprobado, en todos los municipios y en dos años."""
import sys

from comun import RAIZ, SALIDA, abrir, marco, navegador
from playwright.sync_api import sync_playwright

ORIGINAL = RAIZ / "tableros/aprobados/sociales/seguridad/seguridad.html"
TODO = """()=>({k:[...document.querySelectorAll('#kpis .kpi')].map(e=>[...e.querySelectorAll('.valor,.detalle,button,.ayuda')].map(x=>x.textContent).join('|')),
t:['resumen','nota-edad','nota-ranking','contexto-historico','contexto-ranking','corte'].map(i=>document.getElementById(i).textContent),
g:['ranking','edad','historico'].map(k=>JSON.stringify(charts[k].getOption().series.map(s=>[s.name,s.data.map(d=>d&&typeof d==='object'?d.value:d)])))})"""
PON = "([c,a])=>{document.getElementById('anio').value=a;elegirMunicipio(c);actualizar()}"
n, fallas, err = 0, [], []
with sync_playwright() as p:
    b = navegador(p)
    o = abrir(b, ORIGINAL.as_uri(), err)
    o.wait_for_timeout(2500)
    g = abrir(b, SALIDA.as_uri() + "#t=Seguridad", err)
    f = marco(g, "Seguridad")
    for d in ("homicidios", "hurtos", "extorsiones"):
        o.evaluate("d=>{location.hash=d}", d)
        f.evaluate("d=>AZ.vista(d)", d)
        g.wait_for_timeout(300)
        for c in o.evaluate("['todos',...municipios.map(x=>x[0])]"):
            for a in (2026, 2024):
                for q in (o, f):
                    q.evaluate(PON, [c, a])
                n += 1
                if o.evaluate(TODO) != f.evaluate(TODO):
                    fallas.append((d, c, a))
        for a in (2026, 2023):
            for m in ("tasa", "casos"):
                o.evaluate("([a,m])=>{document.getElementById('anio').value=a;medidaMapa=m;elegirMunicipio('todos');actualizar()}", [a, m])
                f.evaluate("([a,m])=>{AZ.pon({i:m,a})}", [a, m])
                g.wait_for_timeout(80)
                x = o.evaluate("Object.fromEntries(charts.mapa.getOption().series[0].data.map(x=>[x.name,x.value]))")
                if x != f.evaluate("([a,m])=>Object.fromEntries(municipios.map(([c])=>[c,AZ.T.inds[m].v(c,a)]))", [a, m]):
                    fallas.append(("mapa", d, a, m))
    b.close()
print(f"{n} combinaciones y 12 mapas. Diferencias: {len(fallas)}. Errores: {sorted(set(err))[:5]}")
print(*fallas[:20], sep="\n")
sys.exit(bool(fallas or err))
