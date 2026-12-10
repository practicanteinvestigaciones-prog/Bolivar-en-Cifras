# =========================================================
# 10 · Ejercicio nuevo: ¿cuánto tarda una obra y cuántas se paralizan? (CEED, seguimiento por obra)
# Fuente: DANE, microdato CEED cat. 873 (II trim. 2026), vía data/final/ceed_micro_recorte.rds (03_ceed_cubo_validacion.R)
# Unidad: la obra (NOFORMULAR, único dentro del municipio). Una obra de uso mixto trae una fila por destino en el mismo
#   trimestre → se colapsa a obra-trimestre; destino = el de mayor área; VIS = tiene alguna unidad VIS o VIP.
# Cohorte: obras que ENTRAN como nuevas (estado proc_nuevas) entre 2012-I y 2025-IV. Evento: primer trimestre culminada.
# Censura: obras sin culminar al último trimestre observado (2026-II) o que dejan de aparecer → Kaplan-Meier.
# Salidas: data/final/duracion_obras_km.csv (curvas), duracion_obras_resumen.csv; doc/auditoria/duracion_obras_chequeos.csv
# =========================================================
suppressMessages(library(data.table))
P <- Sys.getenv("BEC_CONSTRUCCION", ".trabajo_datos/construccion")
m <- readRDS(file.path(P, "data/final/ceed_micro_recorte.rds"))[!is.na(au_am) & estado != "otro"]
m[, p := ANO_CENSO * 4 + TRIMESTRE - 1]; PMAX <- m[, max(p)]
for (j in c("UNI_DEC_VIP", "UNI_DEC_VIS")) set(m, which(is.na(m[[j]])), j, 0L)
o <- m[, .(estado = estado[which.max(AREATOTCO2)], area = sum(as.numeric(AREATOTCO2)), dest = DESTINO2[which.max(AREATOTCO2)],
           vis = sum(UNI_DEC_VIP + UNI_DEC_VIS) > 0), by = .(llave, DPTO_MPIO, NOFORMULAR, p)]
setorder(o, llave, DPTO_MPIO, NOFORMULAR, p)
h <- o[, .(p0 = p[1], e0 = estado[1], p_ini = p[estado == "proc_nuevas"][1], p_cul = p[estado == "culminadas"][1], p_ult = max(p),
           par = any(estado %like% "^par"), dest = dest[1], vis = any(vis), area = area[1]), by = .(llave, DPTO_MPIO, NOFORMULAR)]
coh <- h[!is.na(p_ini) & p_ini == p0 & p_ini >= 2012 * 4 & p_ini <= 2025 * 4 + 3]
coh[, par := h[coh, on = .(llave, DPTO_MPIO, NOFORMULAR), x.par]]
coh[, `:=`(evento = !is.na(p_cul), dur = fifelse(!is.na(p_cul), p_cul - p_ini, pmin(p_ult, PMAX) - p_ini))]
coh[, sale_sin_culminar := !evento & p_ult < PMAX]
coh[, grupo := fcase(dest == 1, "Apartamentos", dest == 4, "Casas", default = "No residencial")]
coh[, cohorte := fcase(p_ini < 2016 * 4, "2012-2015", p_ini < 2020 * 4, "2016-2019", default = "2020-2025")]
chk <- coh[, .(obras = .N, culminadas = sum(evento), siguen = sum(!evento & p_ult == PMAX), salen_sin_culminar = sum(sale_sin_culminar)), by = llave][order(-obras)]
fwrite(chk, file.path(P, "doc/auditoria/duracion_obras_chequeos.csv"), bom = TRUE)
cat("Cohorte:", nrow(coh), "obras en", uniqueN(coh$llave), "áreas; Cartagena:\n"); print(chk[llave == "CARTAGENA"])
cat("Obras que dejan de aparecer sin culminar (todas las áreas):", round(100 * coh[, mean(sale_sin_culminar)], 1), "%\n")

km <- function(d) {   # Kaplan-Meier: % de obras SIN terminar tras t trimestres
  t <- sort(unique(d$dur[d$evento])); s <- 1; out <- list(data.table(t = 0, sin_terminar = 100, en_riesgo = nrow(d)))
  for (ti in t) { n <- d[dur >= ti, .N]; e <- d[dur == ti & evento, .N]; s <- s * (1 - e / n); out[[length(out) + 1]] <- data.table(t = ti, sin_terminar = round(100 * s, 2), en_riesgo = n) }
  r <- rbindlist(out); r[t <= 24]
}
med <- function(k) k[sin_terminar <= 50, min(t)]
q75 <- function(k) k[sin_terminar <= 25, suppressWarnings(min(t))]
seg <- list(list("Todas", quote(TRUE)), list("Apartamentos", quote(grupo == "Apartamentos")), list("Casas", quote(grupo == "Casas")),
            list("No residencial", quote(grupo == "No residencial")), list("Vivienda VIS", quote(grupo != "No residencial" & vis)),
            list("Vivienda No VIS", quote(grupo != "No residencial" & !vis)),
            list("Cohorte 2012-2015", quote(cohorte == "2012-2015")), list("Cohorte 2016-2019", quote(cohorte == "2016-2019")), list("Cohorte 2020-2025", quote(cohorte == "2020-2025")))
curvas <- list(); res <- list()
for (a in c("CARTAGENA", sort(setdiff(unique(coh$llave), "CARTAGENA")))) for (s in seg) {
  d <- coh[llave == a][eval(s[[2]])]; if (nrow(d) < 100) next
  k <- km(d); curvas[[length(curvas) + 1]] <- k[, `:=`(area = a, segmento = s[[1]])]
  res[[length(res) + 1]] <- data.table(area = a, segmento = s[[1]], obras = nrow(d), mediana_trim = med(k), p75_trim = q75(k),
                                       pct_paraliza = round(100 * mean(d$par), 1), pct_sin_terminar_8t = k[t <= 8, last(sin_terminar)])
}
curvas <- rbindlist(curvas); res <- rbindlist(res)
fwrite(curvas, file.path(P, "data/final/duracion_obras_km.csv"), bom = TRUE)
fwrite(res, file.path(P, "data/final/duracion_obras_resumen.csv"), bom = TRUE)
cat("\nCartagena:\n"); print(res[area == "CARTAGENA"])
cat("\nTodas las obras, por área (mediana en trimestres y % que se paraliza):\n"); print(res[segmento == "Todas"][order(mediana_trim, pct_paraliza)])
