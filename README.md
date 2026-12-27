# CONAFOR Wildfire Analysis

An academic machine-learning study of reported wildfire incidents in Mexico from 2015 to 2024. The project combines data cleaning, Random Forest classification of reported fire causes, and exploratory LSTM experiments on the sequence of incident locations.

Developed as a team project for the Samsung Innovation Campus artificial intelligence course delivered with Universidad de Monterrey (UDEM). The [original report](docs/original_report.pdf) and [notebooks](notebooks/) are included.

## Data

Two historical source exports were merged by retaining only 2024 records from the newer export. The original preprocessing pipeline harmonizes Spanish category names, filters incomplete records and selected cause categories, and encodes categorical features.

| Stage | Records |
| --- | ---: |
| Historical export (2015–2023) | 61,072 |
| 2024 records from the later export | 8,002 |
| Combined before preprocessing | 69,074 |
| Processed dataset | 56,098 |
| Historical processed records (2015–2023) | 50,727 |
| 2024 processed records | 5,371 |

The six retained cause classes are agricultural activities, livestock activities, human-related causes, hunters, intentional fires and natural causes. The processed snapshots are packaged in [data/processed/](data/processed/); no external download is needed for the evaluation.

See [data provenance and schema](data/README.md) for the source, category mappings and license.

## Run the classification experiment

Requires Python 3.10+ and scikit-learn.

```sh
python -m venv .venv
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python evaluate.py --output results/random_forest.json
python -m unittest discover -s tests -v
```

The evaluation uses the original Random Forest specification (100 trees, maximum depth 13, minimum split size 10) and six input features: latitude, longitude, their product, month, vegetation code and state code. It also reports a majority-class baseline.

## Resampling decision: why SMOTE was removed

Reviewing the [original reference notebook](https://github.com/Valamca/Fires_Mexico_2015-2023/blob/main/Incendios_forestales.ipynb) exposed a consequential ordering issue. It scaled the full dataset, applied `SMOTE.fit_resample` to records with known causes, and only then created the train/test split. As a result, the test set came from a synthetic, nearly balanced population; synthetic examples were also generated before the split, so information from observations could influence both sides. The reported test score therefore did not estimate performance on an untouched sample with the observed class distribution.

For the reproducible evaluation here, we removed SMOTE and split the original observations before fitting the classifier. The test records retain their observed cause frequencies. We report both accuracy and macro F1, and compare against a majority-class baseline; the separate 2024 evaluation tests transfer to a later year. This makes the limits visible instead of treating a balanced synthetic test set as representative of real incident records.

This is a choice about the evaluation question, not a claim that SMOTE is inherently invalid. If resampling is useful for training, it belongs inside the training partition only; validation and test data should remain real observations at their observed prevalence. For this study, preserving that prevalence was more important than balancing the classes before evaluation.

## Results

Recomputed from the recovered dataset with scikit-learn 1.8.0, pandas 2.2.3 and NumPy 2.3.5.

| Evaluation | Random Forest accuracy | Macro F1 | Majority accuracy |
| --- | ---: | ---: | ---: |
| Random 70/30 split of 2015–2023 | 57.15% | 55.23% | 32.94% |
| 2024 holdout, same trained model | 48.33% | 48.96% | 34.97% |
| 2024 holdout, refit on all 2015–2023 | 48.18% | 47.68% | 34.97% |

![Accuracy and macro F1 for historical and temporal evaluations](results/evaluation.png)

The temporal holdout exposes a performance drop compared with the random historical split. The classifier predicts the recorded cause **conditional on an incident having occurred**. It does not predict whether a fire will start, detect smoke from imagery, or estimate future wildfire risk.

The LSTM notebooks remain exploratory. Overlapping windows, random splitting and fitting scalers before splitting compromise the original evaluation; the historical coordinate-prediction results should not be treated as a validated forecast. See the [methodology audit](docs/evaluation_notes.md).

## Repository layout

- [notebooks/01_data_cleaning.ipynb](notebooks/01_data_cleaning.ipynb) — original data preparation, with local paths updated.
- [notebooks/02_original_experiments.ipynb](notebooks/02_original_experiments.ipynb) — original Random Forest and LSTM experiments, preserved for reference.
- [evaluate.py](evaluate.py) — reproducible classifier evaluation and majority baseline.
- [results/random_forest.json](results/random_forest.json) — complete metrics and confusion matrices.
- [tests/](tests/) — dataset integrity and metrics checks.
- [docs/original_report.pdf](docs/original_report.pdf) — original team report in Spanish (contact emails omitted in the public copy).

To explore the notebooks, install `requirements-notebooks.txt` and launch Jupyter from the repository root. The preparation notebook requires the original input snapshots described in [data/raw/README.md](data/raw/README.md). The experimental notebook retains the original methodology and is not the recommended evaluation path.

## Authors

Original course team, as credited in the report:

- Juan David Gueixpal Ayala — data cleaning, preprocessing and notebook implementation.
- Juan Pablo Salas González
- Gonzalo Ortíz Chávez
- Yahaira García Martínez
- Vladimir Yépez Contreras
- Orlando Madrigal Lagunes

The original study is shared as a team project. The standalone evaluation, baseline comparison, integrity tests and methodology notes were added later to make the archived work reproducible and transparent.

Data source: Comisión Nacional Forestal (CONAFOR), [Estadísticas de incendios forestales 2015–2024](https://www.datos.gob.mx/dataset/incendios_forestales/resource/ddf38874-6243-4437-8f76-19f797cafa5c). The official resource is published under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); this project redistributes the processed, encoded snapshot from the archived study.
