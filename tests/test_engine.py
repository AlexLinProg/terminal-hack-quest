import pytest

from hackquest.engine import Game
from hackquest.story import load_story, parse_story

from conftest import ROOT


def play(story, answers):
    answers = iter(answers)
    out = []
    game = Game(story, read=lambda prompt: next(answers), write=out.append)
    game.run()
    return game, "\n".join(out)


def test_locked_choice_is_hidden():
    s = parse_story({"start": "a", "scenes": {
        "a": {"choices": [
            {"text": "secret door", "goto": "b", "requires": "key"},
            {"text": "leave", "goto": "b"},
        ]},
        "b": {"end": True},
    }})
    game, out = play(s, ["1"])
    assert "secret door" not in out
    assert game.state.scene == "b"


def test_wrong_input_asks_again():
    s = parse_story({"start": "a", "scenes": {
        "a": {"choices": [{"text": "go", "goto": "b", "gives": "key"}]},
        "b": {"end": True},
    }})
    game, out = play(s, ["", "5", "inv", "1"])
    assert "from 1 to 1" in out
    assert "pockets are empty" in out
    assert game.state.items == ["key"]


def test_hint_does_not_cost_a_try():
    s = parse_story({"start": "a", "scenes": {
        "a": {"puzzle": {"type": "log", "log": "x", "answer": "ok", "hint": "say ok",
                         "tries": 1, "on_success": "win", "on_fail": "lose"}},
        "win": {"end": True},
        "lose": {"end": True},
    }})
    game, out = play(s, ["hint", "ok"])
    assert "say ok" in out
    assert game.state.scene == "win"


NEON = ROOT / "stories" / "neon_alley.yaml"
TO_SUBLEVEL = [
    "1", "1", "1",              # office, mira, go to the bar
    "1", "1",                   # ask ono, take napkin
    "1", "floor nine after midnight", "1",
    "1",                        # leave the bar
    "1", "1",                   # badge, floor code
    "sublevel-2",
    "1", "1", "1", "1",         # lev, hale
    "1",                        # decide
]


@pytest.mark.parametrize("pick, ending", [
    ("1", "end_deal"),
    ("2", "end_press"),
    ("3", "end_copy"),
])
def test_neon_alley_endings(pick, ending):
    game, _ = play(load_story(NEON), TO_SUBLEVEL + [pick])
    assert game.state.scene == ending


def test_neon_alley_caught_on_floor_nine():
    answers = TO_SUBLEVEL[:11] + ["no", "idea", "really"]
    game, out = play(load_story(NEON), answers)
    assert game.state.scene == "caught"
    assert "no tries left" in out


def test_save_and_load(tmp_path):
    save = tmp_path / "neon.json"
    story = load_story(NEON)
    answers = iter(["1", "1", "save", "1", "load", "inv", "2"])
    out = []
    game = Game(story, read=lambda p: next(answers), write=out.append, save_path=save)
    with pytest.raises(StopIteration):
        game.run()
    text = "\n".join(out)
    assert "saved to" in text and "loaded" in text
    # after load we are back in office_after with the badge, then went to the street
    assert game.state.scene == "street"
    assert game.state.items == ["lev's badge"]


def test_load_without_save(tmp_path):
    answers = iter(["load", "2", "1", "1", "2", "3"])
    out = []
    game = Game(load_story(NEON), read=lambda p: next(answers), write=out.append,
                save_path=tmp_path / "none.json")
    game.run()
    assert "no save yet" in out
    assert game.state.scene == "end_home"
