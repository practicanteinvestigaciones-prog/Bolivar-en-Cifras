# =========================================================
# 09 v6 · Datos del tablero de construcción (agregados para el HTML). Cambia frente a 09_datos_tablero.R: lee las salidas de 14_correcciones_v6.R
# Lee solo data/final/*.csv (todo validado en 01-08) y escribe outputs/tablero_construccion/datos_tablero_v6.json
# Reglas: ELIC serie principal 2019+ con todos los municipios; serie larga 2005+ solo cobertura 77 (Cartagena y Magangué);
#         2026 = año corrido contra los mismos meses de 2025. Concreto solo 2024+ (quiebre de marco). Paralizadas solo total.
# =========================================================
suppressMessages({library(data.table); library(jsonlite)})
P <- Sys.getenv("BEC_CONSTRUCCION", ".trabajo_datos/construccion")
F <- function(x) fread(file.path(P, "data/final", x), encoding = "UTF-8")
r1 <- function(x) round(x, 1); r2 <- function(x) round(x, 2)
O <- list()

# ---- PIB y empleo ----
pib <- F("pib_construccion_dpto.csv")[, cod := sprintf("%02d", as.integer(cod))]
O$pib <- pib[, .(c = ifelse(departamento == "COLOMBIA", "00", cod), n = departamento, a = año, e = estado, va = r1(va_constr_corr), pct = pct_pib, cr = crec_real, nac = pct_nacional)]
emp <- F("empleo_construccion_dpto.csv")
O$emp <- emp[, .(n = departamento, a = año, ocu = round(ocu_construccion), pct = pct_construccion, inf = pct_informal, enc = encuestas)]

# ---- Licencias (ELIC) ----
e <- F("elic_mes_dpto.csv")[, cod_depto := sprintf("%02d", as.integer(cod_depto))]
ult <- e[, max(año * 100 + mes)]; ua <- ult %/% 100; um <- ult %% 100
O$elic_corte <- list(a = ua, m = um)
e[, grupo := fifelse(destino == "Vivienda", "Vivienda", "No residencial")]
e19 <- e[año >= 2019]
O$elic_dpto_anual <- e19[, .(area = sum(area), und = sum(unidades[destino == "Vivienda"]), viv = sum(area[destino == "Vivienda"])), by = .(c = cod_depto, n = departamento, a = año)]
O$elic_dpto_ac <- e19[año %in% c(ua - 1, ua) & mes <= um, .(area = sum(area), viv = sum(area[destino == "Vivienda"]), vis = sum(area[vis %in% c("VIS (sin VIP)", "VIP")])), by = .(c = cod_depto, n = departamento, a = año)]
# v5: departamento principal → series de licencias para todos los departamentos y municipios (13_datos_departamentos.R)
O$elic_dmes <- e19[, .(viv = sum(area[grupo == "Vivienda"]), nores = sum(area[grupo != "Vivienda"])), by = .(c = cod_depto, a = año, m = mes)]
# mes sin licencias = 0 (antes faltaba la fila y el promedio de 12 meses contaba filas, no meses)
O$elic_dmes <- O$elic_dmes[CJ(c = unique(O$elic_dmes$c), a = 2019L:as.integer(ua), m = 1:12)[a * 100 + m <= ult], on = .(c, a, m)][is.na(viv), viv := 0][is.na(nores), nores := 0][order(c, a, m)]
O$elic_dvis <- e19[destino == "Vivienda", .(area = sum(area), und = sum(unidades)), by = .(c = cod_depto, a = año, v = vis)][order(c, a)]
O$elic_dvis_ac <- e19[destino == "Vivienda" & mes <= um & año %in% c(ua - 1, ua), .(area = sum(area), und = sum(unidades)), by = .(c = cod_depto, a = año, v = vis)]
O$elic_ddest <- e19[, .(area = sum(area)), by = .(c = cod_depto, a = año, d = destino)][order(c, a)]
O$elic_ddest_ac <- e19[mes <= um & año %in% c(ua - 1, ua), .(area = sum(area)), by = .(c = cod_depto, a = año, d = destino)]
O$elic_dlarga <- F("elic_larga_dpto.csv")[, c := sprintf("%02d", as.integer(c))][]
O$elic_dlarga_m <- F("elic_larga_mpios.csv")[, .(c = sprintf("%02d", as.integer(c)), n)]
m <- readRDS(file.path(P, "data/final/elic_mes_mpio_colombia.rds"))
O$elic_mpio <- m[, .(area = sum(area), viv = sum(area[dest == "Vivienda"]), und = sum(und[dest == "Vivienda"])), by = .(c, d, n, a)][order(c, a)]
O$elic_mpio_ac <- m[m <= um & a %in% c(ua - 1, ua), .(area = sum(area), viv = sum(area[dest == "Vivienda"])), by = .(c, a)]
O$elic_mpio_vis <- m[dest == "Vivienda", .(und = sum(und)), by = .(c, a, v = vis)][und > 0]
O$elic_mpio_vis_ac <- m[dest == "Vivienda" & m <= um & a %in% c(ua - 1, ua), .(und = sum(und)), by = .(c, a, v = vis)][und > 0]

