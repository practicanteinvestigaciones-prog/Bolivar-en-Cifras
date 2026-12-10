import re,sys
src=open("precios_5.html",encoding="utf-8").read()
R=[]
def rep(old,new,tag):
    global src
    n=src.count(old)
    if n!=1: print("FALLA",tag,"apariciones:",n); sys.exit(1)
    src=src.replace(old,new); R.append(tag)

rep("const S = { tema: 'ipc', c: CI, y: UY, m: UM, prod: null, dep: '13', yb: null, dv: 'casc' };",
"""const S = { tema: 'ipc', c: CI, prod: null, dep: '13', yb: null, dv: 'casc' };
/* Fecha propia de cada pestaña: Inflación llega al último mes del IPC; Bazurto, al último mes de toneladas.
   S.y y S.m leen y escriben la fecha de la pestaña abierta (Cultivos y ganado es anual y usa S.yb). */
const BY = D.b0 + Math.floor((D.abast.length - 1) / 12), BM = (D.abast.length - 1) % 12 + 1;
const LIM = { ipc: [UY, UM], baz: [BY, BM] }, FECHA = { ipc: { y: UY, m: UM }, baz: { y: BY, m: BM } };
const claveF = () => S.tema === 'baz' ? 'baz' : 'ipc', lim = () => LIM[claveF()];
Object.defineProperty(S, 'y', { get: () => FECHA[claveF()].y, set: v => { FECHA[claveF()].y = v; }, enumerable: true });
Object.defineProperty(S, 'm', { get: () => FECHA[claveF()].m, set: v => { FECHA[claveF()].m = v; }, enumerable: true });
const ultPrecioIdx = () => Object.values(D.precios).reduce((k, a) => Math.max(k, ultimoIdx(a[0])), -1);
const ultPrecioTxt = () => { const k = ultPrecioIdx(); return MES[k % 12] + ' de ' + (D.p0 + Math.floor(k / 12)); };""","estado por pestaña")

rep("$('fAnio').onchange = e => { S.y = +e.target.value; if (S.y === UY && S.m > UM) S.m = UM; render(); };",
    "$('fAnio').onchange = e => { S.y = +e.target.value; if (S.y === lim()[0] && S.m > lim()[1]) S.m = lim()[1]; render(); };","onchange año")

rep("""  $('fCiudad').value = S.c; $('fAnio').value = S.y;
  const meses = S.y === UY ? UM : 12;""",
"""  const [LY, LM] = lim(), y0 = S.tema === 'baz' ? D.b0 : A0;
  let anios = ''; for (let y = LY; y >= y0; y--) anios += '<option value="' + y + '">' + y + (y === LY ? ' (ene–' + MC[LM - 1] + ')' : '') + '</option>';
  $('fAnio').innerHTML = anios;
  if (S.y === LY && S.m > LM) S.m = LM;
  $('fCiudad').value = S.c; $('fAnio').value = S.y;
  const meses = S.y === LY ? LM : 12;""","syncFiltros")

rep("const INICIAL = { c: CI, y: UY, m: UM, dep: '13', dv: 'casc' };","const INICIAL = { c: CI, dep: '13', dv: 'casc' };","INICIAL")
rep("S.c === INICIAL.c && S.y === INICIAL.y && S.m === INICIAL.m &&","S.c === INICIAL.c && S.y === lim()[0] && S.m === lim()[1] &&","inicial")
rep("function restablecer() { Object.assign(S, INICIAL, { prod: prodInicial(), yb: null }); render(); }",
    "function restablecer() { FECHA.ipc = { y: UY, m: UM }; FECHA.baz = { y: BY, m: BM }; Object.assign(S, INICIAL, { prod: prodInicial(), yb: null }); render(); }","restablecer")

rep("""  if (S.tema !== 'agro' && S.y === UY) h += '<span class="etq">' + UY + ': datos hasta ' + MES[UM - 1] + '</span>';""",
"""  if (S.tema === 'ipc' && S.y === UY) h += '<span class="etq">' + UY + ': datos hasta ' + MES[UM - 1] + '</span>';
  if (S.tema === 'baz' && S.y === BY) { const k = ultPrecioIdx(), mismo = k === (BY - D.p0) * 12 + BM - 1;
    h += '<span class="etq">' + BY + ': toneladas hasta ' + MES[BM - 1] + (mismo ? '' : ' · precios hasta ' + MES[k % 12]) + '</span>'; }""","etiqueta")

rep("  if (y >= A0 && y <= UY && m >= 1 && m <= 12 && (y < UY || m <= UM)) { S.y = y; S.m = m; }",
"""  if (['ipc', 'baz', 'agro'].includes(h.get('t'))) S.tema = h.get('t');
  const [LY, LM] = lim();
  if (y >= (S.tema === 'baz' ? D.b0 : A0) && y <= LY && m >= 1 && m <= 12 && (y < LY || m <= LM)) { S.y = y; S.m = m; }""","leerHash")

rep("if (y >= A0 && ix(y, m) < NM) { S.y = y; S.m = m; render(); avisar('Mes cambiado a ' + MES[m - 1] + ' de ' + y); }",
    "if (y >= D.b0 && (y < BY || (y === BY && m <= BM))) { S.y = y; S.m = m; render(); avisar('Mes cambiado a ' + MES[m - 1] + ' de ' + y); }","clic toneladas")

old_f=re.search(r": S\.tema === 'baz' \? 'Precios mayoristas \(desde '.*?Fuente: DANE, SIPSA\.'\n",src,re.S)
if not old_f: print("FALLA fuente baz"); sys.exit(1)
src=src.replace(old_f.group(0),""": S.tema === 'baz' ? 'Precios mayoristas desde ' + D.p0 + ' hasta <b>' + ultPrecioTxt() + '</b> y llegada de toneladas desde ' + D.b0 + ' hasta <b>' + ab + '</b>, en Bazurto, Cartagena. Fuente: DANE, SIPSA.'
""",1); R.append("fuente baz")

old_p=re.search(r"\$\('pieDatos'\)\.innerHTML = '<b>Fuentes\.</b> DANE: IPC.*?ICA: censo pecuario\.' \+\n",src,re.S)
if not old_p: print("FALLA pieDatos"); sys.exit(1)
src=src.replace(old_p.group(0),"""$('pieDatos').innerHTML = (S.tema === 'ipc' ? '<b>Fuente.</b> DANE: IPC (hasta ' + MES[UM - 1] + ' de ' + UY + ').'
    : S.tema === 'baz' ? '<b>Fuente.</b> DANE: SIPSA, precios mayoristas (hasta ' + ultPrecioTxt() + ') y abastecimiento de Bazurto (hasta ' + ab + ').'
    : '<b>Fuentes.</b> UPRA: Evaluaciones Agropecuarias Municipales. ICA: censo pecuario.') +
""",1); R.append("pie fuentes")
rep("(dn ? ' Cifras del IPC y del abastecimiento cotejadas con publicaciones del DANE el '","(dn && S.tema !== 'agro' ? ' Cifras del IPC y del abastecimiento cotejadas con publicaciones del DANE el '","cotejo")

rep("""'<span class="d">' + lab + '</span>' + (v !== null && at(mn, i) && at(mxs, i)""",
"""'<span class="d">' + lab + '</span>' + (v === null && i > ultPrecioIdx() ? '<span class="d">Los precios llegan a ' + ultPrecioTxt() + '</span>' : '') + (v !== null && at(mn, i) && at(mxs, i)""","nota precio")
open("precios_6.html","w",encoding="utf-8").write(src); print("OK",R)
