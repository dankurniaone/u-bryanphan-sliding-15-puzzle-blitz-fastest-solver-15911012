import os
import sys
import lzma
import base64

# Exact solver for batches of 4x4 sliding 15-puzzles.
#
# The lower bound is the best of five additive pattern-database
# partitions of the fifteen tiles into three groups of five.  For one
# partition, each table holds, for every placement of its five tiles,
# the fewest moves of those tiles that bring them home (the blank may
# end anywhere), minus the group's Manhattan distance.  The bound for
# a partition is the whole board's Manhattan distance plus the three
# table residuals, which never overshoots: every move slides one
# tile, that tile belongs to exactly one group in a partition, and the
# group needs at least as many of its own moves as its table says.
# Taking the largest bound over the five partitions keeps it exact.
#
# Search is iterative-deepening depth-first on that bound, with a
# transposition table per round so a board reached again at no fewer
# moves is not opened twice.  The answer printed for a board is the
# first bound at which the solved board is reached, and every smaller
# bound was searched in full first, so it is the fewest moves.
#
# tables.txt holds the fifteen residual tables, each indexed by the
# five tile positions packed four bits apiece, lzma-compressed and
# written in base85, one table per line.

PARTITIONS = (
    ((1, 2, 3, 4, 5), (6, 7, 8, 9, 10), (11, 12, 13, 14, 15)),
    ((1, 2, 3, 5, 6), (4, 7, 8, 11, 12), (9, 10, 13, 14, 15)),
    ((1, 2, 5, 6, 9), (3, 4, 7, 8, 12), (10, 11, 13, 14, 15)),
    ((1, 2, 3, 9, 10), (4, 5, 6, 7, 8), (11, 12, 13, 14, 15)),
    ((1, 2, 6, 7, 11), (3, 4, 8, 12, 15), (5, 9, 10, 13, 14)),
)

NEIGHBORS = []
for cell in range(16):
    row, col = divmod(cell, 4)
    near = []
    if row > 0:
        near.append(cell - 4)
    if row < 3:
        near.append(cell + 4)
    if col > 0:
        near.append(cell - 1)
    if col < 3:
        near.append(cell + 1)
    NEIGHBORS.append(tuple(near))

# MD[tile][cell]: Manhattan distance from cell to the tile's home.
MD = [[0] * 16 for _ in range(16)]
for tile in range(1, 16):
    home_row, home_col = divmod(tile - 1, 4)
    for cell in range(16):
        row, col = divmod(cell, 4)
        MD[tile][cell] = abs(row - home_row) + abs(col - home_col)

# For each tile, the (table index, bit shift) of its slot in each of
# the five partitions, so a move updates five packed codes.
TILE_SLOTS = [None] * 16
for tile in range(1, 16):
    slots = []
    for part_index, groups in enumerate(PARTITIONS):
        for group_index, group in enumerate(groups):
            if tile in group:
                slots.append((part_index * 3 + group_index,
                              4 * group.index(tile)))
    TILE_SLOTS[tile] = tuple(slots)


def load_tables():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "tables.txt"), "rb") as handle:
        lines = handle.read().split()
    return [lzma.decompress(base64.b85decode(line)) for line in lines]


TABLES = load_tables()


def solve(board):
    pos = [0] * 16
    for cell, tile in enumerate(board):
        pos[tile] = cell
    manh = 0
    for tile in range(1, 16):
        manh += MD[tile][pos[tile]]
    codes = [0] * 15
    res = [0] * 15
    for part_index, groups in enumerate(PARTITIONS):
        for group_index, group in enumerate(groups):
            code = 0
            for slot, tile in enumerate(group):
                code |= pos[tile] << (4 * slot)
            index = part_index * 3 + group_index
            codes[index] = code
            res[index] = TABLES[index][code]
    ressum = [res[p * 3] + res[p * 3 + 1] + res[p * 3 + 2]
              for p in range(5)]
    bound = manh + max(ressum)
    blank = pos[0]
    packed = 0
    for cell, tile in enumerate(board):
        packed |= tile << (4 * cell)
    sys.setrecursionlimit(10000)

    while True:
        seen = {}
        next_bound = [1 << 30]

        def dfs(blank, prev, depth, manh, packed, bound=bound):
            best = ressum[0]
            if ressum[1] > best:
                best = ressum[1]
            if ressum[2] > best:
                best = ressum[2]
            if ressum[3] > best:
                best = ressum[3]
            if ressum[4] > best:
                best = ressum[4]
            bound_here = manh + best
            total = depth + bound_here
            if total > bound:
                if total < next_bound[0]:
                    next_bound[0] = total
                return False
            if bound_here == 0:
                return True
            if seen.get(packed, 999) <= depth:
                return False
            seen[packed] = depth
            for near in NEIGHBORS[blank]:
                if near == prev:
                    continue
                tile = board[near]
                (i0, s0), (i1, s1), (i2, s2), (i3, s3), (i4, s4) = \
                    TILE_SLOTS[tile]
                move = blank - near
                oc0 = codes[i0]; or0 = res[i0]
                nc0 = oc0 + (move << s0); nr0 = TABLES[i0][nc0]
                oc1 = codes[i1]; or1 = res[i1]
                nc1 = oc1 + (move << s1); nr1 = TABLES[i1][nc1]
                oc2 = codes[i2]; or2 = res[i2]
                nc2 = oc2 + (move << s2); nr2 = TABLES[i2][nc2]
                oc3 = codes[i3]; or3 = res[i3]
                nc3 = oc3 + (move << s3); nr3 = TABLES[i3][nc3]
                oc4 = codes[i4]; or4 = res[i4]
                nc4 = oc4 + (move << s4); nr4 = TABLES[i4][nc4]
                codes[i0] = nc0; res[i0] = nr0; ressum[0] += nr0 - or0
                codes[i1] = nc1; res[i1] = nr1; ressum[1] += nr1 - or1
                codes[i2] = nc2; res[i2] = nr2; ressum[2] += nr2 - or2
                codes[i3] = nc3; res[i3] = nr3; ressum[3] += nr3 - or3
                codes[i4] = nc4; res[i4] = nr4; ressum[4] += nr4 - or4
                board[blank] = tile
                board[near] = 0
                if dfs(near, blank, depth + 1,
                       manh + MD[tile][blank] - MD[tile][near],
                       packed ^ (tile << (4 * blank))
                       ^ (tile << (4 * near))):
                    return True
                board[blank] = 0
                board[near] = tile
                codes[i0] = oc0; res[i0] = or0; ressum[0] += or0 - nr0
                codes[i1] = oc1; res[i1] = or1; ressum[1] += or1 - nr1
                codes[i2] = oc2; res[i2] = or2; ressum[2] += or2 - nr2
                codes[i3] = oc3; res[i3] = or3; ressum[3] += or3 - nr3
                codes[i4] = oc4; res[i4] = or4; ressum[4] += or4 - nr4
            return False

        if dfs(blank, -1, 0, manh, packed):
            return bound
        bound = next_bound[0]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name)) as handle:
        numbers = [int(word) for word in handle.read().split()]
    answers = []
    for start in range(0, len(numbers), 16):
        answers.append(str(solve(numbers[start:start + 16])))
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as handle:
        handle.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
