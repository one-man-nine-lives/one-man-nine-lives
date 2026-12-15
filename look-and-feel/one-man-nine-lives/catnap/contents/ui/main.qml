// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: techonerd
// main.qml: Catnap, the lock-screen wallpaper. Doorstep's door, by day with a light colour scheme and
// at night with a dark one, with Casper asleep on the doormat: he breathes, twitches the tip of his tail now and then, and little z's
// drift up from his face, small and clear by his nose, bigger and fainter as they rise.
// Parts: ../images/asleep-*.svg and z.svg on one 200 x 120 canvas (catnap-parts.md).
// One Timer drives everything from clockMs, so tests and previews can set any moment.

pragma ComponentBehavior: Bound

import QtQuick
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami

WallpaperItem {
    id: root

    // For tests and previews
    property real clockMs: 0
    property bool still: Kirigami.Units.longDuration === 0
    property int seed: 1337

    // Day or night follows the colour scheme, as in Sunbeam Live
    property bool night: Application.styleHints.colorScheme === Qt.ColorScheme.Dark

    // Motion, worked out from clockMs in updateMotion()
    property real breath: 0             // 0 breathed out, 1 breathed in
    property real headBreath: 0         // the same, 150 ms later
    property real tailTipAngle: 0
    property bool flicking: false
    property var zRise: [-1, -1, -1]    // per z: 0 by his face .. 1 gone; -1 not in the air
    readonly property bool zInAir: zRise[0] >= 0 || zRise[1] >= 0 || zRise[2] >= 0

    // 30 updates a second during a tail flick, 15 while z's float, 8 while he only breathes
    // (measured on a Radeon 680M: about 0.11 % of one core per update a second)
    readonly property int tickInterval: still ? 125 : flicking ? 33 : zInAir ? 66 : 125

    // The background picture is cropped from the left and top: the door, mat and plant stay in view
    readonly property real bgAspect: 2560 / 1440
    readonly property real shownH: Math.max(height, width / bgAspect)
    readonly property real shownW: shownH * bgAspect
    readonly property real shownX: width - shownW
    readonly property real shownY: height - shownH
    readonly property real dpr: Screen.devicePixelRatio > 0 ? Screen.devicePixelRatio : 1

    property real _lastWallMs: 0
    property var _breathStarts: []
    property var _flickStarts: []

    Accessible.ignored: true

    onClockMsChanged: updateMotion()
    onStillChanged: updateMotion()
    onSeedChanged: {
        _breathStarts = []
        _flickStarts = []
        updateMotion()
    }
    Component.onCompleted: updateMotion()

    Timer {
        interval: root.tickInterval
        running: root.visible && !root.still
        repeat: true
        onRunningChanged: root._lastWallMs = running ? Date.now() : 0
        onTriggered: {
            // Wall-clock time, so a late tick never slows Casper down
            const now = Date.now()
            root.clockMs += root._lastWallMs > 0 ? now - root._lastWallMs : interval
            root._lastWallMs = now
        }
    }

    // Deterministic random numbers per seed, index and stream
    function rand(i, stream) {
        let h = ((seed * 1000003) ^ (i * 374761393) ^ (stream * 668265263)) >>> 0
        h = (h ^ (h >>> 13)) * 1274126177 >>> 0
        h = (h ^ (h >>> 16)) * 2246822519 >>> 0
        return ((h ^ (h >>> 13)) >>> 0) / 4294967296
    }
    // Each breath 3.7 to 4.3 s; a flick every 10 to 18 s, one in four followed by a smaller one
    function breathLength(i) { return 3700 + rand(i, 1) * 600 }
    function flickGap(j) { return 10000 + rand(j, 2) * 8000 }
    function hasSecondFlick(j) { return rand(j, 3) < 0.25 }

    function lastStartBefore(starts, t) {
        let lo = 0, hi = starts.length - 1, idx = -1
        while (lo <= hi) {
            const mid = (lo + hi) >> 1
            if (starts[mid] <= t) { idx = mid; lo = mid + 1 } else { hi = mid - 1 }
        }
        return idx
    }

    // Inhale 1.6 s, exhale 1.9 s (both eased), rest for the remainder
    function breathAt(t) {
        if (t < 0)
            return 0
        if (_breathStarts.length === 0)
            _breathStarts = [0]
        while (_breathStarts[_breathStarts.length - 1] + breathLength(_breathStarts.length - 1) <= t)
            _breathStarts.push(_breathStarts[_breathStarts.length - 1] + breathLength(_breathStarts.length - 1))
        const u = t - _breathStarts[lastStartBefore(_breathStarts, t)]
        if (u < 1600)
            return 0.5 * (1 - Math.cos(Math.PI * u / 1600))
        if (u < 3500)
            return 0.5 * (1 + Math.cos(Math.PI * (u - 1600) / 1900))
        return 0
    }

    // One flick: out over 0.8 s, back over 1.0 s, eased; exactly 0 outside that
    function flickAngle(u, peak) {
        if (u <= 0 || u >= 1800)
            return 0
        return u < 800 ? peak * 0.5 * (1 - Math.cos(Math.PI * u / 800))
                       : peak * 0.5 * (1 + Math.cos(Math.PI * (u - 800) / 1000))
    }

    function updateMotion() {
        if (still) {
            breath = 0
            headBreath = 0
            tailTipAngle = 0
            flicking = false
            zRise = [0, -1, -1]          // one faint z by his face, not moving
            return
        }
        const t = Math.max(0, clockMs)
        breath = breathAt(t)
        headBreath = breathAt(t - 150)

        if (_flickStarts.length === 0)
            _flickStarts = [flickGap(0)]
        while (_flickStarts[_flickStarts.length - 1] <= t)
            _flickStarts.push(_flickStarts[_flickStarts.length - 1] + flickGap(_flickStarts.length))
        const j = lastStartBefore(_flickStarts, t)
        let angle = 0
        let busy = false
        if (j >= 0) {
            const u = t - _flickStarts[j]
            if (u < 2000) {
                angle = flickAngle(u, 10)
                busy = true
            } else if (hasSecondFlick(j) && u >= 2400 && u < 4400) {
                angle = flickAngle(u - 2400, 5)
                busy = true
            }
        }
        tailTipAngle = angle
        flicking = busy

        // A burst of three z's every 9 s, 1.1 s apart; each rises steadily for 3.3 s, so they keep
        // an even gap. The air is empty (and updates drop to 8 a second) for 3.5 s of every 9.
        const c = t % 9000
        const rises = []
        for (let i = 0; i < 3; ++i) {
            const u = c - i * 1100
            rises.push(u >= 0 && u < 3300 ? u / 3300 : -1)
        }
        zRise = rises
    }

    Image {
        anchors.fill: parent
        source: root.night ? "../images/background.jpg" : "../images/background-day.jpg"
        fillMode: Image.PreserveAspectCrop
        horizontalAlignment: Image.AlignRight
        verticalAlignment: Image.AlignBottom
        asynchronous: true
        cache: true
        // Never decoded larger than the screen shows it
        sourceSize.height: Math.min(1440, Math.round(root.shownH * root.dpr))
    }

    // Breeze writes the clock in light text, so by day the top of the wall falls into shade behind it
    Rectangle {
        visible: !root.night
        width: parent.width
        height: parent.height * 0.5
        gradient: Gradient {
            GradientStop { position: 0; color: Qt.rgba(0.11, 0.08, 0.05, 0.42) }
            GradientStop { position: 0.5; color: Qt.rgba(0.11, 0.08, 0.05, 0.32) }
            GradientStop { position: 1; color: Qt.rgba(0.11, 0.08, 0.05, 0) }
        }
    }

    // Casper on the doormat: mat centre 71.4 % across the picture, floor line 92.6 % down
    Item {
        id: cat
        width: Math.round(root.shownH * 0.31)
        height: Math.round(width * 0.6)
        x: Math.round(root.shownX + root.shownW * 0.714 - width / 2)
        y: Math.round(root.shownY + root.shownH * 0.926 - height * 106 / 120)
        readonly property size partSize: Qt.size(Math.round(width * root.dpr), Math.round(height * root.dpr))

        Image {
            id: body
            anchors.fill: parent
            source: "../images/asleep-body.svg"
            sourceSize: cat.partSize
            asynchronous: true
            cache: true
            // His back rises 2.5 % from the floor line (112, 106); the floor stays put
            transform: Scale {
                origin.x: body.width * 112 / 200
                origin.y: body.height * 106 / 120
                yScale: 1 + 0.025 * root.breath
            }
        }

        Image {
            anchors.fill: parent
            source: "../images/asleep-tail.svg"
            sourceSize: cat.partSize
            asynchronous: true
            cache: true
        }

        Image {
            id: tip
            anchors.fill: parent
            source: "../images/asleep-tail-tip.svg"
            sourceSize: cat.partSize
            asynchronous: true
            cache: true
            transform: Rotation {
                origin.x: tip.width * 116 / 200
                origin.y: tip.height * 102.5 / 120
                angle: root.tailTipAngle
            }
        }

        // The head rides 60 % of the back's rise (the back is about 81 of the 120 units tall)
        Image {
            anchors.fill: parent
            source: "../images/asleep-head.svg"
            sourceSize: cat.partSize
            asynchronous: true
            cache: true
            transform: Translate { y: -0.6 * 0.025 * root.headBreath * cat.height * 81 / 120 }
        }

        Repeater {
            model: 3

            Image {
                required property int index
                readonly property real rise: Math.max(0, root.zRise[index])
                readonly property real size: cat.width * (0.045 + 0.06 * rise)
                visible: root.zRise[index] >= 0
                width: size
                height: size
                // From in front of his face (0.06, 0.30 of the canvas), up and a little away from him
                x: cat.width * (0.06 - 0.06 * rise) + Math.sin(rise * Math.PI * 2) * cat.width * 0.015 - size / 2
                y: cat.height * (0.30 - 0.48 * rise) - size / 2
                opacity: root.still ? 0.6 : 0.9 * (1 - rise)
                source: root.night ? "../images/z.svg" : "../images/z-day.svg"
                sourceSize: Qt.size(Math.round(cat.width * 0.105 * root.dpr), Math.round(cat.width * 0.105 * root.dpr))
                asynchronous: true
                cache: true
            }
        }
    }
}
