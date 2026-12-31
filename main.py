"""Count every pattern of a list in one text (make.fun, Pattern Matching Sprint).

One Aho-Corasick machine, whose states are plain lists of their 26 next states. The text is walked in one list
comprehension that keeps every state it meets; how often a state was met is then the number of references to it.
"""
import gc
import os
from _collections import deque
from _operator import add, sub
from sys import getrefcount

PIECE = 1 << 20
END = b'\x1a'
CODE = bytes(10) + END + bytes(86) + bytes(range(26)) + bytes(133)  # A letter to its number, a line end to 26.


def main():
    # The names of the busy loops come first: the interpreter is quicker with the first 16 names of a function.
    q = c = h = s = f = a = i = new = fall = after = here = None

    source = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    target = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name = [f for f in os.listdir(source) if f[-3:] == '.in'][0]
    with open(source + '/' + name, 'rb', 0) as file:
        text = file.read()
    stop = len(text) - (text[-1] == 10)
    text = text.translate(CODE)
    start = text.rindex(26, 0, stop) + 1
    patterns = text[text.index(26) + 1:start - 1].split(END)

    # The numbers of the patterns by length, the longest first. So at each depth the patterns that still go on stand in
    # front, and the letters at this depth are a few slices of the patterns of each length written one after another.
    size = len(patterns)
    bins = [[] for i in range(21)]
    for i, s in enumerate(patterns):
        bins[len(s)].append(i)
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
    here = [root] * size
    states = []
    falls = []
    ends = []
    for k in range(groups[0][0]):
        column = b''.join([x[k::n] for n, x in groups if n > k])
        ends.append(here[len(column):])
        new = []
        fall = []
        after = []
        for q, c in zip(here, column):
            h = q[c]
            if h:
                fall.append(h)
                q[c] = h = []
                new.append(h)
            after.append(h)
        deque(map(list.extend, new, fall), 0)
        states += new
        falls += fall
        here = after
    ends.append(here)

    # The walk goes in pieces, so that the list of the states met uses the same memory again. References are counted after
    # each piece; those that are there without a walk come off.
    before = list(map(getrefcount, states))
    here = None
    s = root
    for i in range(start, stop, PIECE):
        met = None
        met = [s := s[c] for c in text[i:min(i + PIECE, stop)]]
        s = None
        after = map(sub, map(getrefcount, states), before)
        here = list(map(add, here, after) if here else after)
        s = met[-1]
    s = after = None

    # What a state stands for ends with what the state it falls back to stands for. The longest come first. Nobody walks
    # any more, so place 0 of a state now holds its number.
    root[0] = 0
    for h, a in zip(states, here):
        h[0] = a
    states.reverse()
    falls.reverse()
    for h, f in zip(states, falls):
        f[0] += h[0]
    counts = [0] * size
    ends.reverse()
    i = iter(order)
    for x in ends:
        for h, a in zip(x, i):
            counts[a] = h[0]
    with open(target + '/' + name[:-3] + '.out', 'wb', 0) as file:
        file.write(b'%d\n' * size % tuple(counts))
    os._exit(0)  # Every answer is written and the file closed; the lists are not taken apart.


gc.disable()
bytes(1 << 24)  # A block this large, freed again, tells the C library to keep freed memory for the next list.
main()
