# Draws the wall of the home page and writes it into index.html, between the comments "wall" and "/wall".
# The ridges are Brownian paths added to the outline of a mountain, and the routes are Brownian bridges: random paths
# with a fixed start and a fixed end. The short strokes are the shadow of the rock, longer where the ridge is steeper.
# The colours come from css/style.css. Run: python img/ridges.py
import math, os, random, re

W, H = 720, 950
HERE = os.path.dirname(os.path.abspath(__file__))


def brownian(n, rng):
    w = [0.0]
    for _ in range(n):
        w.append(w[-1] + rng.gauss(0, 1) / math.sqrt(n))
    return w


def bridge(n, rng):
    w = brownian(n, rng)
    return [x - w[-1] * i / n for i, x in enumerate(w)]


def outline(knots, step=2.0):
    """Points along the outline, one for each step, with the direction of the noise: up where it is flat, across where it is steep."""
    out = []
    for (x0, y0), (x1, y1) in zip(knots, knots[1:]):
        length = math.hypot(x1 - x0, y1 - y0)
        steep = abs(y1 - y0) > 2 * abs(x1 - x0)
        n = max(1, int((length if steep else x1 - x0) / step))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, steep) for i in range(n)]
    return out + [(*knots[-1], False)]


def path(points, close=""):
    return "M" + "L".join(f"{x:.0f} {y:.1f}".replace(".0", "") for x, y in points) + close


# from the back to the front: the knots of the outline, the size of the noise, the class, the seed. They go past the
# right side of the drawing, which the page cuts where the window ends.
RIDGES = [
    ([(0, 930), (10, 620), (60, 400), (150, 250), (330, 92), (430, 60), (560, 190), (720, 300), (1100, 420)], 62, "far", 1),
    ([(28, 930), (44, 640), (70, 440), (130, 376), (250, 262), (380, 196), (520, 250), (640, 372), (720, 400), (1100, 560)], 60, "face", 5),
    ([(34, 930), (56, 660), (110, 540), (260, 560), (420, 640), (560, 560), (720, 500), (1100, 620)], 50, "face", 8),
    ([(500, 926), (530, 840), (575, 768), (640, 742), (700, 770), (745, 850), (765, 926)], 20, "face", 12),
    ([(0, 926), (240, 908), (460, 925), (720, 905), (1100, 915)], 16, "ground", 6),
]


TOPS = []  # the points of each ridge, where the routes end


def draw_ridges():
    out = []
    for knots, size, name, seed in RIDGES:
        rng = random.Random(seed)
        line = outline(knots)
        n = len(line) - 1
        points = [(x - 0.35 * size * w, y + 0.5 * size * w) if steep else (x, y + size * w) for (x, y, steep), w in zip(line, bridge(n, rng))]
        TOPS.append(points)
        out.append(f'<path class="{name}" d="{path([(points[0][0], H)] + points + [(points[-1][0], H)], "Z")}"/>')
        if name == "ground":
            continue
        # the shadow: strokes that go down to the right, where the ridge falls to the right
        strokes = []
        for i in range(4, n - 4, 2):
            fall = (points[i + 4][1] - points[i - 4][1]) / 16
            length = 10 + 62 * max(0.0, min(1.6, fall)) * rng.uniform(0.5, 1.15)
            if fall < 0.05:
                if rng.random() < 0.55:
                    continue
                length = rng.uniform(4, 12)
            x, y = points[i]
            if line[i][2]:
                continue
            strokes.append(f"M{x:.0f} {y + 3:.0f}l{length * 0.3:.0f} {length:.0f}")
        out.append(f'<path class="shade" d="{"".join(strokes)}"/>')
        out.append(f'<path class="edge" d="{path(points)}"/>')
    return out


# the routes: number, id of the project, start, end, seed. An end (x, ridge) is the point
# of that ridge. Those of the packages that add methods to `pricer` start
# from the ledge with its name, at the end of the route of FinancialMonteCarlo.jl
LEDGE = (372, 610)
ROUTES = [
    (1, "toolbox", (118, 925), (92, 1), 3),
    (2, "montecarlo", (352, 932), LEDGE, 11),
    (3, "fft", LEDGE, (222, 1), 21),
    (4, "closedforms", LEDGE, (305, 1), 15),
    (5, "vibrato", LEDGE, (424, 0), 8),
    (6, "calibrator", LEDGE, (505, 1), 31),
    (7, "chebyshev", LEDGE, (622, 1), 24),
    (8, "pattern", (592, 912), (640, 3), 9),
]
NAMES = {"toolbox": "FinancialToolbox.jl", "montecarlo": "FinancialMonteCarlo.jl", "fft": "FinancialFFT.jl",
         "closedforms": "FinancialClosedForms.jl", "vibrato": "VibratoMonteCarlo.jl",
         "calibrator": "FinancialCalibrator.jl", "chebyshev": "FinancialChebyshev.jl", "pattern": "PatternVectors.jl"}


def draw_routes():
    out = []
    for number, key, (x0, y0), (x1, y1), seed in ROUTES:
        if y1 < len(TOPS):
            x1, y1 = (round(c) for c in min(TOPS[y1], key=lambda p: abs(p[0] - x1)))
        steps = max(14, int(math.hypot(x1 - x0, y1 - y0) / 11))
        b = bridge(steps, random.Random(seed))
        size = 0.13 * math.hypot(x1 - x0, y1 - y0)
        points = [(x0 + (x1 - x0) * i / steps + size * b[i], y0 + (y1 - y0) * i / steps) for i in range(steps + 1)]
        d = path(points)
        out.append(f'<a href="#{key}" class="route r-{key}" aria-label="Route {number}: {NAMES[key]}">'
                   f'<path class="hit" d="{d}"/><path class="halo" d="{d}"/><path class="rope" d="{d}"/>'
                   f'<circle cx="{x1}" cy="{y1}" r="17"/><text x="{x1}" y="{y1 + 7}">{number}</text></a>')
    x, y = LEDGE
    out.append(f'<g class="ledge"><rect x="{x - 46}" y="{y - 17}" width="92" height="34"/><text x="{x}" y="{y + 7}">pricer</text></g>')
    return out


if __name__ == "__main__":
    svg = [f'<svg class="wall" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax meet" role="group" aria-label="A mountain with eight numbered climbing routes, one for each package. Routes 3 to 7 start where route 2 ends, at a ledge with the name pricer.">',
           *draw_ridges(), *draw_routes(), "</svg>"]
    page = os.path.join(HERE, "..", "index.html")
    text = open(page, encoding="utf-8").read()
    text = re.sub(r"(<!-- wall -->).*?(<!-- /wall -->)", lambda m: m[1] + "\n" + "\n".join(svg) + "\n" + m[2], text, flags=re.S)
    open(page, "w", encoding="utf-8", newline="\n").write(text)
