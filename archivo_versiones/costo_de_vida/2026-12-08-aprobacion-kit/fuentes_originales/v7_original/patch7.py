import re,sys
src=open("precios_6.html",encoding="utf-8").read(); R=[]
def rep(old,new,tag,cnt=1):
    global src
    n=src.count(old)
    if n!=cnt: print("FALLA",tag,"apariciones:",n); sys.exit(1)
    src=src.replace(old,new); R.append(tag)
def rex(pat,new,tag):
    global src
    m=re.search(pat,src,re.S)
    if not m: print("FALLA",tag); sys.exit(1)
    src=src[:m.start()]+new+src[m.end():]; R.append(tag)

# 1. título
t=re.search(r"<title>(.*?)</title>",src); print("title actual:",t.group(1))
src=src.replace(t.group(0),"<title>Costo de vida · Bolívar en cifras</title>",1)
rep("<h1>Precios y alimentos</h1>","<h1>Costo de vida</h1>","h1")
rep('<a href="#" aria-current="page">Precios y alimentos</a>','<a href="#" aria-current="page">Costo de vida</a>',"eyebrow")

# 2. fuente al final
rep('    <p class="fuente" id="fuente"></p>\n','',"quita fuente del encabezado")
rep('    <p id="pieDatos"></p>','    <p id="fuente"></p>\n    <p id="pieDatos"></p>',"fuente al pie")
rex(r"\$\('fuente'\)\.innerHTML = .*?(?=\n  \$\('pieComo'\))",
"""$('fuente').innerHTML = S.tema === 'ipc' ? '<b>Fuente.</b> DANE, IPC. Inflación anual de 22 ciudades de Colombia, desde ' + A0 + ' hasta ' + MES[UM - 1] + ' de ' + UY + '.'
    : S.tema === 'baz' ? '<b>Fuente.</b> DANE, SIPSA. Precios mayoristas desde ' + D.p0 + ' hasta ' + ultPrecioTxt() + ' y llegada de toneladas desde ' + D.b0 + ' hasta ' + ab + ', en Bazurto, Cartagena.'
    : '<b>Fuentes.</b> UPRA, Evaluaciones Agropecuarias Municipales (cultivos ' + (M.agro_anios || []).join('–') + ') e ICA, censo pecuario (ganado ' + (M.pec_anios || []).join('–') + '), departamentos del Caribe.';""","fuente texto")
rex(r"\$\('pieDatos'\)\.innerHTML = .*?: ''\);",
"""$('pieDatos').innerHTML = dn && S.tema !== 'agro' ? 'Cifras del IPC y del abastecimiento cotejadas con publicaciones del DANE el ' + dn.fecha.split('-').reverse().join('-') + '.' : '';""","pieDatos")

# 3. quitar mensaje «datos hasta»
rex(r"  if \(S\.tema === 'ipc' && S\.y === UY\) h \+= .*?\n  if \(S\.tema === 'baz' && S\.y === BY\) \{.*?\n.*?\}\n","","quita etiqueta datos hasta")

# 4. tarjetas
rex(r"  if \(esAgregado\(c\)\) h \+= tarjeta\('Puesto entre ciudades'.*?(?=  \$\('kpis'\)\.innerHTML = h;)",
"""  /* tarjeta 2: alimentos (división 01 del IPC) */
  const dA = DIVC.indexOf('01'), iA = ix(y, m);
  const va = dA >= 0 && y >= A0 ? D.var[c][dA][iA] : null, vap = dA >= 0 && y - 1 >= A0 ? D.var[c][dA][ix(y - 1, m)] : null, ca = dA >= 0 && y >= A0 ? D.con[c][dA][iA] : null;
  h += tarjeta('Alimentos', 'Cuánto subieron los precios de alimentos y bebidas no alcohólicas (división 01 del IPC) frente al mismo mes del año anterior en ' + esc(nomC(c)) + '. Fuente: DANE, IPC.',
    va == null ? sinDato : '<div class="v num">' + miles(va, 2) + '<small>%</small></div>',
    va == null ? '<span class="d">La fuente no trae esta división para este mes</span>'
      : (vap == null ? '' : '<span class="d">' + chip(va - vap, signo(va - vap) + miles(Math.abs(va - vap), 2) + ' pp') + '<span>vs ' + base + ' (' + pct(vap) + ')</span></span>') + (ca == null ? '' : '<span class="d">Aporta <b>' + pp(ca) + '</b> a la inflación anual</span>'));
  /* tarjeta 3: frente a las demás ciudades (diferencia con la mediana) */
  if (esAgregado(c)) h += tarjeta('Frente a otras ciudades', '«Otras áreas urbanas» agrupa municipios: no entra a la comparación entre ciudades.', '<div class="v na">No aplica</div>', '');
  else {
    const xs = ranking(y, m).orden.map(o => o[1]).sort((a, b) => a - b), n = xs.length;
    const med = n ? (n % 2 ? xs[(n - 1) / 2] : (xs[n / 2 - 1] + xs[n / 2]) / 2) : null;
    h += tarjeta('Frente a otras ciudades', 'Diferencia entre la inflación anual de la ciudad y la mediana de las ' + n + ' ciudades del IPC (la ciudad que queda en el medio al ordenarlas). Con signo positivo la ciudad está por encima de la mediana.',
      v === null || med === null ? sinDato : '<div class="v num">' + signo(v - med) + miles(Math.abs(v - med), 2) + '<small>pp</small></div>',
      v === null || med === null ? '<span class="d">No hay dato en ' + actual + '</span>'
        : '<span class="d">Mediana de las ' + n + ' ciudades: <b>' + pct(med) + '</b></span>' + rangoHTML('Entre las ' + n + ' ciudades', xs, v, x => miles(x, 2) + ' %'));
  }
""","tarjetas")

