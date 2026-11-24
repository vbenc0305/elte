import pytest

from app.services import mathcheck as mc
from app.services.questions import NeedsClarification, grade, make_question


def eq(a, b):
    return mc.expressions_equal(mc.parse_expression(a), mc.parse_expression(b))


def test_polynomial_equivalence():
    assert eq("(x + 1)^2", "x^2 + 2x + 1")
    assert eq("2x(x-3)", "2*x^2 - 6x")
    assert not eq("(x + 1)^2", "x^2 + 1")
    assert eq("(x^2-1)/(x-1)", "x+1")


def test_implicit_multiplication_and_unicode():
    assert eq("2x", "2*x")
    assert eq("x²", "x^2")
    assert eq("λ^2 - 3λ + 2", "(lam-1)(lam-2)")


def test_number_equivalence():
    half = mc.parse_expression("1/2")
    assert mc.numbers_equal(mc.parse_number("0.5"), half)
    assert mc.numbers_equal(mc.parse_number("2/4"), half)
    assert not mc.numbers_equal(mc.parse_number("0.51"), half)
    third = mc.parse_expression("1/3")
    assert mc.numbers_equal(mc.parse_number("0.333"), third)      # rounded to 3 decimals
    assert not mc.numbers_equal(mc.parse_number("0.3"), third)    # too coarse
    assert mc.numbers_equal(mc.parse_number("sqrt(2)/2"), mc.parse_expression("1/sqrt(2)"))


def test_matrix_parsing_and_equality():
    a = mc.parse_matrix("1 2\n3 4")
    b = mc.parse_matrix("[[1,2],[3,4]]")
    c = mc.parse_matrix("1,2;3,4")
    d = mc.parse_matrix([["2/2", "2"], ["3", "4.0"]])
    for m in (b, c, d):
        assert mc.matrices_equal(a, m)[0]
    ok, reason = mc.matrices_equal(a, mc.parse_matrix("1 2 3"))
    assert not ok and "Dimension" in reason
    ok, reason = mc.matrices_equal(mc.parse_matrix("1 2\n3 5"), a)
    assert not ok and "(2,2)" in reason


def test_proportional_vectors():
    assert mc.matrices_equal(mc.parse_matrix("2,4"), mc.parse_matrix("1,2"), "proportional")[0]
    assert not mc.matrices_equal(mc.parse_matrix("2,5"), mc.parse_matrix("1,2"), "proportional")[0]
    assert not mc.matrices_equal(mc.parse_matrix("0,0"), mc.parse_matrix("1,2"), "proportional")[0]


def test_number_list_multiset():
    assert mc.multisets_equal(mc.parse_number_list("3, 2, 2"), mc.parse_number_list("2,2,3"))
    assert not mc.multisets_equal(mc.parse_number_list("2, 3"), mc.parse_number_list("2,2,3"))
    assert mc.parse_number_list("lambda = 1, lambda = 4")[1] == 4


@pytest.mark.parametrize("bad", ["__import__('os')", "x.__class__", "2^3^4", "9^9999", "open('f')", "a;b", "", "x = 3"])
def test_rejects_unsafe_or_unreadable(bad):
    with pytest.raises(mc.MathParseError):
        mc.parse_expression(bad)


def test_numeric_question_grading():
    q = make_question(type="numeric", prompt="p", answer={"value": "3/2"})
    assert grade(q, {"text": "1.5"}).correct
    assert grade(q, {"text": "6/4"}).correct
    assert not grade(q, {"text": "2"}).correct
    with pytest.raises(mc.MathParseError):
        grade(q, {"text": "three halves"})


def test_true_false_requires_justification():
    q = make_question(type="true_false", prompt="p", answer={"value": True}, meta={"justify": True})
    with pytest.raises(NeedsClarification):
        grade(q, {"value": True, "justification": ""})
    assert grade(q, {"value": True, "justification": "Because of the definition."}).correct


def test_fill_blank_and_multi_step():
    q = make_question(type="fill_blank", prompt="A ____ is ____", answer={"blanks": [
        {"accept": ["linearly independent"]}, {"accept": ["x^2+2x+1"], "math": True}]})
    g = grade(q, {"blanks": ["Linearly-Independent", "(x+1)^2"]})
    assert g.correct and g.score == 1
    g = grade(q, {"blanks": ["linearly independent", "x^2"]})
    assert not g.correct and g.score == 0.5

    step_a = make_question(type="numeric", prompt="a", answer={"value": "2"})
    step_b = make_question(type="multiple_choice", prompt="b", choices=["x", "y"], answer={"index": 1})
    m = make_question(type="multi_step", prompt="m", steps=[step_a, step_b])
    assert grade(m, {"answers": [{"text": "2"}, {"index": 1}]}).correct
    assert grade(m, {"answers": [{"text": "2"}, {"index": 0}]}).score == 0.5


def test_proof_is_marked_for_review():
    q = make_question(type="proof", prompt="Prove it", answer={"criteria": ["a", "b"], "model": "m"})
    g = grade(q, {"text": "A sufficiently long proof attempt.", "checked": [True, True]})
    assert g.correct and g.needs_review
    with pytest.raises(NeedsClarification):
        grade(q, {"text": "short", "checked": [True, True]})
