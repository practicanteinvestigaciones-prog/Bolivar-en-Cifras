"""Página web de SALUD (Encargo 12): lee los CSV finales de salud y genera un HTML autónomo.

Cinco pestañas: aseguramiento, vacunación, mortalidad, capacidad instalada y estado de la red.
El script NO modifica ningún CSV: solo lee, agrega, comprueba totales y escribe `salud.html`.

Rutas (se pueden cambiar con variables de entorno):
  BEC_PROCESADO  carpeta `2_Datos\\procesado` (o la `CSV_Indicadores` de Marcela, que tiene las mismas subcarpetas)
  BEC_GEO        archivo `bolivar_municipios.geojson` (por defecto `<procesado>\\_geo\\...` o `Prototipo_web\\geo\\...`)
  BEC_SALIDA     carpeta donde se escribe `salud.html` (por defecto, la carpeta de este script)

Datos personales: el REPS trae el nombre de cada prestador y de cada sede. Muchos prestadores son
profesionales independientes (personas naturales), así que el script NO lleva ningún nombre de prestador
ni de sede de capacidad instalada al HTML: solo municipio, naturaleza jurídica, grupo, concepto y cantidad,
y el número de sedes y prestadores por municipio.
"""
import json, os, pathlib, re, sys, unicodedata
import pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit_tableros_revision import integrar_salud

AQUI = pathlib.Path(__file__).resolve().parent
COMPARTIDA = pathlib.Path(r'G:\Unidades compartidas\CEDEC\DIE 2026\01_Proyectos\bolivar_en_cifras\2_Datos\procesado')
PROC = pathlib.Path(os.environ.get('BEC_PROCESADO', AQUI.parent / 'CSV_Indicadores'))
SAL = PROC / 'salud'
SALIDA = pathlib.Path(os.environ.get('BEC_SALIDA', AQUI))
GEO = os.environ.get('BEC_GEO')
if GEO:
    GEO = pathlib.Path(GEO)
else:
    for g in [PROC / '_geo' / 'bolivar_municipios.geojson', PROC.parent / 'Prototipo_web' / 'geo' / 'bolivar_municipios.geojson']:
        if g.exists():
            GEO = g
            break
PLANTILLA = AQUI / 'plantilla_salud.html'
CARIBE = ['08', '13', '20', '23', '44', '47', '70', '88']
ANIO_POB = 2026              # año de población para «por 1.000 habitantes» (= año del corte del REPS)
CORTE_REPS = '7-dic-2026'


def leer(nombre, carpeta=SAL):
    return pd.read_csv(carpeta / nombre, sep=';', decimal=',', dtype={'cod_divipola': str}, encoding='utf-8-sig')


def num(x, nd=None):
    if pd.isna(x):
        return None
    x = float(x)
    return round(x, nd) if nd is not None else (int(x) if x == int(x) else x)


chequeos = {}
raros = []

# ---------- territorio ----------
ter = leer('dim_territorio.csv', PROC / '_dimensiones')
NOM = dict(zip(ter.cod_divipola, ter.nombre))
NOM['88'] = 'San Andrés y Providencia'
NOM['00'] = 'Colombia'

# ---------- 1. aseguramiento ----------
af = leer('fact_afiliacion.csv')
pv = af.pivot_table(index=['cod_divipola', 'id_año'], columns='medidas', values='Valor', aggfunc='sum').reset_index()
REG = ['Contributivo', 'Subsidiado', 'Excepción & Especiales']
dif = (pv[REG].sum(axis=1) - pv['Afiliados']).abs()
chequeos['afiliacion_regimenes_igual_afiliados'] = f'{int((dif < 1).sum())} de {len(pv)}'
chequeos['afiliacion_mayor_100'] = int((pv['Afiliados'] > pv['Población DANE']).sum())
AF = {}
for d, g in pv.groupby('cod_divipola'):
    AF[d] = [[int(r['id_año'])] + [num(r[c]) for c in REG + ['Afiliados', 'Población DANE']] for _, r in g.sort_values('id_año').iterrows()]

