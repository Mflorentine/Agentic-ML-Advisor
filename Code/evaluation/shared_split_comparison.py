"""Compare the test errors of the three Auto MPG reports on one shared split.

All models are trained on the workspace's 314 training cars and evaluated once on its 78 test cars
(Code/outputs/Auto_MPG/split_seed2026.csv: the 392 cars with a horsepower value, split by car name,
seed 2026). No new split is made. The target for every model is the workspace's fuel use,
CONVERSION / mpg, read from Code/Auto_MPG/core_final.py.

Models:
1. Workspace: k-nearest neighbours. Its recorded test predictions (core_final_predictions.csv) are
   used; a refit with its recorded settings is run only as a check that they reproduce.
2. Claude: tuned gradient boosting, its own procedure from fuel_model.py. Its features, filling of
   missing values, tuning grid, folds, scoring and seeds are read from that file by parsing its code;
   only the data, the target and the split are replaced (listed in the output).
3. Gemini: tuned Extra Trees and gradient boosting, OUR RECONSTRUCTION from the settings and
   features stated in its PDF, which are read from the PDF text. Assumptions are listed in the output.
4. Baseline: the average fuel use of the training cars.

Measures: root mean squared error and mean absolute error, litres per 100 km, on the same 78 cars.
Uncertainty: a bootstrap over the 78 test cars (our choice), with paired differences from the
workspace model. The only numbers set here are the bootstrap's number of resamples and interval
level (our settings, below); everything else is read from the sources or computed.

Run:  cd Code && uv run python evaluation/shared_split_comparison.py
Writes: Code/outputs/evaluation/shared_split.json and shared_split.md
"""
import ast
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pymupdf
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesRegressor, GradientBoostingRegressor
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.model_selection import GridSearchCV, KFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder

HERE = Path(__file__).resolve().parent
CODE = HERE.parent
ROOT = CODE.parent
sys.path.insert(0, str(CODE / "Auto_MPG"))
import core  # noqa: E402  (workspace code, unchanged)
import core_cv  # noqa: E402  (workspace code, unchanged)
import core_final  # noqa: E402  (workspace code, unchanged)

# Our own settings for the bootstrap (not from any report).
BOOTSTRAP_RESAMPLES = 10000
INTERVAL_LEVEL = 0.95
SEED = core_cv.SEED  # the workspace's seed, reused for the bootstrap and for Gemini's unstated seeds

AUTO_MPG = CODE / "outputs" / "Auto_MPG"
PRED = core_final.PRED
FINAL = core_final.OUT
MAE_FILE = AUTO_MPG / "core_mae.json"
CLAUDE = ROOT / "Attachments" / "Evaluation" / "Claude files" / "fuel_model.py"
CLAUDE_CSV = ROOT / "Attachments" / "Evaluation" / "auto-mpg.csv"
GEMINI = ROOT / "Attachments" / "Evaluation" / "Gemini Report.pdf"
OUT_DIR = CODE / "outputs" / "evaluation"
OUT_JSON = OUT_DIR / "shared_split.json"
OUT_MD = OUT_DIR / "shared_split.md"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rmse(y, p):
    return float(np.sqrt(np.mean((np.asarray(y) - np.asarray(p)) ** 2)))


def mae(y, p):
    return float(np.mean(np.abs(np.asarray(y) - np.asarray(p))))


# ---------------------------------------------------------------- data: the workspace's cars and split
def load():
    df = core_final.load_all()
    df["fuel"] = core_final.CONVERSION / df["mpg"]
    train = df[df["set"] == "train"].reset_index(drop=True)
    test = df[df["set"] == "test"].reset_index(drop=True)
    return train, test


