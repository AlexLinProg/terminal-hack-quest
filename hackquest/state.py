from dataclasses import dataclass, field


@dataclass
class State:
    scene: str
    items: list[str] = field(default_factory=list)
    flags: set[str] = field(default_factory=set)

    def has(self, item):
        return item in self.items

    def give(self, item):
        if item not in self.items:
            self.items.append(item)

    def take(self, item):
        if item in self.items:
            self.items.remove(item)

    def to_dict(self):
        return {"scene": self.scene, "items": list(self.items), "flags": sorted(self.flags)}

    @classmethod
    def from_dict(cls, data):
        return cls(scene=data["scene"], items=list(data.get("items", [])), flags=set(data.get("flags", [])))
