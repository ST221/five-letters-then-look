"""Count every pattern of a list in one text (make.fun, Pattern Matching Sprint).

One Aho-Corasick machine, whose states are plain lists of their next states. The text is walked in one list
comprehension that keeps every state it meets; how often a state was met is then the number of references to it.

To keep the machine small, most patterns stand in it by their first five letters only. Such a state is not a list but a
Mark: the walk calls its __getitem__, which notes the place, and the rest of the pattern is compared there afterwards.
Patterns that begin like the repetitive stretches of the text (found by a small sample) would be noted too often, so they
stand in the machine whole.
"""
import gc
import os
from _collections import deque
from _operator import add, itemgetter, sub
from sys import getrefcount

PIECE = 1 << 19
CODE = bytes([26 if c == 10 else (c - 97) % 256 for c in range(256)])  # A letter to its number, a line end to 26.


def walk(s, letters):
    """The states met from s on, one a letter. A function of its own: its names are few, which makes the loop faster."""
    return [s := s[c] for c in letters]


def main():
    source = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    target = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name = [f for f in os.listdir(source) if f[-3:] == '.in'][0]
    with open(source + '/' + name, 'rb') as f:
        data = f.read().translate(CODE)
    start = data.rindex(26, 0, -1) + 1
    patterns = data[data.index(26) + 1:start - 1].split(b'\x1a')

    # Beginnings of four letters that stand in a sample of the stretches that are not random letters, as integers.
    x = b''.join([x for x in [data[i:i + 40] for i in range(start, len(data) - 40, 2000)]
                  if len(set(x[:40])) < 17 or x[:4] in x[4:]]) + b'....'
    often = set()
    for i in range(4):
        often.update(memoryview(x)[i:i - 4].cast('I'))

    # What stands in the machine: patterns whole, or five letters; tails: the patterns with these five letters.
    whole = set(patterns)
    deep = [p for p in whole if len(p) > 4]
    whole.difference_update(deep)
    counts = {}
    tails = {}
    for p, k in zip(deep, memoryview(b''.join([p[:4] for p in deep])).cast('I')):
        if k in often:
            whole.add(p)
        else:
            counts[p] = 0
            q = p[:5]
            if q in tails:
                tails[q].append(p)
            else:
                tails[q] = [p]

    class Mark:
        """A state with something to compare; row is the state to go on from."""
        __slots__ = 'row', 'key'

        def __getitem__(self, c):
            notes.append((left(), self.key))
            return self.row[c]

    # A state is a list: its 26 next states and, last, how often it was met. All states of one and two letters are there.
    letters = range(26)
    root = []
    root += [[] for a in letters]
    root.append(0)
    states = root[:26]
    falls = [root] * 26
    for x in states[:]:
        x += [[] for a in letters]
        x.append(0)
        states += x[:26]
        falls += root[:26]
    deque(map(list.extend, states[26:], falls[26:]), 0)
    marks = []
    ends = []
    last = []
    level = []
    at = []
    for p in whole:
        x = root[p[0]]
        if len(p) > 1:
            x = x[p[1]]
            if len(p) > 2:
                level.append(p)
                at.append(x)
                continue
        ends.append(p)
        last.append(x)
    level += tails
    at += [root[q[0]][q[1]] for q in tails]

    # Longer ones. A new state starts empty and is filled when its level is complete, from the state it falls back to: that
    # is the one that stood in its place before.
    k = 2
    while level:
        new = []
        old = []
        longer = []
        on = []
        size = k + 1
        for p, s in zip(level, at):
            c = p[k]
            x = s[c]
            if x:  # Not empty, so not made in this level: a state to fall back to.
                r = x
                if x.__class__ is Mark:
                    r = x.row
                    if r:  # A place to note inside a pattern that stands whole.
                        s[c] = m = Mark()
                        m.key = x.key
                        m.row = x = []
                        marks.append(m)
                        old.append(r)
                        new.append(x)
                    else:
                        x = r
                elif k == 4 and p in tails:
                    s[c] = m = Mark()
                    m.key = p
                    m.row = x
                    marks.append(m)
                    continue
                else:
                    old.append(x)
                    s[c] = x = []
                    new.append(x)
            if len(p) == size:
                ends.append(p)
                last.append(x)
            else:
                longer.append(p)
                on.append(x)
        deque(map(list.extend, new, old), 0)
        states += new
        falls += old
        level = longer
        at = on
        k = size

    # The walk goes in pieces, so that the list of the states met uses the same memory again. References are counted after
    # each piece; those that are there without a walk come off.
    s = x = r = m = new = old = level = longer = at = on = None
    all = states + marks
    before = list(map(getrefcount, all))
    met = None
    s = root
    for i in range(start, len(data), PIECE):
        way = None
        y = data[i:i + PIECE]
        end = i + len(y) - 6
        y = iter(y)
        left = y.__length_hint__
        notes = []
        way = walk(s, y)
        s = None
        now = map(sub, map(getrefcount, all), before)
        met = list(map(add, met, now) if met else now)
        s = way[-1]
        for k, q in notes:
            w = data[end - k:end - k + 20]
            for y in tails[q]:
                if w.startswith(y):
                    counts[y] += 1

    # What a state stands for ends with what the state it falls back to stands for. The longest come first.
    k = len(states)
    for m, a in zip(marks, met[k:]):
        m.row[26] += a
    del met[k:]
    for a in met, states, falls:
        a.reverse()
    for x, r, a in zip(states, falls, met):
        if a := x[26] + a:
            x[26] = a
            r[26] += a
    counts.update(zip(ends, map(itemgetter(26), last)))
    with open(target + '/' + name[:-3] + '.out', 'w') as f:
        f.write('%d\n' * len(patterns) % tuple(map(counts.__getitem__, patterns)))


gc.disable()
bytes(1 << 24)  # A block this large, freed again, tells the C library to keep freed memory for the next list.
main()
os._exit(0)
