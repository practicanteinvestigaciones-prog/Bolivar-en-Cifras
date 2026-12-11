"""Prueba general: sirve para cualquier tema, sin editarla.

Abre el HTML solo, desde una carpeta vacía y sin internet, y revisa en cada tema: todos los territorios, vistas y pestañas;
tarjetas, mapa, años, reproducir, ranking, descarga, notas, restablecer y presentar; y que nada se desborde en 1440, 1366 y celular.

    uv run --locked python -X utf8 pruebas/tableros/tablero_global/probar_temas.py
    uv run --locked python -X utf8 pruebas/tableros/tablero_global/probar_temas.py --html .trabajo_datos/tablero_global_ejemplo.html --capturas .trabajo_datos/capturas
"""
import argparse
import pathlib
import re
import shutil
import sys
import tempfile

from comun import SALIDA, abrir, marco, navegador
from playwright.sync_api import sync_playwright

a = argparse.ArgumentParser()
a.add_argument("--html", type=pathlib.Path, default=SALIDA)
a.add_argument("--tema", action="append", help="título del tema; por defecto, todos")
a.add_argument("--capturas", type=pathlib.Path)
a = a.parse_args()
DESBORDE = """()=>{const o=[];if(document.documentElement.scrollWidth>innerWidth+1)o.push('la página es más ancha que la pantalla');
document.querySelectorAll('#az-vista .panel').forEach(p=>{const r=p.getBoundingClientRect();p.querySelectorAll('.pest,.cont,.detalle,.lz').forEach(e=>{const x=e.getBoundingClientRect();if(x.bottom>r.bottom+1||x.right>r.right+1)o.push('se sale del panel: '+e.className)});const c=p.querySelector('.cont');if(c&&c.clientHeight<150)o.push('gráfica muy baja: '+c.clientHeight)});return o}"""
fallas = []


def ok(cond, texto):
    if not cond:
        fallas.append(texto)


with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
    solo = pathlib.Path(tmp) / "solo.html"
    shutil.copy(a.html, solo)
    if a.capturas:
        a.capturas.mkdir(parents=True, exist_ok=True)
    temas = a.tema or re.findall(r'"([^"]+)":"', re.search(r"const EXT=(\{.*?\}),", solo.read_text(encoding="utf-8"))[1])
    b = navegador(p)
    for t in temas:
        err = []
        url = solo.as_uri() + "#t=" + t
        g = abrir(b, url, err)
        f = marco(g, t)
        S = lambda: f.evaluate("({...AZ.S,sel:AZ.T.sel()})")
        n = f.evaluate("""()=>{let n=0;const T=AZ.T,v0=AZ.S.v;for(const v of T.vistas){if(v.alAbrir)v.alAbrir();for(const x of T.geo){T.elegir(x.c);for(const i of Object.keys(T.inds)){AZ.pon({v:v.k,i});n++}}}T.reinicia();AZ.vista(v0);return n}""")
        ok(not f.evaluate("AZ.T.resto"), f"{t}: piezas del original sin ubicar: {f.evaluate('AZ.T.resto')}")
        for v in f.evaluate("AZ.T.vistas.map(v=>v.k)"):
            f.click(f"#az-vistas [data-v='{v}']")
            for lado in ("izq", "der"):
                for k in f.evaluate("l=>[...document.querySelectorAll(`.panel[data-l=${l}] .pest button`)].map(b=>b.dataset.k)", lado):
                    f.click(f".panel[data-l={lado}] .pest [data-k='{k}']")
                    g.wait_for_timeout(250)
                    d = f.evaluate(DESBORDE)
                    ok(not d, f"{t} › {v} › {k}: {d}")
                    if a.capturas:
                        g.screenshot(path=a.capturas / f"{t}_{v}_{lado}_{k}.png")
        f.click("#az-reset")
        for i in range(f.locator(".kpi").count()):
            f.locator(".kpi").nth(i).click()
        f.evaluate("AZ.vista(AZ.T.vistas[0].k)")
        otro = f.evaluate("AZ.T.geo.map(x=>x.c).filter(c=>c!==AZ.T.sel()&&AZ.V(c)!=null).at(-1)")
        f.click(".panel[data-l=der] .pest [data-k=rank]")
        f.click(f"#az-rank [data-c='{otro}']")
        ok(S()["sel"] == otro, f"{t}: el ranking no cambia el territorio")
        f.click("#az-anios button >> nth=0")
        a0 = S()["a"]
        f.click("#az-play")
        g.wait_for_timeout(1900)
        ok(S()["a"] != a0, f"{t}: reproducir no avanza")
        f.evaluate("document.querySelector('#az-play').getAttribute('aria-label')==='Pausar'&&document.querySelector('#az-play').click()")
        with g.expect_download() as d:
            f.click("#az-csv")
        ok(len(d.value.path().read_text(encoding="utf-8-sig").splitlines()) > 1, f"{t}: el CSV sale vacío")
        f.click("#az-bnotas")
        ok(len(f.inner_text("#az-notas").strip()) > 40, f"{t}: notas vacías")
        g.keyboard.press("Escape")
        f.click("#az-reset")
        f.click("#az-pres")
        for _ in range(f.evaluate("AZ.T.escenas.length") - 1):
            f.click("#az-psig")
            g.wait_for_timeout(150)
        f.click("#az-px")
        g.context.close()
        for ancho, alto, cel in ((1366, 768, False), (390, 844, True)):
            g = abrir(b, url, err, ancho, alto, cel)
            f = marco(g, t)
            for v in f.evaluate("AZ.T.vistas.map(v=>v.k)"):
                f.evaluate("v=>AZ.vista(v)", v)
                g.wait_for_timeout(250)
                d = f.evaluate(DESBORDE)
                ok(not d, f"{t} › {v} a {ancho} px: {d}")
            if a.capturas:
                g.screenshot(path=a.capturas / f"{t}_{ancho}.png")
            g.context.close()
        ok(not err, f"{t}: errores {sorted(set(err))[:5]}")
        print(f"{t}: {n} combinaciones de vista, territorio e indicador")
    b.close()
print("FALLAS:\n  " + "\n  ".join(fallas) if fallas else "Todo bien.")
sys.exit(bool(fallas))
