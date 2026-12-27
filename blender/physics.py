# Copyright (c) 2026 Seif Hashish. MIT License.
"""How real things move, solved from the equations and read back at any moment.

Everything is in seconds, meters, kilograms and radians, with t counted from the start of the event;
before it nothing has happened yet. Each answer is a pure function of t, so a frame always draws the
same picture, and the timing of every impact is known, for the sound to land on.

  fall(t, h, bounce)          height above the resting place of a thing let go at height h
  hits(h, bounce)             when it lands, and lands again: [(t, speed), ...]
  rattle(t, tilt, radius)     the tilt left in a disc or a foot that lands on one edge and rocks flat
  swing(t, angle, reach)      a thing hung from a point (a shade on its stem, a sign), swaying to rest
  sway(t, angle, hz, damp)    a tall thin thing bending in a gust and coming back
  snap(t, seconds, bounce)    0 to 1 for a flap or tile pulled shut by a magnet or its own weight
  cup_waves(t, radius, taps)  the first two standing waves of a drink, struck at the given moments
  ring(t, r, start, ...)      the height of a circular wave on water, r from where it began

And for things with a body, not only a place (all solved, nothing eased):
  thrown(t, place, speed)     a piece that is thrown: slowed by the air, pulled down, bouncing until it lies
  ride(way, seconds)          a body on springs, a car or a cart: it dives, leans and rises on what its wheels meet
  bent(foot, way, length, pull)   a rod, a branch, a bow under a pull at its tip: the points along it
  reach(shoulder, hand, upper, lower, side)   where the elbow is, so that the hand is where it holds something
  swim(places, t)             a body that drives itself by a wave along its spine, with nothing to push against but itself
Check a scene against a ruler and a clock: a drop of 20 cm takes a fifth of a second.
"""
import bisect, math
from functools import lru_cache
G = 9.81

@lru_cache(None)
def hits(h, bounce=0.2, g=G):
    t, v = math.sqrt(2 * h / g), math.sqrt(2 * h * g); out = [(t, v)]
    while v * bounce > 0.012 * math.sqrt(g / G): v *= bounce; t += 2 * v / g; out.append((t, v))
    return out
def fall(t, h, bounce=0.2, g=G):
    if t <= 0: return h
    H = hits(h, bounce, g)
    if t < H[0][0]: return h - 0.5 * g * t * t
    i = bisect.bisect_right([q[0] for q in H], t) - 1
    if i >= len(H) - 1: return 0.0
    s = t - H[i][0]; return max(0.0, H[i][1] * bounce * s - 0.5 * g * s * s)

@lru_cache(None)
def _table(kind, *a):
    """Small steps of an equation of motion, kept as a list 1/2000 of a second apart."""
    dt, out = 1 / 2000, []
    if kind == 'rattle':                                   # a disc rocking on its rim: gravity pulls it flat, each knock costs speed
        tilt, radius, keep = a; x, v = tilt, 0.0; k = 4 * G / (5 * radius)
        for _ in range(8000):
            out.append(x); v -= k * math.cos(x) * (1 if x > 0 else -1) * dt; y = x + v * dt
            if x * y < 0: v *= keep
            x = y
            if abs(x) < 2e-4 and abs(v) < 0.05: break
        out.append(0.0)
    if kind == 'swing':                                    # a body hung from a point, its weight 'reach' below it
        angle, reach, damp = a; x, v = angle, 0.0; w2 = G * reach / (reach * reach * 1.33)
        for _ in range(12000): out.append(x); v += (-w2 * math.sin(x) - 2 * damp * math.sqrt(w2) * v) * dt; x += v * dt
    return out
def _read(T, t):
    if t <= 0: return T[0]
    i = t * 2000; k = int(i); return T[-1] if k >= len(T) - 1 else T[k] + (T[k + 1] - T[k]) * (i - k)
def rattle(t, tilt, radius, keep=0.72): return _read(_table('rattle', tilt, radius, keep), t)
def swing(t, angle, reach, damp=0.13): return _read(_table('swing', angle, reach, damp), t)
def sway(t, angle, hz, damp=0.08):
    if t <= 0: return angle
    w = 2 * math.pi * hz; return angle * math.exp(-damp * w * t) * math.cos(w * math.sqrt(1 - damp * damp) * t)
def snap(t, seconds=0.3, bounce=0.25): return 1 - fall(t, 1.0, bounce, 2 / seconds ** 2)

