# Draws the two figures of the section on the research and writes them into index.html, like img/ridges.py.
# Run: python img/research.py
import math, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__))


def line(points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)


# the paths of the figure: class of the colour, seed, and the jumps (date: size)
PATHS = [("one", 7, {96: 1.15, 158: 0.6}), ("two", 12, {70: -0.9, 206: 1.1}), ("three", 5, {120: -1.2, 236: -0.75})]


def saltando():
    """Three paths of a jump diffusion, with what each one can do after its last jump, and the law of its end."""
    w, h, n = 560, 390, 300
    left, right, scale, middle = 10, 420, 45, 190
    sigma = 1.0
    step = sigma / math.sqrt(n)
    px = lambda i: left + (right - left) * i / n
    py = lambda x: middle - scale * x
    fans, walks, bells = [], [], []
    for name, seed, jumps in PATHS:
        rng = random.Random(seed)
        x, piece = 0.0, [(px(0), py(0.0))]
        last = max(jumps)
        for i in range(1, last + 1):
            x += step * rng.gauss(0, 1)
            piece.append((px(i), py(x)))
            if i in jumps:
                walks.append(f'<path class="walk {name}" d="{line(piece)}"/>')
                walks.append(f'<path class="jump {name}" d="{line([(px(i), py(x)), (px(i), py(x + jumps[i]))])}"/>')
                x += jumps[i]
                piece = [(px(i), py(x))]
        for _ in range(16):
            y, points = x, [(px(last), py(x))]
            for i in range(last + 1, n + 1):
                y += step * rng.gauss(0, 1)
                if i % 2 == 0:
                    points.append((px(i), py(y)))
            fans.append(f'<path class="maybe {name}" d="{line(points)}"/>')
        walks.append(f'<circle class="mark {name}" cx="{px(last):.1f}" cy="{py(x):.1f}" r="6"/>')
        # the density at maturity: narrower and higher when the last jump is later
        s = sigma * math.sqrt((n - last) / n)
        bell = [(right + 58 / s * math.exp(-0.5 * (z / 20) ** 2), py(x + s * z / 20)) for z in range(-58, 59, 2)]
        bells.append(f'<path class="bell {name}" d="{line(bell)}Z"/>')
    head = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Three paths with jumps, in three colours. After the last jump of each one many continuations are drawn, and at maturity their bell-shaped law: three bells with different centres and widths.">',
            f'<path class="axis" d="M{right} 12V{h - 36}"/>']
    return head + fans + walks + bells + [f'<text class="mid" x="{right}" y="{h - 12}">maturity</text>', "</svg>"]


def spectral():
    """2n + 1 holds on the row of order n."""
    w, h, rows, gap = 560, 380, 5, 40
    centre, out = 272, []
    for n in range(1, rows + 1):
        y = 30 + (n - 1) * 70
        for k in range(-n, n + 1):
            out.append(f'<circle class="hold" cx="{centre + k * gap * 0.84:.0f}" cy="{y}" r="9"/>')
        out.append(f'<text x="0" y="{y + 5}">order {n}</text><text class="end" x="{w}" y="{y + 5}">{2 * n + 1} prices</text>')
    head = f'<svg viewBox="0 0 {w} {h - 40}" role="img" aria-label="Order 1 needs 3 prices, order 2 needs 5, order 3 needs 7, order 4 needs 9 and order 5 needs 11.">'
    return [head] + out + ["</svg>"]


if __name__ == "__main__":
    page = os.path.join(HERE, "..", "index.html")
    text = open(page, encoding="utf-8").read()
    for name, svg in (("saltando", saltando()), ("spectral", spectral())):
        text = re.sub(rf"(<!-- {name} -->).*?(<!-- /{name} -->)", lambda m: m[1] + "\n" + "\n".join(svg) + "\n" + m[2], text, flags=re.S)
    open(page, "w", encoding="utf-8", newline="\n").write(text)
