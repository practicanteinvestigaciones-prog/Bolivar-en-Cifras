# =========================================================
# 14 · Correcciones de la v6, después de la auditoría interna del 10-dic-2026
# A1 Medellín: el anexo parte el nombre del área en dos renglones; aquí cada área se arma por bloque (reinicio de la serie), no por renglón.
# B1 Reloj, obras iniciadas: series PUBLICADAS de cobertura constante (antes: microdato + anexo, con municipios que entran en el camino).
# B2 Reloj, licencias: desde 2015 (los municipios del grupo 302 entran en ene-2015; antes se incluía 2014).
# B3 Estabilidad: cuántas veces la fase leída en su momento coincide con la que se lee hoy.
# B4 Viaje de 100 m²: iniciado y culminado PUBLICADOS, contra licencias de los mismos municipios de cada serie.
# B5 Meses y trimestres sin licencias cuentan como cero.
# Entradas: anex-CEED-EstructuraSeriesMun-IIItrim2026.xlsx, anex-CEED-SerieTipoBaseCausada-IIItrim2026.xlsx («Lista AU_AM»),
#   anex-ELIC-SerieTipoBaseMun-sep2026.xlsx, cemento_mes_dpto.csv, fivi_trim_dpto.csv, ceed_micro_recorte.rds (solo códigos de municipio)
# Salidas (data/final): ceed_areas_estados_publicado_v6.csv · reloj_ciclo_dpto_v6.csv · reloj_estabilidad_v6.csv · embudo_areas_v6.csv · ceed_municipios_v6.csv
# No toca los archivos de la v5.
# =========================================================
suppressMessages({library(readxl); library(data.table)})
P <- Sys.getenv("BEC_CONSTRUCCION", ".trabajo_datos/construccion")
OUT <- file.path(P, "data/final"); F <- function(x) fread(file.path(OUT, x), encoding = "UTF-8")
q <- function(a, t) a * 4L + t - 1L
nz <- function(x) toupper(chartr("ÁÉÍÓÚÜÑáéíóúüñ", "AEIOUUNaeiouun", x))
NOMA <- c(BOGOTA = "Bogotá", MEDELLIN = "Medellín", CUNDINAMARCA = "Cundinamarca (municipios)", CALI = "Cali", BARRANQUILLA = "Barranquilla",
          BUCARAMANGA = "Bucaramanga", PEREIRA = "Pereira", ARMENIA = "Armenia", CARTAGENA = "Cartagena", IBAGUE = "Ibagué", CUCUTA = "Cúcuta", MANIZALES = "Manizales",
          VILLAVICENCIO = "Villavicencio", NEIVA = "Neiva", PASTO = "Pasto", POPAYAN = "Popayán", SANTA = "Santa Marta", TUNJA = "Tunja", VALLEDUPAR = "Valledupar",
          MONTERIA = "Montería", SINCELEJO = "Sincelejo", YOPAL = "Yopal", FLORENCIA = "Florencia")

