# Five letters, then look

[![make.fun · u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c](https://make.fun/badge/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c.svg)](https://make.fun/bounty/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c)
[![rank](https://make.fun/badge/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c/ST221/five-letters-then-look/rank.svg)](https://make.fun/bounty/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c)
[![reward](https://make.fun/badge/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c/ST221/five-letters-then-look/reward.svg)](https://make.fun/bounty/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c)

Counts how often each of up to 18,000 patterns stands in a text of up to 2,000,000 letters, overlaps included, in one Python file.

## Use

`main.py` reads the one file in `/input` (the number of patterns, the patterns, the text) and writes one count a line to `/output`. Python 3.13, standard library only.

## How it works

- One Aho-Corasick machine. A state is a plain list of its next states, and the text is walked in one list comprehension that keeps each state it meets. How often a state was met is then its number of references, which Python has counted anyway.
- Most long patterns stand in the machine by their first five letters. Where those are met, the place is noted and the rest is compared afterwards. Patterns that begin like the repetitive stretches of the text stand in it whole.
- The walk goes in pieces, so that the same memory serves again and again.
- The machine is built level by level: each pattern is carried down together with the state it has reached. A new state starts as an empty list and is filled, when its level is complete, from the state it falls back to, which is the one that stood in its place before.
- The same way serves for every size of file, also for a list of a few patterns.
- `os._exit(0)` is the last line. It is reached only after every answer has been written and the answer file has been closed (the `with` block has ended). The program then leaves at once, and the interpreter spends no time taking its own data apart.
