"""Probing experiment (Chapter 7): is the true value of a remapped operand digit linearly decodable?

    uv run python -m symarith.analysis.probing                 # probes (about 3 h on 8 CPU cores)
    uv run python -m symarith.analysis.probing --figures-only  # figures and report from results/probing/analysis.json

Reads the activations of Qwen3.5-9B written by scripts/extract_activations.py
(runs/probing/activations/). Multinomial logistic probes on standardised features predict a digit's
value from the residual stream. Positions: A operand-digit tokens of the prompt, B the last prompt
token, D the token before the ordinary digit of an explicit decoding step in the chain of thought.

    H1  value probe at layer 16 vs. controls: majority class, value from the displayed symbol,
        layer-0 (embedding) probe, shuffled labels;
    H2  unseen (symbol, value) pairs: problems split in halves, a fifth of the pairs held out;
    H3  probe accuracy on digits the model later decodes correctly vs. wrongly; a probe trained on
        correctly decoded digits, tested on mis-decoded ones, scored against the true and written value;
    H4  the backwards value f(symbol) at layer 26, by how the model later decoded the digit.

Also: learning curves, a label-noise check (items whose transcript the local model reproduces at every
decoded digit), per-layer curves, and (exploratory, best layers chosen on the same data) the last prompt
token and the decoding steps. Predictions are out-of-fold (5-fold CV grouped by problem; every problem
has its own mapping). C is chosen per outer fold by inner 3-fold group CV. Intervals: cluster bootstrap
over problems with one shared set of resamples. The screening table compares working and answer-only
prompts.
"""

from __future__ import annotations

import argparse
import json
import re
import time
import warnings
from collections import defaultdict

import numpy as np
from joblib import Parallel, delayed
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from symarith.analysis.common import RESULTS, RUNS, accuracy, fmt_p, items, paired, pyplot, responses, write

ACTIVATIONS = RUNS / "probing" / "activations"
OUT = RESULTS / "probing"
LAYER, BACKWARDS_LAYER = 16, 26
C_GRID = (1e-4, 1e-3, 1e-2, 1e-1)
SELECTION_QUANTILES = (0.25, 0.5, 0.75, 1.0)
N_FOLDS = 5
SEED = 0
N_JOBS = -1
FULL_ATTENTION = tuple(range(4, 33, 4))  # every 4th block of Qwen3.5 is full attention
CATEGORIES = ("correct", "backwards", "copied", "other")
LEARNING_FRACTIONS = (0.125, 0.25, 0.5, 1.0)
LEARNING_REPEATS = 3
PAIR_REPEATS = 10
PAIR_HELD_FRACTION = 0.2
N_BOOT = 2000


# --- probes ----------------------------------------------------------------------------------

def load_kind(kind: str) -> tuple[np.ndarray, list[dict]]:
    acts = np.load(ACTIVATIONS / f"acts_{kind}.npy", mmap_mode="r")
    meta = [json.loads(line) for line in (ACTIVATIONS / f"meta_{kind}.jsonl").open()]
    assert len(meta) == acts.shape[0]
    return acts, meta


def remapped(kind: str) -> tuple[np.ndarray, list[dict]]:
    acts, meta = load_kind(kind)
    rows = np.flatnonzero([m["condition"] == "digit" for m in meta])
    return acts[rows], [meta[i] for i in rows]


def fold_ids(groups: np.ndarray, n_folds: int = N_FOLDS, seed: int = SEED) -> np.ndarray:
    """Group k-fold with shuffled group order (all rows of a problem share a fold)."""
    unique = np.unique(groups)
    order = np.random.default_rng(seed).permutation(len(unique))
    fold_of = {g: i % n_folds for g, i in zip(unique, order)}
    return np.array([fold_of[g] for g in groups])


def fit(X: np.ndarray, y: np.ndarray, C: float):
    scaler = StandardScaler().fit(X)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        model = LogisticRegression(C=C, max_iter=500).fit(scaler.transform(X), y)
    return lambda Z: model.predict(scaler.transform(Z))


def layer_X(acts: np.ndarray, layer: int, rows: np.ndarray | None = None) -> np.ndarray:
    return np.asarray(acts[:, layer] if rows is None else acts[rows, layer], dtype=np.float32)


def select_C(acts, y, groups) -> float:
    """C by inner 3-fold group CV on the training part of outer fold 0, at four layers."""
    train = np.arange(len(y))[fold_ids(groups) != 0]
    inner = fold_ids(groups[train], 3, SEED + 1)
    layers = sorted({round(q * (acts.shape[1] - 1)) for q in SELECTION_QUANTILES})
    jobs = [(C, layer, f) for C in C_GRID for layer in layers for f in range(3)]

    def score(X, C, f):
        tr, te = inner != f, inner == f
        return float(np.mean(fit(X[tr], y[train][tr], C)(X[te]) == y[train][te]))

    accs = Parallel(n_jobs=N_JOBS)(delayed(score)(layer_X(acts, layer, train), C, f) for C, layer, f in jobs)
    scores = {C: np.mean([a for (c, _, _), a in zip(jobs, accs) if c == C]) for C in C_GRID}
    return max(scores, key=scores.get)