# ---------------------------------------------------------------- 1. workspace
def workspace(train, test):
    final = json.loads(FINAL.read_text(encoding="utf-8"))
    rec = pd.read_csv(PRED)
    assert list(rec["file_line"]) == list(test["file_line"]), "recorded predictions are not in test order"
    assert np.allclose(rec["actual_litres_per_100km"], test["fuel"]), "recorded actuals differ from CONVERSION / mpg"
    k = int(final["k_chosen"])
    refit = core_final.make_knn(k).fit(core_cv.features(train), train["fuel"]).predict(core_cv.features(test))
    check = {"k_chosen": k, "refit_matches_recorded_predictions": bool(np.allclose(refit, rec["predicted_litres_per_100km"])),
             "max_abs_difference_refit_vs_recorded": float(np.max(np.abs(refit - rec["predicted_litres_per_100km"])))}
    return rec["predicted_litres_per_100km"].to_numpy(), rec["baseline_litres_per_100km"].to_numpy(), final, check


# ---------------------------------------------------------------- 2. Claude, settings parsed from fuel_model.py
def _assigned(tree, name):
    val = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            val = node.value
    assert val is not None, name
    return val


def _calls(node, fname):
    return [n for n in ast.walk(node) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == fname]


def _kw(call):
    """Keyword arguments of a call that are literals (names such as cv=cv are skipped)."""
    out = {}
    for k in call.keywords:
        try:
            out[k.arg] = ast.literal_eval(k.value)
        except ValueError:
            pass
    return out


def claude_settings():
    tree = ast.parse(CLAUDE.read_text(encoding="utf-8"))
    s = {"num": ast.literal_eval(_assigned(tree, "num")), "cat": ast.literal_eval(_assigned(tree, "cat"))}
    for node in tree.body:  # df['year'] = df['model year'] + offset ; df['l100'] = factor / df['mpg']
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Subscript):
            key = ast.literal_eval(node.targets[0].slice)
            if key == "year":
                s["year_offset"] = ast.literal_eval(node.value.right)
                s["year_from"] = ast.literal_eval(node.value.left.slice)
            if key == "l100":
                s["own_conversion_factor"] = ast.literal_eval(node.value.left)
    for c in ast.walk(tree):
        if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr == "read_csv":
            s["own_data_path"] = ast.literal_eval(c.args[0])
    gss = _calls(tree, "GroupShuffleSplit")[0]
    s["own_split"] = {"GroupShuffleSplit": _kw(gss), "groups": "car name"}
    kf = _calls(_assigned(tree, "cv"), "KFold")[0]
    s["cv"] = {"n_splits": ast.literal_eval(kf.args[0]), **_kw(kf)}
    gs = _calls(tree, "GridSearchCV")[0]
    s["grid"] = ast.literal_eval(gs.args[1])
    s["scoring"] = _kw(gs)["scoring"]
    s["n_jobs"] = _kw(gs).get("n_jobs")
    gbr = _calls(gs.args[0], "GradientBoostingRegressor")[0]
    s["gbr_fixed"] = _kw(gbr)
    pipe_def = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "pipe")
    s["imputer"] = _kw(_calls(pipe_def, "SimpleImputer")[0])
    s["onehot"] = _kw(_calls(pipe_def, "OneHotEncoder")[0])
    s["scaled_for_gb"] = ast.literal_eval(gs.args[0].args[1])  # pipe(model, False): no scaling
    return s


def claude(train, test, s):
    def frame(d):
        f = d.rename(columns={"model_year": s["year_from"]}).copy()
        f["year"] = f[s["year_from"]] + s["year_offset"]
        return f[s["num"] + s["cat"]]
    num_steps = [SimpleImputer(**s["imputer"])] + (["passthrough"] if not s["scaled_for_gb"] else [])
    pipe = make_pipeline(ColumnTransformer([("n", make_pipeline(*num_steps), s["num"]),
                                            ("c", OneHotEncoder(**s["onehot"]), s["cat"])]),
                         GradientBoostingRegressor(**s["gbr_fixed"]))
    cv = KFold(**s["cv"])
    gs = GridSearchCV(pipe, s["grid"], cv=cv, scoring=s["scoring"], n_jobs=s["n_jobs"]).fit(frame(train), train["fuel"])
    best = {k.split("__")[-1]: v for k, v in gs.best_params_.items()}
    return gs.predict(frame(test)), best, float(-gs.best_score_)


