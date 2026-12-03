"""Import the remaining study-plan chapters into Vincent's 'current' track.

Usage:  python3 Current_semester_path/import_plan_chapters.py [--dry-run]

Run it with the backend virtualenv (it imports the app package). It only adds rows; chapters that were already imported
(same file hash) are skipped. Import order = chapter unlock order (week_number, order_index).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app import db as dbm  # noqa: E402
from app.config import Settings  # noqa: E402
from app.errors import AppError  # noqa: E402
from app.services import importer  # noqa: E402

DOCS = ROOT / "docs"
USER = "Vincent"
PLAN = [  # (file, week number)
    ("lecture_09_orthogonality.md", 9),
    ("lecture_B1_positive_definite_and_inner_products.md", 9),
    ("lecture_B2_normed_spaces_and_matrix_norms.md", 9),
    ("lecture_B3_metric_spaces.md", 9),
    ("lecture_10_gram_schmidt_qr_spectral.md", 10),
    ("lecture_11a_svd_pseudoinverse.md", 11),
    ("lecture_11b_svd_applications.md", 11),
    ("lecture_P1_probability_spaces.md", 12),
    ("lecture_M_cumulative_review.md", 13),
]


def main() -> None:
    dry = "--dry-run" in sys.argv
    settings = Settings()
    db = dbm.connect(settings.database_path)
    user = db.execute("SELECT id FROM users WHERE username = ?", (USER,)).fetchone()
    subject = db.execute("SELECT id FROM subjects WHERE user_id = ? ORDER BY id LIMIT 1", (user["id"],)).fetchone()
    for name, week in PLAN:
        path = DOCS / name
        title = path.read_text(encoding="utf-8").splitlines()[0]
        if dry:
            print(f"[dry] week {week}: {title}")
            continue
        try:
            res = importer.import_document(db, settings, user["id"], subject["id"], name, path.read_bytes(),
                                           split_mode="document", track="current", week_number=week)
        except AppError as exc:
            print(f"SKIP {name}: {exc}")
            continue
        db.commit()
        print(f"OK   {name}: {res}")


if __name__ == "__main__":
    main()
