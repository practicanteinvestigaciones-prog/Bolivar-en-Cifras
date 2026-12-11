# =========================================================
# 13 · Datos para el tablero con «departamento principal» (v5): todo lo que antes era solo de Bolívar, para cualquier departamento
# Entradas (ya validadas en 01-11): anex-ELIC-SerieTipoBaseMun-sep2026.xlsx (hoja «elic»), cemento_mes_dpto.csv, fivi_trim_dpto.csv,
#   ceed_micro_recorte.rds (microdato CEED con llave de área), ceed_areas_estados_publicado.csv, pib_construccion_dpto.csv (nombres y códigos),
#   data/raw/geo/mpios_dpto/*.geo.json (MGN 2024, servicio DIVIPOLA del DANE, capa 317, simplificado 0,003°)
# Salidas (data/final): elic_mes_mpio_colombia.rds · elic_larga_dpto.csv · elic_larga_mpios.csv · reloj_ciclo_dpto.csv · embudo_areas.csv
#   y data/final/geo/mgn2024_municipios_colombia.geo.json
# Controles: Bolívar debe salir idéntico a lo ya validado (elic_mes_dpto.csv, reloj_ciclo.csv, embudo de 09).
# =========================================================
suppressMessages({library(readxl); library(data.table); library(jsonlite)})
P <- Sys.getenv("BEC_CONSTRUCCION", ".trabajo_datos/construccion")
OUT <- file.path(P, "data/final"); F <- function(x) fread(file.path(OUT, x), encoding = "UTF-8")
q <- function(a, t) a * 4 + t - 1

# ---- 1) licencias por municipio, todo el país ----
f_base <- file.path(P, "data/raw/ELIC/anex-ELIC-SerieTipoBaseMun-sep2026.xlsx")
e <- as.data.table(read_excel(f_base, sheet = "elic"))
e[, `:=`(mes = as.integer(mes), cod_divipola = paste0(cod_depto, cod_muni))]
mun <- as.data.table(read_excel(f_base, sheet = "lista municipios")); setnames(mun, tolower(names(mun)))
DEST <- c("Vivienda", "Industria", "Oficina", "Bodega", "Comercio", "Alojamiento", "Educación", "Salud - asistencial",
          "Administración pública", "Religioso", "Social", "Otro")
e[, destino_txt := DEST[destino]]
e[, vis_txt := fcase(VIS_NVIS == 0, "No aplica", VIS_NVIS == 1, "VIS (sin VIP)", VIS_NVIS == 2, "No VIS", VIS_NVIS == 3, "VIP")]
chk <- merge(e[, .(a13 = sum(area)), by = .(cod_depto, año)],
             F("elic_mes_dpto.csv")[, .(a01 = sum(area)), by = .(cod_depto = sprintf("%02d", as.integer(cod_depto)), año)], by = c("cod_depto", "año"))
cat("Control ELIC vs elic_mes_dpto.csv:", nrow(chk), "dpto-año; máx |dif| =", chk[, max(abs(a13 - a01))], "\n"); stopifnot(chk[, max(abs(a13 - a01))] == 0)
mm <- e[año >= 2019, .(area = sum(area), und = sum(unidades)), by = .(c = cod_divipola, d = cod_depto, a = año, m = mes, dest = destino_txt, vis = vis_txt)]
mm <- merge(mm, mun[, .(c = paste0(cod_depto, cod_muni), n = municipio)], by = "c", all.x = TRUE)
cat("Municipios con licencias 2019+:", uniqueN(mm$c), "; sin nombre:", mm[is.na(n), uniqueN(c)], "\n")
saveRDS(mm, file.path(OUT, "elic_mes_mpio_colombia.rds"))
ua <- e[, max(año)]
# serie larga: municipios con cobertura desde 2005 («77») en cada departamento
lg <- e[cobertura == "77" & año < ua, .(viv = sum(area[destino_txt == "Vivienda"]), nores = sum(area[destino_txt != "Vivienda"])), by = .(c = cod_depto, a = año)][order(c, a)]
fwrite(lg, file.path(OUT, "elic_larga_dpto.csv"), bom = TRUE)
lm <- merge(unique(e[cobertura == "77", .(c = cod_depto, cm = cod_divipola)]), mun[, .(cm = paste0(cod_depto, cod_muni), n = municipio)], by = "cm")
fwrite(lm[order(c, n)], file.path(OUT, "elic_larga_mpios.csv"), bom = TRUE)
cat("Serie larga: municipios por dpto ->", paste(lm[, .N, by = c][, paste0(c, ":", N)], collapse = " "), "\n")

