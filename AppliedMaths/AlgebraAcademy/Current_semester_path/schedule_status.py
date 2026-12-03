"""Compare Vincent's completed chapters with the dated schedule in vincent-study-plan.md.

Usage:  python3 Current_semester_path/schedule_status.py [YYYY-MM-DD]   (default: today)

A chapter counts as done when its status is 'completed' for subject of user 'Vincent'.
Chapters are matched by a keyword in their title (the keyword must appear in the chapter title
when the chapter is imported; new chapters are titled accordingly).
"""
import sqlite3
import sys
from datetime import date
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "backend" / "data" / "algebra_academy.db"
EXAM = date(2026, 12, 18)

# (due date, chapter title keyword, label). Due = must be completed by the END of that day.
SCHEDULE = [
    (date(2026, 12, 3), "Lecture 7", "Lecture 7 similarity, eigenvalues, diagonalization"),
    (date(2026, 12, 3), "Lecture 8", "Lecture 8 inner product spaces"),
    (date(2026, 12, 4), "Lecture 9", "Lecture 9 orthogonality"),
    (date(2026, 12, 5), "B1", "B1 inner products and positive definite matrices"),
    (date(2026, 12, 6), "B2", "B2 norms and matrix norms"),
    (date(2026, 12, 7), "B3", "B3 metric spaces"),
    (date(2026, 12, 8), "Lecture 10", "Lecture 10 Gram-Schmidt, QR, spectral"),
    (date(2026, 12, 9), "Lecture 11a", "Lecture 11a SVD and pseudoinverse"),
    (date(2026, 12, 10), "Lecture 11b", "Lecture 11b SVD applications"),
    (date(2026, 12, 11), "P1", "P1 probability spaces, conditional probability, Bayes"),
]


def main() -> None:
    today = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.today()
    con = sqlite3.connect(DB)
    uid = con.execute("select id from users where username='Vincent'").fetchone()[0]
    rows = con.execute(
        "select c.title, c.status, c.completion_date from chapters c "
        "join subjects s on s.id=c.subject_id where s.user_id=?", (uid,)
    ).fetchall()

    def done(keyword: str):
        for title, status, completed in rows:
            if keyword in title and status == "completed":
                return completed[:10] if completed else "?"
        return None

    print(f"Date: {today}   days to exam: {(EXAM - today).days}\n")
    behind = []
    for due, keyword, label in SCHEDULE:
        d = done(keyword)
        if d:
            state = f"done {d}" + (" (late)" if d != "?" and date.fromisoformat(d) > due else "")
        elif due < today:
            state = "BEHIND"
            behind.append(label)
        elif due == today:
            state = "due today"
        else:
            state = "upcoming"
        print(f"{due}  {label:<58} {state}")
    print()
    print("STATUS: " + ("ON SCHEDULE" if not behind else f"BEHIND by {len(behind)} chapter(s): " + "; ".join(behind)))


if __name__ == "__main__":
    main()