def cv_curve(acts, y, groups, C, train_mask=None, test_mask=None, extra_labels=None):
    """Per-layer out-of-fold accuracy with C fixed; ``extra_labels`` are scored against the same predictions."""
    n = len(y)
    train_mask = np.ones(n, bool) if train_mask is None else train_mask
    test_mask = np.ones(n, bool) if test_mask is None else test_mask
    folds = fold_ids(groups)

    def layer_preds(X):
        out = np.full(n, -1)
        for f in range(N_FOLDS):
            tr, te = (folds != f) & train_mask, (folds == f) & test_mask
            if te.any():
                out[te] = fit(X[tr], y[tr], C)(X[te])
        return out

    preds = np.stack(Parallel(n_jobs=N_JOBS)(delayed(layer_preds)(layer_X(acts, l)) for l in range(acts.shape[1])))
    out = {"n_test": int(test_mask.sum()), "acc": [], "fold_sd": []}
    for layer in range(acts.shape[1]):
        fold_accs = [np.mean(preds[layer, (folds == f) & test_mask] == y[(folds == f) & test_mask])
                     for f in range(N_FOLDS) if ((folds == f) & test_mask).any()]
        out["acc"].append(float(np.mean(preds[layer, test_mask] == y[test_mask])))
        out["fold_sd"].append(float(np.std(fold_accs)))
    for name, labels in (extra_labels or {}).items():
        out[f"acc_vs_{name}"] = [float(np.mean(preds[l, test_mask] == labels[test_mask])) for l in range(acts.shape[1])]
    return out, preds


def majority_baseline(y, groups, mask=None) -> float:
    mask = np.ones(len(y), bool) if mask is None else mask
    folds = fold_ids(groups)
    hits = []
    for f in range(N_FOLDS):
        tr, te = (folds != f) & mask, (folds == f) & mask
        values, counts = np.unique(y[tr], return_counts=True)
        hits.extend(y[te] == values[np.argmax(counts)])
    return float(np.mean(hits))


def symbol_only_baseline(symbols, y, groups) -> float:
    """Held-out accuracy of the most frequent value per displayed symbol."""
    folds = fold_ids(groups)
    hits = []
    for f in range(N_FOLDS):
        tr, te = folds != f, folds == f
        table = {}
        for s in np.unique(symbols[tr]):
            values, counts = np.unique(y[tr][symbols[tr] == s], return_counts=True)
            table[s] = values[np.argmax(counts)]
        hits.extend(np.array([table.get(s, -1) for s in symbols[te]]) == y[te])
    return float(np.mean(hits))


def best_layer(curve, preds, y, groups) -> dict:
    """The best layer of a curve, with a cluster-bootstrap interval (exploratory: chosen on the same data)."""
    layer = int(np.argmax(curve["acc"]))
    correct = preds[layer] == y
    rng = np.random.default_rng(SEED)
    unique = np.unique(groups)
    by_group = {g: correct[groups == g] for g in unique}
    stats = [np.concatenate([by_group[g] for g in rng.choice(unique, len(unique))]).mean() for _ in range(N_BOOT)]
    return {"layer": layer, "acc": curve["acc"][layer],
            "ci95": [float(np.percentile(stats, 2.5)), float(np.percentile(stats, 97.5))]}


def _score(X_tr, y_tr, X_te, y_te, C) -> float:
    return float(np.mean(fit(X_tr, y_tr, C)(X_te) == y_te))


def _fit_predict(X_tr, y_tr, X_te, C) -> np.ndarray:
    return fit(X_tr, y_tr, C)(X_te)


def oof_predict(X, y, groups, train_mask=None, test_mask=None) -> tuple[np.ndarray, list[float]]:
    """Out-of-fold predictions (-1 where not tested); C chosen per outer fold by inner group CV."""
    n = len(y)
    train_mask = np.ones(n, bool) if train_mask is None else train_mask
    test_mask = np.ones(n, bool) if test_mask is None else test_mask
    folds = fold_ids(groups)
    jobs = []
    for f in range(N_FOLDS):
        tr = np.flatnonzero((folds != f) & train_mask)
        inner = fold_ids(groups[tr], 3, SEED + 1)
        jobs += [(f, C, tr[inner != i], tr[inner == i]) for C in C_GRID for i in range(3)]
    scores = Parallel(n_jobs=N_JOBS)(delayed(_score)(X[a], y[a], X[b], y[b], C) for _, C, a, b in jobs)
    chosen = []
    for f in range(N_FOLDS):
        mean = {C: np.mean([s for (ff, c, _, _), s in zip(jobs, scores) if ff == f and c == C]) for C in C_GRID}
        chosen.append(max(mean, key=mean.get))
    splits = [((folds != f) & train_mask, (folds == f) & test_mask) for f in range(N_FOLDS)]
    parts = Parallel(n_jobs=N_JOBS)(delayed(_fit_predict)(X[tr], y[tr], X[te], C)
                                    for (tr, te), C in zip(splits, chosen) if te.any())
    preds = np.full(n, -1)
    for (_, te), p in zip([s for s in splits if s[1].any()], parts):
        preds[te] = p
    return preds, chosen


