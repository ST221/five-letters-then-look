# Five letters, then look

[![make.fun · u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c](https://make.fun/badge/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c.svg)](https://make.fun/bounty/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c)
[![rank](https://make.fun/badge/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c/ST221/five-letters-then-look/rank.svg)](https://make.fun/bounty/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c)
[![reward](https://make.fun/badge/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c/ST221/five-letters-then-look/reward.svg)](https://make.fun/bounty/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c)

Counts how often each of up to 18,000 patterns stands in a text of up to 2,000,000 letters, overlaps included, in one Python file.

## Use

`main.py` reads the one file in `/input` (the number of patterns, the patterns, the text) and writes one count a line to `/output`. Python 3.13, standard library only.

## How it works

- One Aho-Corasick machine. A state is a plain list of its 26 next states, and the text is walked in one list comprehension that keeps each state it meets. How often a state was met is then its number of references, which Python has counted anyway.
- The machine is built level by level, with the longest patterns first: the patterns that still go on stand in front, and their letters at one depth are a few slices. A new state starts as an empty list and is filled, when its level is complete, from the state that stood in its place before, which is the one it falls back to.
- A pattern of eight letters or more that is probably rare (its beginning is in no small sample of the text, and it has more than five different letters there) stands in the machine by its first five letters only. Where these are met, the rest is compared with the text. The comparing has a limit: a text that the sample misjudged is done once more with every pattern whole, so no text makes the program slow.
- The walk goes in pieces, so that the same memory serves again.
- `os._exit(0)` is the last line. It is reached only after every answer has been written and the answer file has been closed (the `with` block has ended). The program then leaves at once, and the interpreter spends no time taking its own data apart.
