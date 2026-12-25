from .state import State


class Game:
    def __init__(self, story, read=input, write=print):
        self.story = story
        self.read = read
        self.write = write
        self.state = State(scene=story.start)

    def scene(self):
        return self.story.scenes[self.state.scene]

    def show(self, scene):
        self.write("")
        self.write(scene.text)
        if scene.end:
            return
        self.write("")
        for i, choice in enumerate(scene.choices, 1):
            self.write(f"  {i}. {choice.text}")

    def ask(self, count):
        while True:
            answer = self.read("> ").strip()
            if answer.isdigit() and 1 <= int(answer) <= count:
                return int(answer) - 1
            self.write(f"type a number from 1 to {count}")

    def step(self):
        scene = self.scene()
        self.show(scene)
        if scene.end or not scene.choices:
            return False
        choice = scene.choices[self.ask(len(scene.choices))]
        self.state.scene = choice.goto
        return True

    def run(self):
        self.write(f"== {self.story.title} ==")
        while self.step():
            pass
