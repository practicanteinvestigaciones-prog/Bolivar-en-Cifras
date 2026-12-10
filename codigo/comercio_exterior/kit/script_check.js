
const D = /*__DATA__*/null;
let X = null; const XZ = /*__DETAIL_ZLIB__*/"";
const GEO = /*__GEO__*/null;
const Y0 = D.anio0, ULT = D.ultimo, NP = D.productos.length;
const MES = ['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'];
const FL = { exp: 'Exportaciones', imp: 'Importaciones' };
const corteDe = y => (y === ULT ? D.corte : 12);
const anioIni = (D.corte < 12) ? ULT - 1 : ULT;
const S = { y: anioIni, m: null, p: null, c: null, d: null, tab: 'exp' };

/* ---------- utilidades ---------- */
const miles = (n, dec = 0) => {
  const [e, d] = Math.abs(n).toFixed(dec).split('.');
  return (n < 0 ? '−' : '') + e.replace(/\B(?=(\d{3})+(?!\d))/g, '.') + (d ? ',' + d : '');
};
const fM = v => { const m = v / 1e6, a = Math.abs(m); return miles(m, a >= 10 ? 0 : a >= 1 ? 1 : 2); };
const usd = v => 'US$ ' + fM(v) + ' M';
const pct = (v, d = 1) => miles(v, d) + ' %';
const cssv = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const cort = (s, n) => (s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s);
const $ = id => document.getElementById(id);

/* Indices por anio y filtros */
const filasAnio = {};
function indexarDetalle() {
  for (const f of ['exp', 'imp']) {
    const d = X[f], idx = [];
    for (let i = 0; i < d.y.length; i++) (idx[d.y[i]] ||= []).push(i);
    filasAnio[f] = idx;
  }
}
function filas(f, y = S.y, mmax = corteDe(y)) {
  const d = X[f], ix = filasAnio[f][y - Y0] || [], out = [];
  for (const i of ix) {
    if (d.m[i] > mmax) continue;
    if (S.m !== null && d.m[i] !== S.m) continue;
    if (S.p !== null && d.p[i] !== S.p) continue;
    if (S.c !== null && d.c[i] !== S.c) continue;
    if (f === 'exp' && S.d !== null && d.d[i] !== S.d) continue;
    out.push(i);
  }
  return out;
}
const total = (f, y, mmax) => { const d = X[f]; let t = 0; for (const i of filas(f, y, mmax)) t += d.v[i]; return t; };