# 5. título del ranking
rep("  $('subRank').textContent = 'Inflación anual en '","  $('tRank').textContent = esAgregado(S.c) ? 'Las 22 ciudades' : nomC(S.c) + ' frente a otras ' + (R.n - 1) + ' ciudades';\n  $('subRank').textContent = 'Inflación anual en '","título ranking")

# 6. vista infográfica
rep('<div class="tabs" role="tablist" aria-label="Vista"><button class="tab" role="tab" data-dv="casc" aria-selected="true">Aporte del mes</button>',
    '<div class="tabs" role="tablist" aria-label="Vista"><button class="tab" role="tab" data-dv="info" aria-selected="true">En un vistazo</button><button class="tab" role="tab" data-dv="casc" aria-selected="false">Aporte del mes</button>',"botón vista")
rep('      <div id="cascada" role="img"','      <div id="infoBox"></div>\n      <div id="cascada" role="img"',"contenedor info")
rep("const INICIAL = { c: CI, dep: '13', dv: 'casc' };","const INICIAL = { c: CI, dep: '13', dv: 'info' };","INICIAL dv")
rep("const S = { tema: 'ipc', c: CI, prod: null, dep: '13', yb: null, dv: 'casc' };","const S = { tema: 'ipc', c: CI, prod: null, dep: '13', yb: null, dv: 'info' };","S dv")
rep("if (['casc', 'heat'].includes(h.get('dv'))) S.dv = h.get('dv');","if (['info', 'casc', 'heat'].includes(h.get('dv'))) S.dv = h.get('dv');","hash dv")
rep("$('cascada').hidden = S.dv !== 'casc'; $('dCasc').hidden = S.dv !== 'casc';","$('infoBox').hidden = S.dv !== 'info'; $('cascada').hidden = S.dv !== 'casc'; $('dCasc').hidden = S.dv === 'heat';","visibilidad")
rep("if (S.dv === 'casc') renderCascada(); else renderHeat(); }","if (S.dv === 'info') renderInfo(); else if (S.dv === 'casc') renderCascada(); else renderHeat(); }","dispatch")
rep("chW.__csv || []),","(S.dv === 'info' ? INFO_CSV : chW && chW.__csv) || []),","csv info")
rep("function renderCascada() {","""let INFO_CSV = [];
/* ---------- vista infográfica: 100 cuadros = lo que suman los grupos de gasto ---------- */
function renderInfo() {
  const { c, y, m } = S, i = ix(y, m), tot = ipc(c, y, m), box = $('infoBox');
  const items = y < A0 ? [] : D.con[c].map((s, d) => [d, s[i], D.var[c][d][i]]).filter(x => x[1] !== null && x[1] !== undefined).sort((a, b) => b[1] - a[1]);
  if (!items.length) { box.innerHTML = '<p class="nota">Sin aportes por división para este mes</p>'; INFO_CSV = []; $('notaDiv').textContent = ''; return; }
  const nom = d => CORTO[DIVC[d]] || DIVN[d], pos = items.filter(x => x[1] > 0), sp = pos.reduce((s, x) => s + x[1], 0), neg = items.filter(x => x[1] < 0);
  const COL = ['var(--gas)', 'var(--ing)', 'var(--brand)', 'var(--oro)'];
  const color = d => { const k = items.findIndex(x => x[0] === d); return k >= 0 && k < 4 && items[k][1] > 0 ? COL[k] : 'var(--otros)'; };
  const cuota = pos.map(x => x[1] / sp * 100), cel = cuota.map(Math.floor);
  cuota.map((q, k) => [q - Math.floor(q), k]).sort((a, b) => b[0] - a[0]).slice(0, 100 - cel.reduce((a, b) => a + b, 0)).forEach(([, k]) => cel[k]++);
  let cuadros = ''; pos.forEach((x, k) => { for (let j = 0; j < cel[k]; j++) cuadros += '<i style="background:' + color(x[0]) + '" title="' + esc(nom(x[0])) + '"></i>'; });
  const t3 = pos.slice(0, 3).reduce((s, x) => s + x[1], 0) / sp * 100, mx = Math.max(...items.map(x => Math.abs(x[1])));
  const hero = '<p class="info-h">De la inflación anual de <b>' + (tot === null ? miles(sp, 2) + ' pp' : pct(tot)) + '</b>, <b>' + miles(items[0][1], 2) + ' puntos</b> vienen de «' + esc(nom(items[0][0])) + '».</p>' +
    '<p class="info-s">Los tres grupos que más aportan suman el <b>' + miles(t3, 0) + ' %</b> del total.</p>';
  const tiles = items.map(([d, v, vr]) => '<li class="tile"><span class="sw" style="background:' + color(d) + '"></span><span class="tn"><b>' + DIVC[d] + '</b> · ' + esc(nom(d)) + '</span>' +
    '<span class="tv num">' + miles(v, 2) + '<small> pp</small></span><span class="tp">' + (v > 0 ? miles(v / sp * 100, 0) + ' % del total' : 'resta al total') + '</span>' +
    '<span class="tb"><i style="width:' + (Math.abs(v) / mx * 100).toFixed(0) + '%;background:' + (v >= 0 ? color(d) : 'var(--neg)') + '"></i></span>' +
    '<span class="tr">Precios del grupo: <b>' + (vr == null ? 'sin dato' : signo(vr) + miles(Math.abs(vr), 1) + ' %') + '</b> en el año</span></li>').join('');
  box.innerHTML = '<div class="info"><div class="info-l"><div class="waffle" role="img" aria-label="100 cuadros que reparten la inflación anual entre los grupos de gasto">' + cuadros + '</div>' +
    '<p class="info-c">Cada cuadro es el 1 % de lo que suman los grupos de gasto. Los cuatro grupos que más aportan tienen color; los demás van en gris.</p></div>' +
    '<div class="info-r">' + hero + '<ol class="tiles">' + tiles + '</ol></div></div>';
  let acc = 0; items.forEach(x => acc += x[1]);
  $('notaDiv').textContent = 'Puntos porcentuales (pp) que aporta cada grupo; sumados dan la inflación anual (' + (tot === null ? 'sin dato' : pct(tot)) + ').' + (neg.length ? ' Restan: ' + neg.map(x => nom(x[0])).join(', ') + '.' : '');
  INFO_CSV = items.map(([d, v]) => [DIVC[d], DIVN[d], v]).concat([['', 'Suma de aportes', Math.round(acc * 100) / 100], ['', 'Inflación anual', tot]]);
}

function renderCascada() {""","renderInfo")

