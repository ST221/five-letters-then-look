"""Count every pattern of a list in one text (make.fun, Pattern Matching Sprint).

One Aho-Corasick machine, whose states are plain lists of their next states. The text is walked in one list
comprehension that keeps every state it meets; how often a state was met is then the number of references to it.

To keep the machine small, most patterns stand in it by their first four letters only. Such a state is not a list but a
Mark: the walk calls its __getitem__, which notes the place, and the rest of the pattern is compared there afterwards.
Patterns that begin like the repetitive stretches of the text (found by a small sample) would be noted too often, so they
stand in the machine whole.
"""
import os
from sys import getrefcount


def count(patterns, text):
    """How often each pattern (letters 0 to 25) stands in the text, as a dict."""
    notes = []

    class Mark:
        __slots__ = 'row', 'keys'

        def __getitem__(self, c):
            notes.append((left(), self.keys))
            return self.row[c]

    # A sample of the stretches that are not random letters: their groups of four.
    often = set()
    for i in range(0, len(text), 2000):
        x = text[i:i + 60]
        if len(set(x)) < 18:
            often.update([x[j:j + 4] for j in range(57)])

    three = set()
    four = set()
    deep = []
    tails = {}
    for p in patterns:
        k = len(p)
        if k > 2:
            three.add(p[:3])
            if k > 3:
                q = p[:4]
                four.add(q)
                if k > 4:
                    if q in often:
                        deep.append(p)
                    elif q in tails:
                        tails[q].append(p[4:])
                    else:
                        tails[q] = [p[4:]]

    # States of one and two letters: all of them. The last item of a row is the state's number.
    letters = range(26)
    two = [[[] for b in letters] for a in letters]
    root = two + [0]
    states = [root] + two
    fall = [0] * 27
    n = 27
    for a in letters:
        for b in letters:
            x = two[a][b]
            x += two[b]
            x.append(n)
            fall.append(b + 1)
            states.append(x)
            n += 1
    for a in letters:
        two[a].append(a + 1)

    # Three letters. A new state's row starts as the row of the state it falls back to, once that one is complete.
    new = []
    for a, b, c in three:
        two[a][b][c] = x = []
        new.append(x)
    for x, (a, b, c) in zip(new, three):
        x += two[b][c]
        fall.append(x[26])
        x[26] = n
        n += 1
    states += new

    # Four letters, then the patterns that stand whole.
    number = {}
    level = four
    k = 3
    rows = None
    while level:
        k += 1
        new = []
        for q in level:
            if rows:
                s = rows[q[:-1]]
                c = q[-1]
            else:
                a, b, c, d = q
                s = two[a][b][c]
                c = d
            if s.__class__ is Mark:
                s = s.row
            old = s[c]
            if old.__class__ is Mark:
                x = Mark()
                x.row = r = []
                x.keys = old.keys + (q,) if q in tails else old.keys
                old = old.row
            elif q in tails:
                x = Mark()
                x.row = r = []
                x.keys = q,
            else:
                x = r = []
            s[c] = x
            new.append((r, old))
            states.append(x)
        rows = {}
        for q, (r, old), x in zip(level, new, states[n:]):
            r += old
            fall.append(r[26])
            r[26] = number[q] = n
            rows[q] = x
            n += 1
        level = {p[:k + 1] for p in deep if len(p) > k}

    s = x = r = old = rows = new = None
    before = list(map(getrefcount, states))
    s = root
    walk = iter(text)
    left = walk.__length_hint__
    met = [s := s[c] for c in walk]
    s = None
    met = [b - a for a, b in zip(before, map(getrefcount, states))]
    for i in range(n - 1, 0, -1):
        met[fall[i]] += met[i]

    end = len(text) + 1
    found = {}
    for k, x in notes:
        k = end - k - 1
        w = text[k - 1:k + 16]
        for q in x:
            for y in tails[q]:
                if w.startswith(y):
                    y = q + y
                    found[y] = found.get(y, 0) + 1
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
            n = int(data[:data.index(10)])
            lines = data.translate(bytes([255 if c == 10 else (c - 97) % 256 for c in range(256)])).split(b'\xff', n + 2)
            patterns = lines[1:n + 1]
            found = count(set(patterns), lines[n + 1])
            with open(target + '/' + name[:-3] + '.out', 'w') as f:
                f.write('\n'.join([str(found.get(p, 0)) for p in patterns]) + '\n')


main()
os._exit(0)