/* ---------- filtros ---------- */
const nomP = i => D.productos[i][0], nomC = i => D.paises[i];
function initFiltros() {
  const sel = $('fAnio');
  for (let y = ULT; y >= Y0; y--) sel.insertAdjacentHTML('beforeend', '<option value="' + y + '">' + (y === ULT && D.corte < 12 ? y + ' (ene-' + MES[D.corte - 1].slice(0,3) + ')' : y) + '</option>');
  for (let m = 1; m <= 12; m++) $('fMes').insertAdjacentHTML('beforeend', '<option value="' + m + '">' + MES[m - 1] + '</option>');
  const usedProducts = new Set(), usedCountries = new Set();
  for (const f of ['exp', 'imp']) { X[f].p.forEach(i => usedProducts.add(i)); X[f].c.forEach(i => usedCountries.add(i)); }
  [...usedProducts].sort((a,b) => nomP(a).localeCompare(nomP(b),'es')).forEach(i => $('fProd').insertAdjacentHTML('beforeend','<option value="' + i + '">' + esc(D.productos[i][1]) + '</option>'));
  [...usedCountries].sort((a,b) => nomC(a).localeCompare(nomC(b),'es')).forEach(i => $('fPais').insertAdjacentHTML('beforeend','<option value="' + i + '">' + esc(nomC(i)) + '</option>'));
  X.aduanas.exp.forEach((name,i) => $('fAduana').insertAdjacentHTML('beforeend','<option value="' + i + '">' + esc(name) + '</option>'));
  $('fAnio').onchange = e => { S.y = +e.target.value; render(); };
  $('fMes').onchange = e => { S.m = e.target.value ? +e.target.value : null; render(); };
  $('fProd').onchange = e => { S.p = e.target.value === '' ? null : +e.target.value; render(); };
  $('fPais').onchange = e => { S.c = e.target.value === '' ? null : +e.target.value; render(); };
  $('fAduana').onchange = e => { S.d = e.target.value === '' ? null : +e.target.value; render(); };
  $('limpiar').onclick = () => { S.y = anioIni; S.m = S.p = S.c = S.d = null; render(); };
  $('descargarCSV').onclick = descargarCSV;
  document.querySelectorAll('.tab').forEach(t => t.onclick = () => { S.tab = t.dataset.f; renderRank(); });
  document.querySelector('.map-grid').addEventListener('click', e => {
    const button = e.target.closest('[data-country-id]');
    if (!button) return;
    S.c = +button.dataset.countryId;
    render();
  });
  $('tablaProductos').addEventListener('click', e => {
    const button = e.target.closest('[data-chapter-id]');
    if (!button) return;
    S.p = +button.dataset.chapterId;
    render();
  });
}
function syncFiltros() {
  $('fAnio').value = S.y;
  $('fMes').value = S.m === null ? '' : S.m;
  $('fProd').value = S.p === null ? '' : S.p;
  $('fPais').value = S.c === null ? '' : S.c;
  $('fAduana').value = S.d === null ? '' : S.d;
}
/* ---------- resumen y tarjetas ---------- */
const etiquetaPeriodo = y => (y === ULT && D.corte < 12 ? (D.corte === 1 ? 'enero' : 'ene–' + MES[D.corte - 1]) + ' ' + y : String(y));
function delta(v, p, base) {
  if (!p) return '<span class="d">Sin dato del año anterior</span>';
  const c = (v / p - 1) * 100, s = c >= 0 ? '▲' : '▼';
  return '<span class="d"><b>' + s + ' ' + pct(Math.abs(c)) + '</b> vs ' + base + '</span>';
}
function renderKpis() {
  const y = S.y, ex = total('exp', y), im = total('imp', y), bal = ex - im;
  const hay = y > Y0, exP = hay ? total('exp', y - 1, corteDe(y)) : 0, imP = hay ? total('imp', y - 1, corteDe(y)) : 0;
  const base = etiquetaPeriodo(y - 1).replace(/ \d{4}$/, '') + (y === ULT && D.corte < 12 ? ' ' : '') ;
  const baseTxt = (y === ULT && D.corte < 12) ? String(y - 1) + ' (' + 'mismos meses' + ')' : String(y - 1);
  const cob = im ? ex / im * 100 : 0, cobP = imP ? exP / imP * 100 : 0;
  const definiciones = { Exportaciones: ['Salida de mercanc\u00edas del territorio aduanero nacional con destino a otro pa\u00eds. Tambi\u00e9n incluye la salida a zona franca o dep\u00f3sito franco en los t\u00e9rminos previstos por la norma.', 'https://conceptos.dane.gov.co/conceptos/conceptos/4278/ficha/'], Importaciones: ['Introducci\u00f3n de mercanc\u00edas de procedencia extranjera al territorio aduanero nacional. Tambi\u00e9n incluye el ingreso desde zona franca al resto del territorio aduanero nacional, seg\u00fan la norma.', 'https://conceptos.dane.gov.co/conceptos/economica'] };
  const k = (t, color, v, d) => { const def=definiciones[t]; return '<article class="card kpi"><h2>' + (color ? '<i class="dot" style="background:' + color + '"></i>' : '') + t + (def ? '<details class="kpi-def"><summary aria-label="Ver definici\u00f3n formal de ' + t + '">i</summary><span role="tooltip">' + def[0] + ' <a href="' + def[1] + '" target="_blank" rel="noreferrer">Fuente oficial</a></span></details>' : '') + '</h2><div class="v num">' + v + '</div>' + d + '</article>'; };
  $('kpis').innerHTML =
    k('Exportaciones', 'var(--exp)', 'US$ ' + fM(ex) + '<small>M</small>', delta(ex, exP, baseTxt)) +
    k('Importaciones', 'var(--imp)', 'US$ ' + fM(im) + '<small>M</small>', delta(im, imP, baseTxt)) +
    k('Balanza comercial', '', (bal < 0 ? '−' : '+') + 'US$ ' + fM(Math.abs(bal)) + '<small>M</small>',
      '<span class="d"><b>' + (bal < 0 ? 'Déficit' : 'Superávit') + '</b>' + (hay ? ' · ' + baseTxt + ': ' + (exP - imP < 0 ? '−' : '+') + 'US$ ' + fM(Math.abs(exP - imP)) + ' M' : '') + '</span>') +
    k('Cobertura', '', pct(cob, 0), '<span class="d">Las exportaciones cubren ese porcentaje de lo que se importa' + (hay && imP ? ' · <b>' + (cob - cobP >= 0 ? '▲ ' : '▼ ') + miles(Math.abs(cob - cobP), 1) + ' pp</b>' : '') + '</span>');
  const c = $('corte');
  c.hidden = !(y === ULT && D.corte < 12);
  c.textContent = 'Año en curso: cifras de enero a ' + ['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'][D.corte - 1] + ' (último mes con exportaciones e importaciones).';
}

