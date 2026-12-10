# =========================================================
# 03 · Censo de Edificaciones (CEED): flujos trimestrales por área urbana, destino y VIS, validados
# Fuente: DANE, microdato CEED cat. 873, «II trimestre 2026» (DATO_ANONIM_119_IITRIM2026.csv; descarga manual, 6-oct-2026)
# Validación: anex-CEED-EstructuraSeriesMun-IIItrim2026.xlsx, hoja «Serie 23 áreas (91_mpios)» (área por estado de obra)
# Municipios → áreas: hoja «Lista AU_AM» de anex-CEED-SerieTipoBaseCausada-IIItrim2026.xlsx + DIVIPOLA de la lista ELIC
# Salidas: data/final/ceed_trim_area.csv, doc/auditoria/ceed_validacion_estados.csv
# =========================================================
suppressMessages({library(readxl); library(data.table)})
P <- Sys.getenv("BEC_CONSTRUCCION", ".trabajo_datos/construccion"); R <- file.path(P, "data/raw/CEED")
norm <- function(x) toupper(trimws(gsub("\\s+", " ", iconv(x, "UTF-8", "ASCII//TRANSLIT"))))

# ---- municipios → área ----
lst <- as.data.table(read_excel(file.path(R, "anex-CEED-SerieTipoBaseCausada-IIItrim2026.xlsx"), sheet = "Lista AU_AM"))
setnames(lst, c("au_am", "municipio", "cobertura")); lst <- lst[!is.na(municipio)]
mun <- as.data.table(read_excel(file.path(P, "data/raw/ELIC/anex-ELIC-SerieTipoBaseMun-sep2026.xlsx"), sheet = "lista municipios"))
setnames(mun, tolower(names(mun))); mun[, `:=`(cod = as.integer(paste0(cod_depto, cod_muni)), key = norm(municipio))]
mun[, key := sub(" \\(.*\\)$", "", sub(",.*$", "", key))]
mun[key == "CARTAGENA DE INDIAS", key := "CARTAGENA"]   # la lista del CEED la llama «CARTAGENA»
CSV_GRANDE <- Sys.getenv("BEC_CEED_CSV", file.path(P, "data/raw/CEED/DATO_ANONIM_119_IITRIM2026.csv"))   # 691 MB; se extrae del ZIP de data/raw/CEED
if (!file.exists(CSV_GRANDE)) unzip(file.path(R, "2026-10-06_dane-ceed-microdatos_II-trim-2026.zip"), files = basename(CSV_GRANDE), exdir = dirname(CSV_GRANDE))
m <- fread(CSV_GRANDE,
           select = c("NOFORMULAR", "DPTO_MPIO", "ANO_CENSO", "TRIMESTRE", "DESTINO2", "ESTADO_ACT", "MOVIMIENTO", "ESTRATO",
                      "AREATOTCO2", "NUMUNIDEST", "UNI_DEC_VIP", "UNI_DEC_VIS", "UNI_DEC_NOVIS", "AREA_VIP", "AREA_VIS", "AREA_NOVIS"))
cods <- unique(m$DPTO_MPIO)
cand <- mun[cod %in% cods]                                   # solo municipios que existen en el microdato
lst[, key := sub(",.*$", "", norm(municipio))]
mp <- merge(lst, cand[, .(key, cod, cod_depto)], by = "key", all.x = TRUE, allow.cartesian = TRUE)
dup <- mp[, .N, by = .(au_am, key)][N > 1]
if (nrow(dup)) { cat("Nombres ambiguos (se resuelven con el dpto del núcleo del área):\n"); print(dup) }
nucleo <- mp[, .(dep_nucleo = cod_depto[which.max(table(cod_depto)[cod_depto])]), by = au_am]
mp <- merge(mp, nucleo, by = "au_am")[, .SD[if (.N > 1) cod_depto == dep_nucleo else TRUE], by = .(au_am, key)]
cat("Municipios de la lista sin código:", mp[is.na(cod), paste(au_am, municipio, sep = ":")], "\n")
cat("Códigos del microdato sin área:", setdiff(cods, mp$cod), "\n")
stopifnot(!anyDuplicated(mp$cod[!is.na(mp$cod)]))
m <- merge(m, mp[!is.na(cod), .(DPTO_MPIO = cod, au_am)], by = "DPTO_MPIO", all.x = TRUE)

# ---- estados de obra (regla verificada contra el anexo) ----
m[, estado := fcase(ESTADO_ACT %in% c(3, 5) & MOVIMIENTO == "T", "culminadas",
                    ESTADO_ACT == 1 & MOVIMIENTO == "N", "proc_nuevas",
                    ESTADO_ACT == 1 & MOVIMIENTO == "C", "proc_continuan",
                    ESTADO_ACT == 1 & MOVIMIENTO == "R", "proc_reinicio",
                    ESTADO_ACT %in% c(2, 4, 7) & MOVIMIENTO %in% c("I", "S", "N"), "par_nuevas",
                    ESTADO_ACT %in% c(2, 4, 7) & MOVIMIENTO == "C", "par_continuan",
                    default = "otro")]
