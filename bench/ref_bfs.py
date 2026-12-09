import os
import sys
from collections import deque


def shortest_path(grid, width, start, end):
    distance = [-1] * len(grid)
    distance[start] = 0
    queue = deque([start])
    append = queue.append
    pop = queue.popleft
    while queue:
        current = pop()
        if current == end:
            return distance[current]
        depth = distance[current] + 1
        for neighbor in (
            current - 1,
            current + 1,
            current - width,
            current + width,
        ):
            if grid[neighbor] != 35 and distance[neighbor] == -1:
                distance[neighbor] = depth
                append(neighbor)
    return -1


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
            padded.append(b"#" + row + b"#")
        padded.append(border)
        answers.append(str(shortest_path(b"".join(padded), width, start, end)))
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
