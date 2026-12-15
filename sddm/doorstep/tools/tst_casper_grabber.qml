// SPDX-License-Identifier: GPL-3.0-or-later
// Headless test of Doorstep's playful cat: moves the pointer in small steps and checks the
// cat goes waiting -> watching -> reaching -> grabbed (he aims, strikes and catches it, which takes
// a moment, so the test waits for it), lets go again, and calms down when the pointer leaves.
// Run (nothing is installed):
//   QT_QPA_PLATFORM=offscreen /usr/lib/qt6/bin/qmltestrunner -input sddm/doorstep/tools/tst_casper_grabber.qml \
//       -import /usr/lib/x86_64-linux-gnu/qt6/qml

import QtQuick
import QtTest
import "../doorstep" as Doorstep

Item {
    id: scene
    width: 1600
    height: 1000

    Component {
        id: catComponent
        Doorstep.CasperGrabber { x: 1100; y: 600 }
    }

    TestCase {
        name: "CasperGrabber"
        when: windowShown

        // Walk the pointer from (x0, y0) to (x1, y1) in small steps; return the states seen, in order
        function walk(cat, x0, y0, x1, y1, seen) {
            for (let t = 0; t <= 1.0001; t += 0.005) {
                mouseMove(scene, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
                wait(4)
                if (seen[seen.length - 1] !== cat.state)
                    seen.push(cat.state)
            }
            return seen
        }

        // Every state the cat goes through, in order
        function track(cat) {
            const seen = [cat.state]
            cat.stateChanged.connect(() => { if (seen[seen.length - 1] !== cat.state) seen.push(cat.state) })
            return seen
        }

        function test_approach_to_paw_is_grabbed() {
            const cat = createTemporaryObject(catComponent, scene)
            mouseMove(scene, 200, 900)
            wait(20)
            const seen = track(cat)
            walk(cat, 200, 900, cat.x - 10, cat.y + cat.height * 0.7, [])
            tryCompare(cat, "state", "grabbed", 3000)
            compare(seen.join(" > "), "waiting > watching > reaching > grabbed")
            compare(cat.side, "left")
            compare(cat.pawPose, "curl")
            // he lets go after a while, and his paw goes back to the floor
            tryCompare(cat, "state", "released", 3000)
            compare(cat.pawPose, "rest")
        }

        function test_pointer_on_the_right_uses_the_right_paw() {
            const cat = createTemporaryObject(catComponent, scene)
            mouseMove(scene, 1580, 900)
            wait(20)
            const seen = track(cat)
            walk(cat, 1580, 900, cat.x + cat.width + 10, cat.y + cat.height * 0.7, [])
            tryCompare(cat, "state", "grabbed", 3000)
            compare(seen.join(" > "), "waiting > watching > reaching > grabbed")
            compare(cat.side, "right")
        }

        function test_out_of_reach_is_a_miss() {
            const cat = createTemporaryObject(catComponent, scene)
            mouseMove(scene, 200, 900)
            wait(20)
            // near enough to swat at, too far to catch
            walk(cat, 200, 900, cat.x - cat.width * 0.22, cat.y + cat.height * 0.49, [])
            compare(cat.state, "reaching")
            wait(1500)
            verify(cat.state !== "grabbed")
        }

        function test_leg_stays_joined_and_straight() {
            const cat = createTemporaryObject(catComponent, scene)
            // any wrist, near or far: the leg starts at the shoulder and only stretches or tucks a little
            for (const w of [[-60, 60], [20, 170], [69, 140], [140, 40], [69, 300]]) {
                const p = cat.legPoints("left", w[0], w[1])
                compare(p.s.x, cat.shoulderL.x)
                const len = Math.hypot(p.w.x - p.s.x, p.w.y - p.s.y)
                verify(len >= cat.minLen - 0.01 && len <= cat.reach + 0.01, "length " + len)
            }
        }

        function test_leaving_calms_the_cat() {
            const cat = createTemporaryObject(catComponent, scene)
            mouseMove(scene, 200, 900)
            wait(20)
            // close to the cat, but not at the paw
            const near = [cat.x + cat.width / 2, cat.y - cat.height * 0.5]
            walk(cat, 200, 900, near[0], near[1], [])
            compare(cat.state, "watching")
            walk(cat, near[0], near[1], 100, 100, [])
            compare(cat.state, "waiting")
            compare(cat.targetHeadAngle, 0)
        }

        function test_not_playful_ignores_pointer() {
            const cat = createTemporaryObject(catComponent, scene, { playful: false })
            walk(cat, 200, 900, cat.x - 10, cat.y + cat.height * 0.75, [])
            compare(cat.state, "waiting")
        }
    }
}