def cup_waves(t, radius, taps, size=0.0006, depth=0.05):
    """Heights of the first two round waves in a cup, each (wave number, height now). taps: [(when, how hard 0-1)]."""
    out = []
    for root, share, damp in ((3.8317, 1.0, 2.6), (7.0156, 0.55, 4.8)):
        k = root / radius; w = math.sqrt((G * k + 7.2e-5 * k ** 3) * math.tanh(k * depth))
        out.append((k, size * share * sum(p * math.exp(-damp * (t - a)) * math.sin(w * (t - a)) for a, p in taps if t > a)))
    return out
def ring(t, r, start=0.0, length=0.16, size=1.0, fade=1.6):
    k = 2 * math.pi / length; w = math.sqrt(G * k + 7.2e-5 * k ** 3); s = t - start - r * 2 * k / (w if w else 1) * 0.5
    return 0.0 if s <= 0 else size * math.exp(-s / fade) * math.cos(k * r - w * (t - start)) / math.sqrt(1 + r / length)
def j0(x):
    """The shape of a round standing wave."""
    s = term = 1.0
    for n in range(1, 30): term *= -(x * x / 4) / (n * n); s += term
    return s


def thrown(t, place, speed, drag=.35, floor=None, bounce=.35, t0=0.0):
    """Where a thrown piece is, and whether it still flies. The same way at any speed of time: give it a clock that slows down, and it hangs."""
    p, v, s = list(place), list(speed), max(0.0, t - t0)
    for _ in range(7):
        def at(u): e = (1 - math.exp(-drag * u)) / drag; return p[0] + v[0] * e, p[1] + v[1] * e, p[2] + v[2] * e - (u - e) * G / drag
        if floor is None or at(s)[2] >= floor: return at(s), True
        a, b = max(0.0, s * .001), s          # when did it strike? halve the time until it is known
        if v[2] > 0: a = min(b, math.log(1 + v[2] * drag / G) / drag)
        for _ in range(40): m = (a + b) / 2; a, b = (m, b) if at(m)[2] >= floor else (a, m)
        e = math.exp(-drag * b); down = v[2] * e - (1 - e) * G / drag; q = at(b); p = [q[0], q[1], floor]; v = [v[0] * e * .6, v[1] * e * .6, -down * bounce]; s -= b
        if v[2] < .25 or s <= 0: break
    return (p[0], p[1], floor), False


def uneven(x, side=0.0):
    """The height of a real road, a few millimeters, never the same under both wheels."""
    return .006 * math.sin(x * 1.9 + side) + .004 * math.sin(x * 4.7 + side * 2.1) + .009 * math.sin(x * .55 + side * .7)

class ride:
    """way(t) -> (x, y, heading). kicks: [(when, up m/s, nose rad/s, lean rad/s)]: what a landing, a kerb or a blast does to the body.
      r = ride(way, 5); r.body(t) -> (rise, nose, lean) to add to the body; r.wheel(t, x, y) -> how far that wheel stands from its place in the body
    so the body moves over the wheels and the wheels stay on the road. Turn a wheel by way / radius, as an angle."""
    def __init__(s, way, seconds, half=1.35, road=uneven, kicks=(), hz=(1.9, 1.7, 1.6), damp=.32, dive=.0026, roll=.0045, limit=(-.075, .085)):
        s.way, s.road, s.half, s.limit, s.dt = way, road, half, limit, 1 / 600; s.T = []; z = vz = p = vp = r = vr = 0.0; left = sorted(kicks); h = .02; W = [2 * math.pi * q for q in hz]
        for i in range(int(seconds * 600) + 90):
            t = i * s.dt; (x0, y0, _), (x1, y1, a), (x2, y2, _) = way(max(0, t - h)), way(max(0, t)), way(max(0, t + h)); ax, ay = (x2 - 2 * x1 + x0) / h / h, (y2 - 2 * y1 + y0) / h / h; cap = lambda v: max(-14.0, min(14.0, v)); lon, lat = cap(ax * math.cos(a) + ay * math.sin(a)), cap(ay * math.cos(a) - ax * math.sin(a)); mid = lambda x: (road(x, 0) + road(x, 3)) / 2; f, b = mid(x1 + half), mid(x1 - half)
            while left and t >= left[0][0]: _, kz, kp, kr = left.pop(0); vz += kz; vp += kp; vr += kr
            vz += (W[0] ** 2 * ((f + b) / 2 - z) - 2 * damp * W[0] * vz) * s.dt; vp += (W[1] ** 2 * (-dive * lon + (b - f) / (2 * half) - p) - 2 * damp * W[1] * vp) * s.dt; vr += (W[2] ** 2 * (roll * lat - r) - 2 * damp * W[2] * vr) * s.dt; z += vz * s.dt; p += vp * s.dt; r += vr * s.dt; s.T.append((z, p, r))
    def body(s, t): return s.T[max(0, min(len(s.T) - 1, int(t / s.dt)))]
    def wheel(s, t, x, y): z, p, r = s.body(t); return max(s.limit[0], min(s.limit[1], s.road(s.way(max(0, t))[0] + x, 0 if y > 0 else 3) - z - r * y + p * x))


