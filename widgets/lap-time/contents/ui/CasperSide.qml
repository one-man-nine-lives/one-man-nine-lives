// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: techonerd
// Casper side-on, drawn live from a pose (poses.js) so every move between poses is smooth.
// Body, legs and tail are vector strokes; the head is the Doorstep head. In light mode one
// outline goes round the whole cat (every rim is drawn before every fill).

import QtQuick
import QtQuick.Shapes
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

    function pts(list) {
        return list.map(function (p) { return Qt.point(p[0] * cat.k, p[1] * cat.k) })
    }
    readonly property var torso: pts(Poses.spine(pose))
    readonly property var tailLine: pts(Poses.tail(pose))
    readonly property var neckLine: pts(Poses.neck(pose))
    readonly property var nearFront: pts([pose.S].concat(pose.fn))
    readonly property var farFront: pts([pose.S].concat(pose.ff))
    readonly property var nearHind: pts([pose.H].concat(pose.hn))
    readonly property var farHind: pts([pose.H].concat(pose.hf))
    readonly property var haunch: pts([[pose.H[0] - 6, pose.H[1] - 14], [pose.H[0] + 10, pose.H[1] - 8],
                                       [pose.H[0] + 12, pose.H[1] + 6], [pose.H[0] + 4, pose.H[1] + 18]])

    // widths on the 320 canvas
    readonly property real wBody: 40 * k
    readonly property real wLeg: 13 * k
    readonly property real wTail: 10 * k
    readonly property real wNeck: 26 * k
    readonly property real rim: 5 * k

    // shadow on the floor, under the body
    Rectangle {
        readonly property real cx: (cat.pose.S[0] + cat.pose.H[0]) / 2 - 10
        readonly property real half: Math.abs(cat.pose.H[0] - cat.pose.S[0]) / 2 + 60
        x: (cx - half) * cat.k
        y: 178 * cat.k
        width: half * 2 * cat.k
        height: 12 * cat.k
        radius: height / 2
        color: cat.c.shadow
        opacity: cat.c.shadowOpacity
    }

    component Stroke: ShapePath {
        property alias points: line.path
        fillColor: "transparent"
        capStyle: ShapePath.RoundCap
        joinStyle: ShapePath.RoundJoin
        PathPolyline { id: line }
    }
    component Dot: ShapePath {
        id: dot
        property real cx
        property real cy
        property real r
        strokeColor: "transparent"
        strokeWidth: 0
        PathAngleArc { centerX: dot.cx; centerY: dot.cy; radiusX: dot.r; radiusY: dot.r; startAngle: 0; sweepAngle: 360; moveToStart: true }
    }

    Shape {
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer

        // far legs, in the coat shade so the near ones read in front
        Stroke { points: cat.farFront; strokeColor: cat.outlined ? cat.c.rim : "transparent"; strokeWidth: cat.wLeg + cat.rim }
        Stroke { points: cat.farHind; strokeColor: cat.outlined ? cat.c.rim : "transparent"; strokeWidth: cat.wLeg + cat.rim }
        Stroke { points: cat.farFront; strokeColor: cat.c.shade; strokeWidth: cat.wLeg }
        Stroke { points: cat.farHind; strokeColor: cat.c.shade; strokeWidth: cat.wLeg }

        // every outline first ...
        Stroke { points: cat.tailLine; strokeColor: cat.outlined ? cat.c.rim : "transparent"; strokeWidth: cat.wTail + cat.rim }
        Stroke { points: cat.neckLine; strokeColor: cat.outlined ? cat.c.rim : "transparent"; strokeWidth: cat.wNeck + cat.rim }
        Stroke { points: cat.torso; strokeColor: cat.outlined ? cat.c.rim : "transparent"; strokeWidth: cat.wBody + cat.rim }
        Dot { cx: cat.pose.S[0] * cat.k; cy: cat.pose.S[1] * cat.k; r: 23 * cat.k + cat.rim / 2; fillColor: cat.outlined ? cat.c.rim : "transparent" }
        Dot { cx: cat.pose.H[0] * cat.k; cy: cat.pose.H[1] * cat.k; r: 22 * cat.k + cat.rim / 2; fillColor: cat.outlined ? cat.c.rim : "transparent" }
        Stroke { points: cat.nearFront; strokeColor: cat.outlined ? cat.c.rim : "transparent"; strokeWidth: cat.wLeg + cat.rim }
        Stroke { points: cat.nearHind; strokeColor: cat.outlined ? cat.c.rim : "transparent"; strokeWidth: cat.wLeg + cat.rim }

        // ... then every fill, so the cat has one clean outline
        Stroke { points: cat.tailLine; strokeColor: cat.c.coat; strokeWidth: cat.wTail }
        Stroke { points: cat.neckLine; strokeColor: cat.c.coat; strokeWidth: cat.wNeck }
        Stroke { points: cat.torso; strokeColor: cat.c.coat; strokeWidth: cat.wBody }
        Dot { cx: cat.pose.S[0] * cat.k; cy: cat.pose.S[1] * cat.k; r: 23 * cat.k; fillColor: cat.c.coat }
        Dot { cx: cat.pose.H[0] * cat.k; cy: cat.pose.H[1] * cat.k; r: 22 * cat.k; fillColor: cat.c.coat }
        Stroke { points: cat.nearFront; strokeColor: cat.c.coat; strokeWidth: cat.wLeg }
        Stroke { points: cat.nearHind; strokeColor: cat.c.coat; strokeWidth: cat.wLeg }
        Stroke { points: cat.haunch; strokeColor: cat.c.shade; strokeWidth: 3 * cat.k }
    }

    // the Doorstep head, about 66 px wide on the canvas, tilted about the face centre
    Item {
        readonly property real hk: 0.84 * cat.k
        x: cat.pose.N[0] * cat.k - 40 * hk
        y: cat.pose.N[1] * cat.k - 44 * hk
        width: 80 * hk
        height: 80 * hk
        rotation: cat.pose.tilt
        transformOrigin: Item.Center

        Image {
            anchors.fill: parent
            source: cat.hunting ? "casper/hunter-head-" + (cat.dark ? "dark" : "light") + ".svg"
                                : "casper/head-" + (cat.eyesClosed ? "closed" : "open") + "-" + (cat.dark ? "dark" : "light") + ".svg"
            sourceSize: Qt.size(width * 2, height * 2)
            smooth: true
        }
        Image {
            id: pupils
            visible: cat.hunting
            readonly property real dx: cat.gaze.x - cat.pose.N[0] * cat.k
            readonly property real dy: cat.gaze.y - cat.pose.N[1] * cat.k
            readonly property real d: Math.max(1, Math.sqrt(dx * dx + dy * dy))
            readonly property real hk: 0.84 * cat.k
            width: parent.width
            height: parent.height
            // up to 2.5 head units across and 1.8 up or down (the head is tilted, so undo that)
            x: (dx / d * Math.cos(-cat.pose.tilt * Math.PI / 180) - dy / d * Math.sin(-cat.pose.tilt * Math.PI / 180)) * 2.5 * hk
            y: (dx / d * Math.sin(-cat.pose.tilt * Math.PI / 180) + dy / d * Math.cos(-cat.pose.tilt * Math.PI / 180)) * 1.8 * hk
            source: "casper/pupils-wide-" + (cat.dark ? "dark" : "light") + ".svg"
            sourceSize: Qt.size(width * 2, height * 2)
            smooth: true
        }
    }
}