class Bootstrap:
    """Cluster bootstrap over problems with one shared set of resamples (paired differences)."""

    def __init__(self, groups: np.ndarray, n_boot: int = N_BOOT):
        unique, self.inv = np.unique(groups, return_inverse=True)
        self.n_groups = len(unique)
        idx = np.random.default_rng(SEED).integers(0, self.n_groups, (n_boot, self.n_groups))
        self.W = np.stack([np.bincount(r, minlength=self.n_groups) for r in idx]).astype(float)

    def _boot(self, hit, mask):
        s = np.bincount(self.inv, weights=(hit & mask).astype(float), minlength=self.n_groups)
        n = np.bincount(self.inv, weights=mask.astype(float), minlength=self.n_groups)
        with np.errstate(invalid="ignore", divide="ignore"):
            return s.sum() / max(n.sum(), 1), (self.W @ s) / (self.W @ n)

    def mean(self, hit: np.ndarray, mask: np.ndarray | None = None) -> dict:
        mask = np.ones(len(hit), bool) if mask is None else mask
        if not mask.any():
            return {"n": 0, "acc": None, "ci95": [None, None]}
        point, boot = self._boot(hit, mask)
        return {"n": int(mask.sum()), "acc": float(point), "ci95": ci(boot)}

    def diff(self, hit_a, mask_a, hit_b, mask_b) -> dict:
        if not (mask_a.any() and mask_b.any()):
            return {"diff": None, "ci95": [None, None]}
        (pa, ba), (pb, bb) = self._boot(hit_a, mask_a), self._boot(hit_b, mask_b)
        return {"diff": float(pa - pb), "ci95": ci(ba - bb)}


def ci(boot: np.ndarray) -> list[float]:
    return [float(np.nanpercentile(boot, 2.5)), float(np.nanpercentile(boot, 97.5))]


# --- operand digits --------------------------------------------------------------------------

class Digits:
    """The remapped operand digits (position A) with their targets and later decoding."""

    def __init__(self):
        self.acts, meta = load_kind("A")  # memory-mapped: only the rows of one layer are read at a time
        self.rows = np.flatnonzero([m["condition"] == "digit" for m in meta])
        meta = [meta[i] for i in self.rows]
        mappings = {row["problem_id"]: {int(k): int(v) for k, v in row["digit_mapping"].items()}
                    for row in items("probing").values() if row["condition"] == "digit"}
        decoded = [m for m in load_kind("C")[1] if m["condition"] == "digit"]
        steps = [m for m in load_kind("D")[1] if m["condition"] == "digit"]
        written = {(m["problem_id"], m["operand"], m["index"]): m["written"] for m in decoded}
        agrees = defaultdict(list)
        for m in decoded + steps:
            agrees[m["problem_id"]].append(m["local_agrees"])
        decoded_items = {m["problem_id"] for m in decoded}
        self.clean_items = {pid for pid, a in agrees.items() if all(a) and pid in decoded_items}

        self.groups = np.array([m["problem_id"] for m in meta])
        self.values = np.array([m["value"] for m in meta])
        self.symbols = np.array([m["symbol"] for m in meta])
        assert all(mappings[m["problem_id"]][m["value"]] == m["symbol"] for m in meta)
        self.backwards = np.array([mappings[m["problem_id"]][m["symbol"]] for m in meta])
        self.item_correct = np.array([m["item_correct"] for m in meta])
        self.digit_count = np.array([m["digit_count"] for m in meta])
        self.written = np.array([written.get((m["problem_id"], m["operand"], m["index"]), -1) for m in meta])
        self.clean = np.isin(self.groups, list(self.clean_items))
        self.unambiguous = self.backwards != self.values
        self.category = np.array([self._category(i) for i in range(len(meta))])

    def _category(self, i: int) -> str:
        w = self.written[i]
        if w < 0:
            return "missing"
        if w == self.values[i]:
            return "correct"
        if w == self.backwards[i]:
            return "backwards"
        return "copied" if w == self.symbols[i] else "other"

    def X(self, layer: int) -> np.ndarray:
        return np.asarray(self.acts[self.rows, layer], dtype=np.float32)

    def summary(self) -> dict:
        return {
            "n_rows": int(len(self.values)), "n_items": int(len(np.unique(self.groups))),
            "n_clean_items": len(self.clean_items), "n_rows_clean": int(self.clean.sum()),
            "n_unambiguous": int(self.unambiguous.sum()),
            "categories": {c: int((self.category == c).sum()) for c in (*CATEGORIES, "missing")},
        }


def _pair_run(X, values, symbols, split, centre, C):
    tr, te_unseen, te_seen = split
    if centre:
        means = {s: X[tr & (symbols == s)].mean(0) for s in np.unique(symbols)}
        X = X - np.stack([means[s] for s in symbols])
    predict = fit(X[tr], values[tr], C)
    return (float(np.mean(predict(X[te_unseen]) == values[te_unseen])),
            float(np.mean(predict(X[te_seen]) == values[te_seen])))


