from playwright.sync_api import sync_playwright
S=r"C:/Users/maguilar/AppData/Local/Temp/claude/8afb6c898040250b/c2667ca9-f3e4-4569-99eb-818be1c0bae8/scratchpad/precios/"
with sync_playwright() as pw:
    b=pw.chromium.launch(channel="chrome"); errs=[]
    pg=b.new_page(viewport={"width":1366,"height":900})
    pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("console",lambda m:errs.append(m.text) if m.type=="error" else None)
    pg.goto("file:///"+S+"precios_7.html"); pg.wait_for_timeout(2200)
    print("h1:",pg.inner_text("h1"),"| title:",pg.title())
    print("etq:",pg.evaluate("document.querySelector('#corte').innerText"))
    print("kpis:",pg.evaluate("[...document.querySelectorAll('#kpis .kpi')].map(k=>k.innerText.split(String.fromCharCode(10)).join(' | '))"))
    print("tRank:",pg.inner_text("#tRank"))
    print("pie:",pg.evaluate("document.querySelector('footer').innerText.split(String.fromCharCode(10)).join(' // ')")[:700])
    print("cuadros:",pg.evaluate("document.querySelectorAll('.waffle i').length"),"fichas:",pg.evaluate("document.querySelectorAll('.tile').length"))
    pg.screenshot(path=S+"p7_ipc.png",full_page=True)
    pg.click("[data-dv=casc]"); pg.wait_for_timeout(800); print("casc visible:",pg.evaluate("!document.querySelector('#cascada').hidden"))
    pg.click("[data-dv=heat]"); pg.wait_for_timeout(800); print("heat visible:",pg.evaluate("!document.querySelector('#heatBox').hidden"))
    pg.click("[data-dv=info]"); pg.wait_for_timeout(500)
    pg.select_option("#fCiudad","1"); pg.wait_for_timeout(600)
    print("otra ciudad tRank:",pg.inner_text("#tRank"),"| hero:",pg.inner_text(".info-h")[:120])
    for t in ("Bazurto","Cultivos y ganado"):
        pg.get_by_text(t,exact=True).first.click(); pg.wait_for_timeout(900)
        print(t,"->",pg.evaluate("document.querySelector('#fuente').innerText")[:150])
    m=b.new_page(viewport={"width":390,"height":800}); m.goto("file:///"+S+"precios_7.html"); m.wait_for_timeout(2000)
    print("cel ancho:",m.evaluate("document.documentElement.scrollWidth")); m.screenshot(path=S+"p7_cel.png",full_page=True)
    print("errores:",errs); b.close()
