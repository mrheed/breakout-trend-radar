import glob, json, math, os
from statistics import median as md

# Logistic weights over F(); fitted on the 12 practice weeks (see README).
W = [1.758, 0.6267, -9.422, 0.9473, -1.179, 1.208, 0.4767, 3.77, -1.614, -0.4371, 5.416, 10.6, 2.18, 2.664, 0.414, -0.07343, 0.02647, -0.05007, 0.9154]


def theil(y):
    return md([(y[j] - y[i]) / (j - i) for i in range(len(y)) for j in range(i + 1, len(y))]) if len(y) > 2 else 0.0


def line(y):
    s = theil(y)
    n = len(y) - 1
    return s, md([v - s * (i - n) for i, v in enumerate(y)])


def drift(gs):
    # median 14-day OLS log slope of established games: platform drift
    S = []
    for g in gs:
        d = g['daily_visits']
        if len(d) == 14 and min(d) > 4 and g['days_since_release'] >= 30:
            y = [math.log(x) for x in d]
            S.append(sum((i - 6.5) * (v - sum(y) / 14) for i, v in enumerate(y)) / 227.5)
    return md(S) if S else 0.0


def F(g, D):
    d = g['daily_visits']
    a = g['days_since_release']
    v = g['visits']
    l = [math.log(x + 1) for x in d[-min(a, len(d)):]]
    n = len(l) - 1
    w = l[-8:]
    s, c = line(w)
    t, c2 = line(l)
    r = [x - c2 - t * (i - n) for i, x in enumerate(l)]
    need = math.log(1e5 - v)
    k = max(-.15, min(.15, s * .6))
    lf = math.log(g['favorites'] / max(v, 1) + .005)
    ls = math.log(max(g['avg_session_min'], .1))
    a4 = float(a <= 4)
    sc = max(-.2, min(.4, s))
    return [c + math.log(sum(math.exp(k * i) for i in range(1, 31))) - need, sc, c - need,
            min(max(r), 3) if n > 2 else 0.0, lf, ls, float(a == 1), float(a == 2), a4, D * 10,
            max(-.2, min(.4, t)), md(map(abs, r)) if n > 2 else 0.0,
            sum(w[i] > w[i - 1] for i in range(1, len(w))) / max(1, len(w) - 1), math.log(a),
            a4 * lf, a4 * ls, a4 * (c - need), D * 10 * sc]


def rank(snap):
    gs = snap['games']
    D = drift(gs)
    K = 0 if D < -.0125 else 3 if D < .0005 else 5 if D < .016 else 10
    el = [g for g in gs if g['visits'] < 25000]
    sc = {g['id']: W[0] + sum(a * b for a, b in zip(W[1:], F(g, D))) for g in el}
    return sorted(sc, key=lambda i: (-sc[i], i))[:K]


if __name__ == '__main__':
    I = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    O = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    for p in glob.glob(os.path.join(I, '*.in')):
        with open(p, encoding='utf-8-sig') as f:
            res = rank(json.load(f))
        with open(os.path.join(O, os.path.basename(p)[:-3] + '.out'), 'w') as f:
            json.dump({'ranked': res}, f)