# ---------- 2. vacunación (solo departamento; la municipal no está aprobada) ----------
va = leer('fact_vacunacion.csv')
CORTO = {'BCG': 'BCG (recién nacido)', 'PENTA3': 'Pentavalente, 3.ª dosis', 'R2D': 'Rotavirus, 2.ª dosis', 'N2Dm': 'Neumococo, 2.ª dosis',
         'TV': 'Triple viral, 1 año', 'FA': 'Fiebre amarilla', 'HA.UD': 'Hepatitis A', 'DPT.1R': 'DPT, 1.er refuerzo (18 meses)',
         'TVR18M': 'Triple viral, refuerzo 18 meses', 'DPT.2R': 'DPT, 2.º refuerzo (5 años)', 'VAR2REF5A': 'Varicela, refuerzo 5 años',
         'TdaP_Gest': 'Tdap en gestantes'}
ORDEN_BIO = list(CORTO)
bios = va[['cod_biologico', 'biológico']].drop_duplicates().set_index('cod_biologico')['biológico'].to_dict()
assert set(bios) == set(ORDEN_BIO), set(bios) ^ set(ORDEN_BIO)
FUENTES = sorted(va.fuente.dropna().unique())
NOTAS = sorted(va.nota_fuente.dropna().unique())
VAC = []
for _, r in va.iterrows():
    per = str(int(r['id_año'])) if r['corte'] == 'anual' else str(r['corte'])
    VAC.append([r.cod_divipola, per, ORDEN_BIO.index(r.cod_biologico), num(r.cobertura, 6),
                FUENTES.index(r.fuente) if pd.notna(r.fuente) else -1, NOTAS.index(r.nota_fuente) if pd.notna(r.nota_fuente) else -1])
# municipios de Bolívar (ENCARGO_8_1: repositorio del Ministerio; 2020 con observación); solo años completos
vm = leer('fact_vacunacion_municipio.csv'); vm = vm[vm['corte'] == 'anual']
NOTASM = sorted(vm.nota_fuente.dropna().unique())
VACM = [[r.cod_divipola, str(int(r['id_año'])), ORDEN_BIO.index(r.cod_biologico), num(r.cobertura, 6), NOTASM.index(r.nota_fuente) if pd.notna(r.nota_fuente) else -1] for _, r in vm.iterrows()]
chequeos['vacunacion_municipal_filas'] = len(VACM)
chequeos['vacunacion_filas'] = len(VAC)
chequeos['vacunacion_mayor_100'] = int((va.cobertura > 1).sum())
chequeos['vacunacion_periodos'] = sorted(set(v[1] for v in VAC))

# ---------- 3. mortalidad (DANE, Estadísticas Vitales) ----------
ind = leer('indicadores_mortalidad_eevv.csv')
md = leer('fact_mortalidad_eevv_departamento.csv')
mm = leer('fact_mortalidad_eevv_municipio.csv')


def escala(u):
    return 100000 if '100.000' in u else 1000


MI = [[int(r.id_indicador), r.indicador, r.unidad, r.definicion, r.fuente, escala(r.unidad)] for r in ind.itertuples()]
PRELIM = sorted(int(y) for y in md.loc[md.Estado_cifra.str.lower().str.startswith('prelim'), 'id_año'].unique())
fila = lambda r: [r.cod_divipola, int(r.id_año), int(r.id_indicador), num(r.numerador), num(r.denominador), num(r.valor, 4)]
MD = [fila(r) for r in md.itertuples()]
MM = [fila(r) for r in mm.itertuples()]
s = mm.groupby(['id_año', 'id_indicador'])[['numerador', 'denominador']].sum()
b = md[md.cod_divipola == '13'].set_index(['id_año', 'id_indicador'])[['numerador', 'denominador']]
j = s.join(b, rsuffix='_dep')
chequeos['mortalidad_suma_municipios_igual_bolivar'] = f"{int(((j.numerador == j.numerador_dep) & (j.denominador == j.denominador_dep)).sum())} de {len(j)}"
# valor publicado = numerador / denominador × escala (comprobación de la fórmula)
k = mm.id_indicador.map({m[0]: m[5] for m in MI})
calc = (mm.numerador / mm.denominador * k).round(2)
chequeos['mortalidad_valor_igual_formula'] = f"{int(((calc - mm.valor.round(2)).abs() < 0.011).sum())} de {len(mm)}"
chequeos['mortalidad_ceros_municipales'] = int((mm.numerador == 0).sum())
chequeos['mortalidad_anios_preliminares'] = PRELIM

