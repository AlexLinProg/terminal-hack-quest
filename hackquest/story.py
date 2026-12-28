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
    choices = [parse_choice(c) for c in raw.get("choices", [])]
    return Scene(
        id=scene_id,
        text=raw.get("text", "").strip(),
        choices=choices,
        end=bool(raw.get("end", False)),
        puzzle=make_puzzle(raw["puzzle"]) if raw.get("puzzle") else None,
    )


def parse_story(data):
    scenes = {sid: parse_scene(sid, raw) for sid, raw in data["scenes"].items()}
    return Story(title=data.get("title", "Untitled"), start=data["start"], scenes=scenes)


def load_story(path):
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return parse_story(data)
