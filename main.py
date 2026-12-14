import os

# '.'/'S'/'E' -> '1', '#' and the row-ending '\n' -> '0': the newline becomes
# a padding wall bit at the end of every row, so a flat bitmask of width
# C+1 needs no edge masks (a step right off the last column lands on the
# padding bit, which is never open).
TAB_BIT = bytes.maketrans(b'.#SE\n', b'10110')
# '.' -> 0 open, '#'/'\n' -> 1 wall, 'S' -> 2, 'E' -> 3
TAB_CELL = bytes.maketrans(b'.#SE\n', b'\x00\x01\x02\x03\x01')


def solve(chunk, rows, cols):
    w = cols + 1
    # Open-cell bitmask, built in C: translate the raw bytes to a binary
    # string and let int(..., 2) parse it. Bit (len-1-p) is cell p.
    openm = int(chunk.translate(TAB_BIT), 2)
    spos = chunk.find(83)  # 'S'
    epos = chunk.find(69)  # 'E'
    # Vertex/edge counts of the open-cell graph, also in C via popcounts
    # of shifted masks. Average degree picks the search that fits the
    # maze's shape:
    #   avg degree >= 2.3  -> open rooms/caves/random walls: frontiers are
    #                         wide, so bit-parallel bidirectional BFS
    #                         expands a whole frontier per big-int op.
    #   otherwise          -> perfect/braided/serpentine corridors:
    #                         frontiers stay narrow and distances long,
    #                         so a flat cell BFS wins (a bit frontier
    #                         would pay a full-width big-int op per step
    #                         of a path thousands of steps long).
    verts = openm.bit_count()
    edges = (openm & (openm >> 1)).bit_count() + (openm & (openm >> w)).bit_count()

    if 20 * edges >= 23 * verts:
        # Bit-parallel bidirectional BFS. ua/ub are the cells each side has
        # not visited yet; a new frontier meeting the other side's visited
        # set is exactly the cells of it missing from the other's unvisited
        # set. Sides expand alternately one level at a time, so the first
        # meeting gives da + db (see README for the parity argument).
        n = len(chunk)
        fa = 1 << (n - 1 - spos)
        fb = 1 << (n - 1 - epos)
        ua = openm ^ fa
        ub = openm ^ fb
        da = db = 0
        while True:
            fa = ((fa >> 1) | (fa << 1) | (fa >> w) | (fa << w)) & ua
            da += 1
            if fa & ub != fa:
                return da + db
            if not fa:
                return -1
            ua ^= fa
            fb = ((fb >> 1) | (fb << 1) | (fb >> w) | (fb << w)) & ub
            db += 1
            if fb & ua != fb:
                return da + db
            if not fb:
                return -1
            ub ^= fb

    # Flat padded grid for the cell search: newline bytes are walls, and
    # one wall row above and below keeps p-w / p+w in bounds. A list of
    # ints indexes a little faster than a bytearray in the inner loop.
    grid = list(b'\x01' * w + chunk.translate(TAB_CELL) + b'\x01' * w)
    s = spos + w
    e = epos + w
    grid[e] = 0

    # Corridors: plain level-by-level BFS over the flat grid,
    # queue as a list with a head index.
    queue = [s]
    app = queue.append
    head = 0
    dist = 0
    while head < len(queue):
        end = len(queue)
        dist += 1
        while head < end:
            p = queue[head]
            head += 1
            n = p - 1
            if grid[n] == 0:
                if n == e:
                    return dist
                grid[n] = 2
                app(n)
            n = p + 1
            if grid[n] == 0:
                if n == e:
                    return dist
                grid[n] = 2
                app(n)
            n = p - w
            if grid[n] == 0:
                if n == e:
                    return dist
                grid[n] = 2
                app(n)
            n = p + w
            if grid[n] == 0:
                if n == e:
                    return dist
                grid[n] = 2
                app(n)
    return -1


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), 'rb') as f:
        data = f.read()
    nl = data.find(10)
    total = int(data[:nl])
    pos = nl + 1
    answers = []
    for _ in range(total):
        sp = data.find(32, pos)
        nl = data.find(10, sp)
        rows = int(data[pos:sp])
        cols = int(data[sp + 1:nl])
        start = nl + 1
        size = rows * (cols + 1)
        answers.append(str(solve(data[start:start + size], rows, cols)))
        pos = start + size
    out_name = name[:-3] + '.out' if name.endswith('.in') else name + '.out'
    with open(os.path.join(out_dir, out_name), 'w') as f:
        f.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
