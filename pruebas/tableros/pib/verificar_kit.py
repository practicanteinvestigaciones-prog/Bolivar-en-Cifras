"""Compara el PIB aprobado con su versión anterior y comprueba su interfaz en Chromium.

Ejecutar desde sitio: .venv/Scripts/python.exe pruebas/tableros/pib/verificar_kit.py
"""
import hashlib
import json
import re
from pathlib import Path

from bolivar_en_cifras.rutas import PORTADA

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[3]
TABLERO = RAIZ / "tableros/aprobados/economicos/pib"
APROBADO = TABLERO / "pib.html"
ANTERIOR = RAIZ / "archivo_versiones/pib/2026-12-07-pib-aprobado-antes-kit.html"
RECURSOS = RAIZ / "recursos/tableros/pib_kit"
FUENTE = RAIZ / "codigo/pib/kit"
SALIDA = Path(__file__).resolve().parent / "capturas_kit"
INSTANTANEA = """() => {
  const limpiar = d => {
    if (Array.isArray(d)) return d.map(limpiar);
    if (d && typeof d === 'object') return Object.fromEntries(
      ['value','name','clave','id','peso','tasa','anio','nombre','corta']
      .filter(k => k in d).map(k => [k,limpiar(d[k])]));
    return d;
  };
  return {
    tarjetas:[...document.querySelectorAll('.kpi')].map(el => ({
      titulo:el.querySelector('.titulo-ayuda').textContent,
      valor:el.querySelector('.valor').dataset.valorFinal ?? el.querySelector('.valor').textContent,
      detalle:el.querySelector('.detalle').textContent,
      tendencia:el.querySelector('.tendencia').textContent
    })),
    resumen:document.getElementById('resumen').textContent,
    fuentes:document.getElementById('fuentes').textContent,
    graficos:[...graficos.values()].map(c => c.getOption().series.map(s => ({
      type:s.type,name:s.name,data:s.data.map(limpiar)
    })))
  };
}"""


def sin_desborde(pagina):
    assert pagina.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Desborde de página"


def vista(pagina, nombre):
    pagina.evaluate("n => { location.hash = n; }", nombre)
    pagina.wait_for_function("n => vista === n", arg=nombre)


