"""Batch Sudoku solver: bitmask forced moves (naked + hidden singles) with
fewest-candidates depth-first search. Reads /input/<id>.in, writes /output/<id>.out."""
from os import environ, listdir

ROW = [i // 9 for i in range(81)]
COL = [i % 9 for i in range(81)]
BOX = [(i // 27) * 3 + (i % 9) // 3 for i in range(81)]
UNITS = ([[r * 9 + c for c in range(9)] for r in range(9)]
         + [[r * 9 + c for r in range(9)] for c in range(9)]
         + [[(b // 3) * 27 + (b % 3) * 3 + (k // 3) * 9 + k % 3 for k in range(9)] for b in range(9)])
DIGIT = {1 << d: d for d in range(1, 10)}
ALL = 0x3FE


def solve(g, rows, cols, boxes, empties):
    """g: 81 digits (0 = blank); rows/cols/boxes: used-digit masks; empties: blank cells.
    Mutates its arguments; returns the solved grid or None."""
    cand = [0] * 81
    while empties:
        rem = []
        placed = False
        for i in empties:
            r = ROW[i]; c = COL[i]; b = BOX[i]
            m = ALL & ~(rows[r] | cols[c] | boxes[b])
            if not m:
                return None
            if m & (m - 1):
                cand[i] = m
                rem.append(i)
            else:
                g[i] = DIGIT[m]
                rows[r] |= m; cols[c] |= m; boxes[b] |= m
                placed = True
        if placed:
            for i in empties:
                if g[i]:
                    cand[i] = 0
            empties = rem
            continue
        # No naked single: cand is fresh for every blank cell. Look for hidden singles.
        for unit in UNITS:
            once = twice = filled = 0
            for i in unit:
                m = cand[i]
                if m:
                    twice |= once & m
                    once |= m
                else:
                    filled |= 1 << g[i]
            if (once | filled) & ALL != ALL:
                return None
            # Cells filled earlier in this pass leave stale candidates in their
            # peers, so skip digits the unit already holds.
            hidden = once & ~twice & ~filled
            while hidden:
                m = hidden & -hidden
                hidden ^= m
                for i in unit:
                    if cand[i] & m:
                        break
                else:  # its only cell was just filled with another digit
                    return None
                r = ROW[i]; c = COL[i]; b = BOX[i]
                if (rows[r] | cols[c] | boxes[b]) & m:
                    return None
                cand[i] = 0
                g[i] = DIGIT[m]
                rows[r] |= m; cols[c] |= m; boxes[b] |= m
                placed = True
        if placed:
            empties = [i for i in empties if not g[i]]
            continue
        # Branch on the cell with the fewest candidates.
        best = 99
        for i in empties:
            m = cand[i]
            n = bin(m).count("1")
            if n < best:
                best = n; bi = i
                if n == 2:
                    break
        m = cand[bi]
        r = ROW[bi]; c = COL[bi]; b = BOX[bi]
        rest = [i for i in empties if i != bi]
        while m:
            bit = m & -m
            m ^= bit
            g2 = g[:]
            g2[bi] = DIGIT[bit]
            rows2 = rows[:]; cols2 = cols[:]; boxes2 = boxes[:]
            rows2[r] |= bit; cols2[c] |= bit; boxes2[b] |= bit
            res = solve(g2, rows2, cols2, boxes2, rest)
            if res:
                return res
        return None
    return g


def solve_line(line):
    g = [ord(ch) - 48 for ch in line]
    rows = [0] * 9; cols = [0] * 9; boxes = [0] * 9
    empties = []
    for i in range(81):
        v = g[i]
        if v:
            bit = 1 << v
            rows[ROW[i]] |= bit; cols[COL[i]] |= bit; boxes[BOX[i]] |= bit
        else:
            empties.append(i)
    res = solve(g, rows, cols, boxes, empties)
    return "".join(map(str, res))


def main():
    in_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    for name in listdir(in_dir):
        if not name.endswith(".in"):
            continue
        with open(in_dir + "/" + name) as f:
            lines = f.read().split()
        n = int(lines[0])
        out = [solve_line(lines[k]) for k in range(1, n + 1)]
        with open(out_dir + "/" + name[:-3] + ".out", "w") as f:
            f.write("\n".join(out) + "\n")


main()
