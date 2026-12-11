# datos_inicio.py — cifras de la portada, leídas de las páginas aprobadas del repositorio (nada se digita).
# Cada cifra se coteja con el texto que muestra su propia página; si no coincide, se detiene.
# Uso, desde la raíz: uv run --locked python -X utf8 codigo/tablero_global/datos_inicio.py   → escribe inicio.json al lado de este archivo.
import sys, json, re, math, pathlib
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding="utf-8")
R = pathlib.Path(__file__).resolve().parents[2] / "tableros/aprobados"
O = {}
def navegador(p):  # Chromium de Playwright; si no está instalado, Edge
    try: return p.chromium.launch()
    except Exception: return p.chromium.launch(channel="msedge")
def co(x, d=1): return f"{x:,.{d}f}".replace(",", "_").replace(".", ",").replace("_", ".")
with sync_playwright() as p:
    b = navegador(p)
    def abre(f):
        g = b.new_page(viewport={"width": 1440, "height": 900}); g.goto((R / f).as_uri()); g.wait_for_timeout(2500)
        return g, " ".join(g.inner_text("body").split())
    def pon(tema, serie, esperado, texto, **k):
        assert esperado in texto, (tema, esperado)
        assert all(v is not None for _, v in serie), (tema, serie)
        O[tema] = {"s": serie, **k}; print(tema, esperado, serie)
    # Demografía: total = suma de hombres y mujeres de los municipios
    g, t = abre("sociales/demografia/poblacion.html")
    d = g.evaluate("()=>{const d=JSON.parse(document.getElementById('datos').textContent);return {a:d.anios,m:d.municipios,s:d.series,g:d.geo}}")
    tot = lambda c, a: sum(sum(x) for x in d["s"][c][str(a)][0])
    s = [[a, sum(tot(c, a) for c in d["m"])] for a in d["a"]]
    pon("Demografía", s, co(s[-1][1], 0), t)
    my = lambda la: math.degrees(math.log(math.tan(math.pi / 4 + math.radians(la) / 2)))
    muni = []
    for f in d["g"]["features"]:
        c = f["properties"]["cod_divipola"]; q = f["geometry"]; q = [q["coordinates"]] if q["type"] == "Polygon" else q["coordinates"]; tr = ""
        for pol in q:
            for an in pol:
                pts = []
                for x, y in an:
                    z = (round((x + 76.5) * 300), round((11 - my(y)) * 300))
                    if not pts or z != pts[-1]: pts.append(z)
                if len(pts) > 3: tr += "M" + "L".join(f"{x} {y}" for x, y in pts) + "Z"
        muni.append([c, d["m"][c], tot(c, d["a"][-1]), tr])
    assert len(muni) == 46; O["_muni"] = muni; O["_anio_muni"] = d["a"][-1]
    # Educación
    g, t = abre("sociales/educacion/educacion.html")
    k = g.evaluate("()=>Object.keys(D.S).filter(k=>/cobertura_neta/i.test(k)&&/Total/.test(k))"); v = g.evaluate("k=>[D.y0,D.S[k][D.bol]]", [x for x in k if x.count("Total") == max(y.count("Total") for y in k)][0])
    s = [[v[0] + i, x] for i, x in enumerate(v[1]) if x is not None and v[0] + i >= 2018]
    pon("Educación", s, co(s[-1][1]) + " %", t)
    # Pobreza
    g, t = abre("sociales/pobreza_servicios/pobreza_servicios.html")
    v = g.evaluate("()=>[D.anos,D.P['1'][D.bol]]"); s = [[a, x] for a, x in zip(*v) if x is not None]
    pon("Pobreza y condiciones de vida", s, co(s[-1][1]) + " %", t)
    # Salud: % de afiliados en el régimen subsidiado
    g, t = abre("sociales/salud/salud.html")
    v = g.evaluate("()=>D.af['13']"); s = [[r[0], r[2] / r[4] * 100] for r in v]
    pon("Salud", s, f"{s[-1][1]:.0f} están en el régimen subsidiado", t)
    # Seguridad: enero a agosto de cada año
    g, t = abre("sociales/seguridad/seguridad.html")
    v = g.evaluate("()=>insumos.datos.homicidios"); assert v["fin"] == "2026-08-31"
    s = [[int(a), sum(r[5] for r in x if r[0] <= 831)] for a, x in v["casos"].items()]
    pon("Seguridad", s, f"hubo {s[-1][1]} casos de homicidio", t); assert f"-{s[-2][1]-s[-1][1]} casos frente al mismo periodo de 2025" in t
    # PIB
    g, t = abre("economicos/pib/pib.html")
    v = g.evaluate("()=>JSON.parse(document.getElementById('datos-pib').textContent).pibCorriente['13']"); s = [[int(a), x / 1000] for a, x in v.items() if int(a) >= 2018]
    pon("Producto interno bruto", s, f"$ {co(s[-1][1])} billones", t)
    # Inflación de Cartagena: últimos 13 meses
    g, t = abre("economicos/costo_de_vida/costo_de_vida.html")
    v = g.evaluate("()=>[D.a0,D.ultimo,D.ipc[D.ciudades.findIndex(c=>c[0]==='13001')]]"); n = (v[1][0] - v[0]) * 12 + v[1][1]; assert len(v[2]) == n
    M = "ene feb mar abr may jun jul ago sep oct nov dic".split(); s = [[f"{M[i%12]} {v[0]+i//12}", v[2][i]] for i in range(n - 13, n)]
    pon("Costo de vida", s, f"Inflación anual: {co(s[-1][1],2)} %", t)
    # Finanzas: recaudo acumulado a junio
    g, t = abre("economicos/finanzas_publicas/finanzas_publicas.html")
    v = g.evaluate("()=>D.filas.filter(f=>f[0]===0&&f[1]===-1&&f[3]===2).map(f=>[f[2],f[4]/1e9])"); s = sorted(v)
    pon("Finanzas públicas", s, f"INGRESOS (RECAUDO) $ {co(s[-1][1],0)}mil M", t)
    # Competitividad: puntaje 2019-2026 y puesto
    g, t = abre("economicos/competitividad/competitividad.html")
    v = g.evaluate("()=>{const i=D.idc,t=i.terr.indexOf('13');return i.rows.filter(r=>r[0]===t&&r[2]===0).map(r=>[i.anios[r[1]],r[3],r[4]])}"); v.sort()
    pon("Competitividad", [r[:2] for r in v], f"Bolívar {v[-1][2]} de 33 {co(v[-1][1],2)}de 10 puntos", t, puesto=v[-1][2])
    # Comercio exterior: se elige cada año en la página y se leen sus tarjetas
    g, t = abre("comercio_exterior/comercio_exterior/comercio_exterior.html"); E = []
    for a in range(2018, 2026):
        g.select_option("#fAnio", str(a)); g.wait_for_timeout(2600); t = " ".join(g.inner_text("body").split())
        m = re.search(r"Exportaciones i US\$ ([\d.]+) M Valor FOB.*?Importaciones i US\$ ([\d.]+) M", t); E.append([a, *[int(x.replace(".", "")) for x in m.groups()]])
    O["Comercio exterior"] = {"s": [[a, x] for a, x, _ in E], "m": [[a, y] for a, _, y in E]}; print(E)
    b.close()
pathlib.Path(__file__).with_name("inicio.json").write_text(json.dumps(O, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(len(json.dumps(O["_muni"])) // 1024, "KB de mapa")