# ---------------------------------------------------------------- 3. Gemini, our reconstruction from the PDF text
def gemini_settings():
    text = " ".join("".join(p.get_text() for p in pymupdf.open(GEMINI)).split())
    s = {}
    m = re.search(r"n_estimators=(\d+)\s*,\s*max_depth=(\d+)\s*,\s*max_features=([\d.]+)\s*,\s*and\s*min_samples_split=(\d+)", text)
    s["extra_trees"] = {"n_estimators": int(m.group(1)), "max_depth": int(m.group(2)),
                        "max_features": float(m.group(3)), "min_samples_split": int(m.group(4))}
    s["extra_trees_source_text"] = m.group(0)
    m = re.search(r"imputed using (\d+)-Nearest Neighbors", text)
    s["knn_imputer_neighbours"] = int(m.group(1))
    s["ratios"] = [(a, b, c) for a, b, c in re.findall(r"(\w+_\w+) \((?:specific output, )?(\w+) / (\w+)\)", text)]
    m = re.search(r"years_since_(\d+) \(model year", text)
    s["years_since_base"] = int(m.group(1))
    m = re.search(r"origin was one-hot encoded \( ([^)]*) \)", text)
    s["origin_categories"] = [c.strip() for c in m.group(1).split(",")]
    s["own_training_cars"] = int(re.search(r"training \(n = (\d+)\)", text).group(1))
    s["own_total_cars"] = int(re.search(r"N = (\d+) vehicles", text).group(1))
    s["gb_quoted_test_rmse_mae"] = re.search(r"Test RMSE of (\S+) L/100 km, MAE of (\S+) L/100 km", text).groups()
    return s


def gemini_frame(d, s):
    f = pd.DataFrame({c: d[c].astype(float) for c in core.NUMERIC_INPUTS})
    f["origin"] = d["origin"].astype(int).to_numpy()
    for name, a, b in s["ratios"]:
        f[name] = f[a] / f[b]
    f[f"years_since_{s['years_since_base']}"] = f["model_year"] - s["years_since_base"]
    return f


def gemini(train, test, s):
    Xtr, Xte = gemini_frame(train, s), gemini_frame(test, s)
    numeric = [c for c in Xtr.columns if c != "origin"]
    def pipe(model):
        return make_pipeline(ColumnTransformer([("num", KNNImputer(n_neighbors=s["knn_imputer_neighbours"]), numeric),
                                                ("origin", OneHotEncoder(), ["origin"])]), model)
    et = pipe(ExtraTreesRegressor(**s["extra_trees"], random_state=SEED)).fit(Xtr, train["fuel"])
    gb = pipe(GradientBoostingRegressor(random_state=SEED)).fit(Xtr, train["fuel"])
    assert not Xtr[numeric].isna().any().any() and not Xte[numeric].isna().any().any()
    return et.predict(Xte), gb.predict(Xte), numeric, int(train["model_year"].min())


# ---------------------------------------------------------------- bootstrap (our choice)
def bootstrap(y, preds, ref):
    rng = np.random.default_rng(SEED)
    n = len(y)
    idx = rng.integers(0, n, size=(BOOTSTRAP_RESAMPLES, n))
    lo, hi = 100 * (1 - INTERVAL_LEVEL) / 2, 100 * (1 + INTERVAL_LEVEL) / 2
    yb = y[idx]
    out, stats = {}, {}
    for name, p in preds.items():
        e = p[idx] - yb
        stats[name] = {"rmse": np.sqrt(np.mean(e ** 2, axis=1)), "mae": np.mean(np.abs(e), axis=1)}
    for name in preds:
        r = {}
        for m in ("rmse", "mae"):
            v = stats[name][m]
            r[m] = [float(np.percentile(v, lo)), float(np.percentile(v, hi))]
            if name != ref:
                d = v - stats[ref][m]
                r[f"{m}_minus_workspace"] = [float(np.percentile(d, lo)), float(np.percentile(d, hi))]
                r[f"{m}_share_of_resamples_below_workspace"] = float(np.mean(d < 0))
        out[name] = r
    return out