cat("\nClasificación (todas las filas):\n"); print(m[, .(filas = .N), by = .(estado)][order(estado)])
cat("Combinaciones «otro»:\n"); print(m[estado == "otro", .N, by = .(ESTADO_ACT, MOVIMIENTO)])

# ---- validación contra la serie de 23 áreas ----
d <- as.data.table(suppressMessages(read_excel(file.path(R, "anex-CEED-EstructuraSeriesMun-IIItrim2026.xlsx"), sheet = "Serie 23 áreas (91_mpios)", col_names = FALSE)))
setnames(d, c("area_txt", "año", "trim", "total", "culminadas", "proc_nuevas", "proc_continuan", "proc_reinicio", "proc_total", "par_nuevas", "par_continuan", "par_total"))
d[, area_txt := area_txt[1], by = cumsum(!is.na(area_txt))]
d <- d[!is.na(año) & !is.na(trim) & grepl("^[0-9]{4}$", año)]
d[, `:=`(año = as.integer(año), trim = match(trim, c("I", "II", "III", "IV")))]
d[, (4:12) := lapply(.SD, as.numeric), .SDcols = 4:12]
d[, area_txt := trimws(sub("[0-9]+$", "", area_txt))]
cat("\nÁreas en la serie publicada:", uniqueN(d$area_txt), "\n")
# llave común: ciudad núcleo
ciudad <- function(x) { x <- norm(x); x <- sub("^AREA (URBANA|METROPOLITANA) (DE )?", "", x); x <- sub(" (AU|AM)$", "", x); sub(" .*", "", x) }
d[, llave := ciudad(area_txt)]; m[, llave := ciudad(au_am)]
cat("Llaves serie:", paste(sort(unique(d$llave)), collapse = ", "), "\n")
cat("Llaves micro:", paste(sort(unique(m$llave)), collapse = ", "), "\n")
mic <- dcast(m[!is.na(au_am), .(area = sum(AREATOTCO2)), by = .(llave, año = ANO_CENSO, trim = TRIMESTRE, estado)], llave + año + trim ~ estado, value.var = "area", fill = 0)
est <- c("culminadas", "proc_nuevas", "proc_continuan", "proc_reinicio", "par_nuevas", "par_continuan")
v <- merge(melt(d[, c("llave", "año", "trim", est), with = FALSE], id.vars = c("llave", "año", "trim"), value.name = "dane"),
           melt(mic[, c("llave", "año", "trim", est), with = FALSE], id.vars = c("llave", "año", "trim"), value.name = "micro"),
           by = c("llave", "año", "trim", "variable"))
v[, `:=`(dif = micro - dane, dif_pct = 100 * (micro - dane) / pmax(dane, 1))]
cat("\nComparaciones:", nrow(v), "(", uniqueN(v$llave), "áreas;", v[, uniqueN(paste(año, trim))], "trimestres)\n")
cat("Coincidencia exacta por estado (% de celdas):\n"); print(v[, .(exactas = round(100 * mean(dif == 0, na.rm = TRUE), 1), med_abs_pct = round(median(abs(dif_pct), na.rm = TRUE), 2), p95_abs_pct = round(quantile(abs(dif_pct), .95, na.rm = TRUE), 2)), by = variable])
cat("Por trimestre (todas las áreas, % exactas):\n"); print(dcast(v[, .(ex = round(100 * mean(dif == 0, na.rm = TRUE))), by = .(per = paste(año, trim), variable)], per ~ variable, value.var = "ex"))
cat("Cartagena:\n"); print(dcast(v[llave == "CARTAGENA", .(per = paste(año, trim), variable, dif)], per ~ variable, value.var = "dif"))
fwrite(v, file.path(P, "doc/auditoria/ceed_validacion_estados.csv"), bom = TRUE)
saveRDS(m, file.path(P, "data/final/ceed_micro_recorte.rds"))

