// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: techonerd
// Eye break: Casper sits, spots a moth coming in from one side (random each break), drops into a
// low hunting crouch and follows it with wide pupils while it wanders round him (left, right, or
// over the top, never across him). Near the end it drifts within reach, he wiggles, rises up on
// his hind legs and his front paws close on it just as the break ends, whatever its length.
// Everything runs off one clock, so the moth is exactly where his paws meet.

import QtQuick
import org.kde.kirigami as Kirigami
import "poses.js" as Poses

Item {
    id: stage

    property int totalSec: 20
    property int remainingSec: 20
    property bool running: false
    property bool dark: false
    property bool animate: true

    readonly property string variant: dark ? "dark" : "light"
    property real elapsed: 0
    property real startMs: 0
    property bool fromRight: false          // the side the moth comes from, and the way Casper faces

    // ---------------------------------------------------------------- timeline (seconds)
    readonly property real tEnd: Math.max(4, totalSec)
    readonly property real sitUntil: Math.min(0.8, tEnd * 0.06)
    readonly property real crouchAt: sitUntil + Math.min(0.6, tEnd * 0.05)
    readonly property real lureAt: Math.max(tEnd * 0.5, tEnd - 3.2)
    readonly property real wiggleAt: Math.max(tEnd * 0.6, tEnd - 2.2)
    readonly property real riseAt: Math.max(tEnd * 0.8, tEnd - 1.0)
    readonly property real catchAt: riseAt + Math.min(0.45, tEnd * 0.06)
    readonly property bool caught: animate && elapsed >= catchAt

    // ---------------------------------------------------------------- Casper's place
    readonly property real catW: Math.min(width * 0.3, height * 1.5)
    readonly property real k: catW / 320
    readonly property real catX: (width - catW) / 2
    readonly property real catY: height - catW * 200 / 320
    // canvas point (Casper faces left on his canvas) to stage point, mirrored when he faces right
    function toStage(cx, cy) {
        return Qt.point(catX + (fromRight ? 320 - cx : cx) * k, catY + cy * k)
    }
    // where both front paws meet at the top of the catch
    readonly property point catchPoint: {
        const u = Poses.HUNT.upright
        return toStage((u.fn[1][0] + u.ff[1][0]) / 2, (u.fn[1][1] + u.ff[1][1]) / 2)
    }
    readonly property real mothSize: Math.max(20, 22 * k)
    readonly property real margin: 14 * k
    // the moth keeps out of this box (the whole cat, standing included) until he comes for it
    readonly property rect keepOut: Qt.rect(catX - margin, catY - margin, catW + 2 * margin, height - catY + margin)

    // ---------------------------------------------------------------- the pose at `elapsed`
    property var pose: Poses.HUNT.sit
    function updatePose() {
        const H = Poses.HUNT, t = elapsed
        if (!animate) { pose = H.crouch; return }
        if (t < sitUntil) { pose = H.sit; return }
        if (t < crouchAt) { pose = Poses.mix(H.sit, H.crouch, Poses.ease((t - sitUntil) / (crouchAt - sitUntil))); return }
        if (t < riseAt) {
            const p = Poses.copy(H.crouch)
            // hunting stillness: a slow breath and the tail tip flicking
            const b = Math.sin(t * 1.8) * 0.8
            p.S[1] += b; p.N[1] += b * 0.6
            p.tail[2][1] += 5 * Math.sin(t * 3.1); p.tail[1][1] += 2 * Math.sin(t * 3.1 - 0.7)
            if (t >= wiggleAt) {
                // the rump wiggle before he goes, easing in and staying small
                const w = Poses.ease((t - wiggleAt) / 0.4) * Math.sin((t - wiggleAt) * Math.PI * 2 * 2.4)
                p.H[0] += 3 * w; p.hn[0][0] += 3 * w; p.hf[0][0] += 3 * w
                p.tail[2][0] += 6 * w
            }
            pose = p
            return
        }
        pose = Poses.mix(H.crouch, H.upright, Poses.ease((t - riseAt) / (catchAt - riseAt)))
    }

    // ---------------------------------------------------------------- the moth
    property point mothPos: Qt.point(-100, -100)        // top-left of the moth image
    property point vel: Qt.point(0, 0)
    property var route: []

    function sideOf(p) {
        if (p.y + mothSize < keepOut.y) return "top"
        return p.x + mothSize / 2 < width / 2 ? "left" : "right"
    }
    function randomIn(zone) {
        const m = mothSize
        if (zone === "top")
            return Qt.point(Math.random() * (width - m), Math.random() * Math.max(1, keepOut.y - m))
        const left = zone === "left"
        const x0 = left ? 0 : keepOut.x + keepOut.width
        const x1 = left ? keepOut.x - m : width - m
        return Qt.point(x0 + Math.random() * Math.max(1, x1 - x0), Math.random() * (height - m))
    }
    function nextWaypoint() {
        const zones = ["left", "right", "top", "top"]
        const target = zones[Math.floor(Math.random() * zones.length)]
        const here = sideOf(mothPos)
        const crossing = (here === "left" && target === "right") || (here === "right" && target === "left")
        route = crossing ? [randomIn("top"), randomIn(target)] : [randomIn(target)]
    }
    function fly(dt) {
        if (caught)
            return
        const luring = elapsed >= lureAt
        if (!luring && !route.length)
            nextWaypoint()
        const goal = luring ? Qt.point(catchPoint.x - mothSize / 2, catchPoint.y - mothSize / 2) : route[0]
        const dx = goal.x - mothPos.x, dy = goal.y - mothPos.y
        const dist = Math.sqrt(dx * dx + dy * dy)
        if (!luring && dist < mothSize * 0.6) {
            route = route.slice(1)
            return
        }
        let speed = 3 * mothSize * (0.6 + Math.min(1, dist / (mothSize * 4)))
        if (luring)            // arrive a moment before his paws do, then hover
            speed = dist / Math.max(0.15, catchAt - 0.2 - elapsed)
        const settle = luring && dist < mothSize * 0.6
        const wob = Math.sin(elapsed * 7.3) * mothSize * (settle ? 0.15 : 1.2)
        const n = Math.max(1, dist)
        const want = Qt.point(dx / n * speed - dy / n * wob * 0.3, dy / n * speed + wob * 0.5)
        const a = Math.min(1, dt * (luring ? 8 : 2.5))
        vel = Qt.point(vel.x + (want.x - vel.x) * a, vel.y + (want.y - vel.y) * a)
        let nx = mothPos.x + vel.x * dt, ny = mothPos.y + vel.y * dt
        if (!luring) {
            // never over Casper: push out of his box the short way
            const bx = keepOut.x - mothSize, bw = keepOut.width + mothSize, by = keepOut.y - mothSize
            if (nx > bx && nx < bx + bw && ny > by) {
                const toLeft = nx - bx, toRight = bx + bw - nx, toTop = ny - by
                const best = Math.min(toLeft, toRight, toTop)
                if (best === toTop) ny = by
                else if (best === toLeft) nx = bx
                else nx = bx + bw
            }
            nx = Math.max(-mothSize * 2, Math.min(width + mothSize, nx))
            ny = Math.max(0, Math.min(height - mothSize, ny))
        }
        mothPos = Qt.point(nx, ny)
    }

    // ---------------------------------------------------------------- clock
    function restart() {
        startMs = Date.now() - (totalSec - remainingSec) * 1000
        elapsed = totalSec - remainingSec
        fromRight = Math.random() < 0.5
        placed = false
        placeMoth()
        updatePose()
    }
    // the moth flutters in from off-screen on its side (once the stage has a size)
    property bool placed: false
    function placeMoth() {
        if (placed || width <= 0 || height <= 0)
            return
        mothPos = Qt.point(fromRight ? width + mothSize : -mothSize * 2, height * (0.1 + Math.random() * 0.35))
        vel = Qt.point(0, 0)
        route = [randomIn(fromRight ? "right" : "left")]
        placed = true
    }
    onWidthChanged: placeMoth()
    onHeightChanged: placeMoth()
    onRunningChanged: if (running) restart()
    Component.onCompleted: if (running) restart()
    onRemainingSecChanged: {
        const shouldBe = totalSec - remainingSec
        if (remainingSec === totalSec)
            restart()
        else if (elapsed < shouldBe - 2 || elapsed > shouldBe + 2.5)     // only a real jump (a snooze, the machine asleep), never tick jitter
            startMs = Date.now() - shouldBe * 1000
    }

    FrameAnimation {
        running: stage.running && stage.visible && stage.animate
        onTriggered: {
            const before = stage.elapsed
            stage.elapsed = Math.min(stage.totalSec, (Date.now() - stage.startMs) / 1000)
            stage.fly(Math.max(0, Math.min(stage.elapsed - before, 0.05)))
            stage.updatePose()
        }
    }

    // ---------------------------------------------------------------- drawing
    CasperSide {
        id: casper
        x: stage.catX
        y: stage.catY
        width: stage.catW
        height: width * 200 / 320
        dark: stage.dark
        pose: stage.pose
        hunting: stage.elapsed >= stage.sitUntil || !stage.animate
        // the moth's centre in his own (unmirrored) coordinates
        gaze: {
            const mx = stage.mothPos.x + stage.mothSize / 2 - stage.catX
            return Qt.point(stage.fromRight ? width - mx : mx, stage.mothPos.y + stage.mothSize / 2 - stage.catY)
        }
        transform: Scale { origin.x: casper.width / 2; xScale: stage.fromRight ? -1 : 1 }
    }

    Image {
        id: mothImage
        x: stage.mothPos.x
        y: stage.mothPos.y
        width: stage.mothSize
        height: stage.mothSize
        visible: !stage.caught && stage.animate
        source: "casper/moth-" + stage.variant + ".svg"
        sourceSize: Qt.size(width * 2, height * 2)
        smooth: true
        transform: Scale { id: flap; origin.x: mothImage.width / 2; xScale: 1 }
        SequentialAnimation {
            running: stage.running && stage.animate && mothImage.visible
            loops: Animation.Infinite
            NumberAnimation { target: flap; property: "xScale"; to: 0.3; duration: Kirigami.Units.shortDuration * 0.7; easing.type: Easing.InOutQuad }
            NumberAnimation { target: flap; property: "xScale"; to: 1; duration: Kirigami.Units.shortDuration * 0.7; easing.type: Easing.InOutQuad }
        }
    }
}