# ---- 1) series publicadas del CEED, por bloque ----
f_ser <- file.path(P, "data/raw/CEED/anex-CEED-EstructuraSeriesMun-IIItrim2026.xlsx")
lee_serie <- function(tag) {
  h <- grep(tag, excel_sheets(f_ser), value = TRUE, fixed = TRUE); stopifnot(length(h) == 1)
  d <- as.data.table(suppressMessages(read_excel(f_ser, sheet = h, col_names = FALSE, col_types = "text")))[, 1:12]
  setnames(d, c("area_txt", "año", "trim", "total", "culminadas", "proc_nuevas", "proc_continuan", "proc_reinicio", "proc_total", "par_nuevas", "par_continuan", "par_total"))
  d[, trim := match(trimws(trim), c("I", "II", "III", "IV"))]
  d <- d[!is.na(trim)][, año := suppressWarnings(as.integer(round(as.numeric(año))))]
  cat(h, "· filas con el año en blanco en el archivo del DANE:", d[is.na(año), .N], "\n")
  d[, año := nafill(año, "locf")][, p := q(año, trim)]
  d[, blq := cumsum(p <= shift(p, fill = .Machine$integer.max))]          # cada área reinicia la serie
  stopifnot(d[, all(diff(p) == 1), by = blq]$V1)                          # sin huecos
  d[, area_txt := trimws(gsub("[0-9]+", "", paste(na.omit(area_txt), collapse = " "))), by = blq]
  d[, (4:12) := lapply(.SD, function(x) { x <- as.numeric(x); x[is.na(x)] <- 0; x }), .SDcols = 4:12]
  nm <- c(setNames(nz(NOMA), names(NOMA))); nm["CUNDINAMARCA"] <- "CUNDINAMARCA"
  d[, llave := { s <- nz(area_txt[1]); if (grepl("TOTAL", s)) "TOTAL" else names(nm)[vapply(nm, grepl, TRUE, x = s, fixed = TRUE)][1] }, by = blq]
  stopifnot(!anyNA(d$llave), d[, uniqueN(llave)] == d[, uniqueN(blq)])
  sm <- d[llave != "TOTAL", .(s = sum(proc_nuevas)), by = p][d[llave == "TOTAL", .(p, t = proc_nuevas)], on = "p"]
  stopifnot(max(abs(sm$s - sm$t)) == 0)                                   # las áreas suman el total publicado
  d[, blq := NULL][]
}
SER <- list(`53` = lee_serie("(53_mpios)"), `57` = lee_serie("(57_mpios)"), `66` = lee_serie("(66_mpios)"), `91` = lee_serie("(91_mpios)"))
pubA <- SER[["91"]][llave != "TOTAL", .(area_txt, llave, año, trim, total, culminadas, proc_nuevas, proc_continuan, proc_reinicio, proc_total, par_total)]
cat("Áreas serie de 91 municipios:", uniqueN(pubA$llave), "\n"); stopifnot(uniqueN(pubA$llave) == 23, pubA[, .N, by = llave][, all(N == 25)])
fwrite(pubA, file.path(OUT, "ceed_areas_estados_publicado_v6.csv"), bom = TRUE)

# ---- 2) municipios de cada área y serie a la que pertenecen ----
lst <- as.data.table(suppressMessages(read_excel(file.path(P, "data/raw/CEED/anex-CEED-SerieTipoBaseCausada-IIItrim2026.xlsx"), sheet = "Lista AU_AM")))[, 1:3]
setnames(lst, c("au", "mpio", "cob")); lst <- lst[!is.na(mpio)]
lst[, k := names(NOMA)[vapply(nz(NOMA), function(z) grepl(sub(" \\(.*", "", z), nz(au[1]), fixed = TRUE), TRUE)][1], by = au]
cods <- unique(readRDS(file.path(OUT, "ceed_micro_recorte.rds"))[!is.na(llave) & DPTO_MPIO > 0, .(k = llave, c = sprintf("%05d", DPTO_MPIO))])
f_el <- file.path(P, "data/raw/ELIC/anex-ELIC-SerieTipoBaseMun-sep2026.xlsx")
mun <- as.data.table(read_excel(f_el, sheet = "lista municipios")); setnames(mun, tolower(names(mun))); mun[, c := paste0(cod_depto, cod_muni)]
cods <- merge(cods, mun[, .(c, n = municipio)], by = "c")
lm <- function(x) sub(" DE INDIAS$", "", sub(",.*$", "", sub(" \\(.*\\)$", "", trimws(nz(x)))))
cods[, key := lm(n)]; lst[, key := lm(mpio)]
cods <- merge(cods, lst[, .(k, key, cob)], by = c("k", "key"), all.x = TRUE)
cat("Municipios:", nrow(cods), "; sin serie:", cods[is.na(cob), paste(n, collapse = ", ")], "\n"); stopifnot(nrow(cods) == 91, !anyNA(cods$cob))
fwrite(cods[order(k, c), .(k, c, n, cob)], file.path(OUT, "ceed_municipios_v6.csv"), bom = TRUE)

# ---- 3) reloj del ciclo ----
AREA <- c("05" = "MEDELLIN", "08" = "BARRANQUILLA", "11" = "BOGOTA", "13" = "CARTAGENA", "15" = "TUNJA", "17" = "MANIZALES", "18" = "FLORENCIA",
          "19" = "POPAYAN", "20" = "VALLEDUPAR", "23" = "MONTERIA", "25" = "CUNDINAMARCA", "41" = "NEIVA", "47" = "SANTA", "50" = "VILLAVICENCIO",
          "52" = "PASTO", "54" = "CUCUTA", "63" = "ARMENIA", "66" = "PEREIRA", "68" = "BUCARAMANGA", "70" = "SINCELEJO", "73" = "IBAGUE", "76" = "CALI", "85" = "YOPAL")
