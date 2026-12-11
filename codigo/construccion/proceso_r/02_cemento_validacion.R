# =========================================================
# 02 · Despachos de cemento gris (ECG): serie departamental con granel + empacado y canal, validada
# Fuente: DANE, anex-ECG-oct2026.xlsx
#   Anexo 5 = nacional por tipo de empaque · Anexo 6 = departamento × empaque · Anexo 7 = departamento × canal
# Validación: suma de departamentos (A6) = nacional (A5); A7 total = A6 total por dpto y mes.
# Salida: data/final/cemento_mes_dpto.csv, doc/auditoria/cemento_validacion.csv
# =========================================================
suppressMessages({library(readxl); library(data.table)})
P <- Sys.getenv("BEC_CONSTRUCCION", ".trabajo_datos/construccion")
f <- file.path(P, "data/raw/ECG/anex-ECG-oct2026.xlsx")
MESES <- c("Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic")

lee_tabla <- function(hoja, ncol_datos, nombres) {
  d <- as.data.table(suppressMessages(read_excel(f, sheet = hoja, col_names = FALSE)))
  d <- d[, 1:(2 + ncol_datos)]; setnames(d, c("año", "mes", nombres))
  d[, año := suppressWarnings(as.integer(año))][, año := nafill(año, "locf")]
  d <- d[mes %in% MESES]   # filtra por contenido (no por posición)
  d[, mes := match(mes, MESES)]; d
}
# A5 nacional (columna 2 vacía: año en la 1, mes en la 3)
a5 <- as.data.table(suppressMessages(read_excel(f, sheet = "Anexo 5", col_names = FALSE)))[, c(1, 3:6)]
setnames(a5, c("año", "mes", "granel", "empacado", "total"))
a5[, año := nafill(suppressWarnings(as.integer(año)), "locf")]; a5 <- a5[mes %in% MESES][, mes := match(mes, MESES)]
a5[, (3:5) := lapply(.SD, as.numeric), .SDcols = 3:5]
# A6 departamento × empaque
a6 <- lee_tabla("Anexo 6", 4, c("depto_txt", "granel", "empacado", "total"))
a6[, (4:6) := lapply(.SD, as.numeric), .SDcols = 4:6]
a6[, depto_txt := trimws(gsub("[0-9]+$", "", trimws(depto_txt)))]
# A7.1 departamento × canal desde ene-2020 (incluye Atlántico y Bolívar por separado; «comercialización y otros» juntos).
# El Anexo 7 (hasta dic-2019) no se usa: ahí Bolívar va dentro de «Resto».
a7 <- lee_tabla("Anexo 7.1", 5, c("depto_txt", "concreteras", "comercializacion_otros", "constructores", "total"))
a7[, (4:7) := lapply(.SD, as.numeric), .SDcols = 4:7]
a7[, depto_txt := trimws(gsub("[0-9]+$", "", trimws(depto_txt)))]
cat("A7.1:", nrow(a7), "filas, desde", a7[1, año], "; dptos:", paste(sort(unique(a7$depto_txt)), collapse = ", "), "\n")
cat("A5:", nrow(a5), "meses (", a5[1, año], "-", a5[.N, año], a5[.N, mes], ")\nA6:", nrow(a6), "filas;", uniqueN(a6$depto_txt), "departamentos:\n")
print(sort(unique(a6$depto_txt)))

# --- validaciones ---
s6 <- a6[, .(granel = sum(granel), empacado = sum(empacado), total = sum(total)), by = .(año, mes)]
v1 <- merge(a5, s6, by = c("año", "mes"), suffixes = c("_dane_A5", "_suma_A6"))
v1[, `:=`(dif_granel = granel_suma_A6 - granel_dane_A5, dif_empacado = empacado_suma_A6 - empacado_dane_A5, dif_total = total_suma_A6 - total_dane_A5)]
cat("\nSuma de dptos (A6) vs nacional (A5):", nrow(v1), "meses; máx |dif| granel / empacado / total (t):",
    v1[, max(abs(dif_granel))], "/", v1[, max(abs(dif_empacado))], "/", v1[, max(abs(dif_total))], "\n")
cat("A6: granel + empacado = total, máx |dif| =", a6[, max(abs(granel + empacado - total))], "\n")
v2 <- merge(a6[año >= 2020, .(año, mes, depto_txt, total_A6 = total)], a7[, .(año, mes, depto_txt, total_A7 = total,
            suma_canales = concreteras + comercializacion_otros + constructores)], by = c("año", "mes", "depto_txt"), all = TRUE)
cat("A7.1 vs A6 (total por dpto y mes, 2020+):", nrow(v2), "filas; solo en A6:", v2[is.na(total_A7), .N], "(", paste(unique(v2[is.na(total_A7), depto_txt]), collapse = ", "),
    "); solo en A7.1:", v2[is.na(total_A6), .N], "; máx |dif| =", v2[, max(abs(total_A7 - total_A6), na.rm = TRUE)],
    "; canales vs total A7.1:", v2[, max(abs(suma_canales - total_A7), na.rm = TRUE)], "\n")
fwrite(v1, file.path(P, "doc/auditoria/cemento_validacion_A5_A6.csv"), bom = TRUE)
fwrite(v2, file.path(P, "doc/auditoria/cemento_validacion_A6_A7.csv"), bom = TRUE)

# --- salida ---
DIVI <- c("ANTIOQUIA" = "05", "ATLÁNTICO" = "08", "BOGOTÁ, D.C." = "11", "BOLÍVAR" = "13", "BOYACÁ" = "15", "CALDAS" = "17",
          "CASANARE" = "85", "CESAR" = "20", "CUNDINAMARCA" = "25", "HUILA" = "41", "MAGDALENA" = "47", "META" = "50",
          "NARIÑO" = "52", "NORTE DE SANTANDER" = "54", "QUINDÍO" = "63", "SANTANDER" = "68", "SUCRE" = "70",
          "TOLIMA" = "73", "VALLE DEL CAUCA" = "76")
out <- merge(a6, a7[, .(año, mes, depto_txt, concreteras, comercializacion_otros, constructores)], by = c("año", "mes", "depto_txt"), all.x = TRUE)
out[, cod_depto := DIVI[toupper(depto_txt)]]
cat("\nSin código DIVIPOLA (grupos del DANE):", paste(unique(out[is.na(cod_depto), depto_txt]), collapse = ", "), "\n")
fwrite(out[order(año, mes, depto_txt)], file.path(P, "data/final/cemento_mes_dpto.csv"), bom = TRUE)
b <- out[cod_depto == "13" & año >= 2019, .(total = sum(total), meses = .N, pct_empacado = round(100 * sum(empacado) / sum(total), 1),
         pct_comerc_otros = round(100 * sum(comercializacion_otros) / sum(total), 1),
         pct_concreteras = round(100 * sum(concreteras) / sum(total), 1)), by = año]
cat("Bolívar por año:\n"); print(b)
