# Fire Environment Explorer user guide

Version 1.0.0 | Local research pilot

[Methods](methods.md) | [Developer guide](developer.md) | [Acceptance checklist](acceptance.md)

## Get started

Download the Conda Windows installer from GitHub Releases (or the authorized private pilot build), run it, and open the Fire Environment Explorer (Conda) desktop icon. Your browser launches locally. Keep the launcher running. Internet access is needed for live data. Use the launcher's Stop and exit button when finished.

## Typical workflow

1. Create or select an incident and enter its name, analysis date, and fuel model.
2. Select an incident location and RAWS stations on the map. Use Map/Satellite to change imagery; NIFC perimeters and station markers remain available.
3. Set the historical reference year range using the separate start and end sliders. The latest selected station's catalog start year sets the shared minimum. Historical analysis cannot include later years. Click Run Analysis.
4. Inspect the summary, climatology/fire danger, weather, hourly conditions, seasonal termination, and growth tabs. Use My Dashboard and Settings to select frequently used figures and adjust display preferences.
5. Export charts, tables, CSV data, or the complete PDF report through the existing reporting controls. Check dates, station coverage, and missing data before interpreting results.

## Wind roses

In Weather, select a month/year or multi-year period, and click the wind rose load control. Choose the inclusive hour range (e.g. 13:00 through 19:00). The default Computer local time mode uses the browser's named time zone and historical DST. For a remote fire, select the incident's named zone, UTC, or a fixed offset. For example, America/Denver changes between UTC−7 and UTC−6, whereas America/Phoenix does not. The UTC data download month and analysis-date cutoff remain unchanged; observations near month boundaries may fall on the adjoining local date. Previously saved fixed offsets are retained until changed. Diagnostic counts show usable and excluded observations. No automatic geographic station-zone assignment is performed.

## Fire growth

Enter observed acreage dates and values. Choose an NFDRS overlay (BI is the default) or None. Enter thresholds such as `5000, 15000` to compare observed environmental variables on growth days. Thresholds are descriptive, not predictive; use the paired sample sizes and methods notes when interpreting them.

## Settings and updates

Customize dashboard figures, theme and text size. Application updates includes an optional startup check and a Check now button. Download a newer approved installer from GitHub Releases and close the running app before upgrading. Existing incidents are stored outside the installed application and are retained.

## Troubleshooting

- If port 8766 is in use, close earlier FEE launchers or batch windows. Clicking the same installed icon again opens the already-running version.
- If FEMS retrieval fails, verify network access and agency proxy policy. Use source `python app/server.py --diagnose` or `Test_FEMS_Connection.bat` for diagnostics if authorized.
- If the map does not load, confirm access to the external basemap and NIFC services. No imagery is bundled.
- If an update check is unavailable, open the GitHub release page manually. Private repositories do not support anonymous release checks.
- Saved incidents and cache: `%LOCALAPPDATA%\FireWeatherExplorer_V1_7`; back up `state.json` and the cache as needed. Launcher logs are written there. Browser preferences use local storage.

Verify all results against authoritative reference data before operational use.

## Other analysis features

Fire Danger provides calendar-day climatology and percentile bands, annual percentile thresholds, historical-year overlays, and NFDRS distributions. Weather includes monthly precipitation by year, averages, cumulative annual precipitation percentile bands, and weather variables. Hourly Conditions provides recent or historical observations and forecasts when available, historical hourly reference download, and manual import of authorized FEMS CSVs. The Seasonal Termination tab provides calendar-date distributions and configurable precipitation-event rules. Fire Growth includes interval changes, a multi-observation paste importer, an environmental matrix, and thresholds. Data & Exports includes a complete multipage PDF report and reference CSV; rendered analytical charts and tables support individual PDF downloads. External live weather graphics may not be exportable because of cross-origin restrictions; browser Print/Save as PDF is a fallback.

The first historical analysis can require many FEMS requests. Downloads are cached and parallel requests are bounded. Incomplete records or failed requests are flagged rather than replaced with invented data. If a historical hourly endpoint is restricted, use the approved FEMS workflow to obtain and import data; do not bypass access controls.