# ---- 2) reloj del ciclo por departamento (mismo método que 11_reloj_ciclo.R) ----
AREA <- c("05" = "MEDELLIN", "08" = "BARRANQUILLA", "11" = "BOGOTA", "13" = "CARTAGENA", "15" = "TUNJA", "17" = "MANIZALES", "18" = "FLORENCIA",
          "19" = "POPAYAN", "20" = "VALLEDUPAR", "23" = "MONTERIA", "25" = "CUNDINAMARCA", "41" = "NEIVA", "47" = "SANTA", "50" = "VILLAVICENCIO",
          "52" = "PASTO", "54" = "CUCUTA", "63" = "ARMENIA", "66" = "PEREIRA", "68" = "BUCARAMANGA", "70" = "SINCELEJO", "73" = "IBAGUE", "76" = "CALI", "85" = "YOPAL")
NOMA <- c(BOGOTA = "Bogotá", MEDELLIN = "Medellín", CUNDINAMARCA = "Cundinamarca (municipios)", CALI = "Cali", BARRANQUILLA = "Barranquilla",
          BUCARAMANGA = "Bucaramanga", PEREIRA = "Pereira", ARMENIA = "Armenia", CARTAGENA = "Cartagena", IBAGUE = "Ibagué", CUCUTA = "Cúcuta", MANIZALES = "Manizales",
          VILLAVICENCIO = "Villavicencio", NEIVA = "Neiva", PASTO = "Pasto", POPAYAN = "Popayán", SANTA = "Santa Marta", TUNJA = "Tunja", VALLEDUPAR = "Valledupar",
          MONTERIA = "Montería", SINCELEJO = "Sincelejo", YOPAL = "Yopal", FLORENCIA = "Florencia")
el <- e[cobertura != "1000+" & año >= 2014]
s1 <- el[, .(v = sum(area[destino_txt == "Vivienda"])), by = .(c = cod_depto, p = q(año, (mes - 1) %/% 3 + 1))][, serie := "Licencias de vivienda (m²)"]
s2 <- el[, .(v = sum(area[destino_txt != "Vivienda"])), by = .(c = cod_depto, p = q(año, (mes - 1) %/% 3 + 1))][, serie := "Licencias no residenciales (m²)"]
ce <- F("cemento_mes_dpto.csv")[depto_txt != "RESTO" & año >= 2014][, c := sprintf("%02d", as.integer(cod_depto))]
s3 <- ce[, .(v = sum(total), nm = .N), by = .(c, p = q(año, (mes - 1) %/% 3 + 1))][nm == 3][, nm := NULL][, serie := "Cemento despachado (t)"]
mc <- readRDS(file.path(OUT, "ceed_micro_recorte.rds"))
ob <- mc[estado == "proc_nuevas" & ANO_CENSO >= 2014 & !is.na(llave), .(v = sum(as.numeric(AREATOTCO2))), by = .(llave, p = q(ANO_CENSO, TRIMESTRE))]
pu <- F("ceed_areas_estados_publicado.csv")
ob <- rbind(ob, pu[, .(llave, p = q(año, trim), v = proc_nuevas)][!ob, on = .(llave, p)])
s4 <- rbindlist(lapply(names(AREA), function(d) ob[llave == AREA[[d]], .(c = d, p, v, serie = paste0("Obras iniciadas en ", NOMA[[AREA[[d]]]], " (m²)"))]))
pb <- unique(F("pib_construccion_dpto.csv")[departamento != "COLOMBIA", .(c = sprintf("%02d", as.integer(cod)), departamento)])
norm <- function(x) toupper(chartr("ÁÉÍÓÚÜÑáéíóúüñ", "AEIOUUNaeiouun", gsub("[^[:alpha:] ]", "", x)))
fv <- F("fivi_trim_dpto.csv")[medida == "numero" & año >= 2014]
fv[, c := pb$c[match(norm(departamento), norm(pb$departamento))]]
fv[is.na(c) & norm(departamento) %like% "BOGOTA", c := "11"]; fv[is.na(c) & norm(departamento) %like% "VALLE", c := "76"]; fv[is.na(c) & norm(departamento) %like% "^N(OR)?TE", c := "54"]
cat("FIVI sin código:", paste(unique(fv[is.na(c), departamento]), collapse = ", "), "\n")
s5 <- fv[!is.na(c), .(c, p = q(año, trim), v = total)][, serie := "Créditos de vivienda (número)"]
S <- rbindlist(list(s1, s2, s3, s4, s5), use.names = TRUE)[order(c, serie, p)]
hp <- function(y, l = 1600) { n <- length(y); D <- diff(diag(n), differences = 2); as.numeric(solve(diag(n) + l * crossprod(D), y)) }
S[, s4 := frollsum(v, 4), by = .(c, serie)]
S <- S[!is.na(s4)]
ok <- S[, .(ok = all(s4 > 0) & .N >= 20), by = .(c, serie)][ok == TRUE]   # sin ceros (el logaritmo no existe) y con al menos 5 años
cat("Series descartadas (ceros o muy cortas):", nrow(S[, .N, by = .(c, serie)]) - nrow(ok), "\n")
S <- S[ok, on = .(c, serie)][, ok := NULL]
S[, ly := log(s4)][, tend := hp(ly), by = .(c, serie)][, brecha := ly - tend]
S[, z := (brecha - mean(brecha)) / sd(brecha), by = .(c, serie)][, imp := z - shift(z), by = .(c, serie)]
S[, fase := fcase(z >= 0 & imp >= 0, "Auge", z >= 0 & imp < 0, "Desaceleración", z < 0 & imp < 0, "Contracción", z < 0 & imp >= 0, "Recuperación")]
S[, `:=`(año = p %/% 4, trim = p %% 4 + 1)]
rel <- S[año >= 2015 & !is.na(imp), .(c, serie, año, trim, z = round(z, 3), impulso = round(imp, 3), fase)]
fwrite(rel, file.path(OUT, "reloj_ciclo_dpto.csv"), bom = TRUE)
v <- merge(rel[c == "13"], F("reloj_ciclo.csv"), by = c("serie", "año", "trim"))
cat("Control reloj Bolívar vs reloj_ciclo.csv:", nrow(v), "de", nrow(F("reloj_ciclo.csv")), "puntos; máx |dif z| =", v[, max(abs(z.x - z.y))], "; fases distintas:", v[fase.x != fase.y, .N], "\n")
cat("Series por departamento:", paste(rel[, uniqueN(serie), by = c][, paste0(c, ":", V1)], collapse = " "), "\n")