/* ---------- Sankey ---------- */
let chS, chT;
const TOP_C = 7, TOP_P = 7;
function lado(f) {
  const a = X[f], tc = new Map(), tp = new Map(), cr = new Map();
  let tot = 0;
  for (const i of filas(f, S.y)) {
    const v = a.v[i], c = a.c[i], p = a.p[i];
    tc.set(c, (tc.get(c) || 0) + v); tp.set(p, (tp.get(p) || 0) + v);
    const k = c * NP + p; cr.set(k, (cr.get(k) || 0) + v); tot += v;
  }
  const top = (m, n) => new Set([...m].sort((x, y) => y[1] - x[1]).slice(0, n).map(x => x[0]));
  return { tc, tp, cr, tot, topC: top(tc, TOP_C), topP: top(tp, TOP_P) };
}
function datosSankey() {
  const mobile = innerWidth <= 520;
  const col = { exp: cssv('--exp'), imp: cssv('--imp'), otros: cssv('--otros'), brand: cssv('--brand') };
  const nodes = [], links = [], lab = {}, info = {};
  const addNode = (id, label, depth, color, pos, extra = {}) => {
    if (lab[id]) return; lab[id] = label;
    nodes.push({ name: id, depth, itemStyle: { color }, label: { position: pos, ...extra } });
  };
  const bgLabel = { backgroundColor: cssv('--surface'), padding: [2, 5], borderRadius: 4 };
  const lados = { imp: lado('imp'), exp: lado('exp') };
  const cfg = { imp: { dC: 0, dP: 1, pre: 'i', pC: 'left' }, exp: { dC: 4, dP: 3, pre: 'e', pC: 'right' } };
  addNode('hub', 'Bolívar', 2, col.brand, 'right', { show: false });
  for (const f of ['imp', 'exp']) {
    const L = lados[f], g = cfg[f], c = col[f];
    if (!L.tot) continue;
    const cid = k => (L.topC.has(k) ? g.pre + 'c:' + k : g.pre + 'c:o'), pid = k => (L.topP.has(k) ? g.pre + 'p:' + k : g.pre + 'p:o');
    for (const k of L.topC) { addNode(g.pre + 'c:' + k, cort(nomC(k), mobile ? 18 : 24), g.dC, c, g.pC); info[g.pre + 'c:' + k] = [nomC(k), L.tc.get(k), L.tot]; }
    for (const k of L.topP) { addNode(g.pre + 'p:' + k, cort(nomP(k).split(',')[0], 30), g.dP, c, 'right', bgLabel); info[g.pre + 'p:' + k] = [D.productos[k][1], L.tp.get(k), L.tot]; }
    if (L.tc.size > L.topC.size) { let o = 0; L.tc.forEach((v, k) => { if (!L.topC.has(k)) o += v; }); addNode(g.pre + 'c:o', 'Otros países', g.dC, col.otros, g.pC); info[g.pre + 'c:o'] = ['Otros países', o, L.tot]; }
    if (L.tp.size > L.topP.size) { let o = 0; L.tp.forEach((v, k) => { if (!L.topP.has(k)) o += v; }); addNode(g.pre + 'p:o', 'Otros productos', g.dP, col.otros, 'right', bgLabel); info[g.pre + 'p:o'] = ['Otros productos', o, L.tot]; }
    const lc = new Map(), pm = new Map();
    L.cr.forEach((v, k) => { const c0 = Math.floor(k / NP), p0 = k % NP, a = cid(c0), b = pid(p0), kk = a + '|' + b; lc.set(kk, (lc.get(kk) || 0) + v); });
    lc.forEach((v, kk) => { const [a, b] = kk.split('|'); links.push({ source: f === 'imp' ? a : b, target: f === 'imp' ? b : a, value: v, lineStyle: { color: c, opacity: .24 } }); });
    L.tp.forEach((v, k) => { const b = pid(k); pm.set(b, (pm.get(b) || 0) + v); });
    pm.forEach((v, b) => links.push(f === 'imp' ? { source: b, target: 'hub', value: v, lineStyle: { color: c, opacity: .24 } } : { source: 'hub', target: b, value: v, lineStyle: { color: c, opacity: .24 } }));
  }
  return { nodes, links, lab, info, lados };
}
function renderSankey() {
  const { nodes, links, lab, info, lados } = datosSankey();
  const mobile = innerWidth <= 520, L = mobile ? 210 : 130, R = mobile ? 180 : 150, NW = 14;
  $('sankey').style.height = links.length < 4 ? '320px' : mobile ? '560px' : '560px';
  const W = $('sankey').clientWidth;
  const cols = [['De dónde llega', lados.imp.tot], ['Qué se importa', lados.imp.tot], ['Bolívar', null], ['Qué se exporta', lados.exp.tot], ['A dónde va', lados.exp.tot]];
  $('cols').innerHTML = cols.map((c, i) => '<div style="left:' + (L + i * (W - L - R - NW) / 4 + NW / 2) + 'px">' + c[0] + '<span class="num" style="color:' +
    (i < 2 ? 'var(--imp)' : i > 2 ? 'var(--exp)' : 'var(--ink)') + '">' + (c[1] === null ? 'balanza ' + (lados.exp.tot - lados.imp.tot < 0 ? '−' : '+') + fM(Math.abs(lados.exp.tot - lados.imp.tot)) + ' M' : (c[1] ? fM(c[1]) + ' M' : '—')) + '</span></div>').join('');
  if (!chS) {
    chS = echarts.init($('sankey'), null, { renderer: 'svg' });
    chS.on('click', p => {
      if (p.dataType !== 'node') return;
      const [t, id] = p.name.split(':'); if (id === 'o' || t === 'hub') return;
      if (t[1] === 'c') S.c = S.c === +id ? null : +id; else S.p = S.p === +id ? null : +id;
      render();
    });
  }
  if (!links.length) {
    chS.clear(); chS.setOption({ graphic: { type: 'text', left: 'center', top: 'middle', style: { text: 'Sin movimiento con estos filtros', fill: cssv('--muted'), font: '15px Figtree, sans-serif' } } }, true); return;
  }
  chS.setOption({
    graphic: [], animationDuration: 500,
    tooltip: {
      trigger: 'item', confine: true, backgroundColor: '#FFF4E6', borderColor: '#FC8900', borderWidth: 1, borderRadius: 12, padding: 10, extraCssText: 'box-shadow:0 10px 26px rgba(11,55,119,.18);', textStyle: { color: cssv('--ink'), fontFamily: 'Figtree, sans-serif', fontSize: 12 },
      formatter: p => {
        if (p.dataType === 'edge') return esc(lab[p.data.source] + ' → ' + lab[p.data.target]) + '<br><b>' + usd(p.data.value) + '</b>';
        if (p.name === 'hub') return '<b>Bolívar</b><br>Importa ' + usd(lados.imp.tot) + '<br>Exporta ' + usd(lados.exp.tot);
        const [n, v, t] = info[p.name]; const clic = p.name.endsWith(':o') ? '' : '<br><span style="color:' + cssv('--muted') + '">Clic para filtrar</span>';
        return '<b>' + esc(n) + '</b><br>' + usd(v) + ' · ' + pct(v / t * 100) + ' del total' + clic;
      }
    },
    series: [{
      type: 'sankey', left: L, right: R, top: 6, bottom: 6, nodeWidth: NW, nodeGap: 9, draggable: false, nodeAlign: 'justify', layoutIterations: 24,
      data: nodes, links, emphasis: { focus: 'adjacency', lineStyle: { opacity: .55 } }, blur: { itemStyle: { opacity: .35 }, lineStyle: { opacity: .08 } },
      lineStyle: { curveness: .5 }, itemStyle: { borderWidth: 0 },
      label: { color: cssv('--ink'), fontFamily: 'Figtree, sans-serif', fontSize: 12.5, formatter: p => lab[p.name] }
    }]
  }, true);
  chS.resize();
}