e <- as.data.table(read_excel(f_el, sheet = "elic")); e[, `:=`(mes = as.integer(mes), c = paste0(cod_depto, cod_muni))]
pmax_l <- e[año == max(año), q(max(año), max(mes) %/% 3)]                 # último trimestre completo
el <- e[cobertura != "1000+" & año >= 2015, .(viv = sum(area[destino == 1]), nor = sum(area[destino != 1])), by = .(c = cod_depto, p = q(as.integer(año), (mes - 1L) %/% 3L + 1L))][p <= pmax_l]
el <- el[CJ(c = unique(el$c), p = q(2015L, 1L):pmax_l), on = .(c, p)]; el[is.na(viv), viv := 0][is.na(nor), nor := 0]
s1 <- el[, .(c, p, v = viv, serie = "Licencias de vivienda (m²)")]; s2 <- el[, .(c, p, v = nor, serie = "Licencias no residenciales (m²)")]
ce <- F("cemento_mes_dpto.csv")[depto_txt != "RESTO" & año >= 2014][, c := sprintf("%02d", as.integer(cod_depto))]
s3 <- ce[, .(v = sum(total), nm = .N), by = .(c, p = q(año, (mes - 1L) %/% 3L + 1L))][nm == 3][, nm := NULL][, serie := "Cemento despachado (t)"]
s4 <- rbindlist(lapply(names(AREA), function(d) { k <- AREA[[d]]; s <- names(SER)[vapply(SER, function(z) k %in% z$llave, TRUE)][1]   # la serie más larga que trae el área
  SER[[s]][llave == k & año >= 2014, .(c = d, p, v = proc_nuevas, serie = paste0("Obras iniciadas en ", NOMA[[k]], " (m²)"))] }))
pb <- unique(F("pib_construccion_dpto.csv")[departamento != "COLOMBIA", .(c = sprintf("%02d", as.integer(cod)), departamento)])
norm <- function(x) nz(gsub("[^[:alpha:] ]", "", x))
fv <- F("fivi_trim_dpto.csv")[medida == "numero" & año >= 2014]
fv[, c := pb$c[match(norm(departamento), norm(pb$departamento))]]
fv[is.na(c) & norm(departamento) %like% "BOGOTA", c := "11"]; fv[is.na(c) & norm(departamento) %like% "VALLE", c := "76"]; fv[is.na(c) & norm(departamento) %like% "^N(OR)?TE", c := "54"]
s5 <- fv[!is.na(c), .(c, p = q(año, trim), v = total)][, serie := "Créditos de vivienda (número)"]
S <- rbindlist(list(s1, s2, s3, s4, s5), use.names = TRUE)[order(c, serie, p)]
hp <- function(y, l = 1600) { n <- length(y); D <- diff(diag(n), differences = 2); as.numeric(solve(diag(n) + l * crossprod(D), y)) }
FS <- function(z, i) fcase(z >= 0 & i >= 0, "Auge", z >= 0 & i < 0, "Desaceleración", z < 0 & i < 0, "Contracción", z < 0 & i >= 0, "Recuperación")
rel1 <- function(p, v) { s4 <- frollsum(v, 4); ok <- !is.na(s4); p <- p[ok]; s4 <- s4[ok]; if (length(s4) < 20 || any(s4 <= 0)) return(NULL)
  ly <- log(s4); b <- ly - hp(ly); z <- (b - mean(b)) / sd(b); i <- z - shift(z); data.table(p, z, i, f = FS(z, i))[!is.na(i)] }
