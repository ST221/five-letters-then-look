# Five letters, then look

[![make.fun · u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c](https://make.fun/badge/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c.svg)](https://make.fun/bounty/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c)
[![rank](https://make.fun/badge/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c/ST221/five-letters-then-look/rank.svg)](https://make.fun/bounty/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c)
[![reward](https://make.fun/badge/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c/ST221/five-letters-then-look/reward.svg)](https://make.fun/bounty/u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-pattern-matching-sprint-count-every-f5979a3c)

Counts how often each of up to 18,000 patterns stands in a text of up to 2,000,000 letters, overlaps included, in one Python file.

## Use

`main.py` reads the one file in `/input` (the number of patterns, the patterns, the text) and writes one count a line to `/output`. Python 3.13, standard library only.

## How it works

- One Aho-Corasick machine. A state is a plain list of its 26 next states, and the text is walked in one list comprehension that keeps each state it meets. How often a state was met is then its number of references, which Python has counted anyway. Visits to a `Mark` are noted one by one and need no counting.
- Most patterns stand in the machine by their first five letters only. Such a state is not a list but a small `Mark`: the walk calls its `__getitem__`, which notes the place, and the rest of the pattern is compared there afterwards. Patterns with the same five letters meet at one `Mark`, which holds them, so there is no table of beginnings.
- Patterns that begin like the repetitive stretches of the text, found by a small sample, would be noted too often, so they stand in the machine whole. The comparing has a limit: a text that the sample misjudged is done once more with every pattern whole, so that no text makes the program slow.
- The machine is built level by level. A new state starts as an empty list and is filled, when its level is complete, from the state that stood in its place before, which is the one it falls back to.
- In a sandbox a page of memory costs as much as walking hundreds of letters when it is used for the first time. So the text is read and walked in pieces and never held whole, the list of the states met uses the same memory again, and tables that are not needed any more go before the walk. What is noted near the end of a piece is compared when the next one is there.
- `os._exit(0)` is the last line. It is reached only after every answer has been written and the answer file has been closed (the `with` block has ended). The program then leaves at once, and the interpreter spends no time taking its own data apart.
