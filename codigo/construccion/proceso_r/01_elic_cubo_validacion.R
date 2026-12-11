# =========================================================
# 01 · Licencias de construcción (ELIC): cubo departamental y validación contra los cuadros del DANE
# Fuente base: DANE, anex-ELIC-SerieTipoBaseMun-sep2026.xlsx (hoja «elic»; códigos en «guía»)
# Validación contra: anex-ELIC-sep2026.xlsx (A1 nacional, A15 dpto × destino año corrido, A18 VIS por dpto)
#                    anex-ELIC-SerieCoberGeo-sep2026.xlsx (serie de 77 municipios)
# Salidas: data/final/elic_mes_dpto.csv, elic_mes_mpio_bolivar.csv, doc/auditoria/elic_validacion_*.csv
# =========================================================
suppressMessages({library(readxl); library(data.table)})
P <- Sys.getenv("BEC_CONSTRUCCION", ".trabajo_datos/construccion")
R <- file.path(P, "data/raw/ELIC"); OUT <- file.path(P, "data/final"); AUD <- file.path(P, "doc/auditoria")
CORTE <- "sep2026"

# ---- 1) base ----
f_base <- file.path(R, paste0("anex-ELIC-SerieTipoBaseMun-", CORTE, ".xlsx"))
e <- as.data.table(read_excel(f_base, sheet = "elic"))
e[, `:=`(mes = as.integer(mes), cod_divipola = paste0(cod_depto, cod_muni))]
mun <- as.data.table(read_excel(f_base, sheet = "lista municipios"))
setnames(mun, tolower(names(mun)))
dpto_nom <- unique(mun[, .(cod_depto, departamento)])
stopifnot(!anyDuplicated(dpto_nom$cod_depto))
cat("Base:", nrow(e), "filas;", uniqueN(e$cod_divipola), "municipios; ", min(e$año), "-", max(e$año), "; último mes 2026:", e[año == max(año), max(mes)], "\n")

DEST <- c("Vivienda", "Industria", "Oficina", "Bodega", "Comercio", "Alojamiento", "Educación", "Salud - asistencial",
          "Administración pública", "Religioso", "Social", "Otro")
e[, destino_txt := DEST[destino]]
e[, vis_txt := fcase(VIS_NVIS == 0, "No aplica", VIS_NVIS == 1, "VIS (sin VIP)", VIS_NVIS == 2, "No VIS", VIS_NVIS == 3, "VIP")]

# ---- 2) cuadros publicados ----
f_an <- file.path(R, paste0("anex-ELIC-", CORTE, ".xlsx"))
lee <- function(s) as.data.table(suppressMessages(read_excel(f_an, sheet = s, col_names = FALSE)))
norm <- function(x) tolower(trimws(iconv(gsub(",.*", "", x), "UTF-8", "ASCII//TRANSLIT")))
dpto_nom[, llave := norm(departamento)]
ult_mes <- e[año == max(año), max(mes)]; A <- max(e$año)

# A15: año corrido ene-ult_mes del año A, dpto × destino
a15 <- lee("a15"); h <- which(a15[[1]] == "Departamentos y Bogotá")
a15 <- a15[(h + 1):(which(a15[[1]] == "Total") )]; setnames(a15, c("dpto", DEST, "Total"))
a15 <- melt(a15, id.vars = "dpto", variable.name = "destino_txt", value.name = "dane")[, dane := as.numeric(dane)]
a15[, llave := norm(dpto)]
mio15 <- e[año == A & mes <= ult_mes, .(propio = sum(area)), by = .(cod_depto, destino_txt)]
mio15 <- rbind(mio15, mio15[, .(destino_txt = "Total", propio = sum(propio)), by = cod_depto])
mio15 <- merge(mio15, dpto_nom, by = "cod_depto")
mio15 <- rbind(mio15[, .(llave, destino_txt, propio)], mio15[, .(llave = "total", propio = sum(propio)), by = destino_txt])
v15 <- merge(a15, mio15, by = c("llave", "destino_txt"), all = TRUE)
v15[is.na(propio), propio := 0][, dif := propio - dane]
cat("\nA15 (área año corrido", A, "ene-", ult_mes, ", dpto × destino):", nrow(v15), "celdas; sin pareja:", v15[is.na(dane), .N],
    "; máx |dif| =", v15[, max(abs(dif), na.rm = TRUE)], "m2\n")
if (v15[abs(dif) > 0.5, .N]) print(v15[abs(dif) > 0.5][order(-abs(dif))][1:min(.N, 15)])
fwrite(v15, file.path(AUD, "elic_validacion_A15.csv"), bom = TRUE)