def _unit(v): k = math.sqrt(sum(q * q for q in v)) or 1e-12; return [q / k for q in v]
def bent(foot, way, length, pull, stiff=1.0, thin=.86, grip=.16, n=32):
    """foot: where it is held; way: where it points at rest; pull: the force at its tip as (x, y, z), 1 is strong. Every piece bends by the force times its lever over its
    own stiffness, thick at the grip and thin at the tip, so the bend sits where a real one has it. Swing it on with alive.spring: hz 3, damp .1. Gives n points."""
    d, F = _unit(way), math.sqrt(sum(q * q for q in pull)); ds = length / (n - 1)
    if F < 1e-6: return [tuple(foot[k] + d[k] * ds * i for k in range(3)) for i in range(n)]
    u = _unit(pull); co = max(-1.0, min(1.0, sum(a * b for a, b in zip(d, u)))); full = math.acos(co); side = [a - co * b for a, b in zip(d, u)]
    if math.sqrt(sum(q * q for q in side)) < 1e-6: side = [u[1], -u[0], 0] if abs(u[2]) < .9 else [1, 0, 0]
    side = _unit(side); soft = [max((1 - thin * i / (n - 1)) ** 2.1, .075) for i in range(n)]; held = int(grip * n); lo, hi = 0.0, full; A = []
    for _ in range(40):          # guess how the tip stands, walk back to the grip, and see whether it ends as it is held
        m = (lo + hi) / 2; a, y, A = m, 0.0, [m]
        for i in range(n - 2, 0, -1):
            y += math.sin(a) * ds
            if i >= held: a += F * 1.55 / stiff * y / soft[i] * ds / length
            A.append(a)
        lo, hi = (lo, m) if a > full else (m, hi)
    P = [tuple(foot)]
    for a in reversed(A): P.append(tuple(P[-1][k] + (math.cos(a) * u[k] + math.sin(a) * side[k]) * ds for k in range(3)))
    return P


def reach(shoulder, hand, upper, lower, side):
    """side: roughly where the elbow or the knee looks. If the hand is too far away the arm is stretched, not longer: move the body, not the target."""
    d = [b - a for a, b in zip(shoulder, hand)]; far = math.sqrt(sum(q * q for q in d)); u = _unit(d); L = min(far, (upper + lower) * .998); a = (upper ** 2 - lower ** 2 + L * L) / (2 * L); h = math.sqrt(max(1e-8, upper ** 2 - a * a)); k = sum(p * q for p, q in zip(side, u)); p = _unit([s - k * q for s, q in zip(side, u)]); return tuple(shoulder[i] + u[i] * a + p[i] * h for i in range(3))


def swim(X, t, hz=2.4, waves=1.1, size=.10, head=.18, tail=0.0, mass=None):
    """How far each point of a spine stands to the side. X: places along the body, 0 at the head and 1 at the tail; size: the swing of the tail in body lengths.
    The wave runs from head to tail and grows on its way. In the air or in slow water nothing holds the body, so what the tail gains the rest gives: its middle of mass
    stays, and it does not turn as a whole. mass(x): how heavy it is there, for a body that is not an even one. tail: how much the end lags."""
    w = mass or (lambda x: math.sin(math.pi * min(1, max(0, x * .92 + .06))) ** 1.2); f = lambda x: size * (head + (1 - head) * x * x) * math.sin(2 * math.pi * (hz * t - waves * x) - tail * max(0, x - .8) * 5); S = [i / 40 for i in range(41)]; M = [w(x) for x in S]; Y = [f(x) for x in S]; m0 = sum(M); m1 = sum(a * x for a, x in zip(M, S)); c = m1 / m0; j = sum(a * (x - c) ** 2 for a, x in zip(M, S)); y0 = sum(a * y for a, y in zip(M, Y)) / m0; k = sum(a * (x - c) * (y - y0) for a, x, y in zip(M, S, Y)) / j; return [f(x) - y0 - k * (x - c) for x in X]
