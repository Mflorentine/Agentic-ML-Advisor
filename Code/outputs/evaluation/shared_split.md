# Shared-split comparison of the three Auto MPG reports

All models were trained on the workspace's 314 training cars and evaluated once on its 78 test cars (`Code/outputs/Auto_MPG/split_seed2026.csv`: the cars with a horsepower value, split by car name, seed 2026). The target is the workspace's fuel use, 235.2 / mpg, in litres per 100 km. Made by `Code/evaluation/shared_split_comparison.py`; the full record, with every per-car prediction, seed and source checksum, is in `shared_split.json`.

## Results

Errors in litres per 100 km on the same 78 test cars. Intervals are 95% bootstrap percentile intervals over the test cars (10000 resamples, seed 2026; our choice). The paired difference is the model's error minus the workspace model's on the same resampled cars; a negative difference means a lower error than the workspace model.

| Model | RMSE | RMSE 95% interval | RMSE minus workspace (95% interval) | MAE | MAE 95% interval | MAE minus workspace (95% interval) |
| --- | --- | --- | --- | --- | --- | --- |
| Baseline: average fuel use of the training cars | 3.66 | 3.16 to 4.16 | +2.58 (+2.04 to +3.12) | 3.02 | 2.56 to 3.49 | +2.21 (+1.72 to +2.71) |
| Workspace: k-nearest neighbours (recorded predictions) | 1.08 | 0.87 to 1.29 | — | 0.81 | 0.66 to 0.98 | — |
| Claude: tuned gradient boosting (its procedure re-run on our training cars) | 1.13 | 0.89 to 1.36 | +0.05 (-0.11 to +0.23) | 0.81 | 0.64 to 0.99 | -0.00 (-0.14 to +0.15) |
| Gemini: tuned Extra Trees (our reconstruction) | 0.93 | 0.71 to 1.16 | -0.15 (-0.38 to +0.08) | 0.66 | 0.53 to 0.82 | -0.15 (-0.29 to -0.00) |
| Gemini: gradient boosting, default settings (our reconstruction) | 1.13 | 0.92 to 1.34 | +0.05 (-0.16 to +0.26) | 0.86 | 0.70 to 1.03 | +0.05 (-0.11 to +0.21) |

The workspace model's errors equal those recorded in its final evaluation (`core_final.json`, `core_mae.json`), and a refit with its recorded settings (3 neighbours) reproduces its recorded predictions (largest difference 3.6e-15). Claude's grid search on the 314 training cars chose {'learning_rate': 0.05, 'max_depth': 2, 'n_estimators': 200}.

## Changes made to Claude's code (fuel_model.py)

- Data: the workspace's 392 cars with a horsepower value (core_final.load_all) instead of `/mnt/user-data/uploads/auto-mpg.csv` (the 398 cars of the CSV file it was given); its median filling of missing values is kept but has nothing to fill.
- Target: the workspace's 235.2 / mpg instead of its own 235.215 / mpg, so that every model is scored against the same values.
- Split: the workspace's split (314 training and 78 test cars, by car name, seed 2026) instead of its own GroupShuffleSplit {'n_splits': 1, 'test_size': 0.2, 'random_state': 42} by car name.
- Column names mapped: model_year to 'model year' (and so 'model year' + 1900 to 'year', as in its code); car name not used, as in its code.
- Left out, because none of it affects the tuned model: the exploration printouts, the cross-validation of its other four models, the weight-only check, permutation importance, the residual summaries, and the refit on all cars with the save to fuel_model.joblib.
- Kept as written: features ['cylinders', 'displacement', 'horsepower', 'weight', 'acceleration', 'year', 'origin']; SimpleImputer {'strategy': 'median'}; OneHotEncoder {'drop': 'first'}; no scaling for boosting; GradientBoostingRegressor {'subsample': 0.8, 'random_state': 0}; grid {'gradientboostingregressor__n_estimators': [200, 400], 'gradientboostingregressor__learning_rate': [0.02, 0.05], 'gradientboostingregressor__max_depth': [2, 3, 4]}; KFold {'n_splits': 5, 'shuffle': True, 'random_state': 1} (not grouped by car name); scoring 'neg_mean_absolute_error'; n_jobs -1.

## Gemini: our reconstruction and its assumptions

- Extra Trees uses the tuned settings stated in the PDF (n_estimators=500 , max_depth=10 , max_features=0.8 , and min_samples_split=2), not re-tuned, because the PDF gives no grid. Gemini chose them by cross-validation on its own split (stratified by origin, 318 training cars of 398), which may have included some of our 78 test cars.
- Gradient boosting uses scikit-learn's default settings. The PDF gives no tuned settings, and the test errors it quotes for the gradient boosting it recommends (RMSE 1.0507, MAE 0.7470) are those of its 'Default' row.
- All settings not stated in the PDF are scikit-learn's defaults (scikit-learn 1.9.1).
- Random seeds are not stated; both models use the workspace's seed 2026.
- Features: the six recorded inputs ['displacement', 'horsepower', 'weight', 'acceleration', 'model_year', 'cylinders'], origin one-hot with all three codes kept (USA, Europe, Japan in the PDF; the codes are used as they are), and the four added features ['power_to_weight', 'disp_per_cyl', 'hp_per_disp', 'years_since_70'], kept beside the originals since the PDF says they were added. years_since_70 is model year minus 70, which equals the earliest model year in the training cars (70).
- Missing horsepower is filled with a 5-nearest-neighbour imputer, as stated; with the six cars already dropped it has nothing to fill. It is applied to all numeric columns rather than only to horsepower from the four named attributes, which makes no difference here.
- No scaling, since the PDF scales only for linear and kernel models. Car name is not used, as stated.

## Limits

- The 78 test cars were already used once, by the workspace's final evaluation. This second use compares models; it changes nothing in the finished analysis, whose recommendation was made before the test.
- Gemini's two models are our reconstructions from the PDF, with the assumptions listed above, not Gemini's own code. Its Extra Trees settings were tuned on Gemini's own split, which may have included some of these test cars.
- All models use the workspace's cleaning (the six cars without horsepower dropped) and its target (235.2 / mpg), not their own. Claude's procedure was re-run on the workspace's 314 training cars; its tuning folds are not grouped by car name, as in its code.
- This is one split of 78 cars. The bootstrap intervals (our choice: 10000 resamples of the test cars, seed 2026) show how the errors vary with the cars drawn into the test set; they do not include variation from training, and they are a different measure from the workspace's reported uncertainty (the spread across its ten training parts), so the two are not compared.
- The chat models are ensemble methods (gradient boosting, Extra Trees), from outside the book's chapters 2, 3, 4 and 13 to which the workspace is limited by design. The workspace's aim is a traceable, defendable choice within those chapters, not the most accurate model; the result is reported whichever model has the lower error.
