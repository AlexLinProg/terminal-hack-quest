# terminal-hack-quest

Small engine for text quests in the terminal. You write scenes in YAML, the engine shows them,
asks for choices, keeps your inventory and gives you small "hacking" puzzles: break a cipher,
find something in a log and so on.

I made it because I like stories about programming and hacking, and writing them in YAML is much
easier than putting `if` everywhere in the code.

Inside there is a short demo quest, **Neon Alley**: a cyberpunk detective story about a missing
sysadmin, a big corporation and a choice that doesn't have a good answer.

## How to run

1. `pip install -r requirements.txt`
2. `python -m hackquest stories/neon_alley.yaml`

In the game:
- number - pick a choice
- `inv` - what you have
- `save` / `load` - save goes to `saves/<story name>.json`
- `hint` - inside a puzzle, if you are stuck (it doesn't cost a try)
- ctrl+c - quit

## Writing your own story

One file = one story. A scene has text and choices, or text and a puzzle, or it's an end.

```yaml
title: Test Room
start: room

scenes:
  room:
    text: |
      A small server room. There is a desk and a terminal.
    choices:
      - text: Check the desk
        goto: desk
        if_not: desk_checked
      - text: Use the terminal
        goto: login
        requires: sticky note

  desk:
    text: A sticky note under the coffee cup.
    choices:
      - text: Take it
        goto: room
        gives: sticky note
        set: desk_checked

  login:
    text: The password on the note is shifted.
    puzzle:
      type: cipher
      secret: coffee break
      shift: 3
      question: What is the password?
      hint: Move every letter 3 steps back.
      tries: 3
      on_success: inside
      on_fail: room

  inside:
    text: Access granted.
    end: true
```

Fields of a choice (all of them can be a string or a list):
- `requires` - items you need, otherwise the choice is hidden
- `gives` / `takes` - add or remove items
- `set` - set flags
- `if` / `if_not` - show the choice only with or without these flags

Puzzles:
- `cipher` - you write `secret` as normal text, the player sees it with a caesar shift (`shift`, 3 by default)
- `log` - you give a piece of log in `log` and the right `answer` (one or a list)

Both have `question`, `hint`, `tries`, `on_success`, `on_fail` and `gives`. Without `on_fail` the player
just keeps trying. Answers don't care about case and extra spaces.

When the story loads, the engine checks it: links to scenes that don't exist, dead ends, missing fields.
So typos show up right away, not in the middle of the game.

## Tests

```
pip install -r requirements-dev.txt
python -m pytest
```

Tests also play the demo quest to every ending, so if you change it, check them.

## What's next

Maybe more puzzle types (port scan, simple hex dump) and colors in the terminal. And a longer story,
Neon Alley is short for now)