# ---- Censo de Edificaciones (áreas urbanas) ----
ce <- F("ceed_areas_estados_publicado_v6.csv")
ce[, nom := trimws(sub("[0-9]+$", "", sub("^Área urbana de |^Area urbana de |^Área metropolitana de |^Area metropolitana de ", "", area_txt)))]
NOMA <- c(BOGOTA = "Bogotá", MEDELLIN = "Medellín", CUNDINAMARCA = "Cundinamarca (municipios)", CALI = "Cali", BARRANQUILLA = "Barranquilla",
          BUCARAMANGA = "Bucaramanga", PEREIRA = "Pereira", ARMENIA = "Armenia", CARTAGENA = "Cartagena", IBAGUE = "Ibagué", CUCUTA = "Cúcuta", MANIZALES = "Manizales",
          VILLAVICENCIO = "Villavicencio", NEIVA = "Neiva", PASTO = "Pasto", POPAYAN = "Popayán", SANTA = "Santa Marta", TUNJA = "Tunja", VALLEDUPAR = "Valledupar",
          MONTERIA = "Montería", SINCELEJO = "Sincelejo", YOPAL = "Yopal", FLORENCIA = "Florencia")
ce <- ce[llave %in% names(NOMA)][, nom := NOMA[llave]]
O$ceed_areas <- ce[, .(k = llave, n = nom, a = año, t = trim, ini = proc_nuevas, cul = culminadas, proc = proc_total, par = par_total)]
cu <- F("ceed_areas_unidades_vis_publicado.csv")
O$ceed_uni <- cu[llave %in% names(NOMA), .(k = llave, a = año, t = trim, tipo, vis = vis_total, novis = novis_total, tot = total)]
cm <- F("ceed_cartagena_micro.csv")

# ---- Cemento y concreto ----
cem <- F("cemento_mes_dpto.csv")[, cod_depto := ifelse(depto_txt == "RESTO", "99", sprintf("%02d", as.integer(cod_depto)))]
O$cem <- cem[, .(c = cod_depto, n = depto_txt, a = año, m = mes, t = round(total), conc = round(concreteras), com = round(comercializacion_otros), cons = round(constructores))]
con <- F("concreto_mes_dpto.csv")[año >= 2024]
O$conc <- con[, .(n = departamento, a = año, m = mes, viv = round(vivienda), oc = round(obras_civiles), ed = round(edificaciones), ot = round(otros), t = round(total))]

# ---- Costos, precio y financiación ----
ic <- F("icoced_mes_dominio.csv")
O$icoced <- ic[, .(d = dominio, a = año, m = mes, i = indice, va = r2(var_anual), vac = r2(var_ano_corrido))]
gi <- F("icoced_grupos_insumos_oct2026.csv")
O$icoced_grupos <- gi[nivel == "grupo", .(d = dominio, g = grupo, peso, va = var_anual, ca = contr_anual)]
O$icoced_insumos <- gi[nivel == "insumo" & peso >= 0.3][order(-var_anual)][, .(d = dominio, g = grupo, i = insumo, peso, va = var_anual)]
O$ipvn <- F("ipvn_trim_area.csv")[, .(n = area, a = año, t = trim, i = indice, va = var_anual)]
fv <- F("fivi_trim_dpto.csv")
O$fivi <- fv[, .(n = departamento, a = año, t = trim, med = medida, tot = r1(total), nue = r1(nueva), usa = r1(usada))]