def pair_generalisation(X, d: Digits, C: float) -> dict:
    """H2: problems split in halves, a fifth of the present (symbol, value) pairs never trained on."""
    pairs = d.symbols * 10 + d.values
    present = np.unique(pairs)
    unique_groups = np.unique(d.groups)
    rng = np.random.default_rng(SEED + 2)
    splits = []
    for _ in range(PAIR_REPEATS):
        held = rng.choice(present, round(PAIR_HELD_FRACTION * len(present)), replace=False)
        in_half = np.isin(d.groups, rng.choice(unique_groups, len(unique_groups) // 2, replace=False))
        is_held = np.isin(pairs, held)
        splits.append((in_half & ~is_held, ~in_half & is_held, ~in_half & ~is_held))
    jobs = [(sp, centre) for centre in (False, True) for sp in splits]
    res = Parallel(n_jobs=N_JOBS)(delayed(_pair_run)(X, d.values, d.symbols, sp, centre, C) for sp, centre in jobs)
    res = np.array(res).reshape(2, PAIR_REPEATS, 2)
    out = {"C": C, "n_pairs_present": int(len(present)), "repeats": PAIR_REPEATS,
           "n_test_unseen": float(np.mean([sp[1].sum() for sp in splits])),
           "n_test_seen": float(np.mean([sp[2].sum() for sp in splits]))}
    for k, name in enumerate(("raw", "centred")):
        for j, which in enumerate(("unseen", "seen")):
            out[f"{name}_{which}"] = {"mean": float(res[k, :, j].mean()), "sd": float(res[k, :, j].std())}
    return out


def learning_curve(X, y, groups, C, train_mask=None, score_mask=None) -> list[dict]:
    """Accuracy (pooled over outer folds) against the number of training problems, C fixed."""
    n = len(y)
    train_mask = np.ones(n, bool) if train_mask is None else train_mask
    score_mask = np.ones(n, bool) if score_mask is None else score_mask
    folds = fold_ids(groups)
    rng = np.random.default_rng(SEED + 4)
    jobs = []
    for frac in LEARNING_FRACTIONS:
        for rep in range(1 if frac == 1.0 else LEARNING_REPEATS):
            for f in range(N_FOLDS):
                pool = np.unique(groups[(folds != f) & train_mask])
                k = max(2, round(frac * len(pool)))
                chosen = pool if frac == 1.0 else rng.choice(pool, k, replace=False)
                tr = np.isin(groups, chosen) & train_mask & (folds != f)
                te = (folds == f) & score_mask
                jobs.append((frac, rep, len(chosen), tr, te))
    preds = Parallel(n_jobs=N_JOBS)(delayed(_fit_predict)(X[tr], y[tr], X[te], C) for *_, tr, te in jobs)
    hits, counts, sizes = defaultdict(int), defaultdict(int), defaultdict(list)
    for (frac, rep, k, _, te), p in zip(jobs, preds):
        hits[frac, rep] += int((p == y[te]).sum())
        counts[frac, rep] += int(te.sum())
        sizes[frac].append(k)
    out = []
    for frac in LEARNING_FRACTIONS:
        accs = [hits[key] / counts[key] for key in hits if key[0] == frac]
        out.append({"fraction": frac, "train_problems": float(np.mean(sizes[frac])), "acc": float(np.mean(accs)),
                    "sd": float(np.std(accs)), "repeats": len(accs)})
    return out


def link_tables(d: Digits, bs: Bootstrap, p: dict, restrict: np.ndarray) -> dict:
    """H3 and H4 from the stored out-of-fold predictions, on the rows in ``restrict``."""
    cat = d.category
    ok, wrong = (cat == "correct") & restrict, np.isin(cat, CATEGORIES[1:]) & restrict
    hit = p["value"] == d.values
    hit_tc = p["value_train_correct"] == d.values
    hit_tc_written = p["value_train_correct"] == d.written
    hit_b = p["backwards"] == d.backwards
    unamb = d.unambiguous & restrict
    return {
        "H3": {
            "decoded_correct": bs.mean(hit, ok), "decoded_wrong": bs.mean(hit, wrong),
            "diff_correct_minus_wrong": bs.diff(hit, ok, hit, wrong),
            "by_category": {c: bs.mean(hit, (cat == c) & restrict) for c in CATEGORIES},
            "item_correct": bs.mean(hit, d.item_correct & restrict),
            "item_wrong": bs.mean(hit, ~d.item_correct & restrict),
            "diff_item_correct_minus_wrong": bs.diff(hit, d.item_correct & restrict, hit, ~d.item_correct & restrict),
            "train_correct_test_wrong": {"true_value": bs.mean(hit_tc, wrong),
                                         "written_value": bs.mean(hit_tc_written, wrong)},
            "value_probe_says_backwards": {c: bs.mean(p["value"] == d.backwards, (cat == c) & unamb) for c in CATEGORIES},
        },
        "H4": {
            "by_category": {c: bs.mean(hit_b, (cat == c) & unamb) for c in CATEGORIES},
            "diff_backwards_minus_correct": bs.diff(hit_b, (cat == "backwards") & unamb, hit_b,
                                                    (cat == "correct") & unamb),
        },
    }


def analyse(d: Digits) -> dict:
    bs = Bootstrap(d.groups)
    out = {"layer": LAYER, "backwards_layer": BACKWARDS_LAYER, "data": d.summary()}
    p = {}
    t0 = time.time()
    X = d.X(LAYER)
    p["value"], Cs = oof_predict(X, d.values, d.groups)
    C_value = float(np.median(Cs))
    hit = p["value"] == d.values
    hit0 = oof_predict(d.X(0), d.values, d.groups)[0] == d.values
    shuffled = np.random.default_rng(SEED + 3).permutation(d.values)
    hit_shuf = oof_predict(X, shuffled, d.groups)[0] == shuffled
    out["H1"] = {
        "C_per_fold": Cs, "value": bs.mean(hit), "layer0_value": bs.mean(hit0), "shuffled": bs.mean(hit_shuf),
        "majority": majority_baseline(d.values, d.groups),
        "value_from_symbol": symbol_only_baseline(d.symbols, d.values, d.groups),
        "diff_value_minus_layer0": bs.diff(hit, np.ones_like(hit), hit0, np.ones_like(hit0)),
        "by_digit_count": {int(k): bs.mean(hit, d.digit_count == k) for k in np.unique(d.digit_count)},
    }
    print(f"H1 ({time.time() - t0:.0f}s): {out['H1']['value']['acc']:.3f}", flush=True)
    out["H2"] = pair_generalisation(X, d, C_value)
    ok, wrong = d.category == "correct", np.isin(d.category, CATEGORIES[1:])
    p["value_train_correct"], _ = oof_predict(X, d.values, d.groups, train_mask=ok, test_mask=wrong)
    Xb = d.X(BACKWARDS_LAYER)
    u = d.unambiguous
    p["backwards"], Cs_b = oof_predict(Xb, d.backwards, d.groups, train_mask=u)
    shuffled_b = np.random.default_rng(SEED + 5).permutation(d.backwards)
    out["H4_probe"] = {
        "C_per_fold": Cs_b, "backwards": bs.mean(p["backwards"] == d.backwards, u),
        "shuffled": bs.mean(oof_predict(Xb, shuffled_b, d.groups, train_mask=u)[0] == shuffled_b, u),
        "majority": majority_baseline(d.backwards, d.groups, u),
        "from_symbol": symbol_only_baseline(d.symbols[u], d.backwards[u], d.groups[u]),
    }
    print(f"H2-H4 ({time.time() - t0:.0f}s)", flush=True)
    out["all"] = link_tables(d, bs, p, np.ones(len(d.values), bool))
    out["clean"] = link_tables(d, bs, p, d.clean)
    out["learning_curve"] = {
        "value": learning_curve(X, d.values, d.groups, C_value),
        "backwards": learning_curve(Xb, d.backwards, d.groups, float(np.median(Cs_b)), train_mask=u, score_mask=u),
    }
    acts = d.acts[d.rows]
    out["curves"] = {
        "value": cv_curve(acts, d.values, d.groups, C_value)[0]["acc"],
        "backwards": cv_curve(acts, d.backwards, d.groups, float(np.median(Cs_b)), train_mask=u, test_mask=u)[0]["acc"],
        "symbol": cv_curve(acts, d.symbols, d.groups, C_value)[0]["acc"],
        "shuffled": cv_curve(acts, shuffled, d.groups, C_value)[0]["acc"],
        "n_layers": acts.shape[1],
    }
    del acts
    print(f"curves ({time.time() - t0:.0f}s)", flush=True)
    return out


def last_prompt_token() -> dict:
    """Exploratory: the operands' digit values at the last prompt token (position B)."""
    acts, meta = remapped("B")
    groups = np.array([m["problem_id"] for m in meta])
    targets = {
        "op1_units": [m["digits"][len(m["digits"]) // 2 - 1]["value"] for m in meta],
        "op2_units": [m["digits"][-1]["value"] for m in meta],
        "op1_leading": [m["digits"][0]["value"] for m in meta],
        "op2_leading": [m["digits"][len(m["digits"]) // 2]["value"] for m in meta],
    }
    out = {"n": len(meta)}
    for name, y in targets.items():
        y = np.array(y)
        C = select_C(acts, y, groups)
        curve, preds = cv_curve(acts, y, groups, C)
        out[name] = {**curve, "C": C, "majority": majority_baseline(y, groups), "best": best_layer(curve, preds, y, groups)}
    return out


def decoding_steps() -> dict:
    """Exploratory: the explicit decoding steps of the chain of thought (position D); probes trained on
    correctly written steps are tested on mis-written ones against the true and the written value."""
    acts, meta = remapped("D")
    groups = np.array([m["problem_id"] for m in meta])
    values = np.array([m["value"] for m in meta])
    written = np.array([m["written"] for m in meta])
    ok = values == written
    C = select_C(acts, values, groups)
    curve, preds = cv_curve(acts, values, groups, C, extra_labels={"written": written})
    return {"n": len(meta), "n_written_correct": int(ok.sum()), "n_written_wrong": int((~ok).sum()),
            "local_agreement": float(np.mean([m["local_agrees"] for m in meta])), "C": C, "value": curve,
            "value_best": best_layer(curve, preds, values, groups), "majority": majority_baseline(values, groups),
            "train_on_correct_test_on_wrong": cv_curve(acts, values, groups, C, train_mask=ok, test_mask=~ok,
                                                       extra_labels={"written": written})[0]}


# --- screening -------------------------------------------------------------------------------

SCREENED = {"qwen3.5-9b-bf16": "Qwen3.5-9B", "qwen3.5-27b-bf16": "Qwen3.5-27B"}
BARE_BOX = re.compile(r"\s*\$*\\boxed\{[^{}]*\}\$*\s*")


def digit_accuracy(predicted: str, target: str) -> float:
    """Share of answer digits right, right-aligned."""
    padded = predicted[-len(target):].rjust(len(target))
    return sum(p == t for p, t in zip(padded, target)) / len(target)


def screening() -> dict:
    """Working vs. answer-only prompts, with regular and remapped digits, both thinking off."""
    out = {}
    for model in SCREENED:
        rows = responses("screening", model)
        cells = {}
        for c in ("regular", "digit"):
            for s in ("working", "answer_only"):
                cell = [r for r in rows if (r["condition"], r["style"]) == (c, s)]
                cells[f"{c}/{s}"] = {**accuracy(cell),
                                     "digit_accuracy": float(np.mean([digit_accuracy(r["extracted"], r["answer"]) for r in cell])),
                                     "bare_box": float(np.mean([bool(BARE_BOX.fullmatch(r["response"])) for r in cell]))}
        outcome = {(r["condition"], r["style"], r["problem_id"]): r["correct"] for r in rows}
        problems = sorted({r["problem_id"] for r in rows})
        tests = {f"{a[0]}/{a[1]} vs {b[0]}/{b[1]}": paired([(outcome[(*a, p)], outcome[(*b, p)]) for p in problems])
                 for a, b in ((("digit", "working"), ("digit", "answer_only")),
                              (("regular", "working"), ("regular", "answer_only")),
                              (("regular", "answer_only"), ("digit", "answer_only")))}
        out[model] = {"cells": cells, "tests": tests}
    return out


# --- report and figures ----------------------------------------------------------------------

def fmt(m: dict) -> str:
    return "– (n=0)" if m["acc"] is None else f"{m['acc']:.3f} [{m['ci95'][0]:.3f}, {m['ci95'][1]:.3f}] (n={m['n']})"


def fmt_diff(m: dict) -> str:
    return "–" if m["diff"] is None else f"{m['diff']:+.3f} [{m['ci95'][0]:+.3f}, {m['ci95'][1]:+.3f}]"


def report(R: dict) -> str:
    D, H1, H2, H4p = R["data"], R["H1"], R["H2"], R["H4_probe"]
    ext = R["extraction"]
    L = [
        "# Probing", "",
        f"Activations of `{ext['model']}`@`{ext['revision'][:12]}` ({ext['dtype']}), {ext['n_items']} transcripts, "
        f"teacher-forced token agreement {ext['token_agreement']:.4f}. Value layer {R['layer']}, backwards-value layer "
        f"{R['backwards_layer']}. 5-fold CV grouped by problem; 95% cluster-bootstrap intervals over problems.", "",
        "## Data", "",
        f"- {D['n_rows']} remapped operand digits in {D['n_items']} problems.",
        "- Later decoding of each digit in the chain of thought: "
        + ", ".join(f"{c} {n}" for c, n in D["categories"].items()) + ".",
        f"- Label-noise check: {D['n_clean_items']} items ({D['n_rows_clean']} digits) where the local model's greedy "
        "token matches the transcript at every decoded digit.", "",
        "## H1: the true value at the operand-digit tokens", "",
        "| Probe or baseline | Accuracy [95% CI] |", "|---|---|",
        f"| value probe, layer {R['layer']} | {fmt(H1['value'])} |",
        f"| value probe, layer 0 (embeddings) | {fmt(H1['layer0_value'])} |",
        f"| shuffled labels, layer {R['layer']} | {fmt(H1['shuffled'])} |",
        f"| majority class | {H1['majority']:.3f} |",
        f"| value from the displayed symbol | {H1['value_from_symbol']:.3f} |", "",
        f"Value probe minus layer-0 probe: {fmt_diff(H1['diff_value_minus_layer0'])}. By operand length: "
        + ", ".join(f"{k} digits {fmt(m)}" for k, m in H1["by_digit_count"].items()) + ".", "",
        "## H2: unseen (symbol, value) pairs", "",
        f"{H2['n_pairs_present']} pairs present, {round(PAIR_HELD_FRACTION * 100)}% held out, problems split in halves, "
        f"{H2['repeats']} repeats. Mean (SD over repeats):", "",
        "| Features | Unseen pairs | Seen pairs |", "|---|---|---|",
    ]
    for name in ("raw", "centred"):
        L.append(f"| {name} | {H2[f'{name}_unseen']['mean']:.3f} ({H2[f'{name}_unseen']['sd']:.3f}) | "
                 f"{H2[f'{name}_seen']['mean']:.3f} ({H2[f'{name}_seen']['sd']:.3f}) |")
    for scope, heading in (("all", "all items"), ("clean", "label-noise check: clean items only")):
        H3, H4 = R[scope]["H3"], R[scope]["H4"]
        L += ["", f"## H3: encoding and later decoding ({heading})", "",
              "| Digits | Value-probe accuracy [95% CI] |", "|---|---|",
              f"| decoded correctly later | {fmt(H3['decoded_correct'])} |",
              f"| decoded wrongly later | {fmt(H3['decoded_wrong'])} |"]
        L += [f"| … decoded {c} | {fmt(H3['by_category'][c])} |" for c in CATEGORIES[1:]]
        L += [f"| in items answered correctly | {fmt(H3['item_correct'])} |",
              f"| in items answered wrongly | {fmt(H3['item_wrong'])} |", "",
              f"Decoded correctly minus wrongly: {fmt_diff(H3['diff_correct_minus_wrong'])}; items correct minus wrong: "
              f"{fmt_diff(H3['diff_item_correct_minus_wrong'])}. A probe trained only on correctly decoded digits, "
              f"tested on mis-decoded ones: true value {fmt(H3['train_correct_test_wrong']['true_value'])}, written "
              f"value {fmt(H3['train_correct_test_wrong']['written_value'])}.", "",
              f"## H4: the backwards value f(symbol), layer {R['backwards_layer']} ({heading})", ""]
        if scope == "all":
            L += [f"All digits whose backwards value differs from the true value: {fmt(H4p['backwards'])}; shuffled "
                  f"{fmt(H4p['shuffled'])}; majority {H4p['majority']:.3f}; from the symbol {H4p['from_symbol']:.3f}.", ""]
        L += ["| Later decoding | Backwards-probe accuracy | Value probe outputs the backwards value |", "|---|---|---|"]
        L += [f"| {c} | {fmt(H4['by_category'][c])} | {fmt(H3['value_probe_says_backwards'][c])} |" for c in CATEGORIES]
        L += ["", f"Decoded backwards minus correctly: {fmt_diff(H4['diff_backwards_minus_correct'])}."]
    L += ["", "## Learning curves", "", "| Training problems per fold | Value probe | Backwards probe |", "|---:|---|---|"]
    for v, b in zip(R["learning_curve"]["value"], R["learning_curve"]["backwards"]):
        L.append(f"| {v['train_problems']:.0f} | {v['acc']:.3f} (SD {v['sd']:.3f}) | {b['acc']:.3f} (SD {b['sd']:.3f}) |")
    cv = R["curves"]
    L += ["", "## Per layer", "", "C fixed; * = output of a full-attention block.", "",
          "| Layer | Value | Backwards | Symbol | Shuffled |", "|---:|---:|---:|---:|---:|"]
    for l in range(cv["n_layers"]):
        L.append(f"| {l}{'*' if l in FULL_ATTENTION else ''} | {cv['value'][l]:.3f} | {cv['backwards'][l]:.3f} | "
                 f"{cv['symbol'][l]:.3f} | {cv['shuffled'][l]:.3f} |")
    B = R["last_prompt_token"]
    L += ["", "## Exploratory: the last prompt token", "", f"{B['n']} problems; best layer chosen on the same data.", "",
          "| Target | Best layer | Accuracy [95% CI] | Majority |", "|---|---:|---|---:|"]
    for name in ("op1_units", "op2_units", "op1_leading", "op2_leading"):
        t = B[name]["best"]
        L.append(f"| {name} | {t['layer']} | {t['acc']:.3f} [{t['ci95'][0]:.3f}, {t['ci95'][1]:.3f}] | "
                 f"{B[name]['majority']:.3f} |")
    S = R["decoding_steps"]
    tw = S["train_on_correct_test_on_wrong"]
    L += ["", "## Exploratory: decoding steps in the chain of thought", "",
          f"{S['n']} steps ({S['n_written_correct']} written correctly, {S['n_written_wrong']} wrongly). Probes trained on "
          "correctly written steps, tested on mis-written ones:", "",
          "| Layer | All steps: true value | Mis-written: true value | Mis-written: written value |", "|---:|---:|---:|---:|"]
    for i in range(len(tw["acc"])):
        L.append(f"| {i}{'*' if i in FULL_ATTENTION else ''} | {S['value']['acc'][i]:.3f} | {tw['acc'][i]:.3f} | "
                 f"{tw['acc_vs_written'][i]:.3f} |")
    L += ["", "## Screening: working vs. answer-only", "",
          "210 base-10 additions, thinking off. Digits: share of answer digits right; bare: share of responses that "
          "are only a boxed answer.", "",
          "| Model | Digits | Prompt | Accuracy [Wilson 95% CI] | Answer digits right | Bare |", "|---|---|---|---|---:|---:|"]
    for model, sc in R["screening"].items():
        for key, c in sc["cells"].items():
            L.append(f"| {SCREENED[model]} | {key.replace('/', ' | ')} | {c['correct']}/{c['n']} ({100 * c['accuracy']:.1f}%) "
                     f"[{100 * max(c['wilson_95'][0], 0):.1f}, {100 * c['wilson_95'][1]:.1f}] | "
                     f"{100 * c['digit_accuracy']:.1f}% | {100 * c['bare_box']:.1f}% |")
    L += ["", "| Model | Comparison | Only first correct | Only second correct | Exact McNemar p |", "|---|---|---:|---:|---:|"]
    for model, sc in R["screening"].items():
        for name, t in sc["tests"].items():
            L.append(f"| {SCREENED[model]} | {name} | {t['a_only']} | {t['b_only']} | {fmt_p(t['p'])} |")
    return "\n".join(L) + "\n"


BLUE, ORANGE = "#2a78d6", "#eb6834"
INK, MUTED, GRID, CONTROL = "#0b0b0b", "#52514e", "#e4e3df", "#8d8c87"


def _style(ax, xlabel):
    ax.set_xlabel(xlabel, color=MUTED)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED)
    ax.axhline(0.1, color=MUTED, linewidth=1, linestyle=(0, (1, 2)))
    ax.set_ylim(0, 1.02)


def _layers(ax, R):
    cv = R["curves"]
    layers = np.arange(cv["n_layers"])
    for l in FULL_ATTENTION:
        ax.axvline(l, color=GRID, linewidth=1, zorder=0)
    ax.plot(layers, cv["symbol"], color=CONTROL, linewidth=1.5, linestyle="--", label="surface-symbol probe")
    ax.plot(layers, cv["shuffled"], color=CONTROL, linewidth=1.5, linestyle=":", label="control: shuffled labels")
    ax.plot(layers, cv["value"], color=BLUE, linewidth=2, label="true value")
    ax.plot(layers, cv["backwards"], color=ORANGE, linewidth=2, label="backwards value f(symbol)")
    _style(ax, "layer (0 = embeddings; grid = full attention)")


def _learning(ax, R):
    for name, color, label in (("value", BLUE, f"true value (layer {R['layer']})"),
                               ("backwards", ORANGE, f"backwards value (layer {R['backwards_layer']})")):
        lc = R["learning_curve"][name]
        x, y = [r["train_problems"] for r in lc], [r["acc"] for r in lc]
        ax.errorbar(x, y, yerr=[r["sd"] for r in lc], color=color, linewidth=2, marker="o", markersize=5, capsize=3,
                    label=label)
        ax.annotate(f"{y[-1]:.2f}", (x[-1], y[-1]), textcoords="offset points", xytext=(6, 0), va="center",
                    fontsize=8, color=INK)
    ax.set_xscale("log", base=2)
    sizes = [r["train_problems"] for r in R["learning_curve"]["value"]]
    ax.set_xticks(sizes, [f"{s:.0f}" for s in sizes])
    ax.minorticks_off()
    _style(ax, "training problems per fold (log scale)")


def _decoding_steps(ax, R):
    S = R["decoding_steps"]
    tw = S["train_on_correct_test_on_wrong"]
    layers = np.arange(len(tw["acc"]))
    for l in FULL_ATTENTION:
        ax.axvline(l, color=GRID, linewidth=1, zorder=0)
    ax.plot(layers, S["value"]["acc"], color=CONTROL, linewidth=1.5, linestyle="--", label="all steps: true value")
    ax.plot(layers, tw["acc"], color=BLUE, linewidth=2, label="mis-written steps: true value")
    ax.plot(layers, tw["acc_vs_written"], color=ORANGE, linewidth=2, label="mis-written steps: written value")
    _style(ax, "layer (0 = embeddings; grid = full attention)")


def figures(R: dict) -> None:
    plt = pyplot()
    for name, draw, size in (("probe-layers", _layers, (6.4, 3.6)), ("probe-learning", _learning, (4.6, 3.4)),
                             ("probe-cot-decoding", _decoding_steps, (6.4, 3.6))):
        fig, ax = plt.subplots(figsize=size, constrained_layout=True)
        draw(ax, R)
        ax.set_ylabel("held-out probe accuracy", color=MUTED)
        ax.legend(frameon=False, fontsize=8, labelcolor=INK, loc="upper center", ncol=2, bbox_to_anchor=(0.5, -0.2))
        path = RESULTS / "figures" / f"{name}.pdf"
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, bbox_inches="tight", facecolor="white", metadata={"CreationDate": None})
        plt.close(fig)
        print(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--figures-only", action="store_true", help="report and figures from the saved analysis")
    args = parser.parse_args()
    path = OUT / "analysis.json"
    if args.figures_only:
        results = json.loads(path.read_text())
    else:
        results = analyse(Digits())
        results["last_prompt_token"] = last_prompt_token()
        results["decoding_steps"] = decoding_steps()
        results["extraction"] = json.loads((ACTIVATIONS / "extract_stats.json").read_text())
        OUT.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(results, indent=1) + "\n")
    results["screening"] = screening()
    write(OUT / "report.md", report(results))
    figures(results)


if __name__ == "__main__":
    main()