REL <- S[, rel1(p, v), by = .(c, serie)]
rel <- REL[p >= q(2016L, 1L), .(c, serie, año = p %/% 4L, trim = p %% 4L + 1L, z = round(z, 3), impulso = round(i, 3), fase = f)]
fwrite(rel, file.path(OUT, "reloj_ciclo_dpto_v6.csv"), bom = TRUE)
# estabilidad: se recorta la serie en cada uno de los 16 trimestres anteriores a los 4 últimos y se compara la fase de ese momento con la de hoy
EST <- S[, { r <- rel1(p, v); if (is.null(r)) NULL else { u <- max(r$p); w <- (u - 19L):(u - 4L); m <- 0L; n <- 0L
  for (k in w) { x <- rel1(p[p <= k], v[p <= k]); if (is.null(x)) next; n <- n + 1L; m <- m + (x[.N, f] == r[p == k, f]) }
  .(igual = m, lecturas = n) } }, by = .(c, serie)]
fwrite(EST, file.path(OUT, "reloj_estabilidad_v6.csv"), bom = TRUE)
cat("\nEstabilidad Bolívar:\n"); print(EST[c == "13"]); cat("País:", EST[, round(100 * sum(igual) / sum(lecturas), 1)], "% de", EST[, sum(lecturas)], "lecturas\n")
v5 <- F("reloj_ciclo_dpto.csv")[, c := sprintf("%02d", as.integer(c))]
ul <- merge(v5[, .SD[.N], by = .(c, serie)][, .(c, serie, per5 = paste(año, trim), f5 = fase, z5 = z)], rel[, .SD[.N], by = .(c, serie)][, .(c, serie, per6 = paste(año, trim), f6 = fase, z6 = z)], by = c("c", "serie"), all = TRUE)
cat("\nBolívar, v5 y v6:\n"); print(ul[c == "13"]); cat("\nFase final distinta:\n"); print(ul[is.na(f5) | is.na(f6) | f5 != f6])
fwrite(ul, file.path(P, "doc/auditoria/reloj_v5_vs_v6.csv"), bom = TRUE)

# ---- 4) viaje de 100 m² ----
MP <- cods[, .(k, c, cob)]; NUEVOS66 <- c("LA CEJA", "GUADALAJARA DE BUGA", "CANDELARIA", "TULUA", "TOCANCIPA", "DUITAMA", "SOGAMOSO", "SINCELEJO", "YOPAL")
MP[, s66 := cob == "57 MUN" | c %in% cods[key %in% NUEVOS66, c]]; stopifnot(MP[, sum(s66)] == 66)
la <- e[año >= 2015, .(lic = sum(area)), by = .(c, a = as.integer(año))]
em <- rbindlist(lapply(names(SER), function(s) { d <- SER[[s]][llave != "TOTAL", .(ini = sum(proc_nuevas), cul = sum(culminadas), nt = .N), by = .(k = llave, a = año)][nt == 4 & a >= 2015]
  ms <- switch(s, "53" = MP[cob == "57 MUN"], "57" = MP[cob == "57 MUN"], "66" = MP[s66 == TRUE], "91" = MP)
  l <- merge(la, ms[, .(k, c)], by = "c")[, .(lic = sum(lic)), by = .(k, a)]; merge(d[, nt := NULL], l, by = c("k", "a"))[, serie := as.integer(s)] }))
em <- em[order(k, a, -serie)][, .SD[1], by = .(k, a)]                     # cada año, la serie publicada con más municipios
emb <- em[, .(k, a, lic, ini, cul, serie)]
fwrite(emb, file.path(OUT, "embudo_areas_v6.csv"), bom = TRUE)
x <- merge(F("embudo_areas.csv"), emb, by = c("k", "a"), suffixes = c("5", "6"), all = TRUE)
cat("\nViaje de 100 m², 2025 (v5 → v6):\n"); print(x[a == 2025, .(k, ini5 = round(100 * ini5 / lic5), ini6 = round(100 * ini6 / lic6), cul5 = round(100 * cul5 / lic5), cul6 = round(100 * cul6 / lic6))])
cat("\nCartagena:\n"); print(x[k == "CARTAGENA", .(a, serie, lic5, lic6, ini5 = round(100 * ini5 / lic5), ini6 = round(100 * ini6 / lic6), cul5 = round(100 * cul5 / lic5), cul6 = round(100 * cul6 / lic6))])
cat("Filas v5:", x[!is.na(lic5), .N], "v6:", nrow(emb), "\n")
co <- F("concreto_mes_dpto.csv")[departamento == "Bolívar", .(t = sum(total)), by = año]; cat("\nConcreto Bolívar:\n"); print(co)
