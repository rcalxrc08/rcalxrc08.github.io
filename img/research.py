# Draws the two figures of the section on the research and writes them into index.html, like img/ridges.py.
# Run: python img/research.py
import math, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__))


def line(points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)


def saltando():
    """A jump diffusion: Brownian motion and two jumps, the paths it can take after the last one, and their law at T."""
    w, h, n = 560, 380, 300
    left, right, scale, middle = 10, 430, 62, 190
    rng = random.Random(7)
    sigma, jumps = 1.0, {96: 1.15, 186: -1.75}
    step = sigma / math.sqrt(n)
    px = lambda i: left + (right - left) * i / n
    py = lambda x: middle - scale * x
    out, x, piece = [], 0.0, [(px(0), py(0.0))]
    for i in range(1, max(jumps) + 1):
        x += step * rng.gauss(0, 1)
        piece.append((px(i), py(x)))
        if i in jumps:
            out.append(f'<path class="walk" d="{line(piece)}"/>')
            out.append(f'<path class="jump" d="{line([(px(i), py(x)), (px(i), py(x + jumps[i]))])}"/>')
            x += jumps[i]
            piece = [(px(i), py(x))]
    last = max(jumps)
    for _ in range(26):
        y, points = x, [(px(last), py(x))]
        for i in range(last + 1, n + 1):
            y += step * rng.gauss(0, 1)
            if i % 2 == 0:
                points.append((px(i), py(y)))
        out.append(f'<path class="maybe" d="{line(points)}"/>')
    s = sigma * math.sqrt((n - last) / n)
    bell = [(right + 100 * math.exp(-0.5 * (z / 20) ** 2), py(x + s * z / 20)) for z in range(-64, 65, 2)]
    head = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="A path with two jumps. After the last jump many continuations are drawn, and at the end their bell-shaped law.">',
            f'<path class="axis" d="M{right} 20V{h - 40}M{px(last):.1f} 20V{h - 40}"/>']
    tail = [f'<path class="bell" d="{line(bell)}Z"/>', f'<circle class="mark" cx="{px(last):.1f}" cy="{py(x):.1f}" r="6"/>',
            f'<text class="mid" x="{px(last):.0f}" y="{h - 14}">last jump</text><text class="mid" x="{right}" y="{h - 14}">maturity</text>', "</svg>"]
    return head + out + tail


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