css="""
/* vista infográfica de los grupos de gasto */
.info { display: grid; grid-template-columns: minmax(200px, 290px) minmax(0, 1fr); gap: 26px; align-items: start; }
.waffle { display: grid; grid-template-columns: repeat(10, 1fr); gap: 3px; }
.waffle i { aspect-ratio: 1; border-radius: 3px; display: block; }
.info-c { font-size: 12.5px; color: var(--muted); margin: 10px 0 0; }
.info-h { font: 700 24px/1.25 var(--f-display); color: var(--ink); margin: 0 0 4px; text-wrap: balance; }
.info-h b { color: var(--gas-t); }
.info-s { color: var(--ink2); margin: 0 0 14px; }
.tiles { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 10px; }
.tile { background: var(--band); border: 1px solid var(--line); border-radius: 12px; padding: 10px 12px; display: grid; grid-template-columns: auto 1fr; column-gap: 8px; row-gap: 3px; align-items: center; min-width: 0; }
.tile .sw { width: 12px; height: 12px; border-radius: 3px; }
.tile .tn { font-size: 12.5px; color: var(--ink2); line-height: 1.25; min-width: 0; }
.tile .tn b { color: var(--ink); }
.tile .tv { grid-column: 1 / -1; font: 700 24px/1.1 var(--f-display); color: var(--ink); }
.tile .tv small { font: 500 13px var(--f-body); color: var(--muted); }
.tile .tp { grid-column: 1 / -1; font-size: 12.5px; color: var(--ink2); }
.tile .tb { grid-column: 1 / -1; height: 5px; background: var(--soft); border-radius: 3px; overflow: hidden; }
.tile .tb i { display: block; height: 100%; border-radius: 3px; }
.tile .tr { grid-column: 1 / -1; font-size: 12px; color: var(--muted); }
.tile .tr b { color: var(--ink2); font-weight: 600; }
@media (max-width: 760px) { .info { grid-template-columns: minmax(0, 1fr); } .waffle { max-width: 280px; } .info-h { font-size: 20px; } }
"""
rep("footer .sigue a { font-weight: 600; }","footer .sigue a { font-weight: 600; }"+css,"css")
open("precios_7.html","w",encoding="utf-8").write(src); print("OK",R)
