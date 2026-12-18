# Shared setup for 5_results.Rmd and 6_robustness.Rmd: packages, data, El Nino instrument, helpers

library(pacman)
p_load(tidyverse, data.table, fixest, maps)
setFixest_notes(FALSE)
options(width = 160)

data_dir <- "G:/My Drive/ECON740 Research Project"
raw <- file.path(data_dir, "Raw Data")
fin <- file.path(data_dir, "Final Data")
rd <- function(f) fread(file.path(raw, f))

# Country-year panel: heat, El Nino, Indian Ocean Dipole and controls
w <- rd("mhw_country_year_global.csv") %>%
  left_join(rd("mhw_country_year_global_detrended.csv"), by = c("Country", "year")) %>%
  left_join(rd("nino34_annual.csv"), by = "year") %>%
  left_join(rd("dmi_annual.csv"), by = "year") %>%
  left_join(rd("country_region_global.csv"), by = "Country") %>%
  left_join(rd("country_centroids_global.csv"), by = "Country") %>%
  left_join(rd("rain_country_year_global.csv"), by = c("Country", "year")) %>%
  left_join(rd("hits_global.csv"), by = c("Country", "year")) %>%
  left_join(rd("rough_sea_country_year_global.csv"), by = c("Country", "year")) %>%
  left_join(rd("upwelling_country_year_global.csv"), by = c("Country", "year")) %>%
  left_join(rd("chlorophyll_country_year_global.csv"), by = c("Country", "year")) %>%
  mutate(hit64 = coalesce(hit64, 0)) %>%
  as.data.table()

# Exposure: each country's response of heatwave days to El Nino (and the Dipole), 1982-2000 only
sens <- w[year <= 2000, {
  f <- lm(mhw_days ~ nino_djf + nino_cal)
  g <- lm(mhw_days ~ dmi_cal + dmi_son)
  .(b_djf = coef(f)[2], b_cal = coef(f)[3], d_cal = coef(g)[2], d_son = coef(g)[3])
}, by = Country]
w <- merge(w, sens, by = "Country")

# Instrument = predicted heatwave days; all heat variables in units of 30 days
w[, Z := (b_djf * nino_djf + b_cal * nino_cal) / 30]
w[, D := (d_cal * dmi_cal + d_son * dmi_son) / 30]
w <- w[order(Country, year)]
w[, `:=`(h = mhw_days / 30, hl = shift(mhw_days) / 30, Zl = shift(Z), Zf = shift(Z, -1), Dl = shift(D),
         hd = mhw_days_dt / 30, hdl = shift(mhw_days_dt) / 30,
         rl = shift(rain_z), cl = shift(hit64), r = rough_days / 30, rrl = shift(rough_days) / 30,
         u = upwelling, ul = shift(upwelling), chl = log_chl, chll = shift(log_chl)), by = Country]

# Catch: read an outcome, keep usable series, build the regression panel
lc <- function(o) {
  read.csv(file.path(fin, paste0("fish_", o, "_global_1980_2023.csv")), check.names = FALSE) %>%
    pivot_longer(-c(Country, Unit), names_to = "year", values_to = "catch") %>%
    mutate(year = as.integer(year)) %>%
    as.data.table()
}
usable <- function(o) {
  lc(o)[year >= 2010][order(Country, year),
    .(ok = sum(catch <= 0) == 0 & sum(diff(catch) == 0) <= 9 & mean(catch) >= 20), by = Country][ok == TRUE, Country]
}
panel <- function(o, keep = usable(o)) {
  merge(lc(o)[Country %in% keep & catch > 0 & year >= 1983], w, by = c("Country", "year"))[
    !is.na(hl) & !is.na(Zl)][, y := log(catch)]
}

OUTCOMES <- c(nearshore = "Coastal fish & shellfish", nearshore_finfish = "Coastal fish",
              nearshore_shellfish = "Coastal shellfish", total_ex_tuna = "All sea catch, no tuna",
              total_marine = "All sea catch")

# 2SLS: this year's and last year's heat instrumented by this year's and last year's predicted heat
iv <- function(d, ctrl = "1", fe = "Country + year", endo = "h + hl", ins = "Z + Zl", vc = ~Country) {
  feols(as.formula(paste("y ~", ctrl, "|", fe, "|", endo, "~", ins)), d, vcov = vc)
}

# Print a coefficient as "% (s.e.) stars"
stars <- function(p) ifelse(p < .01, "***", ifelse(p < .05, "**", ifelse(p < .1, "*", "")))
est <- function(f, v, scale = 100) {
  ct <- coeftable(f)
  if (!v %in% rownames(ct)) return("")
  sprintf("%.1f (%.1f)%s", scale * ct[v, 1], scale * ct[v, 2], stars(ct[v, 4]))
}
fstat <- function(f) round(fitstat(f, "ivwald1")[[1]]$stat, 1)
