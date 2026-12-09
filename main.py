"""64-Maze Blitz entry: bidirectional per-row bigint bit-parallel BFS.

Representation: each grid row is one Python int used as a bitmask.
Bit (C-1-j) is column j, so the leftmost column is the most significant
bit.  A row's mask has a 1 wherever the cell is open ('.', 'S' or 'E').
The search keeps, per side, the set of still-unvisited open cells
(destructive visited: bits are cleared out of the row masks as cells
are reached), and a frontier of one int per row.  One layer expands as:

    horizontal: ((f >> 1) | (f << 1)) & rowmask & open[row]
    vertical:   f & open[row - 1]   and   f & open[row + 1]

No queue, no distance array.  Only rows that hold frontier bits are
touched, so a layer costs one bigint step per active row.

The search runs from BOTH ends at once (S forward, E backward) and
stops at the first frontier-frontier meeting.  Each half-step expands
the smaller frontier one layer.  The meeting rule is exact: the sums
kf+kb grow by exactly 1 per half-step, so the first intersection found
has the minimal sum -- which is the shortest-path length (any
S->cell->E route is >= L, and the shortest path's cell at forward
distance kf sits in both frontiers exactly when kf+kb == L).  The
target bit (E for the forward side, S for the backward side) is
checked before the meeting check in each expansion, so a direct hit
always wins over a meeting sum.  If either frontier empties, the maze
is unreachable (-1).

Why bidirectional (deviation from Opus's "marginal, skip" note):
local profiling showed it wins big exactly where the plain bitset was
only level with the house reference -- open grids, rooms, dense maps
and unreachable pockets (the small side exhausts first) -- while the
single-cell corridor walk only helped the serpentine shape, where the
bidirectional search without the walk is still inside the cap.  The
bidirectional version is faster than the unidirectional bitset in
total local CPU across all 17 verification cases, and both versions
pass every case exactly.

I/O contract (grader): stdin is closed and stdout is never read.  The
program lists /input (exactly one *.in file), derives the case id from
its name, reads /input/<id>.in and writes /output/<id>.out.
"""
import os

# bytes translate table: open cells ('.', 'S', 'E') -> '1', wall '#' -> '0'.
_TR = bytes.maketrans(b'.SE#', b'1110')


def _expand(cur, nxt, cur_rows, open_rows, rows_n, row_mask):
    """Expand one frontier by one layer. Returns the next row list."""
    nxt_rows = []
    nxt_append = nxt_rows.append
    for i in cur_rows:
        f = cur[i]
        cur[i] = 0
        # left/right neighbours inside row i
        h = (((f >> 1) | (f << 1)) & row_mask) & open_rows[i]
        if h:
            open_rows[i] &= ~h
            if not nxt[i]:
                nxt_append(i)
            nxt[i] |= h
        # neighbour in the row above (same columns, no shift)
        if i:
            u = f & open_rows[i - 1]
            if u:
                open_rows[i - 1] &= ~u
                if not nxt[i - 1]:
                    nxt_append(i - 1)
                nxt[i - 1] |= u
        # neighbour in the row below (same columns, no shift)
        if i + 1 < rows_n:
            d = f & open_rows[i + 1]
            if d:
                open_rows[i + 1] &= ~d
                if not nxt[i + 1]:
                    nxt_append(i + 1)
                nxt[i + 1] |= d
    return nxt_rows


def _solve_one(masks, rows_n, cols_n, start_row, start_bit,
               exit_row, exit_bit, row_mask):
    """Shortest steps from S to E in one maze, or -1 if unreachable."""
    f_open = masks[:]
    b_open = masks[:]
    f_cur = [0] * rows_n
    f_nxt = [0] * rows_n
    b_cur = [0] * rows_n
    b_nxt = [0] * rows_n
    f_cur[start_row] = start_bit
    f_open[start_row] &= ~start_bit
    b_cur[exit_row] = exit_bit
    b_open[exit_row] &= ~exit_bit
    f_rows = [start_row]
    b_rows = [exit_row]
    kf = 0
    kb = 0
    while f_rows and b_rows:
        # expand the smaller frontier (by active rows, cheap proxy)
        if len(f_rows) <= len(b_rows):
            kf += 1
            f_rows = _expand(f_cur, f_nxt, f_rows, f_open, rows_n, row_mask)
            if f_nxt[exit_row] & exit_bit:
                return kf
            for i in f_rows:
                if f_nxt[i] & b_cur[i]:
                    return kf + kb
            if not f_rows:
                return -1
            f_cur, f_nxt = f_nxt, f_cur
        else:
            kb += 1
            b_rows = _expand(b_cur, b_nxt, b_rows, b_open, rows_n, row_mask)
            if b_nxt[start_row] & start_bit:
                return kb
            for i in b_rows:
                if b_nxt[i] & f_cur[i]:
                    return kf + kb
            if not b_rows:
                return -1
            b_cur, b_nxt = b_nxt, b_cur
    return -1


def solve_batch(data):
    """Solve a whole batch; return the output bytes (one line per maze)."""
    toks = data.split()
    total = int(toks[0])
    pos = 1
    out = []
    for _ in range(total):
        r_n = int(toks[pos])
        c_n = int(toks[pos + 1])
        pos += 2
        row_mask = (1 << c_n) - 1
        masks = [0] * r_n
        s_row = s_col = e_row = e_col = -1
        for r in range(r_n):
            row = toks[pos]
            pos += 1
            j = row.find(b'S')
            if j >= 0:
                s_row = r
                s_col = j
            j = row.find(b'E')
            if j >= 0:
                e_row = r
                e_col = j
            masks[r] = int(row.translate(_TR), 2)
        s_bit = 1 << (c_n - 1 - s_col)
        e_bit = 1 << (c_n - 1 - e_col)
        try:
            ans = _solve_one(masks, r_n, c_n, s_row, s_bit,
                             e_row, e_bit, row_mask)
        except Exception:
            ans = -1
        out.append(str(ans))
    return ('\n'.join(out) + '\n').encode()


def main():
    try:
        names = [n for n in os.listdir('/input') if n.endswith('.in')]
    except OSError:
        names = []
    if not names:
        return
    name = names[0]
    case_id = name[:-3]
    with open('/input/' + name, 'rb') as f:
        data = f.read()
    try:
        out = solve_batch(data)
    except Exception:
        out = b''
    os.makedirs('/output', exist_ok=True)
    with open('/output/' + case_id + '.out', 'wb') as f:
        f.write(out)


if __name__ == '__main__':
    main()
