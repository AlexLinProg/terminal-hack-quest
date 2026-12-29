import pytest

from hackquest.puzzles import CipherPuzzle, LogPuzzle, caesar, make_puzzle


def test_caesar_shift_and_back():
    assert caesar("abc xyz", 3) == "def abc"
    assert caesar(caesar("Hello, World", 7), -7) == "Hello, World"


def test_cipher_shows_shifted_text():
    p = CipherPuzzle({"secret": "open", "shift": 1, "on_success": "x"})
    assert p.screen() == ["pqfo"]


def test_answer_ignores_case_and_spaces():
    p = CipherPuzzle({"secret": "open the gate", "on_success": "x"})
    assert p.check("  Open   THE gate ")
    assert not p.check("open gate")


def test_log_puzzle_many_answers():
    p = LogPuzzle({"log": "a\n\nb\n", "answer": ["ws-17", "ws 17"], "on_success": "x"})
    assert p.screen() == ["a", "b"]
    assert p.check("WS 17")


def test_log_puzzle_needs_answer():
    with pytest.raises(ValueError):
        LogPuzzle({"log": "a", "on_success": "x"})


def test_unknown_puzzle_type():
    with pytest.raises(ValueError):
        make_puzzle({"type": "sudoku", "on_success": "x"})
