"""Count every pattern of a list in one text (make.fun, Pattern Matching Sprint).

One Aho-Corasick machine, whose states are plain lists of their next states. The text is walked in one list
comprehension that keeps every state it meets; how often a state was met is then the number of references to it.

To keep the machine small, most patterns stand in it by their first five letters only. Such a state is not a list but a
Mark: the walk calls its __getitem__, which notes the place, and the rest of the pattern is compared there afterwards.
Patterns that begin like the repetitive stretches of the text (found by a small sample) would be noted too often, so they
stand in the machine whole.
"""
import os
from _operator import add
from sys import getrefcount

PIECE = 1 << 18


def count(patterns, text, start):
    """How often each pattern (letters 0 to 25) stands in text[start:], as a dict. The text ends with a 26."""
    notes = []

    class Mark:
        """A state with something to compare; row is the state to go on from (a list, or another Mark)."""
        __slots__ = 'row', 'key'

        def __getitem__(self, c):
            notes.append((left(), self.key))
            return self.row[c]

    # A sample of the stretches that are not random letters: their groups of four.
    often = set()
    for i in range(start, len(text), 2000):
        x = text[i:i + 60]
        if len(set(x)) < 18:
            often.update([x[j:j + 4] for j in range(57)])

    # States of one and two letters: all of them. The last item of a row is the state's number.
    letters = range(26)
    two = [[[] for b in letters] for a in letters]
    root = two + [0]
    states = [root] + two
    fall = [0] * 27
    n = 27
    for a in letters:
        for b, x in enumerate(two[a], 1):
            x += two[b - 1]
            x.append(n)
            n += 1
        states += two[a]
        fall += range(1, 27)
    for a in letters:
        two[a].append(a + 1)

    # Three letters. A new state's row starts as the row of the state it falls back to, once that one is complete.
    level = sorted({p[:3] for p in patterns if len(p) > 2})
    new = [[] for q in level]
    for x, (a, b, c) in zip(new, level):
        two[a][b][c] = x
    for x, (a, b, c) in zip(new, level):
        x += two[b][c]
        fall.append(x[26])
        x[26] = n
        n += 1
    states += new

    # Four letters: the same.
    level = sorted({p[:4] for p in patterns if len(p) > 3})
    new = [[] for q in level]
    old = []
    for x, (a, b, c, d) in zip(new, level):
        s = two[a][b][c]
        old.append(s[d])
        s[d] = x
    for x, s in zip(new, old):
        x += s
        fall.append(x[26])
        x[26] = n
        n += 1
    states += new
    rows = dict(zip(level, new))
    number = dict(zip(level, range(n - len(new), n)))

    # Longer ones: whole, or a Mark after five letters.
    deep = []
    tails = {}
    for p in patterns:
        if len(p) > 4:
            if p[:4] in often:
                deep.append(p)
            else:
                q = p[:5]
                if q in tails:
                    tails[q].append(p)
                else:
                    tails[q] = [p]
    for q in tails:
        s = rows[q[:4]]
        x = Mark()
        x.key = q
        x.row = r = s[q[4]]
        s[q[4]] = x
        fall.append(r[26])
        states.append(x)
        n += 1
    k = 5
    while level := {p[:k] for p in deep if len(p) >= k}:
        new = []
        for q in level:
            s = rows[q[:-1]]
            c = q[-1]
            r = s[c]
            s[c] = x = []
            if r.__class__ is Mark:  # A place to note inside a pattern that stands whole.
                s[c] = m = Mark()
                m.key = r.key
                m.row = x
                states.append(m)
                r = r.row
            else:
                states.append(x)
            new.append((x, r))
        for q, (x, s) in zip(level, new):
            x += s
            fall.append(x[26])
            x[26] = number[q] = n
            rows[q] = x
            n += 1
        k += 1

    s = x = r = m = old = rows = new = None
    # The walk goes in pieces, so that the list of the states met uses the same memory again and again. References are
    # counted after each piece; those from the rows themselves, counted once without a walk, come off at the end.
    before = list(map(getrefcount, states))
    met = [0] * n
    s = root
    found = {}
    pieces = range(start, len(text), PIECE)
    for i in pieces:
        x = text[i:i + PIECE]
        end = i + len(x) - 6
        walk = iter(x)
        left = walk.__length_hint__
        notes = []
        way = [s := s[c] for c in walk]
        s = root
        met = list(map(add, met, map(getrefcount, states)))
        s = way[-1]
        way = None
        for k, q in notes:
            w = text[end - k:end - k + 20]
            for y in tails[q]:
                if w.startswith(y):
                    found[y] = found.get(y, 0) + 1
    k = len(pieces)
    met = [b - a * k for a, b in zip(before, met)]
    for i in range(n - 1, 0, -1):
        met[fall[i]] += met[i]

    for p in patterns:
        k = len(p)
        if k == 1:
            found[p] = met[p[0] + 1]
        elif k == 2:
            found[p] = met[27 + p[0] * 26 + p[1]]
        elif k == 3:
            a, b, c = p
            found[p] = met[two[a][b][c][26]]
        elif p in number:
            found[p] = met[number[p]]
    return found


def main():
    source = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    target = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    for name in os.listdir(source):
        if name[-3:] == '.in':
            with open(source + '/' + name, 'rb') as f:
                data = f.read()
            head = data.index(10)
            text = data.rindex(10, 0, -1) + 1
            data = data.translate(bytes([26 if c == 10 else (c - 97) % 256 for c in range(256)]))
            patterns = data[head + 1:text - 1].split(b'\x1a')
            found = count(set(patterns), data, text)
            with open(target + '/' + name[:-3] + '.out', 'w') as f:
                f.write('\n'.join([str(found.get(p, 0)) for p in patterns]) + '\n')


main()
os._exit(0)
