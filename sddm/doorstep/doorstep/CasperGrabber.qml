// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: techonerd
// CasperGrabber.qml: Casper on the doormat, and the pointer is his toy.
//
// States: waiting -> watching -> reaching -> grabbed -> released
//   watching: his eyes and head follow the pointer.
//   reaching: the paw on the pointer's side rises and aims, then strikes (fast, a little overshoot).
//             A miss goes back to aiming and he tries again; a hit grabs.
//   grabbed:  the toes curl round the pointer and he pulls it in to his chest; the real pointer hides.
//   released: the paw opens, the pointer drops, the paw goes back to the floor.
//
// Everything is worked out in body units: the 160 x 200 canvas of casper/<variant>/body.svg, floor at
// y 177. The front legs are drawn live as straight forelegs that swing from the shoulder and stretch a
// little when he reaches, the way a cat swats (no human elbow), so they stay
// joined at the shoulder and bend at the elbow; each paw part turns with its forearm, toes leading.

import QtQuick
import QtQuick.Shapes
import org.kde.kirigami as Kirigami
import "." as Doorstep

Item {
    id: root

    property bool isDark: true
    property bool playful: true
    property string forceState: ""

    property real headAngle: 0
    property real targetHeadAngle: 0
    // Which front paw reaches: "left" or "right" as the viewer sees it
    property string side: "left"
    // Where his eyes look, -1..1 across and down; the pupils slide inside the eyes
    property real lookX: 0
    property real lookY: 0
    property real tailAngle: 0

    readonly property string partsDir: "casper/" + (isDark ? "dark/" : "light/")
    readonly property real k: width / 160                    // pixels per body unit
    readonly property bool animate: Kirigami.Units.longDuration > 0 && forceState === ""

    // --- the front legs, in body units ------------------------------------------------------------
    // Straight, parallel forelegs a little apart, from the chest down to the paws
    // Each foreleg tapers from legTop wide at the shoulder to legBottom at the wrist, where the paw is wider
    readonly property real legTop: 15
    readonly property real legBottom: 9.5
    readonly property real pawSize: 24                       // the 24 x 24 paw parts, in body units
    readonly property point shoulderL: Qt.point(69, 108)
    readonly property point shoulderR: Qt.point(91, 108)
    readonly property point restL: Qt.point(69, 165.8)      // the paws stand at the front of the floor (y 179.4), level with the hind feet
    readonly property point restR: Qt.point(91, 165.8)
    readonly property real legLen: restL.y - shoulderL.y     // standing length
    readonly property real minLen: legLen * 0.8              // tucked in
    readonly property real reach: legLen * 1.3               // stretched out to swat

    // The wrists, each on its own spring
    property real wristLX: restL.x
    property real wristLY: restL.y
    property real wristRX: restR.x
    property real wristRY: restR.y
    property real spring: 3
    property real damping: 0.35
    Behavior on wristLX { enabled: root.animate; SpringAnimation { spring: root.spring; damping: root.damping; epsilon: 0.05 } }
    Behavior on wristLY { enabled: root.animate; SpringAnimation { spring: root.spring; damping: root.damping; epsilon: 0.05 } }
    Behavior on wristRX { enabled: root.animate; SpringAnimation { spring: root.spring; damping: root.damping; epsilon: 0.05 } }
    Behavior on wristRY { enabled: root.animate; SpringAnimation { spring: root.spring; damping: root.damping; epsilon: 0.05 } }

    // The pose of the active paw: rest, spread (aiming and striking) or curl (holding the pointer)
    property string pawPose: "rest"
    property bool striking: false
    // The pointer he caught: 0 held, 1 dropped and gone
    property real dropped: 1
    Behavior on dropped { enabled: root.animate && root.state === "released"; NumberAnimation { duration: Kirigami.Units.longDuration * 2; easing.type: Easing.InQuad } }

    // The last pointer position, in this item's pixels
    property real mouseX: -1e6
    property real mouseY: -1e6

    implicitWidth: Kirigami.Units.gridUnit * 9
    implicitHeight: Kirigami.Units.gridUnit * 11.25
    width: implicitWidth
    height: implicitHeight

    Accessible.ignored: true

    state: "waiting"
    states: [
        State { name: "waiting" },
        State { name: "watching" },
        State { name: "reaching" },
        State { name: "grabbed" },
        State { name: "released" }
    ]

    onStateChanged: {
        if (state === "waiting" || state === "watching") {
            aimTimer.stop()
            strikeTimer.stop()
            striking = false
            pawPose = "rest"
            setWrist(side, side === "left" ? restL : restR)
            if (state === "waiting") {
                targetHeadAngle = 0
                lookX = 0
                lookY = 0
            }
        }
    }

    onForceStateChanged: applyForcedState()
    Component.onCompleted: applyForcedState()

    // For previews and tests: a pointer up and to his left, and each state as a still
    function applyForcedState() {
        if (forceState === "") return
        side = "left"
        const p = Qt.point(-14, 112)
        state = forceState
        if (forceState === "watching") {
            targetHeadAngle = -5
            lookX = -0.8
            lookY = 0.3
        } else if (forceState === "reaching") {
            targetHeadAngle = -6
            lookX = -1
            lookY = 0.4
            pawPose = "spread"
            setWrist("left", along(shoulderL, p, reach * 0.8))
        } else if (forceState === "grabbed") {
            targetHeadAngle = -4
            pawPose = "curl"
            dropped = 0
            setWrist("left", curlPoint("left"))
        } else if (forceState === "released") {
            targetHeadAngle = -3
            pawPose = "rest"
            dropped = 0.4
            setWrist("left", Qt.point(50, 150))
        }
        headAngle = targetHeadAngle
    }

    // --- helpers ------------------------------------------------------------------------------
    function shoulderOf(s) { return s === "left" ? shoulderL : shoulderR }
    function restOf(s) { return s === "left" ? restL : restR }

    function setWrist(s, p) {
        if (s === "left") { wristLX = p.x; wristLY = p.y } else { wristRX = p.x; wristRY = p.y }
    }

    // The point `len` along the line from a towards b (or b itself, if it is closer)
    function along(a, b, len) {
        const dx = b.x - a.x, dy = b.y - a.y
        const d = Math.max(0.001, Math.hypot(dx, dy))
        const t = Math.min(len, d) / d
        return Qt.point(a.x + dx * t, a.y + dy * t)
    }

    // Where he holds his catch: pulled in and pinned to the floor beside his other paw
    function curlPoint(s) {
        const sh = shoulderOf(s)
        return Qt.point(sh.x + (s === "left" ? -14 : 14), 160)
    }

    // The pointer in body units
    function pointerInBody() {
        const p = catContainer.mapFromItem(root, mouseX, mouseY)
        return Qt.point(p.x / k, p.y / k)
    }

    // A foreleg is straight: it swings from the shoulder and only stretches or tucks a little
    // (minLen .. reach). o is where its soft contour starts, a little below the shoulder.
    function legPoints(s, wx, wy) {
        const sh = shoulderOf(s)
        let dx = wx - sh.x, dy = wy - sh.y
        const d = Math.max(0.001, Math.hypot(dx, dy))
        const len = Math.max(minLen, Math.min(reach, d))
        dx = dx / d * len
        dy = dy / d * len
        return { s: sh, w: Qt.point(sh.x + dx, sh.y + dy), o: Qt.point(sh.x + dx * 0.3, sh.y + dy * 0.3) }
    }

    // The outline of a tapered foreleg from p.s to p.w, as a closed polyline in pixels: `grow` widens it
    // (the soft contour is the same shape grown by 1.6), and the growth fades in from `from` to `full`
    // along the leg, so the contour starts softly below the shoulder with no step in the leg's width.
    function legOutline(p, grow, from, full) {
        const dx = p.w.x - p.s.x, dy = p.w.y - p.s.y
        const L = Math.max(0.001, Math.hypot(dx, dy))
        const ux = dx / L, uy = dy / L, nx = -uy, ny = ux
        const r0 = legTop / 2, r1 = legBottom / 2
        const g = (t) => {
            if (grow === 0) return 0
            const v = Math.max(0, Math.min(1, (t - from) / Math.max(0.001, full - from)))
            return grow * v * v * (3 - 2 * v)
        }
        const t0 = grow === 0 ? 0 : from
        const n = 14
        const a = [], b = []
        for (let i = 0; i <= n; i++) {
            const t = t0 + (1 - t0) * i / n
            const r = r0 + (r1 - r0) * t + g(t)
            const cx = p.s.x + dx * t, cy = p.s.y + dy * t
            a.push(Qt.point((cx + nx * r) * k, (cy + ny * r) * k))
            b.push(Qt.point((cx - nx * r) * k, (cy - ny * r) * k))
        }
        const out = a.slice()
        const ang = Math.atan2(ny, nx)
        const rw = r1 + g(1)
        for (let i = 1; i < 10; i++) {                         // round end at the wrist (under the paw)
            const t = ang - Math.PI * i / 10
            out.push(Qt.point((p.w.x + Math.cos(t) * rw) * k, (p.w.y + Math.sin(t) * rw) * k))
        }
        for (let i = b.length - 1; i >= 0; i--) out.push(b[i])
        const rs = r0 + (r1 - r0) * t0 + g(t0)
        const sx = p.s.x + dx * t0, sy = p.s.y + dy * t0
        for (let i = 1; i < 10; i++) {                         // round end at the top
            const t = ang + Math.PI + Math.PI * i / 10
            out.push(Qt.point((sx + Math.cos(t) * rs) * k, (sy + Math.sin(t) * rs) * k))
        }
        out.push(out[0])
        return out
    }

    // --- pointer handling ---------------------------------------------------------------------
    function pointerMoved(x, y) {
        mouseX = x
        mouseY = y
        if (!playful || forceState !== "") return
        const p = pointerInBody()
        trackHead(p)
        if (state === "grabbed" || state === "released") return

        // The paw on the pointer's side; a dead band in the middle stops it flipping back and forth
        let s = side
        if (p.x < 80 - 14) s = "left"
        else if (p.x > 80 + 14) s = "right"
        if (s !== side) {
            setWrist(side, restOf(side))
            side = s
        }

        const d = Math.hypot(p.x - shoulderOf(side).x, p.y - shoulderOf(side).y)
        if (d < reach * 1.9) {
            if (state !== "reaching") {
                state = "reaching"
                aimTimer.interval = 380
                aimTimer.restart()
            }
            if (!striking) aim(p)
        } else if (state === "reaching" || state === "waiting") {
            state = "watching"
        }
    }

    function pointerLeft() {
        if (!playful || forceState !== "") return
        if (state !== "grabbed" && state !== "released") state = "waiting"
    }

    function trackHead(p) {
        // A small tilt towards the pointer; the eyes do most of the following
        const dx = (p.x - 80) / 160, dy = (p.y - 36) / 200
        targetHeadAngle = Math.max(-8, Math.min(8, dx * 6))
        lookX = Math.max(-1, Math.min(1, dx * 1.5))
        lookY = Math.max(-1, Math.min(1, dy * 1.5))
    }

    // Aiming: the paw up and open, most of the way towards the pointer
    function aim(p) {
        spring = 3
        damping = 0.32
        pawPose = "spread"
        setWrist(side, along(shoulderOf(side), p, reach * 0.72))
    }

    function strike() {
        const p = pointerInBody()
        striking = true
        spring = 9
        damping = 0.26
        // The wrist lands just short of the pointer, so the toes come down on it
        const sh = shoulderOf(side)
        setWrist(side, along(sh, p, Math.max(20, Math.hypot(p.x - sh.x, p.y - sh.y) - 10)))
        strikeTimer.restart()
    }

    function strikeLanded() {
        striking = false
        const p = pointerInBody()
        const sh = shoulderOf(side)
        if (Math.hypot(p.x - sh.x, p.y - sh.y) <= reach + 22) {
            grab()
        } else if (state === "reaching") {
            aim(p)
            aimTimer.interval = 600 + Math.random() * 500     // a moment, then another try
            aimTimer.restart()
        }
    }

    function grab() {
        aimTimer.stop()
        state = "grabbed"
        pawPose = "curl"
        dropped = 0
        spring = 2.2
        damping = 0.45
        setWrist(side, curlPoint(side))
        holdTimer.restart()
    }

    function release() {
        state = "released"
        pawPose = "rest"
        dropped = 1
        spring = 3
        damping = 0.4
        setWrist(side, restOf(side))
        cooldownTimer.restart()
    }

    // --- timers -------------------------------------------------------------------------------
    Timer {
        id: aimTimer
        interval: 380
        onTriggered: if (root.state === "reaching") root.strike()
    }
    Timer {
        id: strikeTimer
        interval: 200
        onTriggered: root.strikeLanded()
    }
    Timer {
        id: holdTimer
        interval: 1700
        onTriggered: root.release()
    }
    Timer {
        id: cooldownTimer
        interval: 900
        onTriggered: {
            root.pawPose = "rest"
            root.state = zone.containsMouse ? "watching" : "waiting"
            if (zone.containsMouse) root.pointerMoved(root.mouseX, root.mouseY)
        }
    }

    // A slow, uneven tail swish: each sweep picks a new side, size and pace, with now and then a rest
    Timer {
        id: tailTimer
        interval: 1500
        running: root.playful && root.state !== "grabbed" && root.animate
        repeat: true
        onTriggered: {
            tailAnim.to = Math.random() < 0.25 ? 0 : (root.tailAngle > 0 ? -1 : 1) * (3 + Math.random() * 6)
            tailAnim.duration = 1800 + Math.random() * 1400
            interval = tailAnim.duration + 400 + Math.random() * 1800
            tailAnim.restart()
        }
    }
    NumberAnimation {
        id: tailAnim
        target: root
        property: "tailAngle"
        easing.type: Easing.InOutSine
    }

    // The head turns slowly and only a little
    onTargetHeadAngleChanged: {
        if (animate) {
            headAnim.to = targetHeadAngle
            headAnim.restart()
        } else {
            headAngle = targetHeadAngle
        }
    }
    SmoothedAnimation {
        id: headAnim
        target: root
        property: "headAngle"
        velocity: 10
    }

    // One hover area round the cat (Qt.NoButton: it never blocks a click). While he holds the
    // pointer the real one hides, so only his catch shows.
    MouseArea {
        id: zone
        anchors.centerIn: parent
        width: Math.max(parent.width * 3.5, 500)
        height: Math.max(parent.height * 3.5, 500)
        hoverEnabled: root.playful && root.forceState === ""
        acceptedButtons: Qt.NoButton
        preventStealing: false
        cursorShape: root.state === "grabbed" ? Qt.BlankCursor : Qt.ArrowCursor
        Accessible.ignored: true

        onPositionChanged: (mouse) => {
            const p = zone.mapToItem(root, mouse.x, mouse.y)
            root.pointerMoved(p.x, p.y)
        }
        onExited: root.pointerLeft()
    }

    // --- the cat ------------------------------------------------------------------------------
    Item {
        id: catContainer
        anchors.fill: parent

        // Tail, swishing slowly around its base (15, 60 in the 70 x 70 part)
        Image {
            id: tailImage
            x: parent.width * 0.56
            y: parent.height * 0.50
            width: parent.width * 0.44
            height: parent.height * 0.35
            source: root.partsDir + "tail.svg"
            fillMode: Image.PreserveAspectFit
            smooth: true
            transform: Rotation {
                origin.x: (tailImage.width - tailImage.paintedWidth) / 2 + tailImage.paintedWidth * 15 / 70
                origin.y: (tailImage.height - tailImage.paintedHeight) / 2 + tailImage.paintedHeight * 60 / 70
                angle: root.tailAngle
            }
        }

        Image {
            id: catBody
            anchors.fill: parent
            source: root.partsDir + "body.svg"
            fillMode: Image.PreserveAspectFit
            smooth: true
        }

        // Head on the neck: 0.42 of the body's width, neck pivot (40, 68) of the head at (80, 72)
        Item {
            id: headItem
            width: parent.width * 0.42
            height: width
            x: 80 * root.k - width / 2
            y: 72 * root.k - height * 68 / 80

            readonly property bool eyesClosed: root.state === "grabbed" || root.state === "released"
            readonly property real unit: width / 80

            transformOrigin: Item.Bottom
            rotation: root.headAngle

            Image {
                anchors.fill: parent
                source: root.partsDir + "head.svg"
                fillMode: Image.PreserveAspectFit
                smooth: true
            }
            Image {
                anchors.fill: parent
                source: root.partsDir + (headItem.eyesClosed ? "eyes-closed.svg" : "eyes-open.svg")
                fillMode: Image.PreserveAspectFit
                smooth: true
            }
            Image {
                width: parent.width
                height: parent.height
                x: root.lookX * headItem.unit * 2.5
                y: root.lookY * headItem.unit * 1.5
                visible: !headItem.eyesClosed
                source: root.partsDir + "pupils.svg"
                fillMode: Image.PreserveAspectFit
                smooth: true
                Behavior on x { enabled: root.animate; SmoothedAnimation { velocity: headItem.unit * 30 } }
                Behavior on y { enabled: root.animate; SmoothedAnimation { velocity: headItem.unit * 30 } }
            }
        }

        // What he caught: a plain arrow under his toes (drawn before the legs), the size of a real pointer
        Image {
            id: caught
            readonly property var leg: root.side === "left" ? legL : legR
            // a little past the toes, so the paw holds it down and the arrow pokes out
            readonly property real tipX: leg.tipX + Math.cos(leg.angle) * 3
            readonly property real tipY: leg.tipY + Math.sin(leg.angle) * 3
            visible: root.dropped < 1
            opacity: 1 - root.dropped
            width: Kirigami.Units.gridUnit * 0.8
            height: Kirigami.Units.gridUnit * 1.2
            x: tipX * root.k - width * 0.5
            y: tipY * root.k - height * 0.5 + root.dropped * 16 * root.k
            source: root.partsDir + "pointer.svg"
            sourceSize: Qt.size(Math.round(width * 2), Math.round(height * 2))
            smooth: true
        }

        Leg { id: legL; cat: root; which: "left"; wx: root.wristLX; wy: root.wristLY }
        Leg { id: legR; cat: root; which: "right"; wx: root.wristRX; wy: root.wristRY }

    }

    // A front leg: upper arm and forearm in the coat colour over a soft contour (which starts a little
    // below the shoulder, so the leg grows out of the chest), and the paw turned with the forearm
    component Leg: Item {
        id: leg
        property var cat                     // the CasperGrabber: shoulders, colours, pose
        property string which: "left"
        property real wx
        property real wy
        readonly property var pts: leg.cat.legPoints(which, wx, wy)
        readonly property real angle: Math.atan2(pts.w.y - pts.s.y, pts.w.x - pts.s.x)
        // the end of the toes, where a caught pointer sits
        readonly property real tipX: pts.w.x + Math.cos(angle) * 15.5
        readonly property real tipY: pts.w.y + Math.sin(angle) * 15.5
        readonly property bool active: leg.cat.side === which
        readonly property real kk: leg.cat.k
        anchors.fill: parent

        Shape {
            anchors.fill: parent
            preferredRendererType: Shape.CurveRenderer
            ShapePath {
                fillColor: leg.cat.line
                strokeColor: "transparent"
                strokeWidth: 0
                PathPolyline { path: leg.cat.legOutline(leg.pts, 1.6, 0.18, 0.42) }
            }
            ShapePath {
                fillColor: leg.cat.coat
                strokeColor: "transparent"
                strokeWidth: 0
                PathPolyline { path: leg.cat.legOutline(leg.pts, 0, 0, 1) }
            }
        }

        // 24 x 24 paw part (drawn pawSize wide), wrist at (12, 4), toes pointing down; turned so the toes lead
        Image {
            id: pawImage
            readonly property real u: leg.cat.pawSize / 24 * leg.kk
            width: 24 * u
            height: 24 * u
            x: leg.pts.w.x * leg.kk - 12 * u
            y: leg.pts.w.y * leg.kk - 4 * u
            // pads only show once the paw is off the floor
            readonly property real lift: Math.hypot(leg.pts.w.x - leg.cat.restOf(leg.which).x, leg.pts.w.y - leg.cat.restOf(leg.which).y)
            source: leg.cat.partsDir + "paw-" + (!leg.active || (leg.cat.pawPose === "spread" && lift < 12) ? "rest" : leg.cat.pawPose) + ".svg"
            sourceSize: Qt.size(Math.round(width * 2), Math.round(height * 2))
            smooth: true
            transform: Rotation { origin.x: 12 * pawImage.u; origin.y: 4 * pawImage.u; angle: leg.angle * 180 / Math.PI - 90 }
        }
    }

    // Coat and contour colours for the live legs, generated from the palette like the SVG parts
    Doorstep.Palette { id: pal }
    readonly property color coat: pal.casperCoat
    readonly property color line: isDark ? pal.casperLineDark : pal.casperLineLight
}
