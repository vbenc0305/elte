import json

import pytest

from app.services import generators as gen
from app.services.questions import grade, public_view, reference_submission, answer_display

SEEDS = range(1, 9)


def _cases():
    for key, g in gen.GENERATORS.items():
        for d in g.difficulties:
            yield key, d


@pytest.mark.parametrize("key,difficulty", list(_cases()))
def test_generator_produces_gradable_questions(key, difficulty):
    for seed in SEEDS:
        q = gen.generate(key, difficulty, seed)
        json.dumps(q)  # must be serialisable for snapshots
        view = public_view(q)
        assert "answer" not in view and "explanation" not in view
        assert q["difficulty"] in ("beginner", "intermediate", "advanced")
        assert q["prompt"].strip()
        g = grade(q, reference_submission(q))
        assert g.correct and g.score == pytest.approx(1.0), (key, seed, q["prompt"], g)
        assert answer_display(q)
        # determinism: same seed, same question
        assert gen.generate(key, difficulty, seed)["fingerprint"] == q["fingerprint"]


def test_wrong_answers_are_rejected():
    for key, g in gen.GENERATORS.items():
        q = gen.generate(key, g.difficulties[0], 3)
        t = q["type"]
        if t == "numeric":
            assert not grade(q, {"text": "98765"}).correct
        elif t == "multiple_choice":
            wrong = (q["answer"]["index"] + 1) % len(q["choices"])
            assert not grade(q, {"index": wrong}).correct
        elif t == "true_false":
            assert not grade(q, {"value": not q["answer"]["value"], "justification": "some reasoning here"}).correct
        elif t == "number_list":
            assert not grade(q, {"text": "98765"}).correct
        elif t in ("matrix", "vector"):
            rows = len(q["answer"]["matrix"])
            cols = len(q["answer"]["matrix"][0])
            bad = [["0"] * cols for _ in range(rows)]
            assert not grade(q, {"matrix": bad}).correct
        elif t == "expression":
            assert not grade(q, {"text": "x^9+1"}).correct


def test_same_skill_gives_varied_questions():
    prompts = {gen.generate("det.3x3", "intermediate", s)["fingerprint"] for s in range(1, 30)}
    assert len(prompts) > 20


def test_every_topic_family_has_generators():
    for tag in ["det", "inverse", "rank", "indep", "span", "basis", "subspace", "linmap", "lincomb", "vspace",
                "eigen.char_poly", "eigen.eigenvalues", "eigen.eigenvector", "eigen.multiplicity", "eigen.diagonalizable",
                "basis.coordinates", "similar",
                "inner.def", "inner.angle", "inner.pythagoras", "inner.norm", "inner.contain", "inner.gram"]:
        assert gen.generators_for_tags([tag]), tag
        for diff in ("beginner", "intermediate", "advanced"):
            q = gen.generate_for_tags([tag], diff, seed=5)
            assert q is not None, (tag, diff)


def test_guided_exercises_have_five_stages():
    for fam in gen.GUIDED:
        for seed in range(1, 6):
            q = gen.generate_guided([fam], seed)
            assert q["type"] == "multi_step" and len(q["steps"]) == 5
            assert [s["meta"]["stage"] for s in q["steps"]][0] == "Understand the problem"
            assert grade(q, reference_submission(q)).correct
            assert len(public_view(q)["steps"]) == 5


def test_inner_product_topics_alternate_theory_and_guided_practice():
    """A chapter with inner product topics gets a guided practice lesson after every theory lesson."""
    from app.services import content_builder as cb
    for title, tag in [("Inner product spaces: definition and basic properties", "inner.def"),
                       ("Norm, angle and orthogonality", "inner.angle"),
                       ("The Pythagorean theorem", "inner.pythagoras"),
                       ("The induced norm and its properties", "inner.norm"),
                       ("The containment problem and the representation problem", "inner.contain"),
                       ("The Gram matrix and the Gaussian normal equations", "inner.gram")]:
        tags = cb.assign_tags("Lecture 8: Inner product spaces", title, [])
        assert tags and tags[0] == tag, (title, tags)
        assert gen.generate_guided(tags, 1) is not None, title


def test_instantiate_roundtrip():
    q = gen.generate("eigen.eigenvector", "intermediate", 11)
    q["meta"]["difficulty"] = "intermediate"
    again = gen.instantiate(q["meta"])
    assert again["fingerprint"] == q["fingerprint"]


def test_instantiate_roundtrip_guided_inner_product():
    q = gen.generate_guided(["inner.gram", "inner.def"], 7)
    assert q["meta"]["generator"] == "guided.inner.gram"
    assert gen.instantiate(q["meta"])["fingerprint"] == q["fingerprint"]


MIDTERM_LEAF_TAGS = ["pd.def", "pd.inner", "norm.p", "norm.expand", "norm.matrix", "metric.def", "metric.new", "metric.equiv",
                     "metric.cauchy", "gs.process", "gs.orth", "gs.qr", "spec.decomp", "svd.decomp", "svd.pinv", "svd.apply",
                     "svd.iter", "prob.space", "prob.cond", "prob.bayes"]


@pytest.mark.parametrize("tag", MIDTERM_LEAF_TAGS)
def test_midterm_topics_have_generators_at_every_difficulty(tag):
    assert len(gen.generators_for_tags([tag])) >= 3
    for difficulty in ("beginner", "intermediate", "advanced"):
        for seed in (1, 2, 3):
            q = gen.generate_for_tags([tag], difficulty, seed)
            assert q is not None, (tag, difficulty)
            assert grade(q, reference_submission(q)).correct


@pytest.mark.parametrize("title,tag", [
    ("Operator norms and matrix norms", "norm.matrix"),
    ("The Moore–Penrose pseudoinverse", "svd.pinv"),
    ("Law of total probability and Bayes' theorem", "prob.bayes"),
    ("Equivalent metrics", "metric.equiv"),
    ("Tests for positive definiteness", "pd.def"),
    ("The Gram–Schmidt process", "gs.process"),
    ("Spectral decomposition of symmetric matrices", "spec.decomp"),
])
def test_midterm_section_titles_get_their_tag(title, tag):
    from app.services import content_builder as cb
    assert cb.assign_tags("Chapter", title, [])[0] == tag
