from dataclasses import dataclass, field

import yaml

from .puzzles import make_puzzle


class StoryError(Exception):
    pass


@dataclass
class Choice:
    text: str
    goto: str
    requires: list[str] = field(default_factory=list)
    gives: list[str] = field(default_factory=list)
    takes: list[str] = field(default_factory=list)
    sets: list[str] = field(default_factory=list)
    if_flags: list[str] = field(default_factory=list)
    if_not: list[str] = field(default_factory=list)


def as_list(value):
    # "keycard" and [keycard] mean the same thing in yaml
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    return list(value)


@dataclass
class Scene:
    id: str
    text: str
    choices: list[Choice] = field(default_factory=list)
    end: bool = False
    puzzle: object = None


@dataclass
class Story:
    title: str
    start: str
    scenes: dict[str, Scene]


def parse_choice(raw):
    return Choice(
        text=raw["text"],
        goto=raw["goto"],
        requires=as_list(raw.get("requires")),
        gives=as_list(raw.get("gives")),
        takes=as_list(raw.get("takes")),
        sets=as_list(raw.get("set")),
        if_flags=as_list(raw.get("if")),
        if_not=as_list(raw.get("if_not")),
    )


def parse_scene(scene_id, raw):
    if not isinstance(raw, dict):
        raise StoryError(f"scene '{scene_id}' should be a mapping")
    try:
        choices = [parse_choice(c) for c in raw.get("choices", [])]
        puzzle = make_puzzle(raw["puzzle"]) if raw.get("puzzle") else None
    except KeyError as e:
        raise StoryError(f"scene '{scene_id}': missing field {e}") from None
    except ValueError as e:
        raise StoryError(f"scene '{scene_id}': {e}") from None
    return Scene(
        id=scene_id,
        text=raw.get("text", "").strip(),
        choices=choices,
        end=bool(raw.get("end", False)),
        puzzle=puzzle,
    )


def check_story(story):
    def need(scene_id, target, what):
        if target not in story.scenes:
            raise StoryError(f"scene '{scene_id}': {what} points to unknown scene '{target}'")

    if story.start not in story.scenes:
        raise StoryError(f"start scene '{story.start}' not found")
    for scene in story.scenes.values():
        for choice in scene.choices:
            need(scene.id, choice.goto, "choice")
        if scene.puzzle:
            need(scene.id, scene.puzzle.on_success, "on_success")
            if scene.puzzle.on_fail:
                need(scene.id, scene.puzzle.on_fail, "on_fail")
        elif not scene.end and not scene.choices:
            raise StoryError(f"scene '{scene.id}' has no choices and is not an end")


def parse_story(data):
    if not isinstance(data, dict) or "scenes" not in data or "start" not in data:
        raise StoryError("story needs 'start' and 'scenes'")
    scenes = {sid: parse_scene(sid, raw) for sid, raw in data["scenes"].items()}
    story = Story(title=data.get("title", "Untitled"), start=data["start"], scenes=scenes)
    check_story(story)
    return story


def load_story(path):
    with open(path, encoding="utf-8") as f:
        try:
            data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise StoryError(f"bad yaml: {e}") from None
    return parse_story(data)
