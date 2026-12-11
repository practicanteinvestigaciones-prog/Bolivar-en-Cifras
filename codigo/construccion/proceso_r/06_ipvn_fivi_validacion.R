# =========================================================
# 06 · Precio de vivienda nueva (IPVN) y financiación de vivienda (FIVI)
# Fuentes: DANE, anex-IPVN-IndicesAreaUrbaMetro-IIItrim2026.xlsx (índice por área, base IV-2016 = 100, 2016-I a 2026-III)
#          anex-IPVN-VarAnualAreaUrbaMetro-IIItrim2026.xlsx (variación anual publicada, para cotejar)
#          anex-FIVI-IIItrim2026.xlsx (2015-I a 2026-III): A15–A20 por dpto (créditos incl. subrogaciones; valor en millones de $ CONSTANTES).
#          OJO: A1 nacional está en $ corrientes e incluye leasing → no se compara con A15; se valida contra la columna «Total nacional» de A15–A20.
#          (total / nueva / usada, valor y número). El corte VIS / No VIS (A4, A11) solo existe a nivel nacional.
# Salidas: data/final/ipvn_trim_area.csv, fivi_trim_dpto.csv, fivi_trim_nacional_vis.csv
# =========================================================
suppressMessages({library(readxl); library(data.table)})
P <- Sys.getenv("BEC_CONSTRUCCION", ".trabajo_datos/construccion")
RI <- file.path(P, "data/raw/IPVN"); RF <- file.path(P, "data/raw/FIVI/anex-FIVI-IIItrim2026.xlsx")
TRIM <- c("I", "II", "III", "IV")
hoja <- function(f, s) as.data.table(suppressMessages(read_excel(f, sheet = s, col_names = FALSE)))

# ---- IPVN ----
d <- hoja(file.path(RI, "anex-IPVN-IndicesAreaUrbaMetro-IIItrim2026.xlsx"), "Indices")
h <- which(d[[1]] %in% "Año")[1]; nm <- trimws(gsub("[0-9]+$", "", unlist(d[h])))
x <- d[(h + 1):nrow(d)]; setnames(x, make.unique(ifelse(is.na(nm), "v", nm)))
x[, año := nafill(suppressWarnings(as.integer(Año)), "locf")]; x <- x[Trimestre %in% TRIM][, trim := match(Trimestre, TRIM)]
areas <- setdiff(names(x), c("Año", "Trimestre", "año", "trim", grep("^v", names(x), value = TRUE)))
ipvn <- melt(x[, c("año", "trim", areas), with = FALSE], id.vars = c("año", "trim"), variable.name = "area", value.name = "indice")
ipvn[, indice := suppressWarnings(as.numeric(indice))]; setorder(ipvn, area, año, trim)
ipvn[, var_anual := round(100 * (indice / shift(indice, 4) - 1), 2), by = area]
cat("IPVN:", uniqueN(ipvn$area), "áreas;", ipvn[, min(año)], "-", ipvn[.N, paste(año, TRIM[trim])], "\n")

# Cotejo con la variación anual publicada (último bloque de la hoja: mismas áreas en columnas)
va <- hoja(file.path(RI, "anex-IPVN-VarAnualAreaUrbaMetro-IIItrim2026.xlsx"), excel_sheets(file.path(RI, "anex-IPVN-VarAnualAreaUrbaMetro-IIItrim2026.xlsx"))[1])
hv <- which(va[[1]] %in% "Año")[1]; nv <- trimws(gsub("[0-9]+$", "", unlist(va[hv])))
y <- va[(hv + 1):nrow(va)]; setnames(y, make.unique(ifelse(is.na(nv), "v", nv)))
y[, año := nafill(suppressWarnings(as.integer(Año)), "locf")]; y <- y[Trimestre %in% TRIM][, trim := match(Trimestre, TRIM)]
y <- melt(y[, c("año", "trim", intersect(areas, names(y))), with = FALSE], id.vars = c("año", "trim"), variable.name = "area", value.name = "pub")
y[, pub := suppressWarnings(as.numeric(pub))]
cv <- merge(ipvn, y, by = c("area", "año", "trim"))[!is.na(pub) & !is.na(var_anual)]
cat("IPVN var. anual recalculada vs publicada:", nrow(cv), "cifras; máx |dif| =", round(cv[, max(abs(var_anual - pub))], 3), "pp; >0,1 pp:", cv[abs(var_anual - pub) > 0.1, .N], "\n")
if (cv[abs(var_anual - pub) > 0.1, .N]) print(head(cv[abs(var_anual - pub) > 0.1][order(-abs(var_anual - pub))], 10))
fwrite(ipvn, file.path(P, "data/final/ipvn_trim_area.csv"), bom = TRUE)
cat("Cartagena AU vs Total, var. anual III trimestre:\n"); print(dcast(ipvn[area %in% c("Total", "Cartagena AU") & trim == 3 & año >= 2019], año ~ area, value.var = "var_anual"))