/* ---------- tabla accesible ---------- */
function renderTabla() {
  const m = new Map();
  for (const f of ['exp', 'imp']) { const a = X[f]; for (const i of filas(f, S.y)) { const r = m.get(a.p[i]) || { exp: 0, imp: 0 }; r[f] += a.v[i]; m.set(a.p[i], r); } }
  const r = [...m].sort((x, y) => (y[1].exp + y[1].imp) - (x[1].exp + x[1].imp)).slice(0, 12);
  $('tabla').innerHTML = r.length ? '<table><thead><tr><th>Producto</th><th>Exportaciones</th><th>Importaciones</th><th>Balanza</th></tr></thead><tbody>' +
    r.map(([p, v]) => '<tr><td>' + esc(D.productos[p][1].split(';')[0]) + '</td><td class="num">' + fM(v.exp) + '</td><td class="num">' + fM(v.imp) + '</td><td class="num">' + (v.exp - v.imp < 0 ? '−' : '+') + fM(Math.abs(v.exp - v.imp)) + '</td></tr>').join('') +
    '</tbody></table><p class="nota-rank">Millones de US$. Los 12 productos de mayor valor combinado.</p>' : '<p class="vacio">Sin datos</p>';
}

/* ---------- serie mensual ---------- */
function renderSerie() {
  const n = (ULT - Y0 + 1) * 12, ser = {};
  for (const f of ['exp', 'imp']) {
    const d = X[f], arr = new Array(n).fill(null); let last = -1;
    for (let i = 0; i < d.y.length; i++) last = Math.max(last, d.y[i] * 12 + d.m[i] - 1);
    if (S.m === null) for (let i = 0; i <= last; i++) arr[i] = 0;
    for (let i = 0; i < d.y.length; i++) {
      if (S.m !== null && d.m[i] !== S.m) continue;
      if (S.p !== null && d.p[i] !== S.p) continue;
      if (S.c !== null && d.c[i] !== S.c) continue;
      if (f === 'exp' && S.d !== null && d.d[i] !== S.d) continue;
      const j = d.y[i] * 12 + d.m[i] - 1; arr[j] = (arr[j] ?? 0) + d.v[i];
    }
    ser[f] = arr;
  }
  const cats = Array.from({ length: n }, (_, i) => (Y0 + Math.floor(i / 12)) + '-' + String(i % 12 + 1).padStart(2, '0'));
  const ini = (S.y - Y0) * 12, fin = ini + corteDe(S.y) - 1;
  const mk = (f, c) => ({
    name: FL[f], type: 'line', data: ser[f], showSymbol: S.m !== null, symbol: 'circle', symbolSize: 7, lineStyle: { width: 2, color: c }, itemStyle: { color: c },
    areaStyle: { color: c, opacity: .08 }, emphasis: { disabled: true }, z: 3,
    markArea: f === 'exp' ? { silent: true, itemStyle: { color: cssv('--brand'), opacity: .09 }, data: [[{ xAxis: cats[ini] }, { xAxis: cats[Math.min(fin, n - 1)] }]] } : undefined
  });
  if (!chT) {
    chT = echarts.init($('serie'), null, { renderer: 'svg' });
    chT.getZr().on('click', e => {
      const pt = [e.offsetX, e.offsetY]; if (!chT.containPixel('grid', pt)) return;
      const i = Math.round(chT.convertFromPixel({ seriesIndex: 0 }, pt)[0]); const y = Y0 + Math.floor(i / 12);
      if (y >= Y0 && y <= ULT) { S.y = y; render(); }
    });
  }
  const ink = cssv('--muted'), line = cssv('--line');
  chT.setOption({
    animationDuration: 700, grid: { left: 52, right: 14, top: 14, bottom: 26 },
    tooltip: {
      trigger: 'axis', confine: true, backgroundColor: '#FFF4E6', borderColor: '#FC8900', borderWidth: 1, borderRadius: 12, padding: 10, extraCssText: 'box-shadow:0 10px 26px rgba(11,55,119,.18);', textStyle: { color: cssv('--ink'), fontFamily: 'IBM Plex Sans, sans-serif', fontSize: 12 },
      axisPointer: { type: 'line', lineStyle: { color: ink } },
      formatter: ps => {
        const [y, m] = ps[0].axisValue.split('-'); const g = f => (ps.find(p => p.seriesName === FL[f]) || {}).value;
        const ex = g('exp'), im = g('imp');
        const context = [S.m ? MES[S.m - 1] : '', S.p !== null ? D.productos[S.p][1] : '', S.c !== null ? nomC(S.c) : '', S.d !== null ? X.aduanas.exp[S.d] : ''].filter(Boolean).join(' / ');
        let h = '<b>' + MES[+m - 1] + ' ' + y + '</b>' + (context ? '<br><small>' + esc(context) + '</small>' : '');
        h += '<br><i class="dot" style="background:' + cssv('--exp') + '"></i> Exportaciones FOB ' + (ex == null ? '?' : usd(ex));
        h += '<br><i class="dot" style="background:' + cssv('--imp') + '"></i> Importaciones CIF ' + (im == null ? '?' : usd(im));
        return '<div class="tooltip-bec"><span class="tooltip-bec__tag">Dato clave</span><div class="tooltip-bec__title">Flujos de comercio exterior</div><p>' + h + '</p><p>Los valores corresponden al mes señalado y a las selecciones activas; FOB para exportaciones y CIF para importaciones.</p></div>';
      }
    },
    xAxis: { type: 'category', data: cats, boundaryGap: false, axisLine: { lineStyle: { color: line } }, axisTick: { show: false },
      axisLabel: { interval: 0, hideOverlap: true, color: ink, fontSize: innerWidth <= 520 ? 10 : 12, formatter: v => { if (!v.endsWith('-01')) return ''; const year = Number(v.slice(0, 4)); return innerWidth <= 520 && year % 2 ? '' : v.slice(0, 4); } } },
    yAxis: { type: 'value', axisLabel: { color: ink, fontSize: 12, formatter: v => miles(v / 1e6) }, splitLine: { lineStyle: { color: line } }, name: 'US$ M', nameTextStyle: { color: ink, align: 'left', padding: [0, 0, 0, -40] } },
    series: [mk('exp', cssv('--exp')), mk('imp', cssv('--imp'))]
  }, true);
}

