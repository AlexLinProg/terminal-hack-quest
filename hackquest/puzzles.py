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
