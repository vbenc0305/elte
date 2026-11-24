"""Live feasibility test: can a landmark check remove the false F2 detections? (evaluation protocol 2.1)

Run from the repository folder (cognitiveScience):

    python scripts/check_face_validity_gui.py
    python scripts/check_face_validity_gui.py --subsets F2          # F2 only
    python scripts/check_face_validity_gui.py --images-root C:\\data\\emotic

A window opens and starts working at once. It re-runs YuNet on the target box of every audited tile of
the chosen subsets (default: F2, then F1 as a control) exactly as the pipeline does, but keeps the
five landmarks (eyes, nose, mouth corners) that the stored detections do not contain. Each tile
appears as soon as it is processed:

  * left   the target person's box with the selected face box (red) and landmarks
           (eyes green, nose yellow, mouth magenta);
  * right  a zoom on the detected face;
  * border red = your audit verdict says the assignment is WRONG, green = right.

Five geometry checks are computed from the landmarks (all must hold for a plausible, roughly upright
face): inside (landmarks lie in the face box), order (eyes above nose above mouth, measured along the
head's own axis), eyes (eye distance is 20-80 % of the box width), mouth (mouth width is 0.4-1.4 x the
eye distance), roll (eye line within 60 degrees of horizontal, left/right eyes not swapped).

"Reject if failed checks >= N" (top right) decides which tiles the check would throw out of the subset.
The summary panel shows live how many audit-WRONG tiles it catches and how many audit-RIGHT faces it
would lose, and the resulting error rate. Use the filters to look only at the tiles you care about.

Needs numpy, pandas, pyarrow and opencv-python-headless (pip install opencv-python-headless).
tkinter ships with the standard Windows Python. Results are saved to cache/audit/face_validity_check.csv.
"""

from __future__ import annotations

import argparse
import base64
import queue
import sys
import threading
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

try:
    import numpy as np
    import pandas as pd
except ImportError as exc:  # pragma: no cover
    raise SystemExit(f"{exc}. Install with: python -m pip install numpy pandas pyarrow")
try:
    import cv2
except ImportError:  # pragma: no cover
    raise SystemExit("OpenCV is missing. Install with: python -m pip install opencv-python-headless")
try:
    import tkinter as tk
    from tkinter import messagebox, ttk
except ImportError:  # pragma: no cover
    raise SystemExit("tkinter is missing (re-run the Python installer and tick 'tcl/tk and IDLE').")

from ctxemo import paths  # noqa: E402
from ctxemo.data.crops import clip_bbox, crop_with_padding, expand_bbox, point_in_box  # noqa: E402
from ctxemo.io_table import read_table  # noqa: E402

DEFAULT_MODEL = r"C:\data\models\face_detection_yunet_2023mar.onnx"
FALLBACK_IMAGES_ROOT = Path(r"C:\data\emotic")
CHECKS = ("inside", "order", "eyes", "mouth", "roll")
CTX_PX, ZOOM_PX, GAP = 170, 130, 6
LM_COLORS = [(0, 255, 0), (0, 255, 0), (0, 255, 255), (255, 0, 255), (255, 0, 255)]  # BGR: eyes, nose, mouth
COLS = 4


# ----------------------------------------------------------------------------- geometry and detection
def geometry_checks(face: np.ndarray) -> dict[str, bool]:
    """face = YuNet row mapped to image coordinates: x, y, w, h, 5 x (landmark x, y), score."""
    x, y, w, h = (float(v) for v in face[:4])
    lm = np.asarray(face[4:14], dtype=float).reshape(5, 2)  # right eye, left eye, nose, right mouth, left mouth (viewer's left first)
    re, le, nose, rm, lmo = lm
    eye_vec = le - re
    eye_d = float(np.hypot(*eye_vec))
    mouth_w = float(np.hypot(*(lmo - rm)))
    inside = bool(np.all((lm[:, 0] >= x - 0.1 * w) & (lm[:, 0] <= x + w * 1.1) & (lm[:, 1] >= y - 0.1 * h) & (lm[:, 1] <= y + h * 1.1)))
    if eye_d <= 1e-6:
        return {"inside": inside, "order": False, "eyes": False, "mouth": False, "roll": False}
    u = eye_vec / eye_d  # along the eye line
    v = np.array([-u[1], u[0]])  # "down" in the head's own frame
    ey, ny, my = ((re + le) / 2) @ v, nose @ v, ((rm + lmo) / 2) @ v
    angle = float(np.degrees(np.arctan2(eye_vec[1], eye_vec[0])))
    return {
        "inside": inside,
        "order": bool(ey < ny < my),
        "eyes": bool(0.2 <= eye_d / max(w, 1e-6) <= 0.8),
        "mouth": bool(0.4 <= mouth_w / eye_d <= 1.4),
        "roll": bool(eye_vec[0] > 0 and abs(angle) <= 60.0),
    }


