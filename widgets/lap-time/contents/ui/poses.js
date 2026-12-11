// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: techonerd
// Casper side-on, for the stretch break. A pose is a set of joints on a 320 x 200 canvas
// (floor at y 182, Casper faces left):
//   S shoulder, H hip, A arch (how far the spine bows up between them), N head centre, tilt (deg)
//   fn / ff  near / far front leg: [elbow, paw]
//   hn / hf  near / far hind leg:  [knee, hock, paw]
//   tail     three Bezier control points after the hip
// Poses blend joint by joint, so any pose can ease into any other.
.pragma library

var STAND = {
    S: [118, 112], H: [214, 112], A: 6, N: [92, 82], tilt: 0,
    fn: [[116, 148], [112, 180]], ff: [[132, 148], [134, 180]],
    hn: [[226, 140], [214, 160], [218, 180]], hf: [[206, 140], [196, 160], [198, 180]],
    tail: [[238, 100], [262, 84], [262, 50]]
}

var POSES = {
    // front stretch: chest down, front legs long along the floor, rear and tail up, chin lifted
    bow: {
        S: [116, 160], H: [222, 100], A: -14, N: [84, 148], tilt: -22,
        fn: [[86, 176], [36, 178]], ff: [[98, 174], [50, 178]],
        hn: [[234, 134], [228, 160], [230, 180]], hf: [[216, 134], [208, 160], [210, 180]],
        tail: [[240, 80], [266, 36], [246, 12]]
    },
    // back-leg stretch: chest up on straight front legs, hind legs pushed far back, hips low
    rear: {
        S: [112, 98], H: [206, 138], A: 2, N: [86, 64], tilt: 12,
        fn: [[112, 140], [110, 180]], ff: [[124, 140], [124, 180]],
        hn: [[238, 156], [266, 170], [292, 180]], hf: [[230, 158], [256, 171], [280, 180]],
        tail: [[226, 118], [246, 72], [228, 48]]
    },
    // hump up: spine arched high, legs straight and close, head low and tucked
    hump: {
        S: [130, 120], H: [206, 120], A: 66, N: [102, 120], tilt: -20,
        fn: [[132, 152], [130, 180]], ff: [[142, 152], [144, 180]],
        hn: [[206, 152], [204, 166], [206, 180]], hf: [[196, 152], [192, 166], [194, 180]],
        tail: [[224, 116], [254, 98], [258, 66]]
    },
    // the in-between: long and low, one front paw reaching up, chin up
    reach: {
        S: [118, 142], H: [216, 150], A: -2, N: [94, 108], tilt: 18,
        fn: [[104, 112], [90, 76]], ff: [[98, 166], [64, 178]],
        hn: [[234, 166], [248, 176], [258, 180]], hf: [[216, 168], [226, 176], [234, 180]],
        tail: [[250, 140], [292, 118], [302, 148]]
    }
}

// Eye break: sitting, the low hunting crouch, and up on his hind legs with both front paws
// reaching overhead to catch (the same stance as the settings icon)
var HUNT = {
    sit: {
        S: [134, 116], H: [194, 150], A: 4, N: [114, 80], tilt: 0,
        fn: [[132, 150], [128, 180]], ff: [[144, 150], [142, 180]],
        hn: [[214, 160], [214, 178], [184, 180]], hf: [[202, 162], [200, 178], [174, 180]],
        tail: [[226, 178], [258, 182], [282, 170]]
    },
    crouch: {
        S: [126, 150], H: [208, 146], A: 6, N: [98, 136], tilt: 0,
        fn: [[112, 172], [94, 180]], ff: [[124, 172], [106, 180]],
        hn: [[226, 164], [216, 178], [196, 180]], hf: [[214, 166], [204, 178], [186, 180]],
        tail: [[240, 166], [272, 178], [300, 172]]
    },
    upright: {
        S: [178, 82], H: [198, 146], A: -4, N: [170, 56], tilt: 6,
        fn: [[146, 56], [118, 18]], ff: [[154, 58], [128, 14]],
        hn: [[184, 166], [204, 176], [182, 180]], hf: [[194, 166], [212, 176], [192, 180]],
        tail: [[222, 170], [256, 182], [282, 166]]
    }
}

var MAIN = ["bow", "rear", "hump"]
var STRIDE = 44            // canvas units a paw travels per step

function clamp01(t) { return Math.max(0, Math.min(1, t)) }
function ease(t) { t = clamp01(t); return t * t * (3 - 2 * t) }

function lerp(a, b, t) {
    if (Array.isArray(a))
        return a.map(function (v, i) { return lerp(v, b[i], t) })
    return a + (b - a) * t
}

function mix(a, b, t) {
    var o = {}
    for (var k in a)
        o[k] = lerp(a[k], b[k], t)
    return o
}

function copy(p) { return JSON.parse(JSON.stringify(p)) }

function bezier(p0, p1, p2, p3, n) {
    var out = []
    for (var i = 0; i <= n; ++i) {
        var t = i / n, a = (1 - t) * (1 - t) * (1 - t), b = 3 * t * (1 - t) * (1 - t),
            c = 3 * t * t * (1 - t), d = t * t * t
        out.push([a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]])
    }
    return out
}

