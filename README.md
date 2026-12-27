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

During the original course project, Juan David Gueixpal Ayala identified a methodological issue in the [reference notebook (March 31, 2024 revision, lines 3167–3192)](https://github.com/Valamca/Fires_Mexico_2015-2023/blob/67eab33296bcb49d7a0288c3a1ad219388d3a673/Incendios_forestales.ipynb#L3167-L3192): the scaler was fitted before splitting, and `SMOTE.fit_resample` was applied to records with known causes before the train/test split. Consequently, the test set contained synthetic samples and reflected an artificially balanced class distribution. Generating synthetic samples before the split also introduced a risk of information leakage between training and test data. The resulting scores did not estimate performance on an untouched sample with the observed cause frequencies.

The team chose to omit SMOTE in the original classification experiment rather than evaluate the model on artificially balanced data. The [archived classification notebook](notebooks/02_original_experiments.ipynb) preserves that decision. The later reproducibility pass retains it: the classifier is fitted only after splitting the historical observations, and evaluation uses real records with the observed frequencies of the six retained cause classes. Accuracy, macro F1 and a majority-class baseline are reported, alongside an evaluation on 2024 records to examine temporal generalization.

This is a choice about the evaluation question, not a claim that SMOTE is inherently invalid. If resampling is useful for training, it should be applied only within training partitions (including each training fold during cross-validation); validation and test records should remain untouched by resampling. The goal was a more defensible estimate of performance, not a higher headline score. See the [methodology audit](docs/evaluation_notes.md) for remaining limitations, including the original categorical encoding and the previously examined 2024 holdout.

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
