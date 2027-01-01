"""Count every pattern of a list in one text (make.fun, Pattern Matching Sprint).

One Aho-Corasick machine, whose states are plain lists of their 26 next states. The text is walked in one list
comprehension that keeps every state it meets; how often a state was met is then the number of references to it.
"""
import gc
import os
from _collections import deque
from _operator import add
from sys import getrefcount

PIECE = 1 << 18  # Smaller ones need less memory, but the references are counted more often.
LETTER = bytes(range(97, 123)) + bytes(230)
END = b'\x1a'
CODE = bytes(10) + END + bytes(86) + bytes(range(26)) + bytes(133)  # A letter to its number, a line end to 26.


class Cut(list):
    """A state in which some long pattern has its first five letters behind it; tails: what these patterns go on with, and
    how often each was found."""
    __slots__ = ('tails',)


def compare(state, c):
    """The walk leaves a Cut with the letter c, which it has just read: compare the tails with the text from c on. In the
    walk, and only there, this is what state[c] does for a Cut. No tail has more than 15 letters; where fewer are left in
    the piece, it is put off until the next piece is there."""
    global left
    left -= 5 + len(state.tails)
    if left < 0:
        raise OverflowError
    i = len(text) - walk.__length_hint__() - 1
    if i + 15 > len(text):
        late.append((state.tails, text[i:]))
    else:
        for x in state.tails:
            if text.startswith(x, i):
                state.tails[x] += 1
    return row(state, c)


def main(cutting):
    global text, walk, late
    # The names of the busy loops come first: the interpreter is quicker with the first 16 names of a function.
    q = c = h = s = f = a = i = new = fall = after = here = None

    source = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    target = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name = [f for f in os.listdir(source) if f[-3:] == '.in'][0]
    # The text is read in pieces and never held whole: in a sandbox a page of memory used for the first time costs as much
    # as walking hundreds of letters. The first piece holds the patterns, n lines after the line with their number.
    file = os.open(source + '/' + name, os.O_RDONLY)
    stop = os.fstat(file).st_size
    text = os.read(file, PIECE)
    i = text.index(10) + 1
    n = int(text[:i])
    while text.count(10) <= n:
        text += os.read(file, PIECE)
    patterns = text[i:].split(b'\n', n)
    text = patterns.pop() or os.read(file, PIECE)
    start = os.lseek(file, 0, os.SEEK_CUR) - len(text)
    patterns = b'\n'.join(patterns).translate(CODE).split(END)

    # The numbers of the patterns by length, the longest first. So at each depth the patterns that still go on stand in
    # front, and the letters at this depth are a few slices of the patterns of each length written one after another.
    # A pattern of eight letters or more is cut after five when it is probably rare: it has more than five different letters
    # at its beginning, and its first five stand nowhere in a small sample of the text. The machine gets the first four of
    # them as one more pattern of its own, and the fifth leads to a Cut.
    size = len(patterns)
    bins = [[] for i in range(21)]
    tails = {}
    cut = []
    c = (stop - start) // 400 + 1
    sample = {s[i:i + 5] for i in range(start, stop, c) for s in (os.pread(file, 17, i).translate(CODE),) for i in range(13)}
    for i, s in enumerate(patterns):
        c = len(s)
        if c > 7 and cutting and (q := s[:5]) not in sample and len({*s[:8]}) > 5:
            s = s[5:].translate(LETTER)
            if q in tails:
                tails[q][s] = 0
            else:
                tails[q] = {s: 0}
            cut.append((i, q, s))
        else:
            bins[c].append(i)
    if tails:
        bins[4] += range(size, size + len(tails))
        patterns += [q[:4] for q in tails]
    order = []
    groups = []
    for k in range(20, 0, -1):
        if bins[k]:
            order += bins[k]
            groups.append((k, b''.join([patterns[i] for i in bins[k]])))

    # The machine, level by level. here: the state each pattern has reached. A new state starts empty, which also says that
    # it was made in this level; it is filled from the state that stood in its place before, the one it falls back to.
    root = [0] * 26
    root[:] = [root] * 26
    here = [root] * len(patterns)
    states = []
    falls = []
    ends = []
    for k in range(max(groups[0][0], 5) if tails else groups[0][0]):
        column = b''.join([x[k::n] for n, x in groups if n > k])
        ends.append(here[len(column):])
        new = []
        fall = []
        after = []
        if k == 4 and tails:  # The patterns that end here with four letters; those of the cut ones stand last.
            for q, s in zip(ends[4][-len(tails):], tails):
                fall.append(q[s[4]])
                q[s[4]] = h = Cut()
                h.tails = tails[s]
                new.append(h)
        for q, c in zip(here, column):
            h = q[c]
            if h:
                fall.append(h)
                if h.__class__ is Cut:  # The new state ends with the five letters too, so the same is to compare there.
                    s = h.tails
                    h = Cut()
                    h.tails = s
                else:
                    h = []
                q[c] = h
                new.append(h)
            after.append(h)
        deque(map(list.extend, new, fall), 0)
        states += new
        falls += fall
        here = after
    ends.append(here)

    # The walk goes in pieces, so that the list of the states met uses the same memory again. References are counted after
    # each piece; those that are there without a walk come off at the end, once for each piece. So from here on no name
    # but these tables may hold a state.
    c = h = s = f = a = i = None
    q = 0  # The pieces walked.
    before = list(map(getrefcount, states))
    here = None
    s = root
    late = []
    if tails:
        Cut.__getitem__ = compare
    while text:
        start += len(text)
        if start >= stop and text[-1] == 10:
            text = text[:-1]
            if not text:
                break
        met = None
        walk = iter(text.translate(CODE))
        met = [s := s[c] for c in walk]
        s = None
        after = map(getrefcount, states)
        here = list(map(add, here, after) if here else after)
        s = met[-1]
        q += 1
        walk = met = None
        i = late
        late = []
        text = os.read(file, PIECE)
        for h, a in i:
            a += text[:15].partition(b'\n')[0]
            for c in h:
                if a.startswith(c):
                    h[c] += 1
    if tails:
        del Cut.__getitem__
    s = after = None

    # What a state stands for ends with what the state it falls back to stands for. The longest come first. Nobody walks
    # any more, so place 0 of a state now holds its number.
    root[0] = 0
    for h, a, f in zip(states, here, before):
        h[0] = a - q * f
    states.reverse()
    falls.reverse()
    for h, f in zip(states, falls):
        f[0] += h[0]
    counts = [0] * len(patterns)
    ends.reverse()
    i = iter(order)
    for x in ends:
        for h, a in zip(x, i):
            counts[a] = h[0]
    for i, q, s in cut:
        counts[i] = tails[q][s]
    del counts[size:]
    with open(target + '/' + name[:-3] + '.out', 'wb', 0) as file:
        file.write(b'%d\n' * size % tuple(counts))
    os._exit(0)  # Every answer is written and the file closed; the lists are not taken apart.


gc.disable()
bytes(1 << 24)  # A block this large, freed again, tells the C library to keep freed memory for the next list.
row = list.__getitem__
left = 130000  # How much may be compared, in tails, with 5 for the call: then it costs more than whole patterns would.
try:
    main(True)
except OverflowError:  # The sample missed a beginning that comes often. Once more, with every pattern whole.
    del Cut.__getitem__
    main(False)
