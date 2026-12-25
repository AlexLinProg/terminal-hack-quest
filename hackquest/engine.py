from .state import State


class Game:
    def __init__(self, story, read=input, write=print):
        self.story = story
        self.read = read
        self.write = write
        self.state = State(scene=story.start)

    def scene(self):
        return self.story.scenes[self.state.scene]

    def available(self, choice):
        s = self.state
        return (
            all(s.has(item) for item in choice.requires)
            and all(flag in s.flags for flag in choice.if_flags)
            and not any(flag in s.flags for flag in choice.if_not)
        )

    def choices(self, scene):
        return [c for c in scene.choices if self.available(c)]

    def apply(self, choice):
        for item in choice.takes:
            self.state.take(item)
        for item in choice.gives:
            if not self.state.has(item):
                self.state.give(item)
                self.write(f"[+] {item}")
        self.state.flags.update(choice.sets)
        self.state.scene = choice.goto

    def show(self, scene, choices):
        self.write("")
        self.write(scene.text)
        if scene.end:
            return
        self.write("")
        for i, choice in enumerate(choices, 1):
            self.write(f"  {i}. {choice.text}")

    def ask(self, count):
        while True:
            answer = self.read("> ").strip()
            if answer.isdigit() and 1 <= int(answer) <= count:
                return int(answer) - 1
            self.write(f"type a number from 1 to {count}")

    def step(self):
        scene = self.scene()
        choices = self.choices(scene)
        self.show(scene, choices)
        if scene.end or not choices:
            return False
        self.apply(choices[self.ask(len(choices))])
        return True

    def run(self):
        self.write(f"== {self.story.title} ==")
        while self.step():
            pass