# ---------- 4. capacidad instalada (REPS) ----------
ca = leer('fact_capinstalada.csv')
tot = ca.groupby('grupo_capacidad').cantidad.sum()
chequeos['capacidad_totales'] = {g: int(v) for g, v in tot.items()}
chequeos['capacidad_municipios'] = int(ca.cod_divipola.nunique())
chequeos['capacidad_registros_por_naturaleza'] = ca.naju_nombre.value_counts().to_dict()
CAP = [[r.cod_divipola, r.grupo_capacidad, r.coca_nombre, r.naju_nombre, int(r.cantidad)]
       for r in ca.groupby(['cod_divipola', 'grupo_capacidad', 'coca_nombre', 'naju_nombre'], as_index=False).cantidad.sum().itertuples()]
assert sum(x[4] for x in CAP) == int(ca.cantidad.sum())
SEDES = {m: [int(g[['nombre_prestador', 'sede_nombre']].drop_duplicates().shape[0]), int(g.nombre_prestador.nunique())] for m, g in ca.groupby('cod_divipola')}
chequeos['capacidad_sedes_prestadores'] = [int(ca[['nombre_prestador', 'sede_nombre']].drop_duplicates().shape[0]), int(ca.nombre_prestador.nunique())]
# población 2025 por municipio (DANE, proyecciones; CSV de Demografía, separador «,»)
dem = pd.read_csv(PROC / 'Demografia' / 'demografia.csv', dtype={'cod_divipola': str}, usecols=['cod_divipola', 'id_año', 'Total Hombres', 'Total Mujeres'])
dem = dem[(dem.id_año == ANIO_POB) & dem.cod_divipola.str.startswith('13') & (dem.cod_divipola.str.len() == 5)]
POB = {r.cod_divipola: int(r._3 + r._4) for r in dem.itertuples()}
chequeos['poblacion_municipios'] = len(POB)

# ---------- 5. estado de la red pública ----------
er = leer('fact_estado_red.csv')
RED = []
for i, r in er.iterrows():
    fila_csv = i + 2  # fila 1 = encabezado
    ac = r['año_construccion']
    if pd.notna(ac) and not (1800 <= ac <= 2025):
        raros.append({'archivo': 'fact_estado_red.csv', 'fila': fila_csv, 'columna': 'año_construccion', 'valor': num(ac),
                      'municipio': r.Municipio, 'sede': r.sede, 'esperado': 'un año entre 1800 y 2025'})
        ac = None
    ar = r['año_remodelacion']
    if pd.notna(ar) and not (1800 <= ar <= 2025):
        raros.append({'archivo': 'fact_estado_red.csv', 'fila': fila_csv, 'columna': 'año_remodelacion', 'valor': num(ar), 'municipio': r.Municipio, 'sede': r.sede, 'esperado': 'un año entre 1800 y 2025'})
        ar = None
    p = [r.pct_buen_estado, r.pct_regular_estado, r.pct_mal_estado]
    if abs(sum(x for x in p if pd.notna(x)) - 100) > 0.5:
        raros.append({'archivo': 'fact_estado_red.csv', 'fila': fila_csv, 'columna': 'pct_buen/regular/mal_estado', 'valor': '+'.join(str(num(x)) for x in p),
                      'municipio': r.Municipio, 'sede': r.sede, 'esperado': 'que sumen 100'})
    RED.append([r.cod_divipola, str(r.sede).strip().title(), str(r.edificio).strip().title(), num(r.numero_pisos), num(r.area_construida_m2), num(ac), num(ar),
                num(r.pct_buen_estado), num(r.pct_regular_estado), num(r.pct_mal_estado), r.estudio_vulnerabilidad, r.refuerzo_estructural,
                r.tipo_intervencion if pd.notna(r.tipo_intervencion) else None, r.causa_deterioro if pd.notna(r.causa_deterioro) else None,
                r.uso if pd.notna(r.uso) else None, r.licenciamiento, r.sistema_constructivo, str(r.codigo_habilitacion)])