# ---- unidades de vivienda VIS / No VIS: iniciadas (Anexo N) y culminadas (Anexo O) ----
lee_uni <- function(hoja) {
  d <- as.data.table(suppressMessages(read_excel(file.path(R, "anex-CEED-IIItrim2026.xlsx"), sheet = hoja, col_names = FALSE)))[, 1:10]
  setnames(d, c("area_txt", "año", "trim", "vis_aptos", "vis_casas", "vis_total", "novis_aptos", "novis_casas", "novis_total", "total"))
  d[, area_txt := area_txt[1], by = cumsum(!is.na(area_txt))]
  d <- d[grepl("^[0-9]{4}$", año)][, `:=`(año = as.integer(año), trim = match(trim, c("I", "II", "III", "IV")))]
  d[, (4:10) := lapply(.SD, as.numeric), .SDcols = 4:10][, llave := ciudad(trimws(sub("[0-9]+$", "", area_txt)))]
  d[]
}
uni_micro <- function(est) {
  x <- m[!is.na(au_am) & estado == est & DESTINO2 %in% c(1, 4)]
  for (j in c("UNI_DEC_VIP", "UNI_DEC_VIS", "UNI_DEC_NOVIS")) set(x, which(is.na(x[[j]])), j, 0L)
  x[, .(vis_aptos = sum((UNI_DEC_VIS + UNI_DEC_VIP)[DESTINO2 == 1]), vis_casas = sum((UNI_DEC_VIS + UNI_DEC_VIP)[DESTINO2 == 4]),
        novis_aptos = sum(UNI_DEC_NOVIS[DESTINO2 == 1]), novis_casas = sum(UNI_DEC_NOVIS[DESTINO2 == 4]),
        total = sum(NUMUNIDEST)), by = .(llave, año = ANO_CENSO, trim = TRIMESTRE)]
}
vu <- rbindlist(lapply(list(c("Anexo N", "proc_nuevas"), c("Anexo O", "culminadas")), function(z) {
  pub <- melt(lee_uni(z[1])[, .(llave, año, trim, vis_aptos, vis_casas, novis_aptos, novis_casas, total)], id.vars = c("llave", "año", "trim"), value.name = "dane")
  mic <- melt(uni_micro(z[2]), id.vars = c("llave", "año", "trim"), value.name = "micro")
  merge(pub, mic, by = c("llave", "año", "trim", "variable"))[, anexo := z[1]]
}))
vu[, dif := micro - dane]
cat("\nUnidades de vivienda:", nrow(vu), "comparaciones\n")
print(vu[, .(exactas_pct = round(100 * mean(dif == 0, na.rm = TRUE), 1), med_abs = median(abs(dif), na.rm = TRUE), p90_abs = quantile(abs(dif), .9, na.rm = TRUE), na_dane = sum(is.na(dane))), by = .(anexo, variable)])
cat("Cartagena, iniciadas (Anexo N) — dif micro − DANE:\n")
print(dcast(vu[llave == "CARTAGENA" & anexo == "Anexo N", .(per = paste(año, trim), variable, dif)], per ~ variable, value.var = "dif"))
fwrite(vu, file.path(P, "doc/auditoria/ceed_validacion_unidades.csv"), bom = TRUE)

# ---- salidas ----
# (a) Comparación entre áreas: cifras PUBLICADAS por el DANE (el microdato anonimiza el municipio de ~4 % del área: DPTO_MPIO = 0,
#     lo que deja cortas a varias áreas metropolitanas; Cartagena no se afecta).
pubA <- d[llave != "TOTAL", .(area_txt, llave, año, trim, total, culminadas, proc_nuevas, proc_continuan, proc_reinicio, proc_total, par_total)]
fwrite(pubA, file.path(P, "data/final/ceed_areas_estados_publicado.csv"), bom = TRUE)
pubU <- rbind(lee_uni("Anexo N")[, tipo := "iniciadas"], lee_uni("Anexo O")[, tipo := "culminadas"])
fwrite(pubU[!grepl("^Total", area_txt)], file.path(P, "data/final/ceed_areas_unidades_vis_publicado.csv"), bom = TRUE)
cat("\nPublicado: estados", nrow(pubA), "filas; unidades", nrow(pubU), "filas\n")
# (b) Detalle de Cartagena AU (Cartagena, Turbaco, Clemencia): microdato
DEST <- c("Apartamentos", "Oficinas", "Comercio", "Casas", "Bodegas", "No comercializables")
ca <- m[llave == "CARTAGENA" & estado != "otro"]
for (j in c("UNI_DEC_VIP", "UNI_DEC_VIS", "UNI_DEC_NOVIS", "AREA_VIP", "AREA_VIS", "AREA_NOVIS")) set(ca, which(is.na(ca[[j]])), j, 0L)
ca <- ca[, .(area = sum(as.numeric(AREATOTCO2)), unidades = sum(NUMUNIDEST), obras = .N,
             und_vip = sum(UNI_DEC_VIP), und_vis = sum(UNI_DEC_VIS), und_novis = sum(UNI_DEC_NOVIS),
             area_vip = sum(as.numeric(AREA_VIP)), area_vis = sum(as.numeric(AREA_VIS)), area_novis = sum(as.numeric(AREA_NOVIS))),
         by = .(año = ANO_CENSO, trim = TRIMESTRE, cod_divipola = DPTO_MPIO, estado, destino = DEST[DESTINO2], estrato = ESTRATO)]
fwrite(ca[order(año, trim)], file.path(P, "data/final/ceed_cartagena_micro.csv"), bom = TRUE)
cat("Cartagena micro:", nrow(ca), "filas;", ca[, min(año)], "-", ca[, max(año)], "\n")
