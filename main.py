"""Count every pattern of a list in one text (make.fun, Pattern Matching Sprint).

One Aho-Corasick machine, whose states are plain lists of their next states. The text is walked in one list
comprehension that keeps every state it meets; how often a state was met is then the number of references to it.

To keep the machine small, most patterns stand in it by their first five letters only. Such a state is not a list but a
Mark: the walk calls its __getitem__, which notes the place, and the rest of the pattern is compared there afterwards.
Patterns that begin like the repetitive stretches of the text (found by a small sample) would be noted too often, so they
stand in the machine whole.

In a sandbox a page of memory used for the first time costs as much as walking hundreds of letters. So the text is read in
pieces and never held whole, and the list of the states met uses the same memory again for each piece.
"""
import gc
import os
from _collections import deque
from _operator import add, itemgetter
from sys import getrefcount

PIECE = 1 << 18
CODE = bytes([26 if c == 10 else (c - 97) % 256 for c in range(256)])  # A letter to its number, a line end to 26.


def pieces(file, text, size):
    """The size letters from text on, as numbers, in pieces. Each but the last has at least 32, also if a read stops short."""
    while size:
        while len(text) < 32 and len(text) < size:
            text += os.read(file, PIECE) or b'?' * size    # the file never ends here
        y = text[:size].translate(CODE)
        size -= len(y)
        text = None
        yield y
        y = None
        text = os.read(file, PIECE) if size else b''


def walk(s, letters):
    """The states met from s on, one a letter. A function of its own: its names are few, which makes the loop faster."""
    return [s := s[c] for c in letters]


def main(cutting):
    source = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    target = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name = [f for f in os.listdir(source) if f[-3:] == '.in'][0]
    # The first read holds the patterns, n lines after the line with their number, and mostly some of the text.
    file = os.open(source + '/' + name, os.O_RDONLY)
    text = os.read(file, PIECE)
    while b'\n' not in text:
        text += os.read(file, PIECE)
    i = text.index(10) + 1
    n = int(text[:i])
    while text.count(10) <= n:
        text += os.read(file, PIECE)
    patterns = text.translate(CODE)[i:].split(b'\x1a', n)
    text = text[len(text) - len(patterns.pop()):]
    start = os.lseek(file, 0, os.SEEK_CUR) - len(text)
    stop = os.fstat(file).st_size
    stop -= os.pread(file, 1, stop - 1) == b'\n'

    # Beginnings of four letters that stand in a sample of the stretches that are not random letters, as integers.
    x = b''.join([x for x in [os.pread(file, 40, i).translate(CODE) for i in range(start, stop - 40, 2000)]
                  if len(set(x)) < 17 or x[:4] in x[4:]]) + b'....'
    often = set()
    for i in range(4):
        often.update(memoryview(x)[i:i - 4].cast('I'))

    # What stands in the machine: patterns whole, or five letters; counts: for now the patterns that stand there by five.
    whole = set(patterns)
    deep = [p for p in whole if len(p) > 4]
    whole.difference_update(deep)
    counts = {}
    for p, k in zip(deep, memoryview(b''.join([p[:4] for p in deep])).cast('I')):
        if k in often or not cutting:
            whole.add(p)
        else:
            counts[p] = 0

    class Mark:
        """A state with something to compare; row is the state to go on from."""
        __slots__ = 'row', 'key'

        def __getitem__(self, c):
            notes.append((left(), self))
            return self.row[c]

    # A state is a list of its 26 next states. All states of one and two letters are there.
    letters = range(26)
    root = []
    root += [[] for a in letters]
    states = root[:]
    falls = [root] * 26
    for x in states[:]:
        x += [[] for a in letters]
        states += x
        falls += root
    deque(map(list.extend, states[26:], falls[26:]), 0)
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
    level += counts
    at += [root[p[0]][p[1]] for p in counts]

    # Longer ones. A new state starts empty and is filled when its level is complete, from the state it falls back to: that
    # is the one that stood in its place before. A Mark takes the place of a state of five letters. Patterns that share these
    # letters go down together and meet at the Mark, so no table of the beginnings is needed: its key is the pattern, or a
    # tuple of them.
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
                    if k == 4:  # Made in this level, as no state of four letters or less has a Mark to fall back to.
                        r = x.key
                        x.key = (r, p) if r.__class__ is bytes else r + (p,)
                        continue
                    r = x.row
                    if r:  # A place to note inside a pattern that stands whole.
                        s[c] = m = Mark()
                        m.key = x.key
                        m.row = x = []
                        old.append(r)
                        new.append(x)
                    else:
                        x = r
                elif k == 4 and p in counts:
                    s[c] = m = Mark()
                    m.key = p
                    m.row = x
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

    # References are counted after each piece; those that are there without a walk come off at the end, once for each
    # piece. So from here on no name but these tables may hold a state. Marks need no counting: each visit to one is noted.
    p = s = x = r = m = new = old = level = longer = at = on = None
    # Tables that are not needed any more go first: the list of the states met takes their room.
    whole = deep = often = None
    before = list(map(getrefcount, states))
    met = None
    noted = []
    n = work = 0
    s = root
    # What is noted is looked up when the next piece is there: it may begin in the piece before and go on in the next one.
    past = b'\x1a' * 5
    text = pieces(file, text, stop - start)
    here = next(text, b'')
    while here:
        y = iter(here)
        left = y.__length_hint__
        notes = []
        way = walk(s, y)
        s = None
        met = list(map(add, met, map(getrefcount, states)) if met else map(getrefcount, states))
        s = way[-1]
        way = left = y = None
        n += 1
        end = len(here) - 1
        after = next(text, b'')
        here = past + here + after[:20]
        work += 6 * len(notes)
        for k, m in notes:
            if work > 130000:    # The sample missed a beginning that comes often: whole patterns cost less.
                return False
            noted.append(m)    # Not the whole note: a place and a tuple for each would stay in memory.
            m = m.key
            if m.__class__ is bytes:
                if here.startswith(m, end - k):
                    counts[m] += 1
            else:
                work += len(m)
                for y in m:
                    if here.startswith(y, end - k):
                        counts[y] += 1
        past = here[end + 1:end + 6]
        here = after
    if s.__class__ is Mark:    # Five letters that end with the text: no letter calls the Mark.
        noted.append(s)
        for y in (s.key,) if s.key.__class__ is bytes else s.key:
            if len(y) == 5:
                counts[y] += 1

    # What a state stands for ends with what the state it falls back to stands for. The longest come first. Nobody walks any
    # more, so place 0 of a state now holds its number.
    root[0] = 0
    for x, a, y in zip(states, met, before):
        x[0] = a - n * y
    for m in noted:
        m.row[0] += 1
    states.reverse()
    falls.reverse()
    for x, r in zip(states, falls):
        r[0] += x[0]
    counts.update(zip(ends, map(itemgetter(0), last)))
    with open(target + '/' + name[:-3] + '.out', 'w') as f:
        f.write('%d\n' * len(patterns) % tuple(map(counts.__getitem__, patterns)))
    return True


gc.disable()
bytes(1 << 24)  # A block this large, freed again, tells the C library to keep freed memory for the next list.
main(True) or main(False)
os._exit(0)
