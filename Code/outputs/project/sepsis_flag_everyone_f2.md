# Sepsis: F2 of flagging every patient

Computed after the Sepsis analysis was finished, by `Code/project_02_sepsis_flag_everyone_f2.py`, from `Code/outputs/sepsis/06_split.json`; the test value was checked against the saved test labels with scikit-learn. Formula: 5p / (4p + 1) for a positive share p (ML Guide.md, section 16).

| Rows | Patients | With sepsis | Positive share p | F2 of flagging everyone |
| --- | --- | --- | --- | --- |
| Training | 31,270 | 984 | 0.0315 | 0.1397 |
| Test | 7,818 | 246 | 0.0315 | 0.1397 |

For comparison, the recommended model's test F2 at its threshold of 0.04 is 0.2326 (`core_final.json`).
