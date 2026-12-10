# =========================================================
# 05 · Concreto premezclado (EC): producción por departamento y destino, validada
# Fuente: DANE, anex-EC-oct2026.xlsx (ene-2022 a oct-2026; m3)
#   A1 = nacional · A3.1 = 10 dptos + Resto · A4 = dpto × destino (vivienda, obras civiles, edificaciones, otros)
# Validación: suma de dptos (A3.1) = nacional (A1); A4 total = A3.1; destinos de A4 suman su total.
# Salida: data/final/concreto_mes_dpto.csv
# =========================================================
suppressMessages({library(readxl); library(data.table)})
P <- Sys.getenv("BEC_CONSTRUCCION", ".trabajo_datos/construccion")
f <- file.path(P, "data/raw/EC/anex-EC-oct2026.xlsx")
MESES <- c("Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic")
hoja <- function(s) as.data.table(suppressMessages(read_excel(f, sheet = s, col_names = FALSE)))
fecha <- function(d) { d[, año := nafill(suppressWarnings(as.integer(unlist(d[, 1]))), "locf")]; d <- d[unlist(d[, 2]) %in% MESES]; d[, mes := match(unlist(d[, 2]), MESES)]; d }

a1 <- fecha(hoja("Anexo 1")); a1 <- a1[, .(año, mes, nacional = as.numeric(unlist(a1[, 3])))]
h3 <- hoja("Anexo 3"); fila_dep <- which(apply(h3, 1, function(r) any(r %in% "Bolívar")))[1]
deps <- unlist(h3[fila_dep, 3:14]); a3 <- fecha(h3)
a3 <- a3[, c(3:14, ncol(a3) - 1, ncol(a3)), with = FALSE]; setnames(a3, c(gsub("[0-9]+$", "", deps), "año", "mes"))
a3 <- melt(a3, id.vars = c("año", "mes"), variable.name = "departamento", value.name = "m3")[, m3 := as.numeric(m3)]
a4 <- fecha(hoja("Anexo 4")); a4 <- a4[, c(3:8, ncol(a4) - 1, ncol(a4)), with = FALSE]
setnames(a4, c("departamento", "vivienda", "obras_civiles", "edificaciones", "otros", "total", "año", "mes"))
a4[, (2:6) := lapply(.SD, as.numeric), .SDcols = 2:6][, departamento := gsub("[0-9]+$", "", trimws(departamento))]

s3 <- a3[departamento != "Total", .(suma = sum(m3)), by = .(año, mes)]
v1 <- merge(a1, s3, by = c("año", "mes")); cat("A3 suma de dptos vs A1 nacional:", nrow(v1), "meses; máx |dif| =", signif(v1[, max(abs(suma - nacional))], 3), "m3\n")
cat("A3 «Total» vs A1:", signif(merge(a1, a3[departamento == "Total"], by = c("año", "mes"))[, max(abs(m3 - nacional))], 3), "\n")
v2 <- merge(a3[departamento != "Total"], a4, by = c("año", "mes", "departamento"), all = TRUE)
cat("A4 vs A3 por dpto y mes:", nrow(v2), "filas; sin pareja", v2[is.na(m3) | is.na(total), .N], "(", paste(unique(v2[is.na(m3) | is.na(total), departamento]), collapse = ", "),
    "); máx |dif| =", signif(v2[, max(abs(total - m3), na.rm = TRUE)], 3), "; destinos vs total:", signif(v2[, max(abs(vivienda + obras_civiles + edificaciones + otros - total), na.rm = TRUE)], 3), "\n")
fwrite(v2, file.path(P, "doc/auditoria/concreto_validacion.csv"), bom = TRUE)
fwrite(a4[order(departamento, año, mes)], file.path(P, "data/final/concreto_mes_dpto.csv"), bom = TRUE)
b <- a4[departamento == "Bolívar", .(meses = .N, total = round(sum(total)), pct_vivienda = round(100 * sum(vivienda) / sum(total), 1),
         pct_obras_civiles = round(100 * sum(obras_civiles) / sum(total), 1), pct_edif = round(100 * sum(edificaciones) / sum(total), 1)), by = año]
cat("Bolívar:\n"); print(b)
cat("Participación de Bolívar en el nacional, 2025:", round(100 * a4[departamento == "Bolívar" & año == 2025, sum(total)] / a1[año == 2025, sum(nacional)], 1), "%\n")
