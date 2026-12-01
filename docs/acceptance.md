# Pilot acceptance checklist

- [ ] GitHub Actions completes; download installer and checksum from correct run.
- [ ] Install on a clean, authorized Windows 10/11 x64 computer without Python or Conda. Check desktop and Start menu shortcuts.
- [ ] Launch browser, reopen icon without a second server, stop and restart launcher. Confirm logs and port handling.
- [ ] Open an existing incident; verify saved workspace, browser preferences, and cached data survive install and upgrade.
- [ ] Run live FEMS retrieval for station 20503 and multiple stations. Compare historical and forecast date handling to reference FEMS reports.
- [ ] Check independent year sliders, equal-year selection, station coverage, current/historical dates, reference CSVs and percentile bands.
- [ ] Test single-month and multi-year wind roses, local and named time zones, fixed UTC offsets, overnight filtering and DST transitions using actual FEMS timestamps.
- [ ] Check weather precipitation, fire danger, hourly conditions, seasonal analysis, dashboard preferences and growth thresholds against independent calculations.
- [ ] Test map/satellite switch, zoom, NIFC perimeters, chart/PDF and CSV exports.
- [ ] Test offline update checking, approved public release update notification, and installer upgrade. Verify private repositories fail gracefully.
- [ ] Confirm authorized managed-machine installation without security bypass, institutional release approval, license, and data/service permissions.

Offline tests do not substitute for these manual acceptance checks.