# Vivienda por dpto según segmento (área y unidades; casas/aptos), año corrido
seg <- function(def, nm) {
  m <- e[año == A & mes <= ult_mes & VIS_NVIS %in% def,
         .(area_tot = sum(area), area_casas = sum(area[tipo_vivi == 1]), area_aptos = sum(area[tipo_vivi == 2]),
           und_tot = sum(unidades), und_casas = sum(unidades[tipo_vivi == 1]), und_aptos = sum(unidades[tipo_vivi == 2])), by = cod_depto]
  m <- merge(dpto_nom, m, by = "cod_depto", all.x = TRUE); for (j in names(m)[4:9]) set(m, which(is.na(m[[j]])), j, 0)
  m <- rbind(m[, -c("cod_depto", "departamento")], m[, c(list(llave = "total"), lapply(.SD, sum)), .SDcols = 4:9])
  setnames(m, 2:7, paste0(nm, "_", names(m)[2:7])); m
}
cmp <- function(pub, mio, nombre) {
  v <- merge(melt(pub[, -"dpto"], id.vars = "llave", value.name = "dane"), melt(mio, id.vars = "llave", value.name = "propio"), by = c("llave", "variable"), all = TRUE)
  v[, dif := propio - dane]
  cat(nombre, ": celdas", nrow(v), "; sin pareja", v[is.na(dane) | is.na(propio), .N], "; máx |dif| =", v[, max(abs(dif), na.rm = TRUE)], "\n")
  fwrite(v, file.path(AUD, paste0("elic_validacion_", sub(" .*", "", nombre), ".csv")), bom = TRUE)
}
cols6 <- c("area_tot", "area_casas", "area_aptos", "und_tot", "und_casas", "und_aptos")
# A18 = VIP (código 3)
a18 <- lee("a18"); h <- which(a18[[1]] == "Departamentos y Bogotá")
a18 <- a18[(h + 2):which(a18[[1]] == "Total")]; setnames(a18, c("dpto", paste0("vip_", cols6)))
a18[, (2:7) := lapply(.SD, as.numeric), .SDcols = 2:7][, llave := norm(dpto)]
cmp(a18, seg(3, "vip"), "A18 (VIP, código 3)")
# A11 = VIS (códigos 1 + 3, es decir VIS incluye VIP) y No VIS (código 2)
a11 <- lee("a11"); h <- which(a11[[1]] == "Departamentos y Bogotá")
a11 <- a11[(h + 3):which(a11[[1]] == "Total")]
setnames(a11, c("dpto", paste0("vis_", cols6[1:3]), paste0("novis_", cols6[1:3]), paste0("vis_", cols6[4:6]), paste0("novis_", cols6[4:6])))
a11[, (2:13) := lapply(.SD, as.numeric), .SDcols = 2:13][, llave := norm(dpto)]
cmp(a11, merge(seg(c(1, 3), "vis"), seg(2, "novis"), by = "llave"), "A11 (VIS = 1+3 y No VIS = 2)")

# A1: nacional, mes, año corrido y doce meses; total / vivienda / no habitacional
a1 <- lee("a1"); bloques <- which(a1[[1]] %in% c("Total", "Vivienda") | grepl("^Destinos no", a1[[1]]))
res <- list()
for (b in bloques) {
  g <- if (a1[[1]][b] == "Total") 1:12 else if (a1[[1]][b] == "Vivienda") 1 else 2:12
  for (k in 1:3) {
    y <- as.numeric(a1[[1]][b + k]); fila <- as.numeric(unlist(a1[b + k, 2:4]))
    mes_ <- e[año == y & mes == ult_mes & destino %in% g, sum(area)]
    ac_ <- e[año == y & mes <= ult_mes & destino %in% g, sum(area)]
    dm_ <- e[((año == y & mes <= ult_mes) | (año == y - 1 & mes > ult_mes)) & destino %in% g, sum(area)]
    res[[length(res) + 1]] <- data.table(grupo = a1[[1]][b], año = y, medida = c("mes", "año corrido", "doce meses"), dane = fila, propio = c(mes_, ac_, dm_))
  }
}
v1 <- rbindlist(res)[, dif := propio - dane]
cat("A1 nacional:", nrow(v1), "celdas; máx |dif| =", v1[, max(abs(dif))], "\n"); fwrite(v1, file.path(AUD, "elic_validacion_A1.csv"), bom = TRUE)

# Serie de 77 municipios (cobertura constante desde 2005): total anual nacional vs SerieCoberGeo
f_cg <- file.path(R, paste0("anex-ELIC-SerieCoberGeo-", CORTE, ".xlsx"))
cg <- as.data.table(suppressMessages(read_excel(f_cg, sheet = 1 + 1, col_names = FALSE)))
cat("\nSerieCoberGeo, hoja 1 (encabezados):\n"); print(cg[8:12, 1:8])

# ---- 3) salidas ----
cubo <- e[, .(area = sum(area), unidades = sum(unidades), licencias = sum(licencias)),
          by = .(año, mes, cod_depto, destino = destino_txt, vis = vis_txt, tipo_vivi, cobertura)]
cubo <- merge(cubo, dpto_nom[, .(cod_depto, departamento)], by = "cod_depto")
fwrite(cubo[order(cod_depto, año, mes)], file.path(OUT, "elic_mes_dpto.csv"), bom = TRUE)
bol <- e[cod_depto == "13", .(area = sum(area), unidades = sum(unidades), licencias = sum(licencias)),
         by = .(año, mes, cod_divipola, destino = destino_txt, vis = vis_txt, estrato, modalidad, cobertura)]
bol <- merge(bol, mun[, .(cod_divipola = paste0(cod_depto, cod_muni), municipio)], by = "cod_divipola", all.x = TRUE)
fwrite(bol[order(cod_divipola, año, mes)], file.path(OUT, "elic_mes_mpio_bolivar.csv"), bom = TRUE)
cat("\nSalidas: elic_mes_dpto.csv (", nrow(cubo), "filas), elic_mes_mpio_bolivar.csv (", nrow(bol), "filas)\n")
cat("Bolívar, cobertura por municipio:\n"); print(e[cod_depto == "13", .(desde = min(año), mpios = uniqueN(cod_divipola)), by = cobertura])