function spine(p) {
    var s = p.S, h = p.H, mx = (s[0] + h[0]) / 2, my = (s[1] + h[1]) / 2 - p.A
    return bezier(s, [s[0] + (mx - s[0]) * 0.7, my], [h[0] - (h[0] - mx) * 0.7, my], h, 20)
}

function tail(p) { return bezier(p.H, p.tail[0], p.tail[1], p.tail[2], 16) }

function neck(p) {
    return [p.S, [(p.S[0] + p.N[0]) / 2 + 4, (p.S[1] + p.N[1]) / 2 + 6], [p.N[0] + 2, p.N[1] + 14]]
}

// One paw over a step cycle f (0..1): 60 % on the ground sliding back as the body moves on,
// 40 % lifted and swung forward.
function step(f) {
    f = f - Math.floor(f)
    if (f < 0.6)
        return [-STRIDE / 2 + STRIDE * (f / 0.6), 0]
    var u = (f - 0.6) / 0.4
    return [STRIDE / 2 - STRIDE * ease(u), -9 * Math.sin(Math.PI * u)]
}

// The walking pose at cycle phase (lateral walk: near hind, near front, far hind, far front)
function walk(phase) {
    var p = copy(STAND)
    var legs = { hn: 0, fn: 0.25, hf: 0.5, ff: 0.75 }
    for (var k in legs) {
        var d = step(phase + legs[k]), j = p[k], last = j.length - 1
        for (var i = 0; i < last; ++i) {
            var w = (i + 1) / (last + 1)
            j[i][0] += d[0] * w; j[i][1] += d[1] * w * 0.8
        }
        j[last][0] += d[0]; j[last][1] += d[1]
    }
    var bob = 1.6 * Math.sin(phase * Math.PI * 4)
    p.S[1] += bob; p.H[1] -= bob * 0.6; p.N[1] += bob * 0.8
    p.tail[1][0] += 5 * Math.sin(phase * Math.PI * 2); p.tail[2][0] += 8 * Math.sin(phase * Math.PI * 2 - 0.6)
    return p
}

// A small idle breath on a held pose, so a long hold never looks frozen
function breathe(p, t) {
    var o = copy(p), b = Math.sin(t * 1.6) * 1.2
    o.S[1] += b; o.N[1] += b * 0.7
    o.tail[2][0] += 4 * Math.sin(t * 0.9); o.tail[1][0] += 2 * Math.sin(t * 0.9 - 0.5)
    return o
}

// Plan a stretch break of `total` seconds on a screen `width` px wide for a cat `catW` px long.
// Casper starts just off the right edge, stops at points spread across the middle of the screen
// for a random cat stretch each (never the same twice running, sometimes with the reaching
// in-between), and walks at one steady pace so his tail leaves the left edge as the break ends.
function plan(total, width, catW, rnd) {
    var stops = total >= 240 ? 5 : total >= 150 ? 4 : total >= 80 ? 3 : total >= 35 ? 2 : 1
    var xs = [width + catW * 0.55]                      // fully hidden on the right
    for (var i = 0; i < stops; ++i)
        xs.push(stops === 1 ? width / 2 : width * (0.72 - 0.44 * i / (stops - 1)))
    xs.push(-catW * 0.55)                               // fully gone on the left
    var dist = xs[0] - xs[xs.length - 1]
    // a calm walk (about 0.6 body lengths a second), never a sprint, never more than 60 % of the break
    // an unhurried walk: half the break, but between 0.25 and 1 body lengths a second
    var walkTime = Math.min(total * 0.7, Math.max(dist / catW, Math.min(dist / (catW * 0.25), total * 0.5)))
    var end = total - 0.3                               // the overlay closes the moment the count hits 0
    var stretchTime = Math.max(0, end - walkTime) / stops
    var segs = [], t = 0, last = ""
    for (i = 0; i < xs.length - 1; ++i) {
        var wt = walkTime * (xs[i] - xs[i + 1]) / dist
        segs.push({ kind: "walk", t0: t, t1: t + wt, x0: xs[i], x1: xs[i + 1] })
        t += wt
        if (i === xs.length - 2)
            break
        var choices = MAIN.filter(function (m) { return m !== last })
        var main = choices[Math.floor(rnd() * choices.length)]
        last = main
        var holds = []
        var filler = stretchTime >= 14 && rnd() < 0.55
        var fillerHold = filler ? Math.min(4, stretchTime * 0.2) : 0
        var tr = Math.min(1.4, stretchTime / 6)
        var mainHold = Math.max(0, stretchTime - fillerHold - tr * (filler ? 3 : 2))
        if (filler && rnd() < 0.5) {
            holds.push({ pose: "reach", hold: fillerHold }); holds.push({ pose: main, hold: mainHold })
        } else {
            holds.push({ pose: main, hold: mainHold })
            if (filler) holds.push({ pose: "reach", hold: fillerHold })
        }
        segs.push({ kind: "stretch", t0: t, t1: t + stretchTime, x: xs[i + 1], tr: tr, holds: holds })
        t += stretchTime
    }
    return segs
}

// Seeded random numbers, so a resize can re-plan the same break (same stretches) for the new size
function seeded(seed) {
    var a = seed >>> 0
    return function () {
        a = (a + 0x6D2B79F5) >>> 0
        var t = a
        t = Math.imul(t ^ (t >>> 15), t | 1)
        t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296
    }
}
