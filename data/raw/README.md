# Replaying the historical preprocessing

The evaluated processed snapshot is already included; these raw files are optional.

To replay the original cleaning notebook, place your original CSV exports here:

- `Incendios.csv` (2015–2023 export; Latin-1)
- `Incendios_2024.csv` (later historical export, including 2024; UTF-8)

The recovered files originally had `.xls` extensions but are CSV text. Rename copies, not their contents. The notebook filters the newer export to 2024 before concatenation to avoid repeating previous years.

The current public CONAFOR resource is [here](https://www.datos.gob.mx/dataset/incendios_forestales/resource/ddf38874-6243-4437-8f76-19f797cafa5c), but its historical data may differ from the original snapshots.

Launch Jupyter, open `notebooks/01_data_cleaning.ipynb` and run all cells. It writes `R.csv` and `Completo.csv` into this raw working directory, leaving the versioned processed snapshots untouched.
