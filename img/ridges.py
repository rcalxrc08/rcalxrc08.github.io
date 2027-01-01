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


# the routes: number, id of the project, start, end, seed. An end (x, ridge) is the point of that ridge. Those of the
# packages that add methods to `pricer` start from the ledge, at the end of the route of FinancialMonteCarlo.jl
LEDGE = (372, 610)
ROUTES = [
    (1, "toolbox", (118, 925), (70, 1), 3),
    (2, "montecarlo", (352, 932), LEDGE, 11),
    (3, "fft", LEDGE, (268, 1), 2),
    (4, "vibrato", LEDGE, (424, 0), 55),
    (5, "calibrator", LEDGE, (530, 1), 303),
    (6, "pattern", (592, 912), (640, 3), 9),
    (8, "chebyshev", LEDGE, (640, 1), 49),
]
# FinancialClosedForms.jl uses both FinancialToolbox.jl and FinancialMonteCarlo.jl: its route leaves route 1 at the
# height LEAVE, meets the line that comes from the ledge at MEET, and goes up alone
LEAVE, MEET, TOP = 655, (172, 505), (168, 1)
NAMES = {"toolbox": "FinancialToolbox.jl", "montecarlo": "FinancialMonteCarlo.jl", "fft": "FinancialFFT.jl",
         "closedforms": "FinancialClosedForms.jl", "vibrato": "VibratoMonteCarlo.jl",
         "calibrator": "FinancialCalibrator.jl", "chebyshev": "FinancialChebyshev.jl", "pattern": "PatternVectors.jl"}


def top(x, ridge):
    return tuple(round(c) for c in min(TOPS[ridge], key=lambda p: abs(p[0] - x)))


def wander(start, end, seed, size=0.13, step=11):
    """A Brownian bridge from `start` to `end`."""
    (x0, y0), (x1, y1) = start, end
    length = math.hypot(x1 - x0, y1 - y0)
    steps = max(10, int(length / step))
    b, a = bridge(steps, random.Random(seed)), bridge(steps, random.Random(seed + 100))
    flat = abs(y1 - y0) < abs(x1 - x0)  # a flat line wanders up and down, a steep one left and right
    return [(x0 + (x1 - x0) * i / steps + (0 if flat else size * length * b[i]),
             y0 + (y1 - y0) * i / steps + (size * length * b[i] if flat else 0)) for i in range(steps + 1)]


def route(number, key, d, end):
    (x, y) = end
    return (f'<a href="#{key}" class="route r-{key}" aria-label="Route {number}: {NAMES[key]}">'
            f'<path class="hit" d="{d}"/><path class="rope" d="{d}"/>'
            f'<circle cx="{x}" cy="{y}" r="17"/><text x="{x}" y="{y + 7}">{number}</text></a>')


def draw_routes():
    lines, ends = {}, {}
    for number, key, start, end, seed in ROUTES:
        ends[key] = top(*end) if end[1] < len(TOPS) else end
        lines[key] = wander(start, ends[key], seed)
    d = {key: path(points) for key, points in lines.items()}
    shared = [p for p in lines["toolbox"] if p[1] >= LEAVE]
    ends["closedforms"] = top(*TOP)
    d["closedforms"] = (path(shared + wander(shared[-1], MEET, 4)[1:] + wander(MEET, ends["closedforms"], 15)[1:])
                        + path(wander(LEDGE, MEET, 6)))
    numbers = {"closedforms": 7, **{key: number for number, key, *_ in ROUTES}}
    # the outlines first, so that the routes join where they meet. Route 2 is the last: its number is the ledge.
    order = sorted(d, key=lambda key: (key == "montecarlo", key != "closedforms", numbers[key]))
    return [f'<path class="halo" d="{"".join(d.values())}"/>'] + [route(numbers[key], key, d[key], ends[key]) for key in order]


if __name__ == "__main__":
    svg = [f'<svg class="wall" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax meet" role="group" aria-label="A mountain with eight numbered climbing routes, one for each package. Routes 3, 4, 5, 7 and 8 start from the ledge where route 2 ends. Route 7 also shares the first part of route 1.">',
           *draw_ridges(), *draw_routes(), "</svg>"]
    page = os.path.join(HERE, "..", "index.html")
    text = open(page, encoding="utf-8").read()
    text = re.sub(r"(<!-- wall -->).*?(<!-- /wall -->)", lambda m: m[1] + "\n" + "\n".join(svg) + "\n" + m[2], text, flags=re.S)
    open(page, "w", encoding="utf-8", newline="\n").write(text)