/* ---------- ranking de empresas ---------- */
function renderRank() {
  document.querySelectorAll('.tab').forEach(t => t.setAttribute('aria-selected', t.dataset.f === S.tab));
  const f = S.tab, d = X[f], m = new Map(); let tot = 0;
  for (const i of filas(f, S.y)) { m.set(d.e[i], (m.get(d.e[i]) || 0) + d.v[i]); tot += d.v[i]; }
  const top = [...m].sort((x,y) => y[1] - x[1]).slice(0,20), col = f === 'exp' ? 'var(--exp)' : 'var(--imp)';
  $('rank').innerHTML = top.length ? top.map(([e,v],idx) => {
    const share = tot ? v / tot * 100 : 0, name = D[f].empresas[e];
    const tip=BEC.tooltip({titulo:name,periodo:etiquetaPeriodo(S.y),valor:usd(v),descripcion:'Valor ' + (f==='exp'?'FOB':'CIF') + ' acumulado para esta empresa bajo los filtros activos.',interpretacion:'Puesto ' + (idx+1) + ' de ' + m.size + ' empresas con datos; representa ' + pct(share) + ' del flujo seleccionado.'});
    return '<li><details class="rank-detail"><summary aria-label="Puesto ' + (idx+1) + ', ' + esc(name) + ', ' + usd(v) + ', ' + pct(share) + '. Activar para ver interpretaci\u00f3n">' +
      '<div class="t"><span title="' + esc(name) + '">' + (idx+1) + '. ' + esc(name) + '</span><span class="num">' + fM(v) + ' M</span></div><div class="b"><i style="width:' + (v / top[0][1] * 100) + '%;background:' + col + '"></i></div></summary><div class="rank-lectura">' + tip + '</div></details></li>';
  }).join('') : '<li class="vacio">Sin datos</li>';
  const c5 = top.slice(0,5).reduce((sum,row) => sum + row[1],0);
  $('notaRank').textContent = top.length ? 'Top 20 de ' + miles(m.size) + ' empresas con datos; las cinco primeras representan ' + pct(c5 / tot * 100,0) + ' del valor filtrado.' : '';
}


