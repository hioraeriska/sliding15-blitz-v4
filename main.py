import lzma
import os
import sys
from base64 import b64decode

PARTS = (
    ((1, 2, 5, 6, 9), (3, 4, 7, 8, 12), (10, 11, 13, 14, 15)),
    ((1, 2, 3, 4, 8), (5, 6, 7, 10, 11), (9, 12, 13, 14, 15)),
)
GOAL = sum(t << (4 * (t - 1)) for t in range(1, 16))
TCELL = [(p % 4) * 4 + p // 4 for p in range(16)]

MD = [0] * 256
for _t in range(16):
    for _p in range(16):
        MD[_t * 16 + _p] = abs((_t - 1) // 4 - _p // 4) + abs((_t - 1) % 4 - _p % 4) if _t else 0

NB = []
for _b in range(16):
    _r, _c = divmod(_b, 4)
    _ns = []
    if _r > 0:
        _ns.append((_b - 4, 4 * (_b - 4)))
    if _r < 3:
        _ns.append((_b + 4, 4 * (_b + 4)))
    if _c > 0:
        _ns.append((_b - 1, 4 * (_b - 1)))
    if _c < 3:
        _ns.append((_b + 1, 4 * (_b + 1)))
    NB.append(tuple(_ns))

SLOTS = []
for _part in PARTS:
    _slot = {}
    for _gi, _g in enumerate(_part):
        for _i, _t in enumerate(_g):
            _slot[_t] = (_gi, 4 * _i + 2)
    SLOTS.append(_slot)

# A table index packs the blank row in the low two bits, then the five
# group tile positions in nibbles above it.  DELTA gives, for a tile
# sliding into the blank, the Manhattan change and the twelve index
# changes: two partitions, each read directly and under transpose
# mirror, three groups per reading.
DELTA = [None] * 4096
for _t in range(1, 16):
    _gr, _gc = divmod(_t - 1, 4)
    _tt = _gc * 4 + _gr + 1
    for _blank in range(16):
        for _nb, _ in NB[_blank]:
            _dcs = []
            for _pi in range(2):
                _gi, _sh = SLOTS[_pi][_t]
                _dc = [_nb // 4 - _blank // 4] * 3
                _dc[_gi] += (_blank - _nb) << _sh
                _dcs += _dc
                _gi2, _sh2 = SLOTS[_pi][_tt]
                _tb, _tnb = TCELL[_blank], TCELL[_nb]
                _dc = [_tnb // 4 - _tb // 4] * 3
                _dc[_gi2] += (_tb - _tnb) << _sh2
                _dcs += _dc
            DELTA[(_t * 16 + _blank) * 16 + _nb] = (
                MD[_t * 16 + _blank] - MD[_t * 16 + _nb], *_dcs)

TABS = None


def load_tables():
    global TABS
    if TABS is not None:
        return
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "tables.txt"), "rb") as fh:
        lines = fh.read().split()
    TABS = [lzma.decompress(b64decode(line)) for line in lines]


def initial_state(board):
    pos = [0] * 16
    for p, t in enumerate(board):
        pos[t] = p
    md = 0
    for t in range(1, 16):
        md += MD[t * 16 + pos[t]]
    pp = [0] * 16
    for t in range(16):
        tt = ((t - 1) % 4) * 4 + (t - 1) // 4 + 1 if t else 0
        pp[tt] = TCELL[pos[t]]
    codes = []
    esums = []
    for pi, part in enumerate(PARTS):
        for src in (pos, pp):
            total = 0
            for gi, g in enumerate(part):
                code = src[0] // 4
                for i, t in enumerate(g):
                    code |= src[t] << (4 * i + 2)
                codes.append(code)
                total += TABS[pi * 3 + gi][code]
            esums.append(total)
    bint = 0
    for p, t in enumerate(board):
        bint |= t << (4 * p)
    start = (bint, pos[0], -1, 0, md, *codes)
    return start, md + 2 * max(esums)


def solve(board):
    load_tables()
    start, h = initial_state(board)
    buckets = [[[] for _ in range(90)] for _ in range(160)]
    buckets[h][0].append(start)
    closed = {start[0]: 0}
    cget = closed.get
    f = h
    curg = 0
    a0, a1, a2, b0, b1, b2 = TABS
    delta, nbtab, goal = DELTA, NB, GOAL
    while True:
        while not buckets[f][curg]:
            if curg > 0:
                curg -= 1
                continue
            f += 1
            curg = 89
            while curg > 0 and not buckets[f][curg]:
                curg -= 1
        node = buckets[f][curg].pop()
        (bint, blank, prev, g, md,
         c0, c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11) = node
        if cget(bint, 999) < g:
            continue
        if bint == goal:
            return g
        ng = g + 1
        bshift = 4 * blank
        for nb, nbshift in nbtab[blank]:
            if nb == prev:
                continue
            t = (bint >> nbshift) & 15
            nbint = bint + (t << bshift) - (t << nbshift)
            if cget(nbint, 999) <= ng:
                continue
            closed[nbint] = ng
            (dmd, dc0, dc1, dc2, dc3, dc4, dc5,
             dc6, dc7, dc8, dc9, dc10, dc11) = delta[(t * 16 + blank) * 16 + nb]
            nmd = md + dmd
            nc0 = c0 + dc0
            nc1 = c1 + dc1
            nc2 = c2 + dc2
            nc3 = c3 + dc3
            nc4 = c4 + dc4
            nc5 = c5 + dc5
            nc6 = c6 + dc6
            nc7 = c7 + dc7
            nc8 = c8 + dc8
            nc9 = c9 + dc9
            nc10 = c10 + dc10
            nc11 = c11 + dc11
            e = a0[nc0] + a1[nc1] + a2[nc2]
            e2 = a0[nc3] + a1[nc4] + a2[nc5]
            if e2 > e:
                e = e2
            e2 = b0[nc6] + b1[nc7] + b2[nc8]
            if e2 > e:
                e = e2
            e2 = b0[nc9] + b1[nc10] + b2[nc11]
            if e2 > e:
                e = e2
            nf = ng + nmd + 2 * e
            buckets[nf][ng].append(
                (nbint, nb, blank, ng, nmd,
                 nc0, nc1, nc2, nc3, nc4, nc5, nc6, nc7, nc8, nc9, nc10, nc11))
            if nf < f:
                f = nf
                curg = ng
            elif nf == f and ng > curg:
                curg = ng


def solve_easy(board, md):
    # Manhattan-only A* for near-solved boards; avoids loading tables.
    import heapq

    pos = [0] * 16
    for p, t in enumerate(board):
        pos[t] = p
    bint = 0
    for p, t in enumerate(board):
        bint |= t << (4 * p)
    heap = [(md, 0, bint, pos[0], -1, md)]
    closed = {bint: 0}
    while heap:
        _f, neg_g, bint, blank, prev, md = heapq.heappop(heap)
        g = -neg_g
        if bint == GOAL:
            return g
        ng = g + 1
        for nb, nbshift in NB[blank]:
            if nb == prev:
                continue
            t = (bint >> nbshift) & 15
            nbint = bint + (t << (4 * blank)) - (t << nbshift)
            if closed.get(nbint, 999) <= ng:
                continue
            closed[nbint] = ng
            nmd = md + MD[t * 16 + blank] - MD[t * 16 + nb]
            heapq.heappush(heap, (ng + nmd, -ng, nbint, nb, blank, nmd))


def board_md(board):
    pos = [0] * 16
    for p, t in enumerate(board):
        pos[t] = p
    return sum(MD[t * 16 + pos[t]] for t in range(1, 16))


def main():
    in_dir = "/input"
    names = []
    if os.path.isdir(in_dir):
        names = [n for n in sorted(os.listdir(in_dir)) if n.endswith(".in")]
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()
        name = None
    nums = [int(x) for x in data.split()]
    answers = []
    for i in range(0, len(nums) - 15, 16):
        board = nums[i:i + 16]
        md = board_md(board)
        if md <= 22:
            answers.append(str(solve_easy(board, md)))
        else:
            answers.append(str(solve(board)))
    text = "\n".join(answers)
    if text:
        text += "\n"
    if name is not None:
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", name[:-3] + ".out"), "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
