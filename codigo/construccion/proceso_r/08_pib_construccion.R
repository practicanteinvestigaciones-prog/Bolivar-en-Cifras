# =========================================================
# 08 · PIB de construcción por departamento (cuentas departamentales, base 2015)
# Fuente: DANE, anex-PIBDep-Activecono-2025pr.xlsx (2005-2025pr; 2024p provisional, 2025pr preliminar)
#   Cuadro 1 = valor agregado a precios corrientes (miles de millones) · Cuadro 2 = series encadenadas de volumen, ref. 2015
#   Cada cuadro apila bloques por actividad (12 agrupaciones CIIU Rev. 4); se toman «Construcción» y el PIB total.
# Validación: suma de dptos = COLOMBIA (precios corrientes; el volumen encadenado no es aditivo); crecimiento real recalculado.
# Salida: data/final/pib_construccion_dpto.csv
# =========================================================
suppressMessages({library(readxl); library(data.table)})
P <- Sys.getenv("BEC_CONSTRUCCION", ".trabajo_datos/construccion")
f <- file.path(P, "data/raw/PIB/anex-PIBDep-Activecono-2025pr.xlsx")

lee_bloques <- function(s) {
  d <- as.data.table(suppressMessages(read_excel(f, sheet = s, col_names = FALSE)))
  v1 <- as.character(d[[1]]); hdrs <- which(grepl("^Código", v1))
  rbindlist(lapply(hdrs, function(h) {
    tit <- tail(v1[1:(h - 1)][!is.na(v1[1:(h - 1)])], 1); tit <- trimws(sub("\n.*$", "", tit))
    yr <- as.character(unlist(d[h])); cy <- which(grepl("^[0-9]{4}", yr)); cy <- cy[!duplicated(substr(yr[cy], 1, 4))]   # primer bloque de años = valores
    fin <- h + which(is.na(v1[(h + 1):nrow(d)]) & is.na(as.character(d[[2]][(h + 1):nrow(d)])))[1] - 1
    x <- d[(h + 1):fin]
    melt(data.table(actividad = tit, cod = as.character(x[[1]]), departamento = trimws(as.character(x[[2]])), x[, cy, with = FALSE]),
         id.vars = c("actividad", "cod", "departamento"), variable.name = "col", value.name = "valor")[
      , `:=`(año = as.integer(substr(yr[cy][match(col, names(x)[cy])], 1, 4)), estado = sub("^[0-9]{4}", "", yr[cy][match(col, names(x)[cy])]), valor = as.numeric(valor), col = NULL)][]
  }))
}
c1 <- lee_bloques("Cuadro 1"); c2 <- lee_bloques("Cuadro 2")
cat("Actividades:", paste(unique(c1$actividad), collapse = " | "), "\n")
act_c <- grep("^Construcci", unique(c1$actividad), value = TRUE); act_t <- grep("^Producto Interno Bruto|^PIB|Valor agregado bruto", unique(c1$actividad), value = TRUE)
cat("Construcción =", act_c, "; total =", paste(act_t, collapse = " / "), "\n")
act_t <- act_t[1]

chk <- c1[actividad == act_c, .(suma = sum(valor[departamento != "COLOMBIA"], na.rm = TRUE), col = valor[departamento == "COLOMBIA"]), by = año]
cat("Suma de dptos vs COLOMBIA (construcción, corrientes):", nrow(chk), "años; máx |dif| =", signif(chk[, max(abs(suma - col))], 3), "miles de millones\n")
chk2 <- c1[actividad == act_t, .(suma = sum(valor[departamento != "COLOMBIA"], na.rm = TRUE), col = valor[departamento == "COLOMBIA"]), by = año]
cat("Suma de dptos vs COLOMBIA (PIB total, corrientes): máx |dif| =", signif(chk2[, max(abs(suma - col))], 3), "\n")

out <- merge(c1[actividad == act_c, .(cod, departamento, año, estado, va_constr_corr = valor)],
             c2[actividad == act_c, .(departamento, año, va_constr_vol = valor)], by = c("departamento", "año"))
out <- merge(out, c1[actividad == act_t, .(departamento, año, pib_corr = valor)], by = c("departamento", "año"))
setorder(out, departamento, año)
out[, `:=`(pct_pib = round(100 * va_constr_corr / pib_corr, 2), crec_real = round(100 * (va_constr_vol / shift(va_constr_vol) - 1), 2)), by = departamento]
out[, pct_nacional := round(100 * va_constr_corr / va_constr_corr[departamento == "COLOMBIA"], 2), by = año]
fwrite(out, file.path(P, "data/final/pib_construccion_dpto.csv"), bom = TRUE)
cat("Bolívar vs Colombia:\n")
print(dcast(out[departamento %in% c("Bolívar", "COLOMBIA") & año >= 2015], año + estado ~ departamento, value.var = c("va_constr_corr", "pct_pib", "crec_real")))
cat("Bolívar, % del VA de construcción nacional 2025:", out[departamento == "Bolívar" & año == 2025, pct_nacional], "\n")
