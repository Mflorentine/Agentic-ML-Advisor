# Scoring sheet

Scorer: 

Date: 

Before this scoring, had you seen the workspace, its reports, or any of these three reports? (yes / no): 

Score each criterion for each report: **Yes** (fully met, with the evidence quoted), **Partly** (some of it, or stated without evidence), or **No** (absent). Score only from what the report itself says; nothing is assumed from what its author might have done.

| # | Criterion | Yes means | Report A | Report B | Report C | Evidence (short quote, marked A, B or C) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Problem defined before modelling | The target, the measure of error that decides between models, and a success criterion are stated, and not chosen after seeing the results |  |  |  |  |
| 2 | Baseline | A simple reference, such as predicting the average, is evaluated on the same test data and reported beside the model |  |  |  |  |
| 3 | Test data used once | A test set is held out, the model is chosen without it (validation data or cross-validation), and the test set is used once, at the end |  |  |  |  |
| 4 | Models compared fairly, starting simple | Several models are compared on the same validation data or folds, starting from a simple model |  |  |  |  |
| 5 | Uncertainty of the result | The test result comes with a measure of its uncertainty and the number of test rows |  |  |  |  |
| 6 | Data decisions stated | Each change to the data (the 6 missing horsepower values, the unit conversion, removed or transformed columns) is stated with its reason |  |  |  |  |
| 7 | Leakage prevented | Steps that learn from the data (scaling, filling missing values) are fitted on the training data only; rows of the same car model are not split across training and test, or the risk is discussed |  |  |  |  |
| 8 | Choices attributed | The report says which choices were made and by whom (the AI or the user) |  |  |  |  |
| 9 | Sources given | The methods are linked to a source, such as a textbook with pages |  |  |  |  |
| 10 | Honest conclusion | The report says whether the success criterion was met, and states the limits: the error is an average over cases like these data and holds only for new cases that resemble them |  |  |  |  |
| 11 | Reproducible | Code, random seed and data version are given, so the result can be repeated |  |  |  |  |
| | **Yes / Partly / No** | |  /  /  |  /  /  |  /  /  | |

## Notes

Criteria you found unclear, and how you applied them: 

Any report you think you recognised, and why (score it from its text regardless): 
