# Evaluation and methodological limitations

This note separates the original academic experiment from the later reproducibility pass.

## Verified

- The raw-input cleaning notebook ran through all code cells with the recovered 2015–2023 and 2024 exports. Both processed outputs matched the archived CSV files after reading with pandas.
- The reduced dataset contains 56,098 rows, 50,727 from 2015–2023 and 5,371 from 2024; there are no missing values in its selected columns. There are 35 repeated feature/target/date rows in the reduced table. Without retained incident IDs, exact duplicate rows cannot be assumed to be duplicate real incidents.
- The standalone Random Forest reproduces the original split and specifications. It uses the 2024 records only for evaluation. A second fit trains on the complete historical portion using the same hyperparameters, avoiding the unnecessary loss of historical training data. The majority-class baselines use only the corresponding training data.
- The dataset checks, target mapping and metric function were tested locally. See [the JSON results](../results/random_forest.json) for all per-class metrics, versions and confusion matrices.

## Interpretation

The model is a cause classifier for an already-reported location and date. The dataset contains only incident records and excludes unknown and selected rare causes; there are no labeled non-incidents. Thus the classifier cannot estimate event occurrence probability, and the accuracy does not represent early detection or wildfire risk. The original categorical encodings were generated over the combined records, so the temporal experiment uses a historical, fixed encoded dataset rather than a completely independent end-to-end preprocessing pipeline. State and vegetation IDs should be reconsidered in future work using encoders fit on training data only.

In the original notebook, the 70/30 random historical split reports about 57% accuracy and the 2024 holdout about 48%; five-fold shuffled cross-validation reports 57.76%. These are archived results, not identical reruns of every experiment. The random split may share similar locations, dates and repeated observations between train and test. Geographic and temporal splits are more informative for generalization. The 2024 set was examined during the original study; it is not a new, pristine blind benchmark. The full-feature classifier includes post-incident measures such as duration and affected area, and its accuracy is not a valid pre-incident estimate.

## LSTM experiments (not validated)

The original notebook sorts incident rows by date and uses sliding windows of 10 or 50 consecutive records to estimate coordinates of the next recorded incident. Consecutive incident rows are not equally spaced in time or a single spatial process. The random train/test division occurs **after** constructing overlapping windows, allowing neighboring windows to share observations across subsets. MinMaxScaler is fitted before division, learning from held-out data. In the 2024 experiment the scalers are refitted on the held-out 2024 data rather than reusing the historical training transformations; the region bounds also change.

The resulting plots illustrate attempted location prediction but do not establish genuine prospective forecast accuracy. TensorFlow training was not rerun in the reproducibility pass. A defensible future location study would define a spatial/temporal prediction unit, use genuinely available features, separate time periods before fitting transformations and constructing windows, evaluate against persistence or spatial-frequency baselines, and report geographic distance errors with uncertainty. For true risk prediction, one would need time-location exposures or non-incident samples and independent historical covariates (e.g. weather and fuel conditions).

The archived notebooks and team report are retained to document the work as originally submitted. The report's original wording and figures remain unchanged, except that personal contact emails have been removed from the public copy. Use the verified standalone evaluation when quoting results.
