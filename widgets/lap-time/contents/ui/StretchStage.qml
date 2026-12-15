// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: techonerd
// Stretch break: Casper walks in from the right, stops to stretch (one or two random cat stretches
// at each stop, never the same one twice running), walks on, and leaves on the left as the break ends.
// Everything is timed from the break length, so a 2-minute and a 10-minute break both fit.

import QtQuick
import "poses.js" as Poses

Item {
    id: stage

    property int totalSec: 300
    property int remainingSec: 300
    property bool running: false
    property bool dark: false
    property bool animate: true                 // false when Plasma's animations are off

    // what Casper is doing now, for the caption under him: "walk", "bow", "rear" or "hump"
    readonly property string activity: current.activity

    property real elapsed: 0
    property real startMs: 0
    property var plan: []
    property real seed: 0
    property var current: ({ activity: "walk", x: 1, pose: Poses.STAND })
    property real walked: 0                     // canvas units walked so far, drives the step cycle

    readonly property real catWidth: Math.min(width * 0.34, height * 1.6)

    function restart() {
        startMs = Date.now() - (totalSec - remainingSec) * 1000
        elapsed = totalSec - remainingSec
        seed = Math.floor(Math.random() * 4294967296)
        replan()
    }
    // lay the break out for the current size (the same stretches, if only the size changed)
    function replan() {
        if (width <= 0 || catWidth <= 0)
            return
        plan = Poses.plan(totalSec, width, catWidth, Poses.seeded(seed))
        update()
    }

    // Where Casper is and how he stands at `elapsed`
    function update() {
        if (!plan.length)
            return
        const t = elapsed
        let seg = plan[plan.length - 1]
        for (let i = 0; i < plan.length; ++i) {
            if (t < plan[i].t1) { seg = plan[i]; break }
        }
        if (seg.kind === "walk") {
            const u = Poses.clamp01((t - seg.t0) / Math.max(0.001, seg.t1 - seg.t0))
            const x = seg.x0 + (seg.x1 - seg.x0) * u
            // steps match the ground speed, so his paws never slide
            const unitsWalked = (plan[0].x0 - x) / (catWidth / 320)
            const pose = stage.animate ? Poses.walk(unitsWalked / (Poses.STRIDE / 0.6)) : Poses.STAND
            current = { activity: "walk", x: x, pose: pose }
            return
        }
        // stretching: stand -> first hold -> (second hold) -> stand, easing between them
        const local = t - seg.t0
        const keys = ["walk"].concat(seg.holds.map(function (h) { return h.pose }), ["walk"])
        let at = 0, from = Poses.STAND, to = Poses.STAND, blend = 1, activity = keys[1]
        for (let i = 0; i < seg.holds.length + 1; ++i) {
            const a = i === 0 ? Poses.STAND : Poses.POSES[keys[i]]
            const b = i === seg.holds.length ? Poses.STAND : Poses.POSES[keys[i + 1]]
            if (local < at + seg.tr) {                       // moving from a to b
                from = a; to = b; blend = Poses.ease((local - at) / seg.tr)
                activity = keys[i + 1] === "walk" ? keys[i] : keys[i + 1]
                break
            }
            at += seg.tr
            if (i < seg.holds.length) {
                if (local < at + seg.holds[i].hold) {          // holding b
                    from = b; to = b; blend = 1; activity = keys[i + 1]
                    break
                }
                at += seg.holds[i].hold
            }
        }
        let pose = Poses.mix(from, to, stage.animate ? blend : 1)
        if (stage.animate)
            pose = Poses.breathe(pose, t)
        current = { activity: activity === "walk" ? keys[1] : activity, x: seg.x, pose: pose }
    }

    onRunningChanged: if (running) restart()
    onWidthChanged: replan()
    onCatWidthChanged: replan()
    onRemainingSecChanged: {
        // stay in step with the countdown (snoozes, a busy machine)
        const shouldBe = totalSec - remainingSec
        if (remainingSec === totalSec)
            restart()
        else if (elapsed < shouldBe - 2 || elapsed > shouldBe + 2.5)     // only a real jump (a snooze, the machine asleep), never tick jitter
            startMs = Date.now() - shouldBe * 1000
    }

    FrameAnimation {
        running: stage.running && stage.visible
        onTriggered: {
            stage.elapsed = Math.min(stage.totalSec, (Date.now() - stage.startMs) / 1000)
            stage.update()
        }
    }

    CasperSide {
        id: casper
        width: stage.catWidth
        height: width * 200 / 320
        x: stage.current.x - width / 2
        anchors.bottom: parent.bottom
        dark: stage.dark
        pose: stage.current.pose
        eyesClosed: stage.current.activity !== "walk"
    }
}
