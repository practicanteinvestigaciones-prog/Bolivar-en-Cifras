# =========================================================
# 04 · Índice de costos de la construcción de edificaciones (ICOCED): serie por dominio + detalle Cartagena
# Fuente: DANE, anex-ICOCED-oct2026.xlsx (base dic-2021 = 100; ene-2022 a oct-2026)
#   Anexo 1 = índice y variaciones por dominio · 4.1 / 4.2 = residencial VIS / No VIS por dominio
#   6.7 = dominio × grupo de costo (mes actual) · 7.1 = dominio × grupo × insumo (mes actual)
# El ICOCED es un índice publicado (no hay microdato): la validación es de consistencia interna —
# las variaciones anual y año corrido recalculadas desde el número índice deben igualar las publicadas.
# Salidas: data/final/icoced_mes_dominio.csv, icoced_vis_novis_mes_dominio.csv, icoced_grupos_insumos_oct2026.csv
# =========================================================
suppressMessages({library(readxl); library(data.table)})
P <- Sys.getenv("BEC_CONSTRUCCION", ".trabajo_datos/construccion")
f <- file.path(P, "data/raw/ICOCED/anex-ICOCED-oct2026.xlsx")
MESES <- c("Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre")
limpia_dom <- function(x) trimws(gsub("\\*", "", gsub("_", " ", x)))

# Lee una hoja «ancha» (Total + dominios en bloques). Columna de índice = la que dice «Número índice» en la fila de encabezados.
lee_ancha <- function(hoja) {
  d <- as.data.table(suppressMessages(read_excel(f, sheet = hoja, col_names = FALSE)))
  hdr <- which(apply(d, 1, function(r) any(r %in% "Número índice")))[1]
  idx_cols <- which(unlist(d[hdr]) %in% "Número índice")
  # el nombre del dominio puede estar sobre el índice o sobre la primera columna del bloque (p. ej. la de ponderación)
  ini <- c(1, head(idx_cols, -1) + 1); ini[1] <- idx_cols[1]
  nombres <- vapply(seq_along(idx_cols), function(k) {
    if (k == 1) return("Total")
    v <- unlist(d[1:(hdr - 1), (idx_cols[k - 1] + 1):idx_cols[k], with = FALSE]); v <- v[!is.na(v) & !grepl("^(Dominio|Peso|Ponderaci)", v)]
    if (!length(v)) NA_character_ else limpia_dom(tail(v, 1)) }, character(1))
  sub_hdr <- unlist(d[hdr + 1])
  datos <- d[(hdr + 2):nrow(d)]; datos[, año := nafill(suppressWarnings(as.integer(unlist(datos[, 1]))), "locf")]
  datos <- datos[unlist(datos[, 2]) %in% MESES]; datos[, mes := match(unlist(datos[, 2]), MESES)]
  rbindlist(lapply(seq_along(idx_cols), function(k) {
    j <- idx_cols[k]; fin <- if (k < length(idx_cols)) idx_cols[k + 1] - 1 else ncol(d)
    col <- function(nm) { w <- j - 1 + which(sub_hdr[j:fin] %in% nm)[1]; if (is.na(w)) NA_real_ else suppressWarnings(as.numeric(unlist(datos[, w, with = FALSE]))) }
    data.table(dominio = nombres[k], año = datos$año, mes = datos$mes, indice = suppressWarnings(as.numeric(unlist(datos[, j, with = FALSE]))),
               var_mensual = col("Mensual"), var_ano_corrido = col("Año corrido"), var_anual = col("Anual"))
  }))
}
chequea <- function(x, nombre) {
  setorder(x, dominio, año, mes)
  x[, `:=`(anual_calc = 100 * (indice / shift(indice, 12) - 1)), by = dominio]
  x[, dic_prev := indice[mes == 12][match(año - 1, año[mes == 12])], by = dominio]
  x[, ac_calc := 100 * (indice / dic_prev - 1)][año == 2022, ac_calc := indice - 100]
  cat(nombre, ":", uniqueN(x$dominio), "dominios,", x[, .N], "filas;", x[, min(año)], "-", x[.N, paste(año, mes)],
      "| máx |dif| anual:", round(x[!is.na(var_anual) & !is.na(anual_calc), max(abs(var_anual - anual_calc))], 3),
      "pp; año corrido:", round(x[!is.na(var_ano_corrido), max(abs(var_ano_corrido - ac_calc), na.rm = TRUE)], 3), "pp\n")
  x[, c("anual_calc", "dic_prev", "ac_calc") := NULL][]
}
a1 <- chequea(lee_ancha("Anexo 1"), "Anexo 1 (total)")
print(sort(unique(a1$dominio)))
vis <- chequea(lee_ancha("Anexo 4.1"), "Anexo 4.1 (VIS)")[, segmento := "VIS"]
nov <- chequea(lee_ancha("Anexo 4.2"), "Anexo 4.2 (No VIS)")[, segmento := "No VIS"]
fwrite(a1, file.path(P, "data/final/icoced_mes_dominio.csv"), bom = TRUE)
fwrite(rbind(vis, nov), file.path(P, "data/final/icoced_vis_novis_mes_dominio.csv"), bom = TRUE)

# Grupos de costo e insumos por dominio (solo el mes de corte)
largo <- function(hoja, cols) {
  d <- as.data.table(suppressMessages(read_excel(f, sheet = hoja, col_names = FALSE, skip = 9)))[, seq_along(cols), with = FALSE]
  setnames(d, cols); d <- d[!is.na(get(cols[2])) & !is.na(suppressWarnings(as.numeric(get(cols[length(cols)]))))]
  num <- setdiff(cols, c("dominio", "grupo", "insumo"))
  d[, (num) := lapply(.SD, function(z) suppressWarnings(as.numeric(z))), .SDcols = num][, dominio := limpia_dom(dominio)][]
}
g67 <- largo("Anexo 6.7", c("dominio", "grupo", "peso", "indice", "var_mensual", "var_ano_corrido", "var_anual", "contr_mensual", "contr_ac", "contr_anual"))
i71 <- largo("Anexo 7.1", c("dominio", "grupo", "insumo", "peso", "indice", "var_mensual", "var_ano_corrido", "var_anual"))
cat("Anexo 6.7:", nrow(g67), "filas; pesos por dominio suman:", paste(range(round(g67[, sum(peso), by = dominio]$V1, 1)), collapse = "–"), "\n")
cat("Anexo 7.1:", nrow(i71), "filas;", uniqueN(i71$dominio), "dominios\n")
fwrite(rbind(g67[, nivel := "grupo"], i71[, nivel := "insumo"], fill = TRUE), file.path(P, "data/final/icoced_grupos_insumos_oct2026.csv"), bom = TRUE)

cat("\nCartagena AU vs Total, variación anual a octubre:\n")
print(dcast(a1[dominio %in% c("Total", "Cartagena AU") & mes == 10, .(dominio, año, var_anual)], año ~ dominio, value.var = "var_anual"))
cat("Ranking variación anual oct-2026 (", a1[año == 2026 & mes == 10, .N], "dominios ):\n")
print(a1[año == 2026 & mes == 10][order(-var_anual), .(dominio, var_anual)])
cat("Cartagena, grupos de costo:\n"); print(g67[dominio %like% "Cartagena", .(grupo, peso, var_anual, contr_anual)])
cat("Cartagena, 8 insumos con mayor variación anual (peso >= 0,5):\n"); print(i71[dominio %like% "Cartagena" & peso >= 0.5][order(-var_anual)][1:8, .(grupo, insumo, peso, var_anual)])
