// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: techonerd
// Headless test of Catnap: Casper asleep on the doormat, lock-screen wallpaper.
// Run (nothing is installed):
//   QT_QPA_PLATFORM=offscreen /usr/lib/qt6/bin/qmltestrunner -input look-and-feel/one-man-nine-lives/tools/tst_catnap.qml -import /usr/lib/x86_64-linux-gnu/qt6/qml

import QtQuick
import QtTest

Item {
    id: testRoot
    width: 2560
    height: 1600

    Component {
        id: catnapComponent
        Loader {
            anchors.fill: parent
            source: "../catnap/contents/ui/main.qml"
        }
    }

    function findBySource(item, name) {
        if (item.source !== undefined && item.source.toString().endsWith(name))
            return item
        for (let i = 0; i < item.children.length; ++i) {
            const found = findBySource(item.children[i], name)
            if (found)
                return found
        }
        return null
    }

    TestCase {
        name: "Catnap"
        when: windowShown

        function createCatnap() {
            const loader = createTemporaryObject(catnapComponent, testRoot)
            verify(loader.item !== null, "main.qml loads")
            loader.item.still = false
            loader.item.night = true
            return loader.item
        }

        // The first flick start for the current seed
        function firstFlick(cat) {
            for (let t = 0; t < 20000; t += 10) {
                cat.clockMs = t
                if (cat.flicking)
                    return t
            }
            fail("no flick in the first 20 s")
        }

        function test_day_and_night() {
            const cat = createCatnap()
            cat.night = false
            verify(findBySource(cat, "background-day.jpg"), "the door by day")
            verify(findBySource(cat, "asleep-head.svg"), "the same Casper")
            cat.night = true
            verify(findBySource(cat, "background.jpg"), "the door at night")
        }

        function test_breath_rises_and_rests() {
            const cat = createCatnap()
            cat.clockMs = 0
            compare(cat.breath, 0)
            cat.clockMs = 1600
            verify(Math.abs(cat.breath - 1) < 1e-6, "breathed in at 1.6 s")
            cat.clockMs = 3500
            verify(Math.abs(cat.breath) < 1e-6, "breathed out at 3.5 s")
            cat.clockMs = 3600
            compare(cat.breath, 0)
            cat.clockMs = 1750
            verify(cat.headBreath > cat.breath, "head follows 150 ms later")
        }

        function test_breath_lengths_stay_in_range() {
            const cat = createCatnap()
            for (let i = 0; i < 50; ++i) {
                const len = cat.breathLength(i)
                verify(len >= 3700 && len <= 4300, "breath " + i + " lasts " + len + " ms")
            }
        }

        function test_flick_returns_to_rest() {
            const cat = createCatnap()
            const start = firstFlick(cat)
            verify(start >= 10000 && start <= 18000, "first flick after 10 to 18 s, got " + start)
            let peak = 0
            for (let u = 0; u < 2000; u += 20) {
                cat.clockMs = start + u
                peak = Math.max(peak, cat.tailTipAngle)
            }
            verify(Math.abs(peak - 10) < 0.05, "peak 10 deg, got " + peak)
            cat.clockMs = start + 2000
            compare(cat.tailTipAngle, 0)
        }

        function test_tick_rate_follows_motion() {
            const cat = createCatnap()
            cat.clockMs = 1000                  // z's in the air
            compare(cat.zInAir, true)
            compare(cat.tickInterval, 66)
            cat.clockMs = 6800                  // all three z's gone, no flick yet
            compare(cat.zInAir, false)
            compare(cat.flicking, false)
            compare(cat.tickInterval, 125)
            const start = firstFlick(cat)
            cat.clockMs = start + 300
            compare(cat.tickInterval, 33)
        }

        function test_z_grows_and_fades_as_it_rises() {
            const cat = createCatnap()
            const z = []
            for (const t of [200, 1500, 3000]) {
                cat.clockMs = t
                z.push(cat.zRise[0])
            }
            verify(z[0] >= 0 && z[0] < z[1] && z[1] < z[2] && z[2] <= 1, "rise goes up: " + z)
            cat.clockMs = 3000
            const items = []
            const cats = findBySource(cat, "asleep-body.svg").parent
            for (let i = 0; i < cats.children.length; ++i)
                if (cats.children[i].source !== undefined && cats.children[i].source.toString().endsWith("z.svg"))
                    items.push(cats.children[i])
            compare(items.length, 3)
            // z 0 has risen furthest, z 2 has just left his face: bigger and fainter the higher it is
            verify(items[0].width > items[1].width && items[1].width > items[2].width, "size grows")
            verify(items[0].opacity < items[1].opacity && items[1].opacity < items[2].opacity, "opacity fades")
            verify(items[0].y < items[2].y, "higher up")
        }

        function test_still_freezes_everything() {
            const cat = createCatnap()
            cat.still = true
            for (const t of [0, 1600, 12000, 15000]) {
                cat.clockMs = t
                compare(cat.breath, 0)
                compare(cat.tailTipAngle, 0)
                compare(cat.flicking, false)
                compare(cat.tickInterval, 125)
                compare(cat.zRise[1], -1)
            }
        }

        function test_cat_stays_on_screen_and_on_the_mat() {
            const cat = createCatnap()
            for (const r of [[2560, 1600], [1920, 1080], [2560, 1080], [1600, 1200], [3840, 2400]]) {
                cat.width = r[0]
                cat.height = r[1]
                const body = findBySource(cat, "asleep-body.svg")
                const p0 = body.mapToItem(cat, 0, 0)
                const p1 = body.mapToItem(cat, body.width, body.height)
                verify(p0.x >= 0 && p1.x <= r[0] && p0.y >= 0 && p1.y <= r[1], r + ": on screen")
                verify(p0.x > r[0] * 0.5, r + ": in the right half, clear of the password field")
                const floorY = body.mapToItem(cat, 0, body.height * 106 / 120).y
                verify(Math.abs(floorY - (cat.shownY + cat.shownH * 0.926)) < 1.5, r + ": paws on the mat")
            }
        }
    }
}
