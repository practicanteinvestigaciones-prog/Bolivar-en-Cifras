# =========================================================
# 11 · Reloj del ciclo de la construcción en Bolívar (trimestral, 2015-I a 2026-III)
# Método (tipo «business cycle tracer» de Statistics Netherlands, CBS):
#   serie trimestral → suma móvil de 4 trimestres (quita estacionalidad) → log → tendencia con filtro Hodrick-Prescott (λ = 1600)
#   → brecha = log − tendencia, estandarizada (z) → eje X = brecha (nivel frente a su tendencia), eje Y = cambio de la brecha frente
#   al trimestre anterior (impulso). Cuadrantes: auge (X>0, Y>0), desaceleración (X>0, Y<0), contracción (X<0, Y<0), recuperación (X<0, Y>0).
#   Ojo: el filtro HP es inestable en los extremos; el último punto se revisa cuando llegan datos nuevos.
# Series (todas validadas en 01-06):
#   licencias vivienda y no residencial: ELIC, Bolívar, solo municipios con cobertura desde 2015 (grupos 77, 88 y 302) para no mezclar cobertura
#   cemento gris despachado a Bolívar (ECG) · obras iniciadas, área (CEED microdato AU Cartagena hasta 2026-II; 2026-III del anexo publicado)
#   créditos de vivienda desembolsados en Bolívar, número (FIVI)
# Salida: data/final/reloj_ciclo.csv
# =========================================================
suppressMessages({library(data.table); library(readxl)})
P <- Sys.getenv("BEC_CONSTRUCCION", ".trabajo_datos/construccion")
F <- function(x) fread(file.path(P, "data/final", x))
q <- function(a, t) a * 4 + t - 1
el <- F("elic_mes_mpio_bolivar.csv")[cobertura != "1000+" & año >= 2014]
s1 <- el[, .(v = sum(area[destino == "Vivienda"])), by = .(p = q(año, (mes - 1) %/% 3 + 1))][, serie := "Licencias de vivienda (m²)"]
s2 <- el[, .(v = sum(area[destino != "Vivienda"])), by = .(p = q(año, (mes - 1) %/% 3 + 1))][, serie := "Licencias no residenciales (m²)"]
ce <- F("cemento_mes_dpto.csv")[depto_txt == "BOLÍVAR" & año >= 2014]
s3 <- ce[, .(v = sum(total), nm = .N), by = .(p = q(año, (mes - 1) %/% 3 + 1))][nm == 3][, nm := NULL][, serie := "Cemento despachado (t)"]
cm <- F("ceed_cartagena_micro.csv")[estado == "proc_nuevas" & año >= 2014]
s4 <- cm[, .(v = sum(area)), by = .(p = q(año, trim))]
pu <- F("ceed_areas_estados_publicado.csv")[llave == "CARTAGENA"]
s4 <- rbind(s4, pu[!q(año, trim) %in% s4$p, .(p = q(año, trim), v = proc_nuevas)])[, serie := "Obras iniciadas en Cartagena (m²)"]
fv <- F("fivi_trim_dpto.csv")[departamento == "Bolívar" & medida == "numero" & año >= 2014]
s5 <- fv[, .(p = q(año, trim), v = total)][, serie := "Créditos de vivienda (número)"]
S <- rbindlist(list(s1, s2, s3, s4, s5))[order(serie, p)]
hp <- function(y, l = 1600) { n <- length(y); D <- diff(diag(n), differences = 2); as.numeric(solve(diag(n) + l * crossprod(D), y)) }
S[, s4 := frollsum(v, 4), by = serie]
S <- S[!is.na(s4)]
S[, `:=`(ly = log(s4)), by = serie][, tend := hp(ly), by = serie][, brecha := ly - tend]
S[, z := (brecha - mean(brecha)) / sd(brecha), by = serie][, imp := z - shift(z), by = serie]
S[, fase := fcase(z >= 0 & imp >= 0, "Auge", z >= 0 & imp < 0, "Desaceleración", z < 0 & imp < 0, "Contracción", z < 0 & imp >= 0, "Recuperación")]
S[, `:=`(año = p %/% 4, trim = p %% 4 + 1)]
out <- S[año >= 2015 & !is.na(imp), .(serie, año, trim, valor_trim = round(v), suma_4t = round(s4), z = round(z, 3), impulso = round(imp, 3), fase)]
fwrite(out, file.path(P, "data/final/reloj_ciclo.csv"), bom = TRUE)
cat("Último trimestre por serie:\n"); print(out[, .SD[.N], by = serie][, .(serie, año, trim, z, impulso, fase)])
cat("\nFase por año (IV trimestre o último):\n"); print(dcast(out[trim == 4 | (año == max(año) & trim == max(trim[año == max(año)]))], año ~ serie, value.var = "fase", fun.aggregate = function(x) if (length(x)) x[length(x)] else NA_character_, fill = NA))