def main():
    SALIDA.mkdir(exist_ok=True)
    manifiesto = json.loads((FUENTE / "procedencia.json").read_text(encoding="utf-8"))
    assert hashlib.sha256(ANTERIOR.read_bytes()).hexdigest() == manifiesto["sha256_html_aprobado"]
    original = ANTERIOR.read_text(encoding="utf-8")
    payload = re.search(r'<script type="application/json" id="datos-pib">(.*?)</script>', original, re.S)[1]
    assert payload == (FUENTE / "datos.json").read_text(encoding="utf-8")
    assert payload == re.search(r'<script type="application/json" id="datos-pib">(.*?)</script>', APROBADO.read_text(encoding="utf-8"), re.S)[1]
    for nombre in ("bec.css", "bec.js", "tokens.json"):
        assert (RECURSOS / nombre).read_bytes() == (RAIZ / "kit_diseno_bolivar_en_cifras" / nombre).read_bytes()
    comparaciones = 0
    errores = []
    resultados = []
    with sync_playwright() as pw:
        navegador = pw.chromium.launch()
        version_chromium = navegador.version
        contexto = navegador.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
        contexto.route("https://**/*", lambda route: route.abort())
        referencia = contexto.new_page()
        pagina = contexto.new_page()
        pagina.on("pageerror", lambda e: errores.append(str(e)))
        pagina.on("requestfailed", lambda req: errores.append(req.url))
        referencia.goto(ANTERIOR.as_uri())
        pagina.goto(APROBADO.as_uri())
        pagina.evaluate("document.fonts.ready")

        def comparar():
            nonlocal comparaciones
            assert referencia.evaluate(INSTANTANEA) == pagina.evaluate(INSTANTANEA), "Cifras o series distintas"
            sin_desborde(pagina)
            comparaciones += 1

        for nombre in ("caribe", "contexto"):
            for p in (referencia, pagina):
                vista(p, nombre)
            for anio in pagina.locator("#anio option").evaluate_all("op => op.map(o => o.value)"):
                for p in (referencia, pagina):
                    p.locator("#anio").select_option(anio)
                comparar()
        for p in (referencia, pagina):
            vista(p, "caribe")
            p.locator("#reiniciar").click()
        for selector in ("territorio", "actividad"):
            for valor in pagina.locator(f"#{selector} option").evaluate_all("op => op.map(o => o.value)"):
                for p in (referencia, pagina):
                    p.locator(f"#{selector}").select_option(valor)
                comparar()
        for p in (referencia, pagina):
            p.locator("#reiniciar").click()
        descargas = []
        for p in (referencia, pagina):
            with p.expect_download() as evento:
                p.locator("#descargar").click()
            descargas.append(Path(evento.value.path()).read_bytes())
        assert descargas[0] == descargas[1], "CSV diferente"

        for ancho in (1440, 390):
            pagina.set_viewport_size({"width": ancho, "height": 1000 if ancho == 1440 else 900})
            for nombre in ("caribe", "contexto"):
                vista(pagina, nombre)
                pagina.locator("#reiniciar").click()
                sin_desborde(pagina)
                pagina.mouse.move(0, 0)
                for i, seccion in enumerate(pagina.locator(".seccion").all()):
                    seccion.evaluate("el => el.scrollIntoView({block:'start',behavior:'instant'})")
                    sin_desborde(pagina)
                    assert seccion.evaluate("el => getComputedStyle(el).opacity === '1'")
                    pagina.screenshot(path=str(SALIDA / f"{nombre}_{ancho}_seccion_{i+1}.png"))
                pagina.evaluate("scrollTo(0,0)")
                pagina.screenshot(path=str(SALIDA / f"{nombre}_{ancho}.png"))
                assert pagina.evaluate("[...graficos.values()].every(c => c.getOption().animation === false)")
                assert pagina.evaluate("[...graficos.values()].every(c => c.getOption().textStyle.fontFamily === BEC.FONT)")
                # Cada elemento usa la misma lectura en el tooltip y la consulta accesible.
                muestras = pagina.evaluate("""() => [...graficos.entries()].map(([area,c]) => {
                  const o=c.getOption();let comprobados=0,ejemplo='';
                  o.series.forEach((serie,si)=>serie.data.forEach((d,di)=>{
                    const html=o.tooltip[0].formatter({seriesIndex:si,dataIndex:serie.type==='treemap'?di+1:di,name:d?.name,data:d,value:d?.value??d});
                    if (!html.includes('tooltip-bec')) throw Error('Falta lectura de '+serie.type);
                    if(!ejemplo)ejemplo=html;comprobados++;
                  }));
                  return {tipo:o.series[0].type,elementos:comprobados,ejemplo};
                })""")
                for indice_grafico in range(len(muestras)):
                    area_actual = pagina.locator(".grafico").nth(indice_grafico)
                    area_actual.evaluate("el=>el.scrollIntoView({block:'center',behavior:'instant'})")
                    pagina.mouse.move(0,0)
                    pagina.evaluate("""i=>{
                      const c=[...graficos.values()][i],s=c.getOption().series[0];
                      c.dispatchAction({type:'showTip',seriesIndex:0,dataIndex:s.type==='treemap'?1:s.type==='line'?15:0});
                    }""", indice_grafico)
                    pagina.screenshot(path=str(SALIDA / f"tooltip_{nombre}_{ancho}_{indice_grafico+1}.png"))
                    pagina.evaluate("[...graficos.values()].forEach(c=>c.dispatchAction({type:'hideTip'}))")
                for consulta in pagina.locator(".consulta-grafico").all():
                    consulta.locator("summary").click()
                    selector = consulta.locator("select")
                    selector.focus(); selector.press("End"); selector.press("ArrowUp")
                    assert consulta.locator(".lectura-dato").inner_text()
                    selector.press("Escape")
                    assert consulta.get_attribute("open") is None
                if nombre == "caribe":
                    assert "precios corrientes" in muestras[0]["ejemplo"]
                    assert "crecimiento real" in muestras[0]["ejemplo"]
                    assert "puntos porcentuales" in muestras[1]["ejemplo"]
                    # El punto señala su propio periodo, aunque el filtro anual sea 2025.
                    lectura = pagina.evaluate("""() => {
                      const c=[...graficos.values()][0],o=c.getOption();
                      return o.tooltip[0].formatter({seriesIndex:0,dataIndex:15});
                    }""")
                    assert "2020" in lectura and "2025 preliminar" not in lectura
                    assert "nominal" not in lectura or "precios" in lectura
                    assert "veces el peso nacional" in muestras[3]["ejemplo"]
                    assert "Es un aporte, no su tasa" in muestras[4]["ejemplo"]
                    assert "2026-I" in muestras[7]["ejemplo"] or "2026-II" in muestras[7]["ejemplo"] or "2026-III" in muestras[7]["ejemplo"] or "2026-IV" in muestras[7]["ejemplo"]
                else:
                    assert "no prueba una relación causal" in muestras[1]["ejemplo"]
                    assert "precios corrientes" in muestras[2]["ejemplo"]
                    assert "puntos porcentuales" in muestras[4]["ejemplo"]
                resultados.append({"ancho":ancho,"vista":nombre,"sin_desborde":True,"graficos":len(muestras),"tooltips":muestras})
            campo = pagina.locator("#buscar-municipio-pib")
            campo.fill("cartagena")
            campo.press("ArrowDown")
            campo.press("Enter")
            assert pagina.locator("#ficha-mapa-pib").is_visible()
            assert "Cartagena" in pagina.locator("#ficha-mapa-pib h3").inner_text()
            campo.press("Escape")
            ayuda = pagina.locator(".kpi .titulo-ayuda").first
            ayuda.focus()
            assert pagina.locator(".kpi .ayuda").first.is_visible()
            ayuda.press("Escape")
            assert not pagina.locator(".kpi .ayuda").first.is_visible()
            assert pagina.locator("#consulta,#tabla-datos,#buscar-datos").count() == 0
            assert pagina.locator("h1").inner_text() == "PRODUCTO INTERNO BRUTO"
            assert pagina.locator(".hero-dpto,.volver").count() == 0
            cabecera = pagina.locator("#cabecera-sitio")
            origen_cabecera = contexto.new_page()
            origen_cabecera.set_viewport_size({"width":ancho,"height":1000})
            origen_cabecera.goto(PORTADA.as_uri())
            origen_cabecera.evaluate("document.fonts.ready")
            assert cabecera.bounding_box()["height"] == origen_cabecera.locator("#cabecera-sitio").bounding_box()["height"]
            origen_cabecera.close()
            assert cabecera.locator(".marca-cabecera").count() == 1
            assert pagina.locator(".portada .marca").count() == 0
            assert cabecera.evaluate("el => getComputedStyle(el).fontFamily") == "DM, Arial, sans-serif"
            assert cabecera.evaluate("el => getComputedStyle(el).backgroundColor") == "rgb(255, 255, 255)"
            menu = cabecera.locator("summary").first
            menu.focus(); menu.press("Enter")
            assert cabecera.locator("details").first.get_attribute("open") is not None
            menu.press("Escape")
            assert cabecera.locator("details[open]").count() == 0
            assert menu.evaluate("el=>el===document.activeElement")
            for id_accion in ("descargar", "reiniciar"):
                accion = pagina.locator("#"+id_accion)
                assert accion.get_attribute("aria-label") and accion.get_attribute("title")
                assert accion.locator("svg[aria-hidden=true]").count() == 1
                accion.focus()
                assert accion.locator(".ayuda-accion").is_visible()
                assert accion.evaluate("el=>getComputedStyle(el).outlineStyle") == "solid"
            filtro = pagina.locator(".filtros").bounding_box()
            assert pagina.locator("#descargar").bounding_box()["x"] < pagina.locator("#reiniciar").bounding_box()["x"]
            assert pagina.locator(".acciones-filtros").bounding_box()["x"] + pagina.locator(".acciones-filtros").bounding_box()["width"] >= filtro["x"] + filtro["width"] - 16
            pagina.locator("#reiniciar").click()
            assert pagina.locator("#anio").input_value() == "2025"
            assert pagina.evaluate("municipioPib") == ""
        vista(pagina, "caribe")
        area = pagina.locator(".grafico").first
        area.scroll_into_view_if_needed()
        punto = pagina.evaluate("() => {const [area,c]=[...graficos.entries()][0];const s=c.getOption().series[0];return c.convertToPixel({seriesIndex:0},['2020',s.data[15]]);}")
        caja = area.bounding_box()
        pagina.mouse.click(caja["x"] + punto[0], caja["y"] + punto[1])
        assert pagina.locator("#anio").input_value() == "2020", "Selección de año desde gráfico"
        # La acción equivalente con teclado conserva la selección del año.
        consulta = pagina.locator(".consulta-grafico").first
        consulta.locator("summary").click()
        consulta.locator("select").select_option("14")
        consulta.locator("button").focus()
        pagina.keyboard.press("Enter")
        assert pagina.locator("#anio").input_value() == "2019"
        # Toque sobre un punto real, sin depender del estado hover.
        tactil = navegador.new_context(viewport={"width":390,"height":900},has_touch=True,reduced_motion="reduce")
        movil = tactil.new_page(); movil.goto(APROBADO.as_uri())
        area_tactil = movil.locator(".grafico").first
        area_tactil.scroll_into_view_if_needed()
        caja_tactil = area_tactil.bounding_box()
        punto_tactil = movil.evaluate("() => {const c=[...graficos.values()][0];return c.convertToPixel({seriesIndex:0},['2020',c.getOption().series[0].data[15]])}")
        movil.touchscreen.tap(caja_tactil["x"]+punto_tactil[0],caja_tactil["y"]+punto_tactil[1])
        assert movil.locator("#anio").input_value() == "2020"
        tactil.close()
        pagina.emulate_media(reduced_motion="no-preference")
        pagina.goto(APROBADO.as_uri())
        assert pagina.evaluate("[...graficos.values()].every(c => c.getOption().animationDuration === 1800 && c.getOption().animationDurationUpdate === 1100 && c.getOption().animationDelay(2) === 70)")
        ultimo = pagina.locator('.grafico').last
        assert ultimo.get_attribute('data-animacion') == 'pendiente'
        ultimo.scroll_into_view_if_needed()
        ultimo.wait_for(state='visible')
        pagina.wait_for_function("[...document.querySelectorAll('.grafico')].at(-1).dataset.animacion === 'iniciada'")
        assert pagina.locator(".tarjeta").first.evaluate("el => getComputedStyle(el).transitionDuration === '0.25s, 0.25s'")
        vista(pagina, "caribe")
        pagina.locator("#anio").select_option("2020")
        pagina.locator("#anio").select_option("2025")
        pagina.locator('.valor').first.scroll_into_view_if_needed()
        pagina.wait_for_timeout(1800)
        assert pagina.evaluate("[...document.querySelectorAll('.valor')].every(el => el.textContent === el.dataset.valorFinal)")
        assert pagina.evaluate("[...graficos.values()].every(c => c.getOption().animationDurationUpdate === 1100)")
        pagina.emulate_media(reduced_motion="reduce")
        pagina.wait_for_function("[...graficos.values()].every(c => c.getOption().animation === false)")
        assert pagina.locator(".tarjeta").first.evaluate("el => getComputedStyle(el).transitionDuration === '0s'")
        assert pagina.evaluate("[...document.querySelectorAll('.paisaje .ola,.paisaje .canoa,.paisaje .aves')].every(el => getComputedStyle(el).animationName === 'none')")
        pagina.goto(APROBADO.as_uri())
        pagina.keyboard.press("Tab")
        assert pagina.get_by_text("Saltar al contenido", exact=True).evaluate("el => el === document.activeElement")
        pagina.keyboard.press("Enter")
        assert pagina.locator("main").evaluate("el => el === document.activeElement")
        navegador.close()
    assert not errores, errores
    reporte = {"fecha": "2026-12-07", "chromium":version_chromium, "seleccion_raton_teclado_tacto":"OK", "comparaciones_con_aprobado": comparaciones,
               "datos_identicos": True, "csv_identico": True, "csv_sha256": hashlib.sha256(descargas[0]).hexdigest(),
               "version_anterior_archivada": True, "recursos_pib_coinciden_con_kit": True, "casos": resultados,
               "filtros_municipio_teclado_tooltips_descarga": "OK", "cabecera_aislada": "OK", "tabla_retirada": True, "movimiento_reducido_y_cambio_dinamico": "OK", "errores": errores}
    (SALIDA.parent / "verificacion_kit.json").write_text(json.dumps(reporte, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(reporte, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