# ---- FIVI ----
# primer bloque de una hoja trimestral: encabezado en la fila de «Año», columnas hasta el primer vacío
bloque <- function(s) {
  d <- hoja(RF, s); h <- which(d[[1]] %in% "Año")[1]; hdr <- unlist(d[h]); fin <- which(is.na(hdr))[1] - 1; if (is.na(fin)) fin <- length(hdr)
  sub <- if (is.na(d[[1]][h + 1])) unlist(d[h + 1]) else rep(NA, length(hdr))   # subencabezado solo si la fila siguiente no es dato
  nm <- ifelse(!is.na(sub[1:fin]) & !grepl("^[0-9]{4}$", sub[1:fin]), paste(hdr[1:fin], sub[1:fin]), hdr[1:fin])
  nm <- trimws(gsub("[0-9]+$", "", gsub("\\*", "", nm)))
  x <- d[(h + 1):nrow(d), 1:fin, with = FALSE]; setnames(x, make.unique(nm))
  x[, año := nafill(suppressWarnings(as.integer(get(names(x)[1]))), "locf")]
  x <- x[grepl("^(Enero|Abril|Julio|Octubre)", get(names(x)[2]))][, trim := match(substr(get(names(x)[2]), 1, 3), c("Ene", "Abr", "Jul", "Oct"))]
  x[, c(1, 2) := NULL]; x[, (setdiff(names(x), c("año", "trim"))) := lapply(.SD, function(z) suppressWarnings(as.numeric(z))), .SDcols = setdiff(names(x), c("año", "trim"))]; x[]
}
dep <- rbindlist(lapply(list(c("A15", "valor", "total"), c("A16", "valor", "nueva"), c("A17", "valor", "usada"),
                             c("A18", "numero", "total"), c("A19", "numero", "nueva"), c("A20", "numero", "usada")), function(z)
  melt(bloque(z[1]), id.vars = c("año", "trim"), variable.name = "departamento", value.name = "v")[, `:=`(medida = z[2], tipo = z[3])]))
dep <- dcast(dep, departamento + año + trim + medida ~ tipo, value.var = "v")
tot_dep <- dep[departamento %like% "^Total"]; dep <- dep[!departamento %like% "^Total"]
cat("\nFIVI:", uniqueN(dep$departamento), "dptos;", dep[, min(año)], "-", dep[, max(año * 10 + trim)] %/% 10, "\n")
cat("nueva + usada vs total (por dpto y trimestre): máx |dif| =", signif(dep[, max(abs(nueva + usada - total), na.rm = TRUE)], 3), "\n")
nac <- tot_dep[, .(año, trim, medida, nacional = total, nac_nueva = nueva)]
sd <- merge(dep[, .(suma = sum(total, na.rm = TRUE), suma_n = sum(nueva, na.rm = TRUE)), by = .(año, trim, medida)], nac, by = c("año", "trim", "medida"))
cat("Suma de dptos vs nacional (columna Total nacional de A15–A20):", nrow(sd), "trimestres; máx |dif| % =", round(sd[, max(abs(suma / nacional - 1)) * 100], 4), "\n")
fwrite(dep, file.path(P, "data/final/fivi_trim_dpto.csv"), bom = TRUE)
a4 <- bloque("A4"); a11 <- bloque("A11")
fwrite(rbind(a4[, medida := "valor"], a11[, medida := "numero"], fill = TRUE), file.path(P, "data/final/fivi_trim_nacional_vis.csv"), bom = TRUE)
b <- dep[departamento == "Bolívar" & año >= 2019 & año <= 2025, .(total = round(sum(total)), nueva = round(sum(nueva))), by = .(año, medida)]
cat("Bolívar (valor en millones de $ constantes; número de desembolsos):\n"); print(dcast(b, año ~ medida, value.var = c("total", "nueva")))
cat("Participación de Bolívar en el valor nacional 2025:", round(100 * dep[departamento == "Bolívar" & año == 2025 & medida == "valor", sum(total)] / dep[año == 2025 & medida == "valor", sum(total, na.rm = TRUE)], 2), "%\n")
