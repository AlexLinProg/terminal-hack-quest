from dataclasses import dataclass, field

import yaml


class StoryError(Exception):
    pass


@dataclass
class Choice:
    text: str
    goto: str


@dataclass
class Scene:
    id: str
    text: str
    choices: list[Choice] = field(default_factory=list)
    end: bool = False


@dataclass
class Story:
    title: str
    start: str
    scenes: dict[str, Scene]


def parse_choice(raw):
    return Choice(text=raw["text"], goto=raw["goto"])


def parse_scene(scene_id, raw):
    choices = [parse_choice(c) for c in raw.get("choices", [])]
    return Scene(
        id=scene_id,
        text=raw.get("text", "").strip(),
        choices=choices,
        end=bool(raw.get("end", False)),
    )


def parse_story(data):
    scenes = {sid: parse_scene(sid, raw) for sid, raw in data["scenes"].items()}
    return Story(title=data.get("title", "Untitled"), start=data["start"], scenes=scenes)


def load_story(path):
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return parse_story(data)
