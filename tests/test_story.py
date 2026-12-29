import pytest

from hackquest.story import StoryError, load_story, parse_story

from conftest import ROOT


def story(scenes, start="a"):
    return {"start": start, "scenes": scenes}


def test_demo_stories_load():
    for path in (ROOT / "stories").glob("*.yaml"):
        assert load_story(path).scenes


def test_string_or_list_in_fields():
    s = parse_story(story({
        "a": {"choices": [{"text": "go", "goto": "b", "requires": "key", "set": ["x", "y"]}]},
        "b": {"end": True},
    }))
    choice = s.scenes["a"].choices[0]
    assert choice.requires == ["key"]
    assert choice.sets == ["x", "y"]


def test_unknown_goto():
    with pytest.raises(StoryError, match="unknown scene 'nowhere'"):
        parse_story(story({"a": {"choices": [{"text": "go", "goto": "nowhere"}]}}))


def test_unknown_start():
    with pytest.raises(StoryError, match="start scene"):
        parse_story(story({"a": {"end": True}}, start="b"))


def test_dead_end_scene():
    with pytest.raises(StoryError, match="no choices"):
        parse_story(story({"a": {"text": "hmm"}}))


def test_missing_field_in_choice():
    with pytest.raises(StoryError, match="missing field"):
        parse_story(story({"a": {"choices": [{"text": "go"}]}}))


def test_puzzle_links_are_checked():
    with pytest.raises(StoryError, match="on_fail"):
        parse_story(story({
            "a": {"puzzle": {"type": "log", "log": "x", "answer": "x",
                             "on_success": "a", "on_fail": "gone"}},
        }))
