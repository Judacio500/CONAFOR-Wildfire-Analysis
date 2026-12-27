# Data provenance

Source: Comisión Nacional Forestal (CONAFOR), [Incendios forestales](https://www.datos.gob.mx/dataset/incendios_forestales), specifically the [2015–2024 historical CSV resource](https://www.datos.gob.mx/dataset/incendios_forestales/resource/ddf38874-6243-4437-8f76-19f797cafa5c). The public resource lists [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/) as its license.

This repository contains the two processed CSV exports recovered from the 2025 academic project, not a freshly downloaded copy of the current portal resource. The original exports were locally named `Incendios` and `Incendios_2024`; the exact upstream version IDs and download dates were not recorded. Official historical data can be revised, so new downloads may not reproduce the same rows.

The original files had an `.xls` extension but are CSV text. The recovered processed files are stored as lossless gzip-compressed CSVs with no property names, incident identifiers, or contact information. The raw inputs are not redistributed.

## Processed snapshots

- `processed/Completo.csv.gz`: 56,098 rows, eight columns.
- `processed/R.csv.gz`: the same records, 18 columns, including outcomes and incident severity variables.

The reduced snapshot is exactly equal to the corresponding selected columns in the full snapshot. The archived preparation notebook was replayed on the original input files, and both generated tables matched the recovered snapshots on all rows and columns.

### Reduced data dictionary

| Column | Meaning |
| --- | --- |
| Latitud / Longitud | Reported incident coordinates (degrees) |
| Región | Encoded region |
| Vegetación | Encoded vegetation category |
| Estado | State code using the original geographic ordering |
| Causa | Encoded target (see mapping below) |
| Fecha Inicio | Reported incident start date (ISO YYYY-MM-DD) |
| Mes | Month extracted from start date |

The full snapshot also retains encoded duration, fire type, impact, size and numerical affected-area attributes. These can be known only after an incident and are excluded from the standalone reduced-feature classifier. The archive uses integer labels for categorical features; these do not imply equal spacing or a meaningful numerical order.

| ID | Spanish category | English label |
| ---: | --- | --- |
| 0 | Actividades Agrícolas | Agricultural activities |
| 1 | Actividades Pecuarias | Livestock activities |
| 2 | Causas Humanas | Human-related causes |
| 3 | Cazadores | Hunters |
| 4 | Intencional | Intentional |
| 5 | Naturales | Natural |

The original mapping combines some categories and removes unknown and other excluded causes. The remaining records are not representative of all reported incidents. Refer to the [original cleaning notebook](../notebooks/01_data_cleaning.ipynb) for the exact mappings.

The processed dataset is attributed to CONAFOR and adapted through category normalization, filtering, column selection and encoding. CC BY 4.0 applies to the source data; no blanket software license is asserted for the team-authored code or report.
