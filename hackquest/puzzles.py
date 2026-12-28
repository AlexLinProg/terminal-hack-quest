import string


def caesar(text, shift):
    out = []
    for ch in text:
        if ch in string.ascii_uppercase:
            out.append(chr((ord(ch) - 65 + shift) % 26 + 65))
        elif ch in string.ascii_lowercase:
            out.append(chr((ord(ch) - 97 + shift) % 26 + 97))
        else:
            out.append(ch)
    return "".join(out)


def normalize(answer):
    return " ".join(answer.lower().split())


class Puzzle:
    def __init__(self, raw):
        self.question = raw.get("question", "Your answer?")
        self.on_success = raw["on_success"]
        self.on_fail = raw.get("on_fail")
        self.tries = int(raw.get("tries", 3))
        self.hint = raw.get("hint")
        self.gives = raw.get("gives", [])
        if isinstance(self.gives, str):
            self.gives = [self.gives]
        answers = raw.get("answer", [])
        if isinstance(answers, str):
            answers = [answers]
        self.answers = [normalize(a) for a in answers]

    def screen(self):
        return []

    def check(self, answer):
        return normalize(answer) in self.answers


class CipherPuzzle(Puzzle):
    # the yaml keeps the plain text, the player sees it shifted
    def __init__(self, raw):
        super().__init__(raw)
        self.secret = raw["secret"]
        self.shift = int(raw.get("shift", 3))
        if not self.answers:
            self.answers = [normalize(self.secret)]

    def screen(self):
        return [caesar(self.secret, self.shift)]


class LogPuzzle(Puzzle):
    # shows a piece of a log, the player has to find something in it
    def __init__(self, raw):
        super().__init__(raw)
        self.lines = [line for line in raw["log"].splitlines() if line.strip()]
        if not self.answers:
            raise ValueError("log puzzle needs an answer")

    def screen(self):
        return self.lines


KINDS = {
    "cipher": CipherPuzzle,
    "log": LogPuzzle,
}


def make_puzzle(raw):
    kind = raw.get("type")
    if kind not in KINDS:
        raise ValueError(f"unknown puzzle type: {kind}")
    return KINDS[kind](raw)
