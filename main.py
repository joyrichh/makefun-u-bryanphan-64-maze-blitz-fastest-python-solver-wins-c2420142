import os
import sys

# Single distance list, sign/offset encoded:
#   35            = wall (byte value, from list(grid))
#   46/83/69      = unvisited open / S / E (byte values)
#   -(k+1)        = visited by A (start side) at distance k
#   100000+(k+1)  = visited by B (end side) at distance k


def shortest_path(grid, width, start, end):
    dist = list(grid)
    dist[start] = -1
    dist[end] = 100001
    fa = [start]
    fb = [end]
    da = 0
    db = 0
    best = 10 ** 9

    while fa and fb:
        nxt = []
        append = nxt.append
        if len(fa) <= len(fb):
            depth = da + 1
            neg = -depth - 1
            for current in fa:
                neighbor = current - 1
                x = dist[neighbor]
                if x == 46:
                    dist[neighbor] = neg
                    append(neighbor)
                elif x >= 100000:
                    candidate = depth + x - 100001
                    if candidate < best:
                        best = candidate
                neighbor = current + 1
                x = dist[neighbor]
                if x == 46:
                    dist[neighbor] = neg
                    append(neighbor)
                elif x >= 100000:
                    candidate = depth + x - 100001
                    if candidate < best:
                        best = candidate
                neighbor = current - width
                x = dist[neighbor]
                if x == 46:
                    dist[neighbor] = neg
                    append(neighbor)
                elif x >= 100000:
                    candidate = depth + x - 100001
                    if candidate < best:
                        best = candidate
                neighbor = current + width
                x = dist[neighbor]
                if x == 46:
                    dist[neighbor] = neg
                    append(neighbor)
                elif x >= 100000:
                    candidate = depth + x - 100001
                    if candidate < best:
                        best = candidate
            fa = nxt
            da = depth
        else:
            depth = db + 1
            pos = 100000 + depth + 1
            for current in fb:
                neighbor = current - 1
                x = dist[neighbor]
                if x == 46:
                    dist[neighbor] = pos
                    append(neighbor)
                elif x < 0:
                    candidate = depth - x - 1
                    if candidate < best:
                        best = candidate
                neighbor = current + 1
                x = dist[neighbor]
                if x == 46:
                    dist[neighbor] = pos
                    append(neighbor)
                elif x < 0:
                    candidate = depth - x - 1
                    if candidate < best:
                        best = candidate
                neighbor = current - width
                x = dist[neighbor]
                if x == 46:
                    dist[neighbor] = pos
                    append(neighbor)
                elif x < 0:
                    candidate = depth - x - 1
                    if candidate < best:
                        best = candidate
                neighbor = current + width
                x = dist[neighbor]
                if x == 46:
                    dist[neighbor] = pos
                    append(neighbor)
                elif x < 0:
                    candidate = depth - x - 1
                    if candidate < best:
                        best = candidate
            fb = nxt
            db = depth
        if da + db >= best:
            break

    return best if best < 10 ** 9 else -1


def solve(data):
    tokens = iter(data.split())
    count = next(tokens, None)
    if count is None:
        return b""
    answers = []
    for _ in range(int(count)):
        rows = int(next(tokens))
        columns = int(next(tokens))
        width = columns + 2
        border = b"#" * width
        padded = [border]
        start = -1
        end = -1
        for row_index in range(rows):
            row = next(tokens)
            offset = (row_index + 1) * width + 1
            if start == -1:
                column = row.find(b"S")
                if column != -1:
                    start = offset + column
            if end == -1:
                column = row.find(b"E")
                if column != -1:
                    end = offset + column
            padded.append(b"#" + row.replace(b"S", b".").replace(b"E", b".") + b"#")
        padded.append(border)
        grid = b"".join(padded)
        answers.append(str(shortest_path(grid, width, start, end)))
    return ("\n".join(answers) + "\n").encode("ascii")


def main():
    if os.path.isdir("/input"):
        for filename in sorted(os.listdir("/input")):
            path = os.path.join("/input", filename)
            if os.path.isfile(path):
                with open(path, "rb") as source:
                    answer = solve(source.read())
                os.makedirs("/output", exist_ok=True)
                output = os.path.splitext(filename)[0] + ".out"
                with open(os.path.join("/output", output), "wb") as target:
                    target.write(answer)
                return
    sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
