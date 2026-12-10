# =========================================================
# 07 · Empleo en construcción por departamento
# Fuentes: (1) DANE, anex-GEIHDepartamentos-2025.xls, hoja «Ocu ramas anual  Dptos CIIU 4» (ocupados por rama, miles, 2015-2025, 23 dptos;
#              sin Bogotá) → serie oficial de ocupados en construcción.
#          (2) Cubo propio GEIH con FEX_DPTO (Sistema inteligencia económica, code/44_cubo_23dptos_fexdpto.R → cubo_ramas_<año>.csv;
#              RAMA4D_R4; 2022-2025) → formal / informal dentro de construcción (divisiones CIIU 41, 42, 43).
# Validación: ocupados en construcción del cubo (41-43) = rama «Construcción» del anexo, 23 dptos × 2022-2025.
# Salida: data/final/empleo_construccion_dpto.csv
# =========================================================
suppressMessages({library(readxl); library(data.table)})
P <- Sys.getenv("BEC_CONSTRUCCION", ".trabajo_datos/construccion")
S <- Sys.getenv("BEC_GEIH", ".trabajo_datos/geih")
f <- file.path(S, "data/raw/DANE_docs/GEIH/anex-GEIHDepartamentos-2025.xls")
d <- as.data.table(suppressMessages(read_excel(f, sheet = "Ocu ramas anual  Dptos CIIU 4", col_names = FALSE)))
v1 <- as.character(d[[1]])
ini <- which(v1 %in% "Concepto") - 1                     # la fila anterior a «Concepto» es el nombre del dpto
años <- suppressWarnings(as.integer(unlist(d[ini[1] + 2])))
anx <- rbindlist(lapply(ini, function(i) {
  r <- i + which(grepl("^Construcci", v1[(i + 1):min(i + 25, nrow(d))]))[1]; t <- i + which(v1[(i + 1):min(i + 25, nrow(d))] %in% "Total ocupados")[1]
  data.table(departamento = v1[i], año = años, ocu_construccion = as.numeric(unlist(d[r])) * 1000, ocu_total = as.numeric(unlist(d[t])) * 1000)[!is.na(año)]
}))
cat("Anexo:", uniqueN(anx$departamento), "dptos,", paste(range(anx$año), collapse = "-"), "\n")

cub <- rbindlist(lapply(2022:2025, function(a) fread(file.path(S, sprintf("data/final/bolivar_en_cifras_23dptos/cubo_ramas_%d.csv", a)), colClasses = list(character = c("cod_divipola", "rama4")))))
cub <- cub[estado %like% "^ocupado"][, div := substr(sprintf("%04s", rama4), 1, 2)]
cc <- cub[div %in% c("41", "42", "43"), .(ocu = sum(personas), formal = sum(personas[estado == "ocupado_formal"]), informal = sum(personas[estado == "ocupado_informal"]), n = sum(n)),
          by = .(cod_divipola, año = id_año)]
cat("Estados en el cubo:", paste(unique(cub$estado), collapse = ", "), "\n")
# nombres: el cubo trae código; el anexo trae nombre → llave por orden alfabético de nombres normalizados del anexo y DIVIPOLA
DIV <- c("05" = "Antioquia", "08" = "Atlántico", "13" = "Bolívar", "15" = "Boyacá", "17" = "Caldas", "18" = "Caquetá", "19" = "Cauca", "20" = "Cesar",
         "23" = "Córdoba", "25" = "Cundinamarca", "27" = "Chocó", "41" = "Huila", "44" = "La Guajira", "47" = "Magdalena", "50" = "Meta", "52" = "Nariño",
         "54" = "Norte de Santander", "63" = "Quindío", "66" = "Risaralda", "68" = "Santander", "70" = "Sucre", "73" = "Tolima", "76" = "Valle del Cauca")
cc[, departamento := DIV[sprintf("%02d", as.integer(cod_divipola))]]
anx[, departamento := trimws(departamento)]
v <- merge(anx, cc, by = c("departamento", "año"), all.y = TRUE)
cat("Cotejo cubo vs anexo:", nrow(v), "dpto-año; sin pareja:", v[is.na(ocu_construccion), .N], "(", paste(unique(v[is.na(ocu_construccion), departamento]), collapse = ", "), ")",
    "; máx |dif| =", round(v[, max(abs(ocu - ocu_construccion), na.rm = TRUE)]), "personas\n")
fwrite(v, file.path(P, "doc/auditoria/empleo_construccion_validacion.csv"), bom = TRUE)

out <- merge(anx, cc[, .(departamento, año, ocu_formal = formal, ocu_informal = informal, encuestas = n)], by = c("departamento", "año"), all.x = TRUE)
out[, `:=`(pct_construccion = round(100 * ocu_construccion / ocu_total, 2), pct_informal = round(100 * ocu_informal / (ocu_formal + ocu_informal), 2))]
fwrite(out[order(departamento, año)], file.path(P, "data/final/empleo_construccion_dpto.csv"), bom = TRUE)
cat("Bolívar:\n"); print(out[departamento == "Bolívar", .(año, ocu_construccion = round(ocu_construccion), pct_construccion, pct_informal, encuestas)])
cat("Informalidad en construcción 2025 (23 dptos):", out[año == 2025, round(100 * sum(ocu_informal) / sum(ocu_formal + ocu_informal), 1)], "%\n")