const mapAliases = {
  'antiguaybarbuda':'Antigua and Barbuda','aruba':'Aruba','bahrein':'Bahrain','barbados':'Barbados',
  'boliviaestadoplurinacionalde':'Bolivia','bonaire,saneustaquioysaba':'Bonaire, Saint Eustatius and Saba',
  'bruneidarussalam':'Brunei','caimnislas':'Cayman Islands','islascaimn':'Cayman Islands',
  'chequia':'Czechia','chinaregionadministrativaespecialdehongkong':'Hong Kong','hongkong':'Hong Kong',
  'cocoskeelingislas':'Cocos Islands','congorepublicadel':'Republic of the Congo',
  'coreanortereppopdemde':'North Korea','coreanorterepblicapopulardemocrticade':'North Korea',
  'republicapopulardemocr ticadecorea':'North Korea','coreasurrepblicade':'South Korea',
  'ctedivoire':'Ivory Coast','costademarfil':'Ivory Coast','curazao':'Curacao','espaa':'Spain',
  'federacionderusia':'Russia','estadosunidos':'United States of America','estadosunidosdeamerica':'United States of America',
  'trinidadytabago':'Trinidad and Tobago','reinounidodegranbretanaeirlandadelnorte':'United Kingdom',
  'paisesbajosreinodelos':'Netherlands','paisesbajos':'Netherlands','repblicadecorea':'South Korea','republicadecorea':'South Korea',
  'repblicademoldova':'Moldova','republicademoldova':'Moldova','venezuelarepublicabolivarianade':'Venezuela',
  'republicaunidadetanzania':'United Republic of Tanzania','tanzaniar eunida':'United Republic of Tanzania',
  'republicapopulardemocrticadecorea':'North Korea','republicapopulardemocraticadecorea':'North Korea',
  'iranrepublicaislamicadel':'Iran','iranrepislamicadel':'Iran','irlandaeire':'Ireland',
  'islasmarshall':'Marshall Islands','marshallislas':'Marshall Islands','islaturcasycaicos':'Turks and Caicos Islands',
  'turcasycaicosislas':'Turks and Caicos Islands','islasvrgenesbritnicas':'British Virgin Islands',
  'virgenesislasreinounido':'British Virgin Islands','islasvrgenesdelosestadosunidos':'United States Virgin Islands',
  'virgenesislasestadosunido':'United States Virgin Islands','kazajstan':'Kazakhstan','macao':'Macao',
  'macedonia':'North Macedonia','martinica':'Martinique','mauricio':'Mauritius','micronesiaestadosfederade':'Federated States of Micronesia',
  'nuevazelandia':'New Zealand','polinesiafrancesa':'French Polynesia','reunin':'Reunion',
  'republicaunidadetanzania':'United Republic of Tanzania','tanzanarepunidadetanzania':'United Republic of Tanzania',
  'samoaamericana':'American Samoa','sanvicenteylasgranadinas':'Saint Vincent and the Grenadines',
  'santalucia':'Saint Lucia','siriareparabede':'Syria','sudafricarepublicade':'South Africa',
  'swasilandia':'Eswatini','timorleste':'Timor-Leste','tunicia':'Tunisia','trkiye':'Turkey','turkiye':'Turkey',
  'singapur':'Singapore','chequia':'Czechia','repblicademoldova':'Moldova'
};
const normalizarGeo = value => String(value ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]/g,'');
const geoByName = new Map();
for (const feature of GEO.features) {
  const props = feature.properties || {}, name = props.NAME_ES || props.name || props.ADMIN;
  if (name) { geoByName.set(normalizarGeo(name), name); if (props.ADMIN) geoByName.set(normalizarGeo(props.ADMIN), name); if (props.NAME) geoByName.set(normalizarGeo(props.NAME), name); }
}
function geoCountryName(country) {
  const key = normalizarGeo(country), alias = mapAliases[key];
  return geoByName.get(key) || (alias ? geoByName.get(normalizarGeo(alias)) : null) || null;
}
function descriptionSubpartida(code, year = S.y) {
  const historic = X.descripciones.historico[String(year)] || {};
  return historic[code] || X.descripciones.vigente[code] || ('Subpartida arancelaria ' + code);
}
let chMapImp, chMapExp, chProd;
function renderCountryMap(flow) {
  const id = flow === 'imp' ? 'mapaImportaciones' : 'mapaExportaciones';
  const tableId = flow === 'imp' ? 'tablaMapaImp' : 'tablaMapaExp';
  const d = X[flow], valuesByRegion = new Map(), countries = new Map();
  let totalFlow = 0;
  for (const i of filas(flow, S.y)) {
    const countryId = d.c[i], value = d.v[i], name = nomC(countryId), region = geoCountryName(name);
    totalFlow += value;
    const item = countries.get(countryId) || { name, value: 0, region };
    item.value += value; countries.set(countryId, item);
    if (region) valuesByRegion.set(region, (valuesByRegion.get(region) || 0) + value);
  }
  const tableRows = [...countries.entries()].sort((a,b) => b[1].value - a[1].value);
  const label = flow === 'imp' ? 'país de origen' : 'país de destino';
  $(tableId).innerHTML = tableRows.length ? '<div class="tabla"><table><thead><tr><th>' + (flow === 'imp' ? 'Origen' : 'Destino') + '</th><th>Valor</th><th>Participación</th><th>Mapa</th></tr></thead><tbody>' + tableRows.map(([countryId,row]) =>
    '<tr><td><button type="button" data-country-id="' + countryId + '" aria-label="Filtrar por ' + esc(row.name) + '">' + esc(row.name) + '</button></td><td class="num">' + fM(row.value) + ' M</td><td class="num">' + pct(totalFlow ? row.value / totalFlow * 100 : 0) + '</td><td>' + (row.region ? 'En mapa' : 'Sin poligono') + '</td></tr>'
  ).join('') + '</tbody></table></div>' : '<p class="vacio">Sin datos con estos filtros.</p>';
  const mappedTotal = [...valuesByRegion.values()].reduce((sum,value) => sum + value,0);
  const coverageId = flow === 'imp' ? 'coberturaImp' : 'coberturaExp';
  $(coverageId).textContent = 'El mapa muestra ' + pct(totalFlow ? mappedTotal / totalFlow * 100 : 0) + ' del valor del flujo filtrado. Categor\u00edas o territorios sin pol\u00edgono se conservan en la tabla.';
  const data = [...valuesByRegion.entries()].map(([name,value]) => ({ name, value, label: name }));
  let chart = flow === 'imp' ? chMapImp : chMapExp;
  if (!chart) { chart = echarts.init($(id), null, { renderer:'svg' }); if (flow === 'imp') chMapImp = chart; else chMapExp = chart; }
  const max = Math.max(1,...data.map(item => item.value));
  chart.setOption({
    animationDuration: 800, tooltip: { trigger:'item', confine:true, backgroundColor:'#FFF4E6', borderColor:'#FC8900', borderWidth:1, borderRadius:12, padding:10, extraCssText:'box-shadow:0 10px 26px rgba(11,55,119,.18);',
      formatter: p => { if (!p.data || !p.data.value) return '<b>' + esc(p.name) + '</b><br>Sin valor bajo estos filtros';
        const share = totalFlow ? p.data.value / totalFlow * 100 : 0;
        return BEC.tooltip({ titulo:p.name, periodo:etiquetaPeriodo(S.y), valor:usd(p.data.value), descripcion:'Valor ' + (flow === 'imp' ? 'CIF de las importaciones según país de origen.' : 'FOB de las exportaciones según país de destino.'), interpretacion:pct(share) + ' del flujo total seleccionado; los países con nombres de origen equivalentes se agrupan en la misma geometría.', fuente:'DIAN; mapa Natural Earth.' });
      } },
    visualMap:{ min:0,max, left:8,bottom:8,orient:'horizontal',itemWidth:12,itemHeight:110, calculable:false, text:['Mayor valor','Menor valor'], textStyle:{color:cssv('--muted'),fontFamily:'IBM Plex Sans',fontSize:10}, inRange:{color:['#E3ECF8','#8AA9D5','#0B3777']}, seriesIndex:0 },
    series:[{ type:'map', map:'bec-world', data, roam:false, selectedMode:false, name: flow === 'imp' ? 'Importaciones CIF' : 'Exportaciones FOB',
      itemStyle:{areaColor:'#EDF1F7',borderColor:'#FFFFFF',borderWidth:.7}, emphasis:{label:{show:false},itemStyle:{areaColor:'#FC8900'}}, select:{disabled:true}, nameProperty:'NAME_ES' }]
  },true);
}
function renderMaps() { renderCountryMap('imp'); renderCountryMap('exp'); }