# códigos DIVIPOLA de departamento por nombre (empleo, concreto y FIVI vienen con nombre)
pbn <- unique(pib[departamento != "COLOMBIA", .(c = cod, departamento)])
nrm <- function(z) toupper(chartr("ÁÉÍÓÚÜÑáéíóúüñ", "AEIOUUNaeiouun", gsub("[^[:alpha:] ]", "", z)))
codn <- function(z) { k <- pbn$c[match(nrm(z), nrm(pbn$departamento))]; k[is.na(k) & nrm(z) %like% "BOGOTA"] <- "11"; k[is.na(k) & nrm(z) %like% "^VALLE"] <- "76"; k[is.na(k) & nrm(z) %like% "^N(OR)?TE"] <- "54"; k[is.na(k) & nrm(z) %like% "SAN ANDRES"] <- "88"; k }
for (k in c("emp", "conc", "fivi")) { O[[k]][, c := codn(n)]; cat(k, "sin código:", paste(unique(O[[k]][is.na(c), n]), collapse = ", "), "\n") }

# ---- ejercicios nuevos y piezas interactivas (10, 11) ----
O$dur_km <- F("duracion_obras_km.csv")[, .(k = area, s = segmento, t, st = sin_terminar)]
O$dur_res <- F("duracion_obras_resumen.csv")[, .(k = area, s = segmento, obras, med = mediana_trim, p75 = p75_trim, par = pct_paraliza, st8 = pct_sin_terminar_8t)]
O$reloj <- F("reloj_ciclo_dpto_v6.csv")[, .(c = sprintf("%02d", as.integer(c)), s = serie, a = año, t = trim, z, i = impulso, f = fase)]
# embudo por área urbana del CEED: licenciado (ELIC, municipios del área) vs iniciado / culminado (microdato CEED); 13_datos_departamentos.R
O$embudo <- F("embudo_areas_v6.csv")
O$reloj_est <- F("reloj_estabilidad_v6.csv")[, .(c = sprintf("%02d", as.integer(c)), s = serie, ig = igual, n = lecturas)]
O$ceed_mpios <- F("ceed_municipios_v6.csv")[, .(k, c = sprintf("%05d", as.integer(c)))][order(k, c)]   # 91 municipios, «Lista AU_AM»
# mapas: departamentos (MGN 2024 simplificado, del sistema) y municipios de Bolívar (MGN 2024, servicio DANE, simplificado a 0,003°)
gd <- fromJSON(file.path(Sys.getenv("BEC_GEIH", ".trabajo_datos/geih"), "data/aux/geo/mgn2024_departamentos_simplificado.geo.json"), simplifyVector = FALSE)
O$geo_dpto <- list(type = "FeatureCollection", features = lapply(gd$features, function(f) list(type = "Feature", properties = list(name = f$properties$DPTO, nom = f$properties$NOMBRE), geometry = f$geometry)))
gm <- fromJSON(file.path(P, "data/final/geo/mgn2024_municipios_colombia.geo.json"), simplifyVector = FALSE)   # 1.121 municipios (13_datos_departamentos.R)
O$geo_mpio <- gm

O$version <- format(Sys.Date(), "%d-%m-%Y")
dir.create(file.path(P, "outputs/tablero_construccion"), showWarnings = FALSE, recursive = TRUE)
out <- file.path(P, "outputs/tablero_construccion/datos_tablero_v6.json")
writeLines(toJSON(O, dataframe = "rows", auto_unbox = TRUE, na = "null", digits = NA), out, useBytes = TRUE)
cat("JSON:", round(file.size(out) / 1024), "KB; corte ELIC", ua, um, "\n")
for (k in names(O)) if (is.data.frame(O[[k]])) cat(sprintf("%-18s %6d filas\n", k, nrow(O[[k]])))
