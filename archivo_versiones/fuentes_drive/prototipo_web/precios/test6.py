from playwright.sync_api import sync_playwright
S=r"C:/Users/maguilar/AppData/Local/Temp/claude/8afb6c898040250b/c2667ca9-f3e4-4569-99eb-818be1c0bae8/scratchpad/precios/"
def est(pg,t):
    return pg.evaluate("""()=>({meses:[...document.querySelectorAll('#fMes option')].map(o=>o.textContent).slice(-2), anio0:document.querySelector('#fAnio option').textContent, anios:document.querySelectorAll('#fAnio option').length, mes:document.querySelector('#fMes').value, fuente:document.querySelector('#fuente').textContent, etq:[...document.querySelectorAll('#corte .etq')].map(e=>e.textContent), pie:document.querySelector('#pieDatos').textContent.slice(0,170)})""")
with sync_playwright() as pw:
    b=pw.chromium.launch(channel="chrome"); pg=b.new_page(viewport={"width":1366,"height":900}); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("console",lambda m:errs.append(m.text) if m.type=="error" else None)
    pg.goto("file:///"+S+"precios_6.html"); pg.wait_for_timeout(2000)
    print("IPC:",est(pg,"ipc"))
    pg.get_by_text("Bazurto",exact=True).first.click(); pg.wait_for_timeout(1500)
    print("BAZ:",est(pg,"baz"))
    print("KPIs baz:",pg.evaluate("document.querySelector('#kpisBaz').innerText.split(String.fromCharCode(10)).join(' | ')")[:420])
    pg.screenshot(path=S+"p6_baz.png",full_page=True)
    pg.select_option("#fMes","8"); pg.wait_for_timeout(800)
    print("baz agosto KPIs:",pg.evaluate("document.querySelector('#kpisBaz').innerText.split(String.fromCharCode(10)).join(' | ')")[:260])
    pg.get_by_text("Inflación",exact=True).first.click(); pg.wait_for_timeout(1200)
    print("IPC otra vez:",est(pg,"ipc")["mes"],est(pg,"ipc")["meses"])
    pg.get_by_text("Cultivos y ganado",exact=True).first.click(); pg.wait_for_timeout(1200)
    print("AGRO:",est(pg,"agro")["fuente"][:90],"|",est(pg,"agro")["pie"],"|",est(pg,"agro")["etq"])
    print("hash:",pg.evaluate("location.hash"))
    pg2=b.new_page(); pg2.goto("file:///"+S+"precios_6.html#t=baz&y=2026&m=9&p=1&d=13"); pg2.wait_for_timeout(1500)
    print("hash baz sep:",est(pg2,"baz")["mes"],est(pg2,"baz")["anio0"])
    pg.get_by_text("Bazurto",exact=True).first.click(); pg.wait_for_timeout(500)
    if pg.locator("#reset").is_visible(): pg.locator("#reset").click(); pg.wait_for_timeout(800); print("tras restablecer baz mes:",pg.evaluate("document.querySelector('#fMes').value"))
    print("errores:",errs); b.close()
