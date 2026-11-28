"""Unit tests for the numeric faithfulness guard."""

from __future__ import annotations

from averon.guard.numeric import check, extract_numbers


def test_grounded_number_passes() -> None:
    res = check("The fee is INR 1300000.", ["Annual tuition fee: INR 1300000."])
    assert res.ok
    assert res.ungrounded == []


def test_ungrounded_number_fails() -> None:
    res = check("The fee is INR 999999.", ["Annual tuition fee: INR 1300000."])
    assert not res.ok
    assert "999999" in res.ungrounded


def test_decimal_and_comma_normalisation() -> None:
    nums = extract_numbers("INR 1,00,000.50 and 2.5")
    assert "100000.50" in nums
    assert "2.5" in nums


def test_multiple_numbers_all_must_be_grounded() -> None:
    res = check(
        "Tuition INR 1300000 and hostel INR 180000.",
        ["Tuition INR 1300000.", "Hostel INR 180000."],
    )
    assert res.ok


def test_one_ungrounded_among_many_fails() -> None:
    res = check(
        "Tuition INR 1300000 and hostel INR 999999.",
        ["Tuition INR 1300000.", "Hostel INR 180000."],
    )
    assert not res.ok
    assert "999999" in res.ungrounded


def test_empty_answer_passes() -> None:
    res = check("", ["anything 123"])
    assert res.ok


def test_citation_extraction() -> None:
    res = check("Fee INR 1300000 [DOC-FEE-002].", ["INR 1300000"])
    assert res.citations == ["DOC-FEE-002"]