chequeos['red_edificios_sedes_municipios'] = [len(er), int(er.codigo_habilitacion.nunique()), int(er.cod_divipola.nunique())]
chequeos['red_nombres_de_sede_distintos'] = int(er.sede.nunique())
chequeos['red_anios_construccion_fuera'] = sum(1 for x in raros if x['columna'] == 'año_construccion')

# ---------- 6. servicios habilitados por municipio (REPS, último corte) ----------
sv = leer('fact_servicios.csv'); sv = sv[sv.corte == sv.corte.max()]
SERV = {}
for x in sv.itertuples():
    SERV.setdefault(x.cod_divipola, {}).setdefault(x.servicio, [x.grupo, {}])[1][x.naturaleza] = [int(x.sedes_en_sede), int(x.sedes_otra_modalidad)]
se = leer('fact_sedes.csv'); se = se[se.corte == se.corte.max()]
NSED = {m: {r.naturaleza: int(r.sedes) for r in g.itertuples()} for m, g in se.groupby('cod_divipola')}
CORTE_SERV = pd.to_datetime(sv.corte.max())
CORTE_SERV = f"{CORTE_SERV.day}-{'ene feb mar abr may jun jul ago sep oct nov dic'.split()[CORTE_SERV.month - 1]}-{CORTE_SERV.year}"
chequeos['servicios_municipios'] = [len(SERV), len(NSED)]

# ---------- informalidad laboral por departamento (mismos datos del tablero de Mercado Laboral) ----------
INF = {}
for f in sorted((PROC / 'Desempleo' / 'tablero_v3c').glob('retrato_informal_v2_*.csv')):
    ri = pd.read_csv(f, dtype={'cod_divipola': str}, encoding='utf-8-sig')
    for x in ri[(ri.corte == 'total') & ri.cod_divipola.isin(CARIBE)].itertuples():
        INF.setdefault(str(x.id_año), {})[x.cod_divipola] = num(x.pct_informal, 2)
chequeos['informalidad_caribe'] = {a: len(v) for a, v in INF.items()}

# ---------- datos al HTML ----------
geo = json.loads(GEO.read_text(encoding='utf-8'))
cods_geo = {f['properties']['cod_divipola'] for f in geo['features']}
chequeos['geo_municipios_igual_datos'] = cods_geo == set(mm.cod_divipola) == set(POB)
MUN = sorted(set(mm.cod_divipola), key=lambda c: (c != '13001', NOM.get(c, c)))
D = dict(nom={c: NOM.get(c, c) for c in ['00'] + CARIBE + MUN}, caribe=CARIBE, mun=MUN,
         af=AF, vac=VAC, vacm=VACM, notasm=NOTASM, bios=[[c, CORTO[c], bios[c]] for c in ORDEN_BIO], fuentes=FUENTES, notas=NOTAS,
         mi=MI, md=MD, mm=MM, prelim=PRELIM, cap=CAP, sedes=SEDES, pob=POB, anio_pob=ANIO_POB, corte_reps=CORTE_REPS,
         red=[], inf=INF, serv=SERV, nsedes=NSED, corte_serv=CORTE_SERV, chequeos=chequeos, geo=geo)
html = PLANTILLA.read_text(encoding='utf-8').replace('/*__DATA__*/null', json.dumps(D, ensure_ascii=False, separators=(',', ':')))
SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / 'salud.html').write_text(html, encoding='utf-8')
integrar_salud(SALIDA / 'salud.html')
# lo raro de la fuente, para la bitácora (no se publica en la página)
print(len(raros), 'datos raros de la fuente (ver bitácora del Encargo 12)')
print(json.dumps(chequeos, ensure_ascii=False, indent=1))
print('raros:', len(raros))
print('ok', round(len(html.encode()) / 1024), 'KB')
