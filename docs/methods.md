# Analytical methods and limitations

The Phase 1 build preserves the V6.2 analytical engine; the primary analytical change is wind-hour time-zone conversion.

## Reference years

Catalog start dates estimate record availability rather than guarantee completeness. The shared start is the latest catalog start among selected stations, no earlier than 2005. Default reference ends in the year before analysis. Users can include the analysis year only through the selected analysis date. The current year may be partial. Annual precipitation and hourly SFDI reference calculations use completed prior years, and seasonal termination excludes a truncated analysis year. Selected incident observations remain visible even outside the reference. The range filters analysis, not all underlying downloads.

Daily observed NFDRS and weather values are separated from forecast records. Daily climatology and percentile bands derive from valid observations in the selected reference period. For exact variable-specific aggregation, completeness rules, percentile definitions, and forecast display, consult the source code and tests in `app/web/` and `app/hourly_reference.py`.

## Wind rose

Observed speed and direction pairs are parsed from FEMS hourly weather CSVs; valid calm observations can lack a direction. Frequencies are recalculated on the filtered station-hours using existing speed and direction bins. UTC timestamps are converted to the chosen named zone using browser Intl historical time-zone rules. Explicit timestamp offsets are honored; naïve FEMS timestamps are interpreted as UTC. Fixed offsets apply uniformly; named zones account for DST. Hours are inclusive and may cross midnight. FEMS month downloads and analysis date cutoffs remain UTC. The local time basis applies uniformly to the station group and does not infer each station's geographic zone. Actual source time conventions need live verification.

## Growth thresholds

Acreage differences over one-day intervals with nonnegative growth and an observed end-date environmental value are eligible. Multi-day intervals and negative revisions remain visible but are excluded from threshold statistics. Missing and forecast values are not imputed. Thresholds use cumulative greater-than-or-equal comparisons, with counts, mean, median, minimum, and maximum. Pearson correlation requires at least four paired values and nonzero variance. These relationships do not establish causation or predictive thresholds.

## Data and security

FEMS, NIFC and external map services are remote dependencies. Data coverage, QC, availability, redistribution permissions, and service limits must be checked. Station catalog dates may be stale. There is no central user database. The loopback server is not designed for public exposure or concurrent multi-user hosting. Existing maps offer street and satellite basemaps, not terrain-based 3D.

## SFDI, seasonal events and historical hourly reference

The existing daily Severe Fire Danger Index (SFDI) uses empirical ERC and BI percentile ranks, their product, and the rank of that product, with midranks for ties. Class boundaries are 60, 80, 90 and 97 (Low, Moderate, High, Very High and Severe). Hourly SFDI uses a distinct hourly reference rather than reusing daily values. A valid hourly calibration requires at least 500 complete station-group hours across at least two prior years. Incomplete station groups, wrong fuel models, forecast values and invalid timestamps are excluded from reference construction. When the reference is inadequate the hourly model is not calibrated. Seasonal event probabilities are based on eligible historical records and user-defined event criteria; they are not containment forecasts.

Reference: Jolly, Freeborn, Page and Butler (2019), [Severe Fire Danger Index: A Forecastable Metric to Inform Firefighter and Community Wildfire Risk Management](https://doi.org/10.3390/fire2030047). FEMS: [FEMS website](https://fems.fs2c.usda.gov/), [FEMS information](https://www.wildfire.gov/application/fems).
