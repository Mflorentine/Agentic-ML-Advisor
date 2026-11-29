"""F2 of flagging every patient in Sepsis, the reference the guide asks for beside a tuned F2 (ML Guide.md, section 16).

Sepsis tuned its threshold for F2 but did not report this reference. It needs no model: for a positive
share p, flagging everyone gives precision p and recall 1, so F2 = 5p / (4p + 1).

Route 1 computes it from the recorded counts (outputs/sepsis/06_split.json).
Route 2 recomputes it on the test rows from the saved test labels with scikit-learn, as a check.
Nothing in the finished Sepsis analysis is changed.

Run: cd Code && uv run python project_02_sepsis_flag_everyone_f2.py
Writes: outputs/project/sepsis_flag_everyone_f2.json and .md
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import fbeta_score

CODE = Path(__file__).resolve().parent
SPLIT = CODE / "outputs" / "sepsis" / "06_split.json"
FINAL = CODE / "outputs" / "sepsis" / "core_final.json"
PRED = CODE / "outputs" / "sepsis" / "private" / "core_test_predictions.csv.gz"
OUT = CODE / "outputs" / "project"
BETA = 2


def flag_everyone(positive: int, n: int, beta: float = BETA) -> tuple[float, float]:
    p = positive / n
    return p, (1 + beta**2) * p / (beta**2 * p + 1)


split = json.loads(SPLIT.read_text(encoding="utf-8"))["counts"]
final = json.loads(FINAL.read_text(encoding="utf-8"))

p_train, f2_train = flag_everyone(split["train"]["positive"], split["train"]["patients"])
p_test, f2_test = flag_everyone(split["test"]["positive"], split["test"]["patients"])

# Route 2: the same reference on the test rows, from the saved labels.
pred = pd.read_csv(PRED)
assert len(pred) == split["test"]["patients"] and int(pred["y"].sum()) == split["test"]["positive"]
f2_test_check = fbeta_score(pred["y"], np.ones(len(pred), dtype=int), beta=BETA)
assert abs(f2_test_check - f2_test) < 1e-12, (f2_test_check, f2_test)

result = {
    "what": "F2 of flagging every patient (Sepsis), the reference of ML Guide.md section 16, computed after the analysis was finished",
    "formula": "(1 + beta^2) p / (beta^2 p + 1), beta = 2, i.e. 5p / (4p + 1)",
    "train": {"patients": split["train"]["patients"], "positive": split["train"]["positive"], "p": p_train, "f2_flag_everyone": f2_train},
    "test": {"patients": split["test"]["patients"], "positive": split["test"]["positive"], "p": p_test, "f2_flag_everyone": f2_test,
             "f2_flag_everyone_check_sklearn": f2_test_check},
    "model_for_comparison": {"threshold": final["threshold"], "test_f2": final["at_threshold"]["f2"],
                             "note": "the nested cross-validation F2 is recorded in the Sepsis Appendix and Whole-Project Report Table 4, not in core_final.json"},
    "sources_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (SPLIT, FINAL, PRED)},
}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "sepsis_flag_everyone_f2.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
md = [
    "# Sepsis: F2 of flagging every patient",
    "",
    "Computed after the Sepsis analysis was finished, by `Code/project_02_sepsis_flag_everyone_f2.py`, from `Code/outputs/sepsis/06_split.json`; the test value was checked against the saved test labels with scikit-learn. Formula: 5p / (4p + 1) for a positive share p (ML Guide.md, section 16).",
    "",
    "| Rows | Patients | With sepsis | Positive share p | F2 of flagging everyone |",
    "| --- | --- | --- | --- | --- |",
    f"| Training | {split['train']['patients']:,} | {split['train']['positive']} | {p_train:.4f} | {f2_train:.4f} |",
    f"| Test | {split['test']['patients']:,} | {split['test']['positive']} | {p_test:.4f} | {f2_test:.4f} |",
    "",
    f"For comparison, the recommended model's test F2 at its threshold of {final['threshold']} is {final['at_threshold']['f2']:.4f} (`core_final.json`).",
]
(OUT / "sepsis_flag_everyone_f2.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print(json.dumps({k: result[k] for k in ("train", "test", "model_for_comparison")}, indent=2))
