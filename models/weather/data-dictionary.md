# Weather data dictionary

| Field | Type | Unit |
|---|---|---|
| temp_f | nullable float | Fahrenheit |
| humidity | nullable float | percent |
| wind_mph | nullable float | mph |
| precip_mm | nullable float | mm per hourly observation |
| gust_mph | nullable float | mph |
| metric_coverage | float | fraction |
| observed | nullable float | rating |
| adjusted | nullable float | rating |
| tee_time | ISO timestamp | timezone-aware preferred |
| weather_hour | string | UTC YYYYMMDDHH |
| matched | bool | join status |

NASA T2M Celsius and WS10M m/s are converted; RH2M and PRECTOTCORR retained. NASA gust unavailable. NOAA mappings require verified metadata.
