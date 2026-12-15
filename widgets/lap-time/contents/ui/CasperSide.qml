// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: techonerd
// Casper side-on, drawn live from a pose (poses.js) so every move between poses is smooth.
// The body is one smooth outline (Poses.silhouette), each leg one tapered shape with rounded joints
// running into its paw, and the head is side-on (full face only when he looks round at the moth).
// No black outline: soft contour lines (c.line) set the near legs and paws apart from the body in
// both modes, and in light mode a thin soft edge (c.rim) goes round the whole cat, just enough
// to show on the pale overlay (every rim is drawn before every fill).

import QtQuick
import QtQuick.Shapes
import org.kde.kirigami as Kirigami
import "poses.js" as Poses
import "colors.js" as Palette

Item {
    id: cat

    property var pose: Poses.STAND
    property bool dark: false
    property bool eyesClosed: false
    // hunting: wide round pupils looking at `gaze` (a point in this item's coordinates)
    property bool hunting: false
    property point gaze: Qt.point(0, 0)


    readonly property var c: dark ? Palette.dark : Palette.light
    readonly property real k: width / 320
    readonly property bool outlined: c.rim !== ""

    // a closed path string from points already in pixels: cheap for the Shape to take every frame
    function svgPath(list) {
        let d = "M" + Math.round(list[0][0] * 10) / 10 + " " + Math.round(list[0][1] * 10) / 10
        for (let i = 1; i < list.length; i++) d += "L" + Math.round(list[i][0] * 10) / 10 + " " + Math.round(list[i][1] * 10) / 10
        return d + "Z"
    }

    readonly property real rim: 2.2 * k       // the light-mode edge: 1.1 units each side
    readonly property real contour: 1.3 * k   // the soft line round the near legs and paws

    // A limb as one closed path string in pixels: a radius at each joint, the joint path
    // smoothed (Chaikin, ends kept) so knees, hocks and elbows round off instead of making points.
    // One closed outline per limb, so it is cheap to rebuild every frame. `grow` (pixels) widens it; with fadeFrom >= 0 the growth fades in from there along
    // the limb (from slightly inside it), so a contour starts softly below the body line.
    function limbs(joints, radii, variants, smoothing) {
        let p = joints.map(function (q, i) { return [q[0], q[1], radii[i]] })
        for (let r = 0; r < (smoothing === undefined ? 2 : smoothing); r++) {
            const o = [p[0]]
            for (let i = 0; i < p.length - 1; i++) {
                const a = p[i], b = p[i + 1]
                o.push([a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25, a[2] * 0.75 + b[2] * 0.25],
                       [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75, a[2] * 0.25 + b[2] * 0.75])
            }
            o.push(p[p.length - 1])
            p = o
        }
        const s = []
        for (let i = 0; i < p.length - 1; i++)
            for (let j = 0; j < 2; j++) {
                const t = j / 2, a = p[i], b = p[i + 1]
                s.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t])
            }
        s.push(p[p.length - 1])
        const len = [0]
        for (let i = 1; i < s.length; i++) len.push(len[i - 1] + Math.hypot(s[i][0] - s[i - 1][0], s[i][1] - s[i - 1][1]))
        const total = Math.max(0.001, len[len.length - 1])
        return variants.map(function (v) {
        const grow = v[0], fadeFrom = v[1]
        const radius = (i) => {
            let gr = grow
            if (fadeFrom >= 0) {
                const v = Math.max(0, Math.min(1, (len[i] / total - fadeFrom) / 0.25))
                gr = -k + (grow + k) * v * v * (3 - 2 * v)
            }
            return Math.max(0, s[i][2] * k + gr)
        }
        // one closed outline: down the left side, round the paw end, up the right side, round the top
        const L = [], R = []
        let ang = 0
        for (let i = 0; i < s.length; i++) {
            const a = s[Math.max(0, i - 1)], b = s[Math.min(s.length - 1, i + 1)]
            const h = Math.max(0.001, Math.hypot(b[0] - a[0], b[1] - a[1]))
            const nx = -(b[1] - a[1]) / h, ny = (b[0] - a[0]) / h, r = radius(i)
            L.push([s[i][0] * k + nx * r, s[i][1] * k + ny * r])
            R.push([s[i][0] * k - nx * r, s[i][1] * k - ny * r])
            if (i === 0) ang = Math.atan2(ny, nx)
        }
        // round ends with enough points for their size, so a big haunch stays a curve
        const steps = (r) => Math.max(5, Math.min(20, Math.round(r / k * 0.8)))
        const e = s[s.length - 1], re = radius(s.length - 1), ea = Math.atan2(L[L.length - 1][1] - e[1] * k, L[L.length - 1][0] - e[0] * k)
        const out = Poses.untangle(L), back = Poses.untangle(R.slice().reverse())
        const ne = steps(re)
        for (let j = 1; j < ne; j++)
            out.push([e[0] * k + Math.cos(ea - Math.PI * j / ne) * re, e[1] * k + Math.sin(ea - Math.PI * j / ne) * re])
        for (let i = 0; i < back.length; i++) out.push(back[i])
        const r0 = radius(0), n0 = steps(r0)
        for (let j = 1; j < n0; j++)
            out.push([s[0][0] * k + Math.cos(ang + Math.PI - Math.PI * j / n0) * r0, s[0][1] * k + Math.sin(ang + Math.PI - Math.PI * j / n0) * r0])
        return svgPath(out)
        })
    }

    // paw outline on a local grid (toes to the left, sole at y 5), smoothed once
    readonly property var pawShape: Poses.chaikin([[7, 5], [-6, 5], [-9.6, 2.6], [-8.4, -1.2], [-4.6, -4],
                                                   [0, -4.8], [4.6, -4], [7.8, -1.2], [8.8, 2.4]], 2)
    function pawFrame(at, from) {
        const cx = at[0] - 1.5, cy = Math.min(at[1], 180) - 0.5
        const dx = at[0] - from[0], dy = at[1] - from[1], l = Math.hypot(dx, dy) || 1
        // how far the leg points upward: 0 standing or walking, 1 reaching up
        const up = Math.max(0, Math.min(1, (-dy / l + 0.2) / 0.6))
        // reaching, the toes point along the forearm and the pads face forward
        const th = Math.atan2(-dy, -dx) * up
        return { cx: cx, cy: cy, c: Math.cos(th), s: Math.sin(th) }
    }
    function pawOutline(at, from, grow) {
        const f = pawFrame(at, from), out = []
        for (let i = 0; i < pawShape.length; i++) {
            const q = pawShape[i % pawShape.length], ox = q[0], oy = q[1] - 0.5
            const l = Math.hypot(ox, oy) || 1, g = grow / k
            const x = ox + ox / l * g, y = oy + oy / l * g + 0.5
            out.push([(f.cx + x * f.c - y * f.s) * k, (f.cy + x * f.s + y * f.c) * k])
        }
        return svgPath(out)
    }
    function toeLines(at, from) {
        const f = pawFrame(at, from)
        const tp = (x, y) => ((f.cx + x * f.c - y * f.s) * k).toFixed(1) + " " + ((f.cy + x * f.s + y * f.c) * k).toFixed(1)
        return "M" + tp(-5.6, 4.8) + "L" + tp(-5.2, 1.8) + "M" + tp(-2.2, 5) + "L" + tp(-2, 2)
    }

    // each leg whole, from inside the chest or haunch to the paw, with a radius at every joint
    readonly property var frontR: [9.5, 6.6, 4.4]
    readonly property var farFrontR: [8, 6, 4]
    readonly property var hindR: [22, 8.5, 5.2, 4.2]
    readonly property var farHindR: [17, 7, 4.6, 3.9]

    // the body outline, built once per pose for the edge and the fill
    readonly property var bodies: {
        const grows = [rim / 2 / k, 0], px = function (poly) { return cat.svgPath(poly.map(function (q) { return [q[0] * k, q[1] * k] })) }
        const b = Poses.silhouette(pose, grows).map(px)
        const n = Poses.neckShape(pose, pose.tilt + look, grows).map(px)
        return [b[0], b[1], n[0], n[1]]
    }

    // a soft shadow on the floor under him: darkest in the middle, fading out at the edges
    Image {
        readonly property real cx: (cat.pose.S[0] + cat.pose.H[0]) / 2 - 6
        readonly property real half: Math.abs(cat.pose.H[0] - cat.pose.S[0]) / 2 + 66
        x: (cx - half) * cat.k
        y: 174 * cat.k
        width: half * 2 * cat.k
        height: 14 * cat.k
        source: "casper/shadow-" + (cat.dark ? "dark" : "light") + ".svg"
        sourceSize: Qt.size(width, height)
        smooth: true
    }

    // a round paw a little wider than the leg
    // Everything Casper's body is drawn from, built once per pose (one binding, so nothing is worked
    // out twice in a frame): an SVG path string for each piece, in pixels.
    readonly property var geo: {
        const p = pose, rimG = rim / 2, lit = outlined, endOf = (leg) => leg[leg.length - 1], aboveEnd = (leg) => leg[leg.length - 2]
        // each leg whole, from inside the chest or haunch (widest just below and behind the hip) to the paw
        const haunchAt = [p.H[0] + 3, p.H[1] + 5], tailJ = (function () {
            // the tail leaves the top of his back just in front of the rump, whatever the pose
            const dx = p.H[0] - p.S[0], dy = p.H[1] - p.S[1], l = Math.hypot(dx, dy) || 1
            const base = [p.H[0] - dy / l * 13 + dx / l * 6, p.H[1] + dx / l * -13 + dy / l * 6]
            return Poses.bezier(base, p.tail[0], p.tail[1], p.tail[2], 10)
        })()
        const nearFrontJ = [[p.S[0] + 2, p.S[1] + 8]].concat(p.fn), farFrontJ = [[p.S[0] + 6, p.S[1] + 10]].concat(p.ff)
        const nearHindJ = [haunchAt].concat(p.hn), farHindJ = [[haunchAt[0] - 6, haunchAt[1]]].concat(p.hf)
        const none = [0, -1]
        const ff = limbs(farFrontJ, farFrontR, lit ? [[rimG, -1], none] : [none])
        const fh = limbs(farHindJ, farHindR, lit ? [[rimG, -1], none] : [none])
        const nf = limbs(nearFrontJ, frontR, [[rimG, -1], [contour, 0.35], none])
        const nh = limbs(nearHindJ, hindR, [[rimG, -1], [contour, 0.06], none])
        const tl = limbs(tailJ, tailJ.map(function (q, i) { return 5.5 - 1.9 * i / (tailJ.length - 1) }), lit ? [[rimG, -1], none] : [none], 0)
        return {
            farFrontRim: lit ? ff[0] : "", farHindRim: lit ? fh[0] : "", farFront: ff[ff.length - 1], farHind: fh[fh.length - 1],
            farFrontPawRim: lit ? pawOutline(endOf(p.ff), aboveEnd(p.ff), rimG) : "", farHindPawRim: lit ? pawOutline(endOf(p.hf), aboveEnd(p.hf), rimG) : "",
            farFrontPaw: pawOutline(endOf(p.ff), aboveEnd(p.ff), 0), farHindPaw: pawOutline(endOf(p.hf), aboveEnd(p.hf), 0),
            tailRim: lit ? tl[0] : "", tail: tl[tl.length - 1],
            nearFrontRim: lit ? nf[0] : "", nearFrontLine: nf[1], nearFront: nf[2],
            nearHindRim: lit ? nh[0] : "", nearHindLine: nh[1], nearHind: nh[2],
            frontPawRim: lit ? pawOutline(endOf(p.fn), aboveEnd(p.fn), rimG) : "", hindPawRim: lit ? pawOutline(endOf(p.hn), aboveEnd(p.hn), rimG) : "",
            frontPawLine: pawOutline(endOf(p.fn), aboveEnd(p.fn), contour), hindPawLine: pawOutline(endOf(p.hn), aboveEnd(p.hn), contour),
            frontPaw: pawOutline(endOf(p.fn), aboveEnd(p.fn), 0), hindPaw: pawOutline(endOf(p.hn), aboveEnd(p.hn), 0),
            toes: toeLines(endOf(p.fn), aboveEnd(p.fn)) + toeLines(endOf(p.hn), aboveEnd(p.hn))
        }
    }

    // a filled shape from an SVG path string
    component Fill: ShapePath {
        property alias d: fillPath.path
        strokeColor: "transparent"
        strokeWidth: 0
        fillRule: ShapePath.WindingFill
        PathSvg { id: fillPath }
    }

    Shape {
        id: bodyShape
        anchors.fill: parent
        // the curve renderer: smooth anti-aliased edges; every piece is a single outline
        preferredRendererType: Shape.CurveRenderer
        asynchronous: true
        readonly property color edge: cat.outlined ? cat.c.rim : "transparent"

        // far legs, in the coat shade so the near ones read in front; paw and leg are one shape
        Fill { d: cat.geo.farFrontRim; fillColor: bodyShape.edge }
        Fill { d: cat.geo.farHindRim; fillColor: bodyShape.edge }
        Fill { d: cat.geo.farFrontPawRim; fillColor: bodyShape.edge }
        Fill { d: cat.geo.farHindPawRim; fillColor: bodyShape.edge }
        Fill { d: cat.geo.farFront; fillColor: cat.c.shade }
        Fill { d: cat.geo.farHind; fillColor: cat.c.shade }
        Fill { d: cat.geo.farFrontPaw; fillColor: cat.c.shade }
        Fill { d: cat.geo.farHindPaw; fillColor: cat.c.shade }

        // every edge of the near side first ...
        Fill { d: cat.geo.tailRim; fillColor: bodyShape.edge }
        Fill { d: cat.bodies[0]; fillColor: bodyShape.edge }
        Fill { d: cat.bodies[2]; fillColor: bodyShape.edge }
        Fill { d: cat.geo.nearHindRim; fillColor: bodyShape.edge }
        Fill { d: cat.geo.nearFrontRim; fillColor: bodyShape.edge }
        Fill { d: cat.geo.frontPawRim; fillColor: bodyShape.edge }
        Fill { d: cat.geo.hindPawRim; fillColor: bodyShape.edge }

        // ... then every fill, so the cat has one clean edge
        Fill { d: cat.geo.tail; fillColor: cat.c.coat }
        Fill { d: cat.bodies[1]; fillColor: cat.c.coat }
        Fill { d: cat.bodies[3]; fillColor: cat.c.coat }
        // the near legs: a soft contour round leg and paw together (it starts below the body line),
        // then leg and paw filled as one, so no line runs between them
        Fill { d: cat.geo.nearHindLine; fillColor: cat.c.line }
        Fill { d: cat.geo.hindPawLine; fillColor: cat.c.line }
        Fill { d: cat.geo.nearHind; fillColor: cat.c.coat }
        Fill { d: cat.geo.hindPaw; fillColor: cat.c.coat }
        Fill { d: cat.geo.nearFrontLine; fillColor: cat.c.line }
        Fill { d: cat.geo.frontPawLine; fillColor: cat.c.line }
        Fill { d: cat.geo.nearFront; fillColor: cat.c.coat }
        Fill { d: cat.geo.frontPaw; fillColor: cat.c.coat }
        // two short toe lines on each near paw, up from the sole between the toes
        ShapePath {
            fillColor: "transparent"
            strokeColor: cat.c.line
            strokeWidth: 0.9 * cat.k
            capStyle: ShapePath.RoundCap
            PathSvg { path: cat.geo.toes }
        }
    }

    // The head, about 66 px wide on the canvas, tilted about the face centre. Side-on for the stretches
    // and the walk; on the hunt he turns his face to the moth: in profile while it is in front of him,
    // full face (looking round) when it is above or behind him.
    readonly property real gx: gaze.x - pose.N[0] * k
    readonly property real gy: gaze.y - pose.N[1] * k
    readonly property bool faceOn: hunting && gx > -30 * k
    // hunting, he turns his head to the moth: nose up or down after it in profile, a small tilt face-on
    readonly property real lookTo: !hunting ? 0 : faceOn ? Math.max(-12, Math.min(12, gx / (6 * k)))
                                   : Math.max(-32, Math.min(28, -Math.atan2(gy, -gx) * 180 / Math.PI * 0.7))
    property real look: lookTo
    Behavior on look { SmoothedAnimation { velocity: 140 } }
    // face-on he also nods: chin down to a moth below him, up to one above
    // how far above (-) or below (+) him the moth is, in degrees
    readonly property real elev: Math.atan2(gy, Math.max(Math.abs(gx), 30 * k)) * 180 / Math.PI
    readonly property real nodTo: !faceOn ? 0 : Math.max(-35, Math.min(35, elev * 1.1))
    property real nod: nodTo
    Behavior on nod { SmoothedAnimation { velocity: 120 } }
    // 0 in profile, 1 full face: the head turns between them, and each face shows only on its side
    // of the turn, foreshortened as it swings toward or away from you
    property real turn: faceOn ? 1 : 0
    Behavior on turn { NumberAnimation { duration: Kirigami.Units.longDuration * 2; easing.type: Easing.InOutSine } }
    Item {
        id: headBox
        readonly property real hk: 0.84 * cat.k
        x: cat.pose.N[0] * cat.k - 40 * hk
        y: cat.pose.N[1] * cat.k - 44 * hk
        width: 80 * hk
        height: 80 * hk
        rotation: cat.pose.tilt + cat.look
        transformOrigin: Item.Center

        // profile, a little larger (seen side-on the head is longer than it is wide); drawn at its
        // real size, not scaled up, so it stays sharp
        Item {
            id: profileFace
            anchors.centerIn: parent
            width: parent.width * 1.15
            height: parent.height * 1.15
            visible: cat.turn < 0.5
            transform: Rotation { origin.x: profileFace.width / 2; origin.y: profileFace.height / 2; axis { x: 0; y: 1; z: 0 }
                                  angle: -cat.turn * 120 }
            Image {
                anchors.fill: parent
                source: "casper/side-" + (cat.hunting ? "hunter" : cat.eyesClosed ? "closed" : "open") + "-" + (cat.dark ? "dark" : "light") + ".svg"
                sourceSize: Qt.size(width * 2, height * 2)
                smooth: true
            }
            Image {
                visible: cat.hunting
                anchors.fill: parent
                readonly property real d: Math.max(1, Math.hypot(cat.gx, cat.gy))
                // the pupil slides within the eye toward the moth (head turn undone)
                readonly property real a: -(cat.pose.tilt + cat.look) * Math.PI / 180
                anchors.leftMargin: (cat.gx / d * Math.cos(a) - cat.gy / d * Math.sin(a)) * 2.2 * headBox.hk
                anchors.rightMargin: -anchors.leftMargin
                anchors.topMargin: (cat.gx / d * Math.sin(a) + cat.gy / d * Math.cos(a)) * 0.9 * headBox.hk
                anchors.bottomMargin: -anchors.topMargin
                source: "casper/side-pupil-" + (cat.dark ? "dark" : "light") + ".svg"
                sourceSize: Qt.size(width * 2, height * 2)
                smooth: true
            }
        }

        // full face, looking round
        Item {
            id: frontFace
            anchors.fill: parent
            visible: cat.turn >= 0.5
            // nodding moves the face down (or up) a little and foreshortens it, as the head pitches
            transform: [
                Rotation { origin.x: frontFace.width / 2; origin.y: frontFace.height / 2; axis { x: 1; y: 0; z: 0 }
                           angle: -cat.nod },
                Translate { y: cat.nod * 0.3 * headBox.hk },
                Rotation { origin.x: frontFace.width / 2; origin.y: frontFace.height / 2; axis { x: 0; y: 1; z: 0 }
                           angle: (1 - cat.turn) * 120 }
            ]
            Image {
                anchors.fill: parent
                source: "casper/hunter-head-" + (cat.dark ? "dark" : "light") + ".svg"
                sourceSize: Qt.size(width * 2, height * 2)
                smooth: true
            }
            Image {
                width: parent.width
                height: parent.height
                readonly property real d: Math.max(1, Math.hypot(cat.gx, cat.gy))
                readonly property real a: -(cat.pose.tilt + cat.look) * Math.PI / 180
                // up to 2.5 head units across and 3 up or down (the head is tilted, so undo that)
                x: (cat.gx / d * Math.cos(a) - cat.gy / d * Math.sin(a)) * 2.5 * headBox.hk
                // up or down by how high the moth is, not just its direction, so a moth low behind him still pulls his eyes down
                y: Math.max(-1, Math.min(1, cat.elev / 40)) * 3 * headBox.hk
                source: "casper/pupils-wide-" + (cat.dark ? "dark" : "light") + ".svg"
                sourceSize: Qt.size(width * 2, height * 2)
                smooth: true
            }
        }
    }
}