# ---- 3) viaje de 100 m² por área urbana del CEED (licenciado ELIC en los municipios del área vs iniciado/culminado del microdato) ----
mpA <- unique(mc[!is.na(llave) & DPTO_MPIO > 0, .(llave, c = sprintf("%05d", DPTO_MPIO))])
licA <- merge(e[año >= 2015, .(lic = sum(area)), by = .(c = cod_divipola, a = año)], mpA, by = "c")[, .(lic = sum(lic)), by = .(k = llave, a)]
obA <- mc[ANO_CENSO >= 2015 & !is.na(llave), .(ini = sum(as.numeric(AREATOTCO2[estado == "proc_nuevas"])), cul = sum(as.numeric(AREATOTCO2[estado == "culminadas"])), nt = uniqueN(TRIMESTRE)), by = .(k = llave, a = ANO_CENSO)]
emb <- merge(licA, obA, by = c("k", "a"))[nt == 4][, nt := NULL][k %in% names(NOMA)][order(k, a)]
fwrite(emb, file.path(OUT, "embudo_areas.csv"), bom = TRUE)
au <- c("13001", "13836", "13222")
ref <- merge(e[cod_divipola %in% au & año >= 2015, .(lic = sum(area)), by = .(a = año)],
             F("ceed_cartagena_micro.csv")[año >= 2015, .(ini = sum(area[estado == "proc_nuevas"]), cul = sum(area[estado == "culminadas"])), by = .(a = año)], by = "a")
v <- merge(emb[k == "CARTAGENA"], ref, by = "a")
cat("Control embudo Cartagena:", nrow(v), "años; máx |dif| lic/ini/cul =", v[, max(abs(lic.x - lic.y))], v[, max(abs(ini.x - ini.y))], v[, max(abs(cul.x - cul.y))], "\n")
cat("Municipios por área:", paste(mpA[, .N, by = llave][, paste0(llave, ":", N)], collapse = " "), "\n")

# ---- 4) mapa municipal nacional ----
fs <- list.files(file.path(P, "data/raw/geo/mpios_dpto"), pattern = "geo.json$", full.names = TRUE)
rd <- function(g) if (is.list(g)) lapply(g, rd) else round(g, 3)
feats <- unlist(lapply(fs, function(f) lapply(fromJSON(f, simplifyVector = FALSE)$features, function(x)
  list(type = "Feature", properties = list(name = x$properties$MPIO_CDPMP, nom = x$properties$MPIO_CNMBR, d = x$properties$DPTO_CCDGO), geometry = list(type = x$geometry$type, coordinates = rd(x$geometry$coordinates))))), recursive = FALSE)
dir.create(file.path(OUT, "geo"), showWarnings = FALSE)
writeLines(toJSON(list(type = "FeatureCollection", features = feats), auto_unbox = TRUE, digits = NA), file.path(OUT, "geo/mgn2024_municipios_colombia.geo.json"), useBytes = TRUE)
cat("Mapa municipal:", length(feats), "municipios;", round(file.size(file.path(OUT, "geo/mgn2024_municipios_colombia.geo.json")) / 1024), "KB; sin nombre:",
    sum(vapply(feats, function(x) is.null(x$properties$nom), TRUE)), "; en ELIC sin mapa:", length(setdiff(unique(mm$c), vapply(feats, function(x) x$properties$name, ""))), "\n")