function renderTopProducts() {
  const d = X.exp, byCode = new Map(), totalExport = total('exp',S.y);
  for (const i of filas('exp',S.y)) {
    const code = d.s[i], row = byCode.get(code) || { value:0, chapter:d.p[i] };
    row.value += d.v[i]; byCode.set(code,row);
  }
  const top = [...byCode.entries()].sort((a,b) => b[1].value - a[1].value).slice(0,10).map(([code,row]) => ({code,...row,description:descriptionSubpartida(code)}));
  if (!chProd) chProd = echarts.init($('topProductos'),null,{renderer:'svg'});
  chProd.off('click'); chProd.on('click', p => { const item = top[p.dataIndex]; if (item) { S.p = item.chapter; render(); } });
  chProd.setOption({ animationDuration:850, grid:{left:innerWidth<=520?155:250,right:innerWidth<=520?66:64,top:18,bottom:48},
    tooltip:{trigger:'item',confine:true,backgroundColor:'#FFF4E6',borderColor:'#FC8900',borderWidth:1,borderRadius:12,padding:10,
      formatter:p => { const r=top[p.dataIndex]; if(!r) return ''; return BEC.tooltip({titulo:r.description,periodo:etiquetaPeriodo(S.y),valor:usd(r.value),descripcion:'Mercancía identificada por su subpartida arancelaria de 10 dígitos ('+r.code+').',interpretacion:pct(totalExport?r.value/totalExport*100:0)+' de las exportaciones filtradas; pertenece al capítulo '+D.productos[r.chapter][1]+'.',fuente:'DIAN; descripción de la correlativa arancelaria local.'}); }
    }, xAxis:{type:'value',name:'US$ millones',nameLocation:'middle',nameGap:28,axisLabel:{color:cssv('--muted'),formatter:v=>miles(v/1e6)},splitLine:{lineStyle:{color:cssv('--line')}}},
    yAxis:{type:'category',inverse:true,data:top.map(x=>x.description),axisLabel:{color:cssv('--ink'),align:'right',margin:8,width:innerWidth<=520?135:205,overflow:'truncate',formatter:v=>innerWidth<=520?(v.length>20?v.slice(0,19)+'?':v):(v.length>38?v.slice(0,37)+'...':v)},axisLine:{show:false},axisTick:{show:false}},
    series:[{type:'bar',data:top.map(x=>({value:x.value/1e6,code:x.code})),barMaxWidth:24,itemStyle:{color:cssv('--exp'),borderRadius:[0,5,5,0]},label:{show:true,position:'right',distance:4,color:cssv('--ink'),fontSize:innerWidth<=520?10:12,fontFamily:'IBM Plex Sans',formatter:p=>miles(p.value,1)+' M'}}]
  },true);
  $('tablaProductos').innerHTML=top.length?'<div class="tabla"><table><thead><tr><th>Producto / subpartida</th><th>Capítulo</th><th>Valor FOB</th><th>Participación</th></tr></thead><tbody>'+top.map(r=>'<tr><td><button type="button" data-chapter-id="'+r.chapter+'" aria-label="Filtrar por capítulo '+esc(D.productos[r.chapter][1])+'; producto '+esc(r.description)+'">'+esc(r.description)+' ('+r.code+')</button></td><td>'+esc(D.productos[r.chapter][1])+'</td><td class="num">'+fM(r.value)+' M</td><td class="num">'+pct(totalExport?r.value/totalExport*100:0)+'</td></tr>').join('')+'</tbody></table></div>':'<p class="vacio">Sin datos con estos filtros.</p>';
}

