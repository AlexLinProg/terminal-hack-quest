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

    def inventory(self):
        if not self.state.items:
            self.write("your pockets are empty")
        else:
            self.write("you have: " + ", ".join(self.state.items))

    def ask(self, count):
        while True:
            answer = self.read("> ").strip().lower()
            if answer.isdigit() and 1 <= int(answer) <= count:
                return int(answer) - 1
            if answer in ("inv", "i"):
                self.inventory()
            elif answer in ("help", "?"):
                self.write("number - pick a choice, inv - inventory, ctrl+c - quit")
            else:
                self.write(f"type a number from 1 to {count} (or help)")

    def solve(self, puzzle):
        self.write("")
        for line in puzzle.screen():
            self.write("    " + line)
        self.write("")
        self.write(puzzle.question)
        if puzzle.hint:
            self.write("(type hint if you are stuck)")
        left = puzzle.tries
        while True:
            answer = self.read("$ ")
            if answer.strip().lower() == "hint":
                # a hint does not cost a try
                self.write(puzzle.hint or "no hints here, sorry")
                continue
            if puzzle.check(answer):
                self.write("[ok] access granted")
                for item in puzzle.gives:
                    self.state.give(item)
                    self.write(f"[+] {item}")
                return puzzle.on_success
            left -= 1
            if left > 0:
                self.write(f"[x] wrong, tries left: {left}")
            elif puzzle.on_fail:
                self.write("[x] wrong. no tries left")
                return puzzle.on_fail
            else:
                # no fail scene, so the player just keeps trying
                self.write("[x] wrong")
                left = puzzle.tries

    def step(self):
        scene = self.scene()
        if scene.puzzle:
            self.write("")
            self.write(scene.text)
            self.state.scene = self.solve(scene.puzzle)
            return True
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
