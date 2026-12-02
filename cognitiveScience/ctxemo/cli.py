"""Command line entry point:  python -m ctxemo <command> ...

    inspect-mat        print the structure of Annotations.mat (use this first on the real data)
    build-annotations  Annotations.mat (or CSVs) -> normalised annotations table
    audit              write data_audit.md
    build-val-matched  3-annotator matched labels + disagreement scores (val_matched.parquet) and shared train/val images
    audit-sheets       contact sheets for the manual audit of the F1/F2/F3 face subsets
    detect-faces       run the face detector on every target (stores raw scores)
    assign-subsets     F1/F2/F3 assignment from stored detections (instant, tunable)
    detect-pose        run a pose backend on every target
    caption-sample     pick the ~100-image val sample for the VLM caption pilot
    caption-run        caption a sample with a VLM (GPU, run on Colab); resumable
    caption-report     leakage rates (emotion lexicon) and the manual-audit sheet for a caption file
    probe-build        lint the written caption pairs and build probe_set.jsonl (draft until frozen)
    probe-agreement    agreement between the first writer's expectations and the second writer's blind sheet
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from ctxemo import paths
from ctxemo.data.annotations import (
    load_csv_annotations,
    load_mat_annotations,
    read_annotations,
    inspect_mat,
    validate_annotations,
    write_annotations,
)
from ctxemo.data.dataset import EmoticDataset
from ctxemo.io_table import read_table, write_table


def _default_ann() -> Path:
    return paths.cache_root() / "emotic_annotations.parquet"


def cmd_inspect_mat(a) -> None:
    print(inspect_mat(a.mat, max_depth=a.depth))


def cmd_build_annotations(a) -> None:
    if a.mat:
        df = load_mat_annotations(a.mat)
    else:
        import pandas as pd

        frames = [load_csv_annotations(Path(a.csv_dir) / f"{s}.csv", s) for s in ("train", "val", "test") if (Path(a.csv_dir) / f"{s}.csv").is_file()]
        if not frames:
            raise SystemExit(f"No train.csv/val.csv/test.csv in {a.csv_dir}")
        df = pd.concat(frames, ignore_index=True)
    issues = validate_annotations(df)
    out = write_annotations(df, a.out)
    print(f"wrote {len(df)} persons / {df['image_id'].nunique()} images -> {out}")
    for issue in issues:
        print("  WARNING:", issue)


def cmd_audit(a) -> None:
    from ctxemo.audit import build_audit

    df = read_annotations(a.annotations)
    text = build_audit(df, a.images_root, a.sample_images)
    Path(a.out).write_text(text, encoding="utf-8")
    print(f"wrote {a.out}")


def cmd_audit_sheets(a) -> None:
    from ctxemo.audit_sheets import build_sheets
    from ctxemo.preprocessing.subsets import FaceSubsetParams

    table = build_sheets(
        read_annotations(a.annotations),
        read_table(a.faces),
        a.images_root,
        a.out_dir,
        FaceSubsetParams(tau_hi=a.tau_hi, tau_lo=a.tau_lo, s_clear=a.s_clear),
        split=a.split,
        n_per_subset=a.n,
        seed=a.seed,
    )
    print(table.groupby("assigned").size().to_string())
    print(f"wrote sheets and audit_{a.split}.csv -> {a.out_dir}")


def cmd_build_val_matched(a) -> None:
    from ctxemo.data.matched import build_matched, shared_images

    df = read_annotations(a.annotations)
    out = build_matched(df, k=a.k, seed=a.seed)
    write_table(out, a.out)
    print(f"wrote {len(out)} rows (k={a.k}, seed={a.seed}) -> {a.out}")
    shared = shared_images(df)
    Path(a.shared_out).write_text("\n".join(shared) + "\n", encoding="utf-8")
    print(f"wrote {len(shared)} train&val shared images -> {a.shared_out}")


def cmd_detect_faces(a) -> None:
    from ctxemo.preprocessing.face import YuNetFaceDetector, run_face_detection

    ds = EmoticDataset(a.annotations, a.images_root, split=a.split)
    detector = YuNetFaceDetector(a.model, score_threshold=a.threshold)
    df = run_face_detection(ds, detector, margin=a.margin, limit=a.limit)
    write_table(df, a.out)
    print(f"wrote {len(df)} rows -> {a.out} (detector {detector.name}, margin {a.margin})")


def cmd_assign_subsets(a) -> None:
    from ctxemo.preprocessing.subsets import FaceSubsetParams, add_face_subsets, subset_proportions

    params = FaceSubsetParams(tau_hi=a.tau_hi, tau_lo=a.tau_lo, s_clear=a.s_clear)
    out = add_face_subsets(read_table(a.faces), params)
    write_table(out, a.out)
    print(subset_proportions(out).to_string())


def cmd_detect_pose(a) -> None:
    from ctxemo.preprocessing.pose import MediaPipePoseEstimator, NullPoseEstimator, run_pose

    ds = EmoticDataset(a.annotations, a.images_root, split=a.split)
    est = MediaPipePoseEstimator() if a.backend == "mediapipe" else NullPoseEstimator()
    ids, kps = run_pose(ds, est, limit=a.limit)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(a.out, sample_ids=np.asarray(ids), keypoints=kps)
    print(f"wrote {len(ids)} poses {kps.shape} -> {a.out}")


def cmd_caption_sample(a) -> None:
    from ctxemo.captioning.pilot import select_pilot_sample

    sample = select_pilot_sample(read_annotations(a.annotations), split=a.split, n=a.n, seed=a.seed)
    write_table(sample, a.out)
    print(f"wrote {len(sample)} persons from {a.split} (seed {a.seed}) -> {a.out}")


def cmd_caption_run(a) -> None:
    from ctxemo.captioning.prompt import prompt_hash
    from ctxemo.captioning.run import run_captioning
    from ctxemo.captioning.vlm import QwenVLCaptioner
    from ctxemo.data.dataset import ImageResolver, load_image_rgb

    sample = read_table(a.sample)
    if a.limit:
        sample = sample.iloc[: a.limit]
    resolver = ImageResolver(a.images_root)
    h = prompt_hash(a.model)
    out = a.out or str(paths.cache_root() / "captions" / f"pilot_{a.model.split('/')[-1]}_{h}.jsonl")
    n = run_captioning(sample, lambda folder, name: load_image_rgb(resolver.resolve(folder, name)),
                       QwenVLCaptioner(a.model), out, a.model, h, variants=tuple(a.variants))
    print(f"wrote {n} captions -> {out} (setup hash {h})")


def cmd_caption_report(a) -> None:
    import pandas as pd

    from ctxemo.captioning.lexicon import EmotionLexicon, load_nrc_emolex
    from ctxemo.captioning.pilot import audit_sheet, leakage_report, read_captions

    caps = read_captions(a.captions)
    core = EmotionLexicon()
    strict = EmotionLexicon(extra_words=load_nrc_emolex(a.nrc)) if a.nrc else None
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(leakage_report(caps, core, strict).round(3).to_string(index=False))
    if a.audit_out:
        write_table(audit_sheet(caps, n=a.n, seed=a.seed), a.audit_out)
        print(f"wrote manual-audit sheet ({min(a.n, int((caps['variant'] == 'target').sum()))} captions) -> {a.audit_out}")


def cmd_probe_build(a) -> None:
    from ctxemo.captioning.lexicon import EmotionLexicon
    from ctxemo.probes.build import (build_items, lint_pairs, pool_images, read_pairs, second_writer_sheet,
                                     select_targets, write_items)

    d = Path(a.pairs_dir)
    main_p, ctrl_p = read_pairs(d / "pairs_main.tsv"), read_pairs(d / "pairs_control.tsv")
    lex = EmotionLexicon()
    problems = lint_pairs(main_p, lex) + lint_pairs(ctrl_p, lex, controls=True)
    if problems:
        raise SystemExit("caption pairs fail the lint:\n  " + "\n  ".join(problems))
    cache = paths.cache_root()
    matched, subsets = read_table(cache / "val_matched.parquet"), read_table(cache / "subsets_val.parquet")
    main_t, ctrl_t = select_targets(matched, subsets, 2 * len(main_p), len(ctrl_p), pool_pct=a.pool_pct, seed=a.seed)
    items = build_items(main_p, ctrl_p, main_t, ctrl_t, seed=a.seed)
    digest = write_items(items, a.out)
    (d / "probe_images_val.txt").write_text("\n".join(pool_images(matched, a.pool_pct)) + "\n", encoding="utf-8")
    write_table(second_writer_sheet(main_p, seed=a.seed), d / "second_writer_sheet.csv")
    counts = main_t["face_subset"].value_counts().to_dict()
    print(f"{len(items)} items ({len(main_t)} main targets {counts}, {len(ctrl_t)} controls) -> {a.out}")
    print(f"sha256 {digest}  (DRAFT, not frozen)")


def cmd_probe_agreement(a) -> None:
    from ctxemo.probes.build import read_pairs, writer_agreement

    print(writer_agreement(read_table(a.sheet), read_pairs(a.pairs)))


def cmd_create_subset(a) -> None:
    from ctxemo.data.subset_split import sample_representative_subset

    df = read_annotations(a.annotations)
    ratios = tuple(a.ratios)
    subset_df = sample_representative_subset(df, target_samples=a.n, ratios=ratios, seed=a.seed)
    write_table(subset_df, a.out)

    counts = subset_df["split"].value_counts().to_dict()
    print(f"Created subset of {len(subset_df)} samples ({counts}) -> {a.out}")

    if a.manifest_out:
        manifest = subset_df[["sample_id", "image_id", "folder", "filename", "img_h", "img_w", "x1", "y1", "x2", "y2"]]
        write_table(manifest, a.manifest_out)
        print(f"Wrote caption manifest ({len(manifest)} persons) -> {a.manifest_out}")


def cmd_train(a) -> None:
    import torch
    from torch.utils.data import DataLoader

    from ctxemo.models import (
        CrossAttentionFusionModel,
        FaceOnlyModel,
        FeatureDataset,
        GatedFusionModel,
        LateFusionModel,
        train_model,
    )

    print(f"Loading features from {a.features}...")
    train_ds = FeatureDataset(a.features, split="train")
    val_ds = FeatureDataset(a.features, split="val")
    print(f"Train samples: {len(train_ds)}, Val samples: {len(val_ds)}")

    train_loader = DataLoader(train_ds, batch_size=a.batch_size, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=a.batch_size, shuffle=False)

    if a.model == "face_only":
        model = FaceOnlyModel(face_dim=768, hidden_dim=a.hidden_dim)
    elif a.model == "late_fusion":
        model = LateFusionModel(face_dim=768, text_dim=768, scene_dim=512, shared_dim=a.hidden_dim)
    elif a.model == "cross_attn":
        model = CrossAttentionFusionModel(face_dim=768, text_dim=768, scene_dim=512, shared_dim=a.hidden_dim, n_heads=4)
    elif a.model == "gated":
        model = GatedFusionModel(face_dim=768, text_dim=768, scene_dim=512, shared_dim=a.hidden_dim)
    else:
        raise ValueError(f"Unknown model variant: {a.model}")

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Training {a.model} for {a.epochs} epochs on {dev}...")
    _, res = train_model(
        model,
        train_loader,
        val_loader,
        epochs=a.epochs,
        lr=a.lr,
        device=dev,
        save_path=a.out,
    )
    print(f"Training complete! Best Val mAP: {res['best_val_map']:.4f}, Val CCC: {res['best_metrics']['vad_ccc']:.4f}")
    if a.out:
        print(f"Saved best checkpoint -> {a.out}")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="ctxemo", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("inspect-mat")
    s.add_argument("--mat", required=True)
    s.add_argument("--depth", type=int, default=4)
    s.set_defaults(func=cmd_inspect_mat)

    s = sub.add_parser("build-annotations")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--mat")
    g.add_argument("--csv-dir", help="folder with train.csv / val.csv / test.csv")
    s.add_argument("--out", default=str(_default_ann()))
    s.set_defaults(func=cmd_build_annotations)

    s = sub.add_parser("audit")
    s.add_argument("--annotations", default=str(_default_ann()))
    s.add_argument("--images-root", default=str(paths.emotic_root()))
    s.add_argument("--out", default="data_audit.md")
    s.add_argument("--sample-images", type=int, default=300)
    s.set_defaults(func=cmd_audit)

    s = sub.add_parser("audit-sheets")
    s.add_argument("--annotations", default=str(_default_ann()))
    s.add_argument("--images-root", default=str(paths.emotic_root()))
    s.add_argument("--faces", required=True)
    s.add_argument("--split", default="val", choices=["train", "val", "test"])
    s.add_argument("--tau-hi", type=float, default=0.88)
    s.add_argument("--tau-lo", type=float, default=0.5)
    s.add_argument("--s-clear", type=float, default=32.0)
    s.add_argument("--n", type=int, default=100, help="persons per subset")
    s.add_argument("--seed", type=int, default=0)
    s.add_argument("--out-dir", default=str(paths.cache_root() / "audit"))
    s.set_defaults(func=cmd_audit_sheets)

    s = sub.add_parser("build-val-matched")
    s.add_argument("--annotations", default=str(_default_ann()))
    s.add_argument("--k", type=int, default=3)
    s.add_argument("--seed", type=int, default=0)
    s.add_argument("--out", default=str(paths.cache_root() / "val_matched.parquet"))
    s.add_argument("--shared-out", default=str(paths.cache_root() / "train_val_shared_images.txt"))
    s.set_defaults(func=cmd_build_val_matched)

    s = sub.add_parser("detect-faces")
    s.add_argument("--annotations", default=str(_default_ann()))
    s.add_argument("--images-root", default=str(paths.emotic_root()))
    s.add_argument("--split", required=True, choices=["train", "val", "test"])
    s.add_argument("--model", required=True, help="YuNet ONNX file")
    s.add_argument("--threshold", type=float, default=0.3, help="detector score threshold (keep low; subset thresholds applied later)")
    s.add_argument("--margin", type=float, default=0.10)
    s.add_argument("--limit", type=int)
    s.add_argument("--out", required=True)
    s.set_defaults(func=cmd_detect_faces)

    s = sub.add_parser("assign-subsets")
    s.add_argument("--faces", required=True)
    s.add_argument("--tau-hi", type=float, default=0.88)
    s.add_argument("--tau-lo", type=float, default=0.5)
    s.add_argument("--s-clear", type=float, default=32.0)
    s.add_argument("--out", required=True)
    s.set_defaults(func=cmd_assign_subsets)

    s = sub.add_parser("detect-pose")
    s.add_argument("--annotations", default=str(_default_ann()))
    s.add_argument("--images-root", default=str(paths.emotic_root()))
    s.add_argument("--split", required=True, choices=["train", "val", "test"])
    s.add_argument("--backend", choices=["mediapipe", "null"], default="mediapipe")
    s.add_argument("--limit", type=int)
    s.add_argument("--out", required=True)
    s.set_defaults(func=cmd_detect_pose)

    s = sub.add_parser("caption-sample")
    s.add_argument("--annotations", default=str(_default_ann()))
    s.add_argument("--split", default="val", choices=["train", "val", "test"])
    s.add_argument("--n", type=int, default=100)
    s.add_argument("--seed", type=int, default=0)
    s.add_argument("--out", default=str(paths.cache_root() / "captions" / "pilot_val_100.csv"))
    s.set_defaults(func=cmd_caption_sample)

    s = sub.add_parser("caption-run")
    s.add_argument("--sample", default=str(paths.cache_root() / "captions" / "pilot_val_100.csv"))
    s.add_argument("--images-root", default=str(paths.emotic_root()))
    s.add_argument("--model", default="Qwen/Qwen2-VL-2B-Instruct")
    s.add_argument("--variants", nargs="+", default=["target"], choices=["target", "person_blind"])
    s.add_argument("--limit", type=int)
    s.add_argument("--out")
    s.set_defaults(func=cmd_caption_run)

    s = sub.add_parser("caption-report")
    s.add_argument("--captions", required=True)
    s.add_argument("--nrc", help="NRC-Emotion-Lexicon-Wordlevel-v0.92.txt (optional, stricter second rate)")
    s.add_argument("--audit-out", help="write the manual-audit sheet (csv) here")
    s.add_argument("--n", type=int, default=100)
    s.add_argument("--seed", type=int, default=0)
    s.set_defaults(func=cmd_caption_report)

    s = sub.add_parser("probe-build")
    s.add_argument("--pairs-dir", default=str(paths.REPO_ROOT / "probes"))
    s.add_argument("--out", default=str(paths.REPO_ROOT / "probes" / "probe_set.jsonl"))
    s.add_argument("--pool-pct", type=int, default=30, help="share of val images held out as the probe pool")
    s.add_argument("--seed", type=int, default=0)
    s.set_defaults(func=cmd_probe_build)

    s = sub.add_parser("probe-agreement")
    s.add_argument("--sheet", required=True, help="second_writer_sheet.csv with the second_writer column filled in")
    s.add_argument("--pairs", default=str(paths.REPO_ROOT / "probes" / "pairs_main.tsv"))
    s.set_defaults(func=cmd_probe_agreement)

    s = sub.add_parser("create-subset")
    s.add_argument("--annotations", default=str(_default_ann()))
    s.add_argument("--n", type=int, default=4000, help="target number of samples")
    s.add_argument("--ratios", type=float, nargs=3, default=[0.70, 0.15, 0.15], help="train val test ratios")
    s.add_argument("--seed", type=int, default=42)
    s.add_argument("--out", default=str(paths.cache_root() / "emotic_subset_4k.parquet"))
    s.add_argument("--manifest-out", help="optional output path for caption manifest CSV")
    s.set_defaults(func=cmd_create_subset)

    s = sub.add_parser("train")
    s.add_argument("--features", default=str(paths.cache_root() / "features_4k.npz"))
    s.add_argument("--model", choices=["face_only", "late_fusion", "cross_attn", "gated"], default="cross_attn")
    s.add_argument("--epochs", type=int, default=15)
    s.add_argument("--batch-size", type=int, default=32)
    s.add_argument("--lr", type=float, default=1e-3)
    s.add_argument("--hidden-dim", type=int, default=256)
    s.add_argument("--out", default="artifacts/best_model.pt")
    s.set_defaults(func=cmd_train)

    args = p.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
