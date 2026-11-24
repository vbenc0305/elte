"""Compare candidate tau_hi values for the F1/F2/F3 face subsets (evaluation protocol 2.1).

Run from the repository folder (cognitiveScience):

    python scripts/compare_tau_hi.py
    python scripts/compare_tau_hi.py --tau-hi 0.80 0.85 0.88 --boot 5000

For every tau_hi (tau_lo = 0.5 and s_clear = 32 by default) it reports

  * the size of F1/F2/F3 on ALL val persons (from cache/faces_val.parquet), and
  * the assignment error rate per subset, estimated from the manual audit sample
    (cache/audit/audit_val.csv), with a 95 % bootstrap interval.

How the audit sample is reused. The sample was drawn at tau_hi = 0.8, tau_lo = 0.5, s_clear = 32. Raising
tau_hi only moves audited F1 tiles into F2 (F3 is untouched), so:

  * F1 error   = errors among the audited F1 tiles that stay F1 (exact, they are a random sample of new F1);
  * F2 error   = old F2 tiles + the F1 tiles that moved in. Whether a moved tile is still an error is not
                 recorded in the audit, so F2 is given as a range:
                 best case  = moved tiles are all correct in F2 (e.g. a profile face is fine in F2),
                 worst case = moved tiles stay errors (e.g. a box that is not on a face);
  * F3 error   = unchanged;
  * overall    = subset-size weighted, as a best/worst range.
tau_hi values below the audit value (0.8) cannot be estimated and are skipped.

Only numpy and pandas are needed. Results are also written to cache/audit/tau_hi_comparison.csv.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from ctxemo import paths  # noqa: E402
from ctxemo.preprocessing.subsets import FACE_SUBSETS, FaceSubsetParams, assign_face_subset  # noqa: E402

AUDIT_TAU_HI = 0.8  # setting under which audit_val.csv was drawn
ERROR_LIMIT = 0.10  # protocol 2.1: revise if the error in any subset is above 10 %
CHUNK = 100  # bootstrap replicates per progress step


class Progress:
    """One-line progress bar with percentage, current step and elapsed time / ETA."""

    def __init__(self, total_steps: int, width: int = 28):
        self.total, self.width, self.done = total_steps, width, 0
        self.t0 = time.time()
        self.tty = sys.stdout.isatty()
        self._last_decile = -1

    def step(self, label: str, n: int = 1) -> None:
        self.done = min(self.total, self.done + n)
        frac = self.done / self.total
        elapsed = time.time() - self.t0
        eta = elapsed * (1 - frac) / frac if frac > 0 else 0.0
        if self.tty:
            filled = int(self.width * frac)
            bar = "#" * filled + "-" * (self.width - filled)
            sys.stdout.write(f"\r[{bar}] {100 * frac:5.1f}%  {label:<42.42} {elapsed:5.1f}s (ETA {eta:4.1f}s)")
            sys.stdout.flush()
        elif int(frac * 10) != self._last_decile:  # redirected output: one line per 10 %
            self._last_decile = int(frac * 10)
            print(f"{100 * frac:5.1f}%  {label}", flush=True)

    def finish(self) -> None:
        if self.tty:
            sys.stdout.write("\n")
            sys.stdout.flush()


def load_audit(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    unmarked = ~df["correct"].isin(["y", "n"])
    if unmarked.any():
        raise SystemExit(f"{int(unmarked.sum())} audit tiles have no y/n verdict in {path}")
    df["err"] = (df["correct"] == "n").astype(int)
    return df


def tier_arrays(df: pd.DataFrame, tau_hi: float, tau_lo: float, s_clear: float) -> np.ndarray:
    return assign_face_subset(df["face_score"], df["face_short_side"], FaceSubsetParams(tau_hi, tau_lo, s_clear))


def point_and_boot(audit: pd.DataFrame, new_tier: np.ndarray, n_pop_old: dict[str, int], share_new: dict[str, float],
                   boot: int, rng: np.random.Generator, progress: Progress, label: str) -> dict:
    """Error estimates (point + bootstrap) for one tau_hi. Audited tiles are resampled within their audit tier."""
    old = audit["assigned"].to_numpy()
    err = audit["err"].to_numpy()
    strata = {k: np.flatnonzero(old == k) for k in FACE_SUBSETS}
    n = {k: len(v) for k, v in strata.items()}
    w1 = n_pop_old["F1"] / n["F1"]  # persons represented by one audited F1 tile
    w2 = n_pop_old["F2"] / n["F2"]

    def estimate(i1, i2, i3):
        """i1/i2/i3: indices of audited tiles (rows can repeat) of old F1/F2/F3, shape (reps, n_k)."""
        keep = (new_tier[i1] == "F1")
        ret = keep.sum(1)
        e1 = (err[i1] * keep).sum(1) / np.maximum(ret, 1)
        moved = (~keep).sum(1)
        moved_err = (err[i1] * ~keep).sum(1)
        e2_old = err[i2].sum(1)
        size2 = w2 * n["F2"] + w1 * moved
        e2_best = w2 * e2_old / size2
        e2_worst = (w2 * e2_old + w1 * moved_err) / size2
        e3 = err[i3].mean(1)
        overall_best = share_new["F1"] * e1 + share_new["F2"] * e2_best + share_new["F3"] * e3
        overall_worst = share_new["F1"] * e1 + share_new["F2"] * e2_worst + share_new["F3"] * e3
        return {"F1": e1, "F2_best": e2_best, "F2_worst": e2_worst, "F3": e3,
                "all_best": overall_best, "all_worst": overall_worst, "F1_kept": ret.astype(float)}

    point = {k: float(v[0]) for k, v in estimate(strata["F1"][None], strata["F2"][None], strata["F3"][None]).items()}
    draws: dict[str, list[np.ndarray]] = {k: [] for k in point}
    done = 0
    while done < boot:
        c = min(CHUNK, boot - done)
        idx = [rng.integers(0, n[k], size=(c, n[k])) for k in FACE_SUBSETS]
        res = estimate(*[strata[k][i] for k, i in zip(FACE_SUBSETS, idx)])
        for k, v in res.items():
            draws[k].append(v)
        done += c
        progress.step(f"{label}: bootstrap {done}/{boot}")
    ci = {k: tuple(np.nanpercentile(np.concatenate(v), [2.5, 97.5])) for k, v in draws.items()}
    return {"point": point, "ci": ci}


def main(argv: list[str] | None = None) -> None:
    try:  # make sure the console can print the table on any Windows code page
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    cache = paths.cache_root()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tau-hi", type=float, nargs="+", default=[0.80, 0.85, 0.88])
    ap.add_argument("--tau-lo", type=float, default=0.5)
    ap.add_argument("--s-clear", type=float, default=32.0)
    ap.add_argument("--faces", default=str(cache / "faces_val.parquet"), help="detections of the val split")
    ap.add_argument("--audit", default=str(cache / "audit" / "audit_val.csv"), help="audit sheet with y/n verdicts")
    ap.add_argument("--boot", type=int, default=2000, help="bootstrap replicates per tau_hi (protocol: >= 2000)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=str(cache / "audit" / "tau_hi_comparison.csv"))
    a = ap.parse_args(argv)

    settings = [t for t in a.tau_hi if t >= AUDIT_TAU_HI - 1e-9]
    for t in sorted(set(a.tau_hi) - set(settings)):
        print(f"skipping tau_hi={t}: below the audit setting {AUDIT_TAU_HI}, not estimable from this sample")
    if not settings:
        raise SystemExit("no usable tau_hi values")

    chunks = -(-a.boot // CHUNK)
    progress = Progress(total_steps=2 + len(settings) * (1 + chunks) + 1)
    rng = np.random.default_rng(a.seed)

    progress.step("loading val detections", 0)
    faces = pd.read_parquet(a.faces)
    progress.step("loaded val detections")
    audit = load_audit(Path(a.audit))
    notes: list[str] = []
    merged = audit.merge(faces[["sample_id", "face_score"]], on="sample_id", how="left", suffixes=("", "_val"))
    both = merged["face_score"].notna() & merged["face_score_val"].notna()
    if (~np.isclose(merged.loc[both, "face_score"], merged.loc[both, "face_score_val"])).any():
        notes.append("WARNING: some audit scores differ from faces_val.parquet (detections re-run since the audit?)")
    if (merged["face_score"].isna() != merged["face_score_val"].isna()).any():
        notes.append("WARNING: some audit tiles disagree with faces_val.parquet about whether a face was found")
    at_audit = tier_arrays(audit, AUDIT_TAU_HI, a.tau_lo, a.s_clear)
    if (at_audit != audit["assigned"].to_numpy()).any():
        notes.append("WARNING: audit tiers do not match the audit setting (tau_hi=0.8 / tau_lo / s_clear differ from the sheet)")
    progress.step("loaded audit sheet")

    old_tier = assign_face_subset(faces["face_score"], faces["face_short_side"], FaceSubsetParams(AUDIT_TAU_HI, a.tau_lo, a.s_clear))
    n_pop_old = {k: int((old_tier == k).sum()) for k in FACE_SUBSETS}

    rows = []
    for tau in settings:
        label = f"tau_hi={tau:.2f}"
        tier_val = assign_face_subset(faces["face_score"], faces["face_short_side"], FaceSubsetParams(tau, a.tau_lo, a.s_clear))
        counts = {k: int((tier_val == k).sum()) for k in FACE_SUBSETS}
        share = {k: counts[k] / len(faces) for k in FACE_SUBSETS}
        progress.step(f"{label}: subset sizes on val")
        est = point_and_boot(audit, tier_arrays(audit, tau, a.tau_lo, a.s_clear), n_pop_old, share, a.boot, rng, progress, label)
        rows.append({"tau_hi": tau, **{f"n_{k}": counts[k] for k in FACE_SUBSETS}, **{f"share_{k}": share[k] for k in FACE_SUBSETS},
                     **{f"err_{k}": v for k, v in est["point"].items()},
                     **{f"ci_lo_{k}": v[0] for k, v in est["ci"].items()}, **{f"ci_hi_{k}": v[1] for k, v in est["ci"].items()}})
    result = pd.DataFrame(rows)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(a.out, index=False)
    progress.step("writing results")
    progress.finish()

    pct = lambda x: f"{100 * x:5.1f}%"
    rng_ = lambda lo, hi: f"{pct(lo)} .. {pct(hi)}"
    print(f"\nval persons: {len(faces)}   tau_lo={a.tau_lo}  s_clear={a.s_clear:g}   audit tiles: "
          + ", ".join(f"{k}={int((audit['assigned'] == k).sum())}" for k in FACE_SUBSETS))
    for note in notes:
        print(note)
    print("\nSubset sizes on val")
    print(f"  {'tau_hi':>6} | {'F1':>14} | {'F2':>14} | {'F3':>14}")
    for r in rows:
        print(f"  {r['tau_hi']:>6.2f} | " + " | ".join(f"{r['n_' + k]:>6d} {pct(r['share_' + k])}" for k in FACE_SUBSETS))
    print(f"\nAssignment error from the audit (limit {100 * ERROR_LIMIT:.0f} % per subset; 95 % bootstrap interval in brackets)")
    print(f"  {'tau_hi':>6} | {'F1':^22} | {'F2 best .. worst':^15} | {'F3':^22} | {'overall best .. worst':^15}")
    for r in rows:
        f1 = f"{pct(r['err_F1'])} [{100 * r['ci_lo_F1']:.0f}-{100 * r['ci_hi_F1']:.0f}]"
        f3 = f"{pct(r['err_F3'])} [{100 * r['ci_lo_F3']:.0f}-{100 * r['ci_hi_F3']:.0f}]"
        print(f"  {r['tau_hi']:>6.2f} | {f1:^22} | {rng_(r['err_F2_best'], r['err_F2_worst']):^15} | {f3:^22} | "
              f"{rng_(r['err_all_best'], r['err_all_worst']):^15}")
    print("\nVerdict against the 10 % rule (F2 judged on its worst case)")
    for r in rows:
        ok = {"F1": r["err_F1"] <= ERROR_LIMIT, "F2": r["err_F2_worst"] <= ERROR_LIMIT, "F3": r["err_F3"] <= ERROR_LIMIT}
        print(f"  tau_hi={r['tau_hi']:.2f}: " + "  ".join(f"{k} {'ok' if v else 'FAILS'}" for k, v in ok.items())
              + f"   (F1 audited tiles kept: {int(round(r['err_F1_kept']))}/{int((audit['assigned'] == 'F1').sum())})")
    print(f"\nsaved: {a.out}")


if __name__ == "__main__":
    main()