def main():
    train, test = load()
    y = test["fuel"].to_numpy()
    ws_pred, rec_base, final, ws_check = workspace(train, test)
    base = np.full(len(test), train["fuel"].mean())
    assert np.allclose(base, rec_base), "baseline differs from the recorded baseline"
    cs = claude_settings()
    cl_pred, cl_best, cl_cv = claude(train, test, cs)
    gs_ = gemini_settings()
    assert gs_["years_since_base"] == int(train["model_year"].min())
    et_pred, gb_pred, gem_cols, min_year = gemini(train, test, gs_)

    names = {"baseline": "Baseline: average fuel use of the training cars",
             "workspace": "Workspace: k-nearest neighbours (recorded predictions)",
             "claude": "Claude: tuned gradient boosting (its procedure re-run on our training cars)",
             "gemini_et": "Gemini: tuned Extra Trees (our reconstruction)",
             "gemini_gb": "Gemini: gradient boosting, default settings (our reconstruction)"}
    preds = {"baseline": base, "workspace": ws_pred, "claude": cl_pred, "gemini_et": et_pred, "gemini_gb": gb_pred}
    metrics = {k: {"rmse": rmse(y, p), "mae": mae(y, p)} for k, p in preds.items()}
    final_mae = json.loads(MAE_FILE.read_text(encoding="utf-8"))
    assert np.isclose(metrics["workspace"]["rmse"], final["test_rmse_nearest_cases"])
    assert np.isclose(metrics["workspace"]["mae"], final_mae["mean_absolute_error_nearest_cases"])
    assert np.isclose(metrics["baseline"]["rmse"], final["test_rmse_average_guess"])
    boot = bootstrap(y, preds, "workspace")

    claude_rows = len(pd.read_csv(CLAUDE_CSV))
    claude_changes = [
        f"Data: the workspace's {len(train) + len(test)} cars with a horsepower value (core_final.load_all) instead of `{cs['own_data_path']}` (the {claude_rows} cars of the CSV file it was given); its median filling of missing values is kept but has nothing to fill.",
        f"Target: the workspace's {core_final.CONVERSION} / mpg instead of its own {cs['own_conversion_factor']} / mpg, so that every model is scored against the same values.",
        f"Split: the workspace's split ({len(train)} training and {len(test)} test cars, by car name, seed {final['seed']}) instead of its own GroupShuffleSplit {cs['own_split']['GroupShuffleSplit']} by car name.",
        f"Column names mapped: model_year to '{cs['year_from']}' (and so '{cs['year_from']}' + {cs['year_offset']} to 'year', as in its code); car name not used, as in its code.",
        "Left out, because none of it affects the tuned model: the exploration printouts, the cross-validation of its other four models, the weight-only check, permutation importance, the residual summaries, and the refit on all cars with the save to fuel_model.joblib.",
        f"Kept as written: features {cs['num'] + cs['cat']}; SimpleImputer {cs['imputer']}; OneHotEncoder {cs['onehot']}; no scaling for boosting; GradientBoostingRegressor {cs['gbr_fixed']}; grid {cs['grid']}; KFold {cs['cv']} (not grouped by car name); scoring '{cs['scoring']}'; n_jobs {cs['n_jobs']}.",
    ]
    gemini_assumptions = [
        f"Extra Trees uses the tuned settings stated in the PDF ({gs_['extra_trees_source_text']}), not re-tuned, because the PDF gives no grid. Gemini chose them by cross-validation on its own split (stratified by origin, {gs_['own_training_cars']} training cars of {gs_['own_total_cars']}), which may have included some of our {len(test)} test cars.",
        f"Gradient boosting uses scikit-learn's default settings. The PDF gives no tuned settings, and the test errors it quotes for the gradient boosting it recommends (RMSE {gs_['gb_quoted_test_rmse_mae'][0]}, MAE {gs_['gb_quoted_test_rmse_mae'][1]}) are those of its 'Default' row.",
        "All settings not stated in the PDF are scikit-learn's defaults (scikit-learn " + sklearn.__version__ + ").",
        f"Random seeds are not stated; both models use the workspace's seed {SEED}.",
        f"Features: the six recorded inputs {list(core.NUMERIC_INPUTS)}, origin one-hot with all three codes kept ({', '.join(gs_['origin_categories'])} in the PDF; the codes are used as they are), and the four added features {[r[0] for r in gs_['ratios']] + ['years_since_' + str(gs_['years_since_base'])]}, kept beside the originals since the PDF says they were added. years_since_{gs_['years_since_base']} is model year minus {gs_['years_since_base']}, which equals the earliest model year in the training cars ({min_year}).",
        f"Missing horsepower is filled with a {gs_['knn_imputer_neighbours']}-nearest-neighbour imputer, as stated; with the six cars already dropped it has nothing to fill. It is applied to all numeric columns rather than only to horsepower from the four named attributes, which makes no difference here.",
        "No scaling, since the PDF scales only for linear and kernel models. Car name is not used, as stated.",
    ]
    limits = [
        f"The {len(test)} test cars were already used once, by the workspace's final evaluation. This second use compares models; it changes nothing in the finished analysis, whose recommendation was made before the test.",
        "Gemini's two models are our reconstructions from the PDF, with the assumptions listed above, not Gemini's own code. Its Extra Trees settings were tuned on Gemini's own split, which may have included some of these test cars.",
        f"All models use the workspace's cleaning (the six cars without horsepower dropped) and its target ({core_final.CONVERSION} / mpg), not their own. Claude's procedure was re-run on the workspace's {len(train)} training cars; its tuning folds are not grouped by car name, as in its code.",
        f"This is one split of {len(test)} cars. The bootstrap intervals (our choice: {BOOTSTRAP_RESAMPLES} resamples of the test cars, seed {SEED}) show how the errors vary with the cars drawn into the test set; they do not include variation from training, and they are a different measure from the workspace's reported uncertainty (the spread across its ten training parts), so the two are not compared.",
        "The chat models are ensemble methods (gradient boosting, Extra Trees), from outside the book's chapters 2, 3, 4 and 13 to which the workspace is limited by design. The workspace's aim is a traceable, defendable choice within those chapters, not the most accurate model; the result is reported whichever model has the lower error.",
    ]
    sources = {p.relative_to(ROOT).as_posix(): sha(p) for p in
               [core.SRC, core.SPLIT, PRED, FINAL, MAE_FILE, CODE / "Auto_MPG" / "core.py", CODE / "Auto_MPG" / "core_cv.py",
                CODE / "Auto_MPG" / "core_final.py", CLAUDE, CLAUDE_CSV, GEMINI, Path(__file__)]}
    result = {
        "what": "Test errors of the three Auto MPG reports' recommended models on the workspace's shared split",
        "split": {"file": core.SPLIT.relative_to(ROOT).as_posix(), "training_cars": len(train), "test_cars": len(test), "seed": final["seed"], "grouped_by": "car_name"},
        "target": f"{core_final.CONVERSION} / mpg (litres per 100 km), from Code/Auto_MPG/core_final.py",
        "seeds": {"split": final["seed"], "bootstrap": SEED, "gemini_models": SEED,
                  "claude_gbr_random_state": cs["gbr_fixed"].get("random_state"), "claude_kfold_random_state": cs["cv"].get("random_state")},
        "our_settings": {"bootstrap_resamples": BOOTSTRAP_RESAMPLES, "interval_level": INTERVAL_LEVEL, "interval": "percentile"},
        "versions": {"python": sys.version.split()[0], "scikit-learn": sklearn.__version__, "numpy": np.__version__, "pandas": pd.__version__, "pymupdf": pymupdf.__version__},
        "sources_sha256": sources,
        "models": names,
        "metrics_litres_per_100km": metrics,
        "bootstrap": boot,
        "workspace_check": ws_check,
        "claude_settings_read_from_code": cs,
        "claude_best_params_on_our_training_cars": cl_best,
        "claude_cv_mae_of_best_on_our_training_cars": cl_cv,
        "gemini_settings_read_from_pdf": {**gs_, "ratios": [list(r) for r in gs_["ratios"]]},
        "gemini_feature_columns": gem_cols + ["origin (one-hot)"],
        "claude_changes": claude_changes,
        "gemini_assumptions": gemini_assumptions,
        "limits": limits,
        "predictions": [{"file_line": int(fl), "car_name": cn, "actual": float(a), **{k: float(preds[k][i]) for k in preds}}
                        for i, (fl, cn, a) in enumerate(zip(test["file_line"], test["car_name"], y))],
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, indent=2, ensure_ascii=False, default=str), encoding="utf-8", newline="\n")

    pct = f"{INTERVAL_LEVEL:.0%}"
    md = ["# Shared-split comparison of the three Auto MPG reports", "",
          f"All models were trained on the workspace's {len(train)} training cars and evaluated once on its {len(test)} test cars (`{core.SPLIT.relative_to(ROOT).as_posix()}`: the cars with a horsepower value, split by car name, seed {final['seed']}). The target is the workspace's fuel use, {core_final.CONVERSION} / mpg, in litres per 100 km. Made by `Code/evaluation/shared_split_comparison.py`; the full record, with every per-car prediction, seed and source checksum, is in `shared_split.json`.", "",
          "## Results", "",
          f"Errors in litres per 100 km on the same {len(test)} test cars. Intervals are {pct} bootstrap percentile intervals over the test cars ({BOOTSTRAP_RESAMPLES} resamples, seed {SEED}; our choice). The paired difference is the model's error minus the workspace model's on the same resampled cars; a negative difference means a lower error than the workspace model.", "",
          f"| Model | RMSE | RMSE {pct} interval | RMSE minus workspace ({pct} interval) | MAE | MAE {pct} interval | MAE minus workspace ({pct} interval) |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    for k in preds:
        m, b = metrics[k], boot[k]
        def diff(mm):
            if k == "workspace":
                return "—"
            d = m[mm] - metrics["workspace"][mm]
            return f"{d:+.2f} ({b[mm + '_minus_workspace'][0]:+.2f} to {b[mm + '_minus_workspace'][1]:+.2f})"
        md.append(f"| {names[k]} | {m['rmse']:.2f} | {b['rmse'][0]:.2f} to {b['rmse'][1]:.2f} | {diff('rmse')} | {m['mae']:.2f} | {b['mae'][0]:.2f} to {b['mae'][1]:.2f} | {diff('mae')} |")
    md += ["",
           f"The workspace model's errors equal those recorded in its final evaluation (`core_final.json`, `core_mae.json`), and a refit with its recorded settings ({ws_check['k_chosen']} neighbours) reproduces its recorded predictions (largest difference {ws_check['max_abs_difference_refit_vs_recorded']:.2g}). Claude's grid search on the {len(train)} training cars chose {cl_best}.", "",
           "## Changes made to Claude's code (fuel_model.py)", ""] + [f"- {c}" for c in claude_changes] + [
           "", "## Gemini: our reconstruction and its assumptions", ""] + [f"- {a}" for a in gemini_assumptions] + [
           "", "## Limits", ""] + [f"- {l}" for l in limits] + [""]
    OUT_MD.write_text("\n".join(md), encoding="utf-8", newline="\n")
    print(json.dumps({k: {m: round(v, 4) for m, v in d.items()} for k, d in metrics.items()}))
    print("workspace check:", ws_check, "claude best:", cl_best)


if __name__ == "__main__":
    main()