def detect_target_face(det, image_bgr: np.ndarray, target, margin: float):
    """Same selection as ctxemo.preprocessing.face.detect_faces_in_target, but keeps the landmarks.
    Returns the best row (x, y, w, h, 10 landmark values, score) in image coordinates, or None."""
    crop, (ox, oy) = crop_with_padding(image_bgr, expand_bbox(target, margin))
    if min(crop.shape[:2]) < 8:
        return None
    det.setInputSize((crop.shape[1], crop.shape[0]))
    _, faces = det.detect(np.ascontiguousarray(crop))
    if faces is None or len(faces) == 0:
        return None
    kept = []
    for f in np.asarray(faces, dtype=float):
        f = f.copy()
        f[0] += ox
        f[1] += oy
        f[4:14:2] += ox
        f[5:14:2] += oy
        if point_in_box((f[0] + f[2] / 2, f[1] + f[3] / 2), target):
            kept.append(f)
    if not kept:
        return None
    kept.sort(key=lambda f: (-f[14], -min(f[2], f[3])))
    return kept[0]


# ----------------------------------------------------------------------------- tile rendering
def make_view(image: np.ndarray, region, face, max_px: int, draw_box: bool = True) -> np.ndarray:
    crop, (ox, oy) = crop_with_padding(image, region)
    s = max_px / max(crop.shape[:2])
    size = (max(1, round(crop.shape[1] * s)), max(1, round(crop.shape[0] * s)))
    view = cv2.resize(np.ascontiguousarray(crop), size, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    if face is not None:
        def pt(px, py):
            return int(round((px - ox) * s)), int(round((py - oy) * s))
        if draw_box:
            cv2.rectangle(view, pt(face[0], face[1]), pt(face[0] + face[2], face[1] + face[3]), (0, 0, 255), 1)
        for i, color in enumerate(LM_COLORS):
            cv2.circle(view, pt(face[4 + 2 * i], face[5 + 2 * i]), 2, color, -1)
    return view


def render_tile(image: np.ndarray, target, margin: float, face) -> str:
    ctx = make_view(image, expand_bbox(target, margin), face, CTX_PX)
    canvas = np.full((CTX_PX, CTX_PX + GAP + ZOOM_PX, 3), 255, np.uint8)
    canvas[: ctx.shape[0], : ctx.shape[1]] = ctx
    if face is not None:
        zoom = make_view(image, expand_bbox((face[0], face[1], face[0] + face[2], face[1] + face[3]), 0.4), face, ZOOM_PX, draw_box=False)
        canvas[: zoom.shape[0], CTX_PX + GAP : CTX_PX + GAP + zoom.shape[1]] = zoom
    else:
        cv2.putText(canvas, "no face", (CTX_PX + GAP + 30, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 200), 1, cv2.LINE_AA)
    return base64.b64encode(cv2.imencode(".png", canvas)[1].tobytes()).decode("ascii")


# ----------------------------------------------------------------------------- jobs and worker
def build_jobs(args) -> list[dict]:
    audit = pd.read_csv(args.audit)
    if (~audit["correct"].isin(["y", "n"])).any():
        raise SystemExit(f"{args.audit} has tiles without a y/n verdict")
    audit = audit[audit["assigned"].isin(args.subsets)].copy()
    ann = read_table(args.annotations)[["sample_id", "folder", "filename", "x1", "y1", "x2", "y2"]]
    merged = audit.merge(ann, on="sample_id", how="left")
    if merged["x1"].isna().any():
        raise SystemExit("some audit tiles are not in the annotation table (wrong --annotations file?)")
    merged["rank"] = merged["assigned"].map({s: i for i, s in enumerate(args.subsets)})
    merged = merged.sort_values(["rank", "tile"], kind="stable")
    root = Path(args.images_root)
    first = merged.iloc[0]
    if not (root / first["folder"] / first["filename"]).is_file() and (FALLBACK_IMAGES_ROOT / first["folder"] / first["filename"]).is_file():
        print(f"images not found under {root}; using {FALLBACK_IMAGES_ROOT}")
        root = FALLBACK_IMAGES_ROOT
    jobs = []
    for r in merged.itertuples(index=False):
        jobs.append({
            "tile": r.tile, "subset": r.assigned, "sample_id": r.sample_id, "wrong": r.correct == "n",
            "note": "" if pd.isna(r.note) else str(r.note), "audit_score": r.face_score, "audit_side": r.face_short_side,
            "path": root / r.folder / r.filename, "box": (r.x1, r.y1, r.x2, r.y2),
        })
    missing = [j["path"] for j in jobs if not j["path"].is_file()]
    if missing:
        raise SystemExit(f"{len(missing)} images not found, e.g. {missing[0]}\nPass the folder holding ade20k/, mscoco/, ... with --images-root")
    return jobs


def worker(jobs, args, q: queue.Queue, stop: threading.Event) -> None:
    try:
        det = cv2.FaceDetectorYN.create(str(args.model), "", (320, 320), 0.3, 0.3, 50)  # as ctxemo YuNetFaceDetector
        for job in jobs:
            if stop.is_set():
                break
            image = cv2.imread(str(job["path"]))
            if image is None:
                raise FileNotFoundError(job["path"])
            target = clip_bbox(job["box"], *image.shape[:2])
            face = detect_target_face(det, image, target, args.margin)
            checks = geometry_checks(face) if face is not None else {}
            res = {k: v for k, v in job.items() if k not in ("path", "box")}
            res.update({
                "found": face is not None,
                "score": float(face[14]) if face is not None else np.nan,
                "side": float(min(face[2], face[3])) if face is not None else np.nan,
                "checks": checks,
                "failed": [c for c in CHECKS if checks and not checks[c]],
                "png": render_tile(image, target, args.margin, face),
            })
            q.put(("tile", res))
        q.put(("done", stop.is_set()))
    except Exception as exc:  # shown in the window
        q.put(("error", f"{type(exc).__name__}: {exc}"))


# ----------------------------------------------------------------------------- summary
def rejected(r: dict, min_fail: int) -> bool:
    return (not r["found"]) or len(r["failed"]) >= min_fail


def summarize(results: list[dict], min_fail: int) -> str:
    if not results:
        return "waiting for the first tile ..."
    out = [f"Rule: reject a detection if >= {min_fail} of 5 geometry checks fail (or no face is re-detected).",
           "Tiles the rule rejects would leave the subset (F2 -> F3).", ""]
    out.append(f"{'subset':<7}{'tiles':>6}{'audit wrong':>13}{'audit right':>13}   {'rejected wrong':>16}{'rejected right':>16}   {'error now':>10}{'error after':>12}")
    for s in dict.fromkeys(r["subset"] for r in results):
        rs = [r for r in results if r["subset"] == s]
        n, wrong = len(rs), sum(r["wrong"] for r in rs)
        right = n - wrong
        rw = sum(r["wrong"] and rejected(r, min_fail) for r in rs)
        rr = sum((not r["wrong"]) and rejected(r, min_fail) for r in rs)
        left = n - rw - rr
        after = f"{100 * (wrong - rw) / left:.1f}%" if left else "-"
        out.append(f"{s:<7}{n:>6}{wrong:>13}{right:>13}   {f'{rw} ({100 * rw / max(wrong, 1):.0f}%)':>16}{f'{rr} ({100 * rr / max(right, 1):.0f}%)':>16}   {100 * wrong / n:>9.1f}%{after:>12}")
    out += ["", "Which check does the work? (share of re-detected tiles that FAIL the check)", f"{'subset':<7}{'check':<8}{'among audit-wrong':>19}{'among audit-right':>19}"]
    for s in dict.fromkeys(r["subset"] for r in results):
        rs = [r for r in results if r["subset"] == s and r["found"]]
        for c in CHECKS:
            fw = [not r["checks"][c] for r in rs if r["wrong"]]
            fr = [not r["checks"][c] for r in rs if not r["wrong"]]
            out.append(f"{s:<7}{c:<8}{(f'{100 * np.mean(fw):.0f}% of {len(fw)}' if fw else '-'):>19}{(f'{100 * np.mean(fr):.0f}% of {len(fr)}' if fr else '-'):>19}")
    missed = [r["tile"] for r in results if not r["found"]]
    if missed:
        out += ["", f"{len(missed)} tiles: YuNet found no face on re-detection ({', '.join(missed[:6])}{' ...' if len(missed) > 6 else ''})"]
    mism = [r["tile"] for r in results if r["found"] and abs(r["score"] - r["audit_score"]) > 0.02]
    if mism:
        out += [f"WARNING: {len(mism)} tiles have a different score than in the audit sheet ({', '.join(mism[:6])}): detector or margin differs."]
    return "\n".join(out)


# ----------------------------------------------------------------------------- GUI
class App:
    FILTERS = ["all tiles", "audit WRONG", "audit right", "rejected by check", "kept by check"]

    def __init__(self, root: tk.Tk, jobs: list[dict], args) -> None:
        self.root, self.jobs, self.args = root, jobs, args
        self.q: queue.Queue = queue.Queue()
        self.stop = threading.Event()
        self.results: list[dict] = []
        self.tiles: list[dict] = []
        self.t0 = time.time()
        self.finished = False
        subsets = list(dict.fromkeys(j["subset"] for j in jobs))

        top = ttk.Frame(root, padding=(8, 6))
        top.pack(fill="x")
        self.bar = ttk.Progressbar(top, maximum=len(jobs), length=520)
        self.bar.grid(row=0, column=0, sticky="we")
        self.status = tk.StringVar(value="starting ...")
        ttk.Label(top, textvariable=self.status, width=62).grid(row=0, column=1, padx=8)
        self.stop_btn = ttk.Button(top, text="Stop", command=self.on_stop)
        self.stop_btn.grid(row=0, column=2)

        ctl = ttk.Frame(root, padding=(8, 0))
        ctl.pack(fill="x")
        ttk.Label(ctl, text="Show:").pack(side="left")
        self.filter = tk.StringVar(value=self.FILTERS[0])
        ttk.Combobox(ctl, textvariable=self.filter, values=self.FILTERS, state="readonly", width=18).pack(side="left", padx=4)
        self.subset = tk.StringVar(value="all subsets")
        ttk.Combobox(ctl, textvariable=self.subset, values=["all subsets"] + subsets, state="readonly", width=12).pack(side="left", padx=4)
        ttk.Label(ctl, text="   Reject if failed checks >=").pack(side="left")
        self.min_fail = tk.StringVar(value="1")
        sp = tk.Spinbox(ctl, from_=1, to=5, width=3, textvariable=self.min_fail, command=self.refresh)
        sp.pack(side="left", padx=4)
        sp.bind("<Return>", lambda _e: self.refresh())
        sp.bind("<FocusOut>", lambda _e: self.refresh())
        self.follow = tk.BooleanVar(value=True)
        ttk.Checkbutton(ctl, text="follow newest tile", variable=self.follow).pack(side="left", padx=14)
        ttk.Label(ctl, text="border: red = audit says WRONG, green = audit says right", foreground="#555").pack(side="right")
        for var in (self.filter, self.subset):
            var.trace_add("write", lambda *_: self.relayout())

        self.summary = tk.Text(root, height=15, font=("Consolas", 9), background="#f6f6f6", relief="flat", padx=8, pady=4)
        self.summary.pack(side="bottom", fill="x")
        self.summary.configure(state="disabled")

        body = ttk.Frame(root)
        body.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(body, highlightthickness=0)
        scroll = ttk.Scrollbar(body, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.grid_frame = ttk.Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.grid_frame, anchor="nw")
        self.grid_frame.bind("<Configure>", lambda _e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-e.delta / 120), "units"))

        root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.thread = threading.Thread(target=worker, args=(jobs, args, self.q, self.stop), daemon=True)
        self.thread.start()
        root.after(40, self.poll)

    # -- helpers
    def min_fail_value(self) -> int:
        try:
            return max(1, min(5, int(self.min_fail.get())))
        except ValueError:
            return 1

    def tile_text(self, r: dict) -> str:
        head = f"{r['tile']}   audit: {'WRONG' if r['wrong'] else 'right'}   "
        if not r["found"]:
            return head + "\nNO FACE RE-DETECTED  ->  REJECT"
        verdict = "REJECT" if rejected(r, self.min_fail_value()) else "keep"
        failed = "all 5 checks ok" if not r["failed"] else "failed: " + ", ".join(r["failed"])
        text = f"{head}s={r['score']:.2f}  w={r['side']:.0f}px\n{failed}  ->  {verdict}"
        return text + (f"\nnote: {r['note'][:48]}" if r["note"] else "")

    def matches(self, r: dict) -> bool:
        f, s = self.filter.get(), self.subset.get()
        if s != "all subsets" and r["subset"] != s:
            return False
        rej = rejected(r, self.min_fail_value())
        return {"all tiles": True, "audit WRONG": r["wrong"], "audit right": not r["wrong"],
                "rejected by check": rej, "kept by check": not rej}[f]

    def relayout(self) -> None:
        k = 0
        for t in self.tiles:
            if self.matches(t["res"]):
                t["frame"].grid(row=k // COLS, column=k % COLS, padx=3, pady=3, sticky="n")
                k += 1
            else:
                t["frame"].grid_forget()

    def refresh(self) -> None:
        for t in self.tiles:
            t["label"].configure(text=self.tile_text(t["res"]))
        self.relayout()
        self.write_summary()

    def write_summary(self) -> None:
        self.summary.configure(state="normal")
        self.summary.delete("1.0", "end")
        self.summary.insert("1.0", summarize(self.results, self.min_fail_value()))
        self.summary.configure(state="disabled")

    # -- event loop
    def add_tile(self, r: dict) -> None:
        self.results.append(r)
        img = tk.PhotoImage(data=r["png"])
        frame = tk.Frame(self.grid_frame, background="#d33" if r["wrong"] else "#2a2", padx=3, pady=3)
        inner = tk.Frame(frame, background="white")
        inner.pack()
        tk.Label(inner, image=img, background="white").pack()
        label = tk.Label(inner, text=self.tile_text(r), justify="left", anchor="w", background="white", font=("Segoe UI", 8), wraplength=CTX_PX + GAP + ZOOM_PX)
        label.pack(fill="x")
        self.tiles.append({"res": r, "frame": frame, "label": label, "img": img})
        if self.matches(r):
            self.relayout()
            if self.follow.get():
                self.canvas.update_idletasks()
                self.canvas.yview_moveto(1.0)

    def poll(self) -> None:
        for _ in range(6):
            try:
                kind, payload = self.q.get_nowait()
            except queue.Empty:
                break
            if kind == "tile":
                self.add_tile(payload)
            elif kind == "error":
                self.finish(f"ERROR: {payload}")
                messagebox.showerror("Face validity check", payload)
                return
            elif kind == "done":
                self.finish("stopped" if payload else "finished")
                return
        done, total = len(self.results), len(self.jobs)
        self.bar["value"] = done
        elapsed = time.time() - self.t0
        eta = elapsed * (total - done) / done if done else 0
        self.status.set(f"{100 * done / total:5.1f}%   {done}/{total} tiles   {elapsed:4.0f}s elapsed, ETA {eta:3.0f}s")
        self.root.title(f"Face validity check - {100 * done / total:.0f}%")
        self.write_summary() if done % 5 == 0 or done == total else None
        self.root.after(40, self.poll)

    def finish(self, how: str) -> None:
        self.finished = True
        done, total = len(self.results), len(self.jobs)
        self.bar["value"] = done
        self.status.set(f"{how}: {100 * done / total:.0f}%  ({done}/{total} tiles) in {time.time() - self.t0:.0f}s")
        self.root.title(f"Face validity check - {how}")
        self.stop_btn.configure(state="disabled")
        self.write_summary()
        self.save()

    def save(self) -> None:
        rows = [{"tile": r["tile"], "subset": r["subset"], "audit_wrong": r["wrong"], "found": r["found"], "score": r["score"],
                 "audit_score": r["audit_score"], "short_side": r["side"], **{f"ok_{c}": r["checks"].get(c) for c in CHECKS},
                 "n_failed": len(r["failed"]), "failed": ";".join(r["failed"]), "note": r["note"]} for r in self.results]
        out = Path(self.args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows).to_csv(out, index=False)
        print(f"saved {out}")

    def on_stop(self) -> None:
        self.stop.set()
        self.stop_btn.configure(state="disabled")

    def on_close(self) -> None:
        self.stop.set()
        self.root.destroy()


def parse_args(argv=None):
    cache = paths.cache_root()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--subsets", nargs="+", default=["F2", "F1"], choices=["F1", "F2", "F3"], help="audited subsets to process, in this order")
    ap.add_argument("--audit", default=str(cache / "audit" / "audit_val.csv"))
    ap.add_argument("--annotations", default=str(cache / "emotic_annotations.parquet"))
    ap.add_argument("--images-root", default=str(paths.emotic_root()))
    ap.add_argument("--model", default=DEFAULT_MODEL, help="YuNet ONNX file")
    ap.add_argument("--margin", type=float, default=0.10)
    ap.add_argument("--out", default=str(cache / "audit" / "face_validity_check.csv"))
    return ap.parse_args(argv)


def main(argv=None) -> None:
    args = parse_args(argv)
    if not Path(args.model).is_file():
        raise SystemExit(f"YuNet model not found: {args.model} (pass --model)")
    if not hasattr(cv2, "FaceDetectorYN"):
        raise SystemExit("this OpenCV build has no FaceDetectorYN (need opencv-python-headless >= 4.5.4)")
    jobs = build_jobs(args)
    root = tk.Tk()
    root.title("Face validity check")
    root.geometry("1320x940")
    App(root, jobs, args)
    root.mainloop()


if __name__ == "__main__":
    main()