function csvCell(value) { return '"' + String(value ?? '').replace(/"/g,'""') + '"'; }
function descargarCSV() {
  const headers=['Flujo','A'+String.fromCharCode(241)+'o','Mes','Empresa','Pa'+String.fromCharCode(237)+'s de destino / origen','Cap'+String.fromCharCode(237)+'tulo arancelario','Subpartida','Descripci'+String.fromCharCode(243)+'n de producto','Aduana','Base de valoraci'+String.fromCharCode(243)+'n','Valor USD'];
  const lines=[headers.map(csvCell).join(';')];
  for (const f of ['exp','imp']) {
    const d=X[f];
    for (const i of filas(f,S.y)) {
      const code=String(d.s[i]).padStart(10,'0'), country=nomC(d.c[i]), chapter=D.productos[d.p[i]][1];
      const customs=X.aduanas[f][d.d[i]], value=Number(d.v[i]).toFixed(2).replace('.',',');
      lines.push([f==='exp'?'Exportaciones':'Importaciones',S.y,String(d.m[i]).padStart(2,'0'),D[f].empresas[d.e[i]],country,chapter,code,descriptionSubpartida(code),customs,f==='exp'?'FOB':'CIF',value].map(csvCell).join(';'));
    }
  }
  const blob=new Blob(['\ufeff'+lines.join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'}), url=URL.createObjectURL(blob), a=document.createElement('a');
  a.href=url; a.download='comercio_exterior_'+S.y+'_filtros.csv'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(url),1000);
}

function render() { syncFiltros(); renderKpis(); renderSankey(); renderTabla(); renderSerie(); renderRank(); renderMaps(); renderTopProducts(); }
async function cargarDetalle() {
  if (!('DecompressionStream' in window)) throw new Error('Este navegador no permite cargar el detalle comprimido del tablero.');
  const bytes=Uint8Array.from(atob(XZ),c=>c.charCodeAt(0));
  const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  X=await new Response(stream).json();
  echarts.registerMap('bec-world',GEO);
  indexarDetalle(); initFiltros(); render();
}
cargarDetalle().catch(error => { console.error(error); document.querySelector('main').insertAdjacentHTML('afterbegin','<p class="corte" role="alert">No fue posible cargar los datos del tablero. Abre la copia en un navegador actualizado.</p>'); });
addEventListener('resize', () => { chS && chS.resize(); chT && chT.resize(); chMapImp && chMapImp.resize(); chMapExp && chMapExp.resize(); chProd && chProd.resize(); renderSankey(); });
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', render);
