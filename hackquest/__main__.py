import sys

from .engine import Game
from .story import StoryError, load_story


def main():
    if len(sys.argv) < 2:
        print("usage: python -m hackquest <story.yaml>")
        return 1
    try:
        story = load_story(sys.argv[1])
    except (OSError, StoryError) as e:
        print(f"can't load story: {e}")
        return 1
    try:
        Game(story).run()
    except (KeyboardInterrupt, EOFError):
        print("\nbye")
    return 0


if __name__ == "__main__":
    sys.exit(main())
