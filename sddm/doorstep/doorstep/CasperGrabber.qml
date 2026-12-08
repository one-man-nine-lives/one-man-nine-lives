// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: techonerd
// CasperGrabber.qml — Interactive playful cat easter egg for Doorstep SDDM theme
//
// States: waiting -> watching -> reaching -> grabbed -> released
// Modular vector parts loaded exclusively from casper/<variant>/ per art/casper-parts/README.md

import QtQuick
import org.kde.kirigami as Kirigami

Item {
    id: root

    property bool isDark: true
    property bool playful: true
    property string forceState: ""
    property bool armExtended: false

    property real headAngle: 0
    // At rest the arm hangs down beside the other front leg; positive angles swing it out to the left
    readonly property real restArmAngle: -25
    property real armAngle: restArmAngle
    property real targetHeadAngle: 0
    property real targetArmAngle: restArmAngle
    // Which front paw reaches: "left" or "right" as the viewer sees it; the other leg stays resting
    property string side: "left"
    // Where his eyes look, -1..1 across and down; the pupils slide inside the eyes
    property real lookX: 0
    property real lookY: 0
    property real tailAngle: 0

    readonly property string partsDir: "casper/" + (isDark ? "dark/" : "light/")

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

    readonly property bool isReachingOrGrabbed: state === "reaching" || state === "grabbed" || state === "released"

    onStateChanged: {
        if (state === "waiting") {
            targetHeadAngle = 0
            lookX = 0
            lookY = 0
            targetArmAngle = restArmAngle
            armExtended = false
        } else if (state === "watching") {
            targetArmAngle = restArmAngle
            armExtended = false
        }
    }

    onForceStateChanged: applyForcedState()
    Component.onCompleted: applyForcedState()

    function applyForcedState() {
        if (forceState === "") return
        state = forceState
        if (forceState === "waiting") {
            targetHeadAngle = 0
            headAngle = 0
            targetArmAngle = restArmAngle
            armAngle = restArmAngle
            armExtended = false
        } else if (forceState === "watching") {
            targetHeadAngle = -5
            headAngle = -5
            targetArmAngle = restArmAngle
            armAngle = restArmAngle
            armExtended = false
        } else if (forceState === "reaching") {
            targetHeadAngle = -8
            headAngle = -8
            targetArmAngle = 45
            armAngle = 45
            armExtended = true
        } else if (forceState === "grabbed") {
            targetHeadAngle = -5
            headAngle = -5
            targetArmAngle = 25
            armAngle = 25
            armExtended = false
        } else if (forceState === "released") {
            targetHeadAngle = -3
            headAngle = -3
            targetArmAngle = 10
            armAngle = 10
            armExtended = false
        }
    }

    // ---------------------------------------------------------------
    // Timers for interactive behaviors
    // ---------------------------------------------------------------
    Timer {
        id: reachTimer
        interval: 2000
        repeat: false
        onTriggered: {
            if (root.state === "reaching") {
                root.armExtended = true
            }
        }
    }

    Timer {
        id: grabDurationTimer
        interval: 2000
        repeat: false
        onTriggered: {
            root.state = "released"
            releaseCooldownTimer.restart()
        }
    }

    Timer {
        id: releaseCooldownTimer
        interval: 800
        repeat: false
        onTriggered: {
            root.armExtended = false
            if (!root.playful || root.forceState !== "") {
                root.state = "waiting"
                return
            }
            if (innerZone.containsMouse) {
                root.state = "reaching"
                reachTimer.restart()
            } else if (outerZone.containsMouse) {
                root.state = "watching"
            } else {
                root.state = "waiting"
                root.targetHeadAngle = 0
            }
        }
    }

    // A slow, uneven tail swish: each sweep picks a new side, size and pace, with now and then a rest
    Timer {
        id: tailTimer
        interval: 1500
        running: root.playful && root.state !== "grabbed" && root.forceState === "" && Kirigami.Units.longDuration > 0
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

    // Smooth head & arm motion using Kirigami animation durations
    // The head turns slowly and only a little; the eyes do most of the following
    onTargetHeadAngleChanged: {
        if (Kirigami.Units.shortDuration > 0 && root.forceState === "") {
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

    onTargetArmAngleChanged: {
        if (Kirigami.Units.shortDuration > 0 && root.forceState === "") {
            armAnim.to = targetArmAngle
            armAnim.restart()
        } else {
            armAngle = targetArmAngle
        }
    }

    NumberAnimation {
        id: armAnim
        target: root
        property: "armAngle"
        duration: Kirigami.Units.shortDuration
        easing.type: Easing.OutQuad
    }

    // ---------------------------------------------------------------
    // Mouse Interaction Zones (acceptedButtons: Qt.NoButton never blocks clicks)
    // ---------------------------------------------------------------

    // Soft outer zone around cat for watching state
    MouseArea {
        id: outerZone
        anchors.centerIn: parent
        width: Math.max(parent.width * 3.5, 500)
        height: Math.max(parent.height * 3.5, 500)
        hoverEnabled: root.playful && root.forceState === ""
        acceptedButtons: Qt.NoButton
        preventStealing: false
        Accessible.ignored: true

        onPositionChanged: (mouse) => {
            if (!root.playful || root.forceState !== "") return
            var p = outerZone.mapToItem(root, mouse.x, mouse.y)
            root.trackHead(p.x, p.y)
        }
        onEntered: {
            if (!root.playful || root.forceState !== "") return
            if (root.state === "waiting") {
                root.state = "watching"
            }
        }
        onExited: {
            if (!root.playful || root.forceState !== "") return
            // The inner zone sits on top of this one, so moving closer to the cat also "exits" here
            if (innerZone.containsMouse || grabZone.containsMouse) return
            if (root.state !== "grabbed" && root.state !== "released") {
                root.state = "waiting"
                root.targetHeadAngle = 0
            }
        }
    }

    // Inner zone near the paw for reaching state
    MouseArea {
        id: innerZone
        width: root.width * 1.9
        height: root.height * 1.6
        x: -root.width * 0.45
        y: root.height * 0.15
        hoverEnabled: root.playful && root.forceState === ""
        acceptedButtons: Qt.NoButton
        preventStealing: false
        Accessible.ignored: true

        onPositionChanged: (mouse) => {
            if (!root.playful || root.forceState !== "") return
            var p = innerZone.mapToItem(root, mouse.x, mouse.y)
            root.trackHead(p.x, p.y)
            root.trackArm(p.x, p.y)
        }
        onEntered: {
            if (!root.playful || root.forceState !== "") return
            if (root.state !== "grabbed" && root.state !== "released") {
                root.state = "reaching"
                reachTimer.restart()
            }
        }
        onExited: {
            if (!root.playful || root.forceState !== "") return
            reachTimer.stop()
            root.armExtended = false
            if (root.state !== "grabbed" && root.state !== "released") {
                if (outerZone.containsMouse) {
                    root.state = "watching"
                } else {
                    root.state = "waiting"
                    root.targetHeadAngle = 0
                }
            }
        }
    }

    // ---------------------------------------------------------------
    // Visual Elements: Tail, Body, Head, front legs
    // ---------------------------------------------------------------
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

        // Sitting torso (both front legs are separate)
        Image {
            id: catBody
            anchors.fill: parent
            source: root.partsDir + "body.svg"
            fillMode: Image.PreserveAspectFit
            smooth: true
        }

        // Head around the neck pivot: head base, eyes, and pupils that follow the pointer
        Item {
            id: headItem
            x: parent.width * 0.25
            y: parent.height * 0.04
            width: parent.width * 0.50
            height: parent.width * 0.50

            readonly property bool eyesClosed: root.state === "grabbed" || root.state === "released"
            readonly property real unit: width / 80       // one unit of the 80 x 80 head parts

            transformOrigin: Item.Bottom
            rotation: root.headAngle

            Image {
                id: headBase
                anchors.fill: parent
                source: root.partsDir + "head.svg"
                fillMode: Image.PreserveAspectFit
                smooth: true
            }

            Image {
                id: eyesOverlay
                anchors.fill: parent
                source: root.partsDir + (headItem.eyesClosed ? "eyes-closed.svg" : "eyes-open.svg")
                fillMode: Image.PreserveAspectFit
                smooth: true
            }

            Image {
                id: pupils
                width: parent.width
                height: parent.height
                x: root.lookX * headItem.unit * 2.5
                y: root.lookY * headItem.unit * 1.5
                visible: !headItem.eyesClosed
                source: root.partsDir + "pupils.svg"
                fillMode: Image.PreserveAspectFit
                smooth: true

                Behavior on x { SmoothedAnimation { velocity: headItem.unit * 30 } }
                Behavior on y { SmoothedAnimation { velocity: headItem.unit * 30 } }
            }
        }

        // The resting front leg, on the side away from the pointer
        Item {
            id: restLeg
            x: root.side === "right" ? parent.width * 0.08 : parent.width * 0.545
            y: parent.height * 0.475
            width: parent.width * 0.375
            height: parent.height * 0.40
            transform: Scale { origin.x: restLeg.width / 2; xScale: root.side === "right" ? 1 : -1 }

            Item {
                anchors.fill: parent
                transformOrigin: Item.TopRight
                rotation: root.restArmAngle

                Image {
                    anchors.fill: parent
                    source: root.partsDir + "arm.svg"
                    fillMode: Image.PreserveAspectFit
                    smooth: true
                }
                Image {
                    anchors.fill: parent
                    source: root.partsDir + "paw-closed.svg"
                    fillMode: Image.PreserveAspectFit
                    smooth: true
                }
            }
        }

        // The reaching front leg, on the pointer's side; drawn for the left and mirrored for the right
        Item {
            id: pawArmBox
            x: root.side === "right" ? parent.width * 0.545 : parent.width * 0.08
            y: parent.height * 0.475
            width: parent.width * 0.375
            height: parent.height * 0.40
            transform: Scale { origin.x: pawArmBox.width / 2; xScale: root.side === "right" ? -1 : 1 }

            Item {
                id: pawArm
                anchors.fill: parent

                transformOrigin: Item.TopRight
                rotation: root.armAngle
                scale: root.armExtended ? 1.35 : 1.0

                Behavior on scale {
                    NumberAnimation {
                        duration: Kirigami.Units.longDuration
                        easing.type: Easing.OutBack
                    }
                }

                Image {
                    anchors.fill: parent
                    source: root.partsDir + "arm.svg"
                    fillMode: Image.PreserveAspectFit
                    smooth: true
                }

                // Paw: closed in waiting/watching, open in reaching/released, holding the cursor in grabbed
                Image {
                    anchors.fill: parent
                    source: {
                        if (root.state === "grabbed") {
                            return root.partsDir + "paw-holding-cursor.svg"
                        }
                        if (root.state === "reaching" || root.state === "released") {
                            return root.partsDir + "paw-open.svg"
                        }
                        return root.partsDir + "paw-closed.svg"
                    }
                    fillMode: Image.PreserveAspectFit
                    smooth: true
                }

                // Paw tip reference point
                Item {
                    id: pawTip
                    x: parent.width * 0.27
                    y: parent.height * 0.85
                    width: 1
                    height: 1
                }

                // Grab Zone at Paw Tip
                MouseArea {
                    id: grabZone
                    anchors.centerIn: pawTip
                    width: (root.state === "grabbed") ? (pawArm.width * 2.5) : (Kirigami.Units.gridUnit * 2.5)
                    height: (root.state === "grabbed") ? (pawArm.height * 2.5) : (Kirigami.Units.gridUnit * 2.5)
                    hoverEnabled: root.playful && root.forceState === ""
                    acceptedButtons: Qt.NoButton
                    preventStealing: false
                    Accessible.ignored: true

                    cursorShape: (root.state === "grabbed") ? Qt.BlankCursor : Qt.ArrowCursor

                    onEntered: {
                        if (!root.playful || root.forceState !== "") return
                        if (root.state !== "grabbed" && root.state !== "released") {
                            root.triggerGrab()
                        }
                    }
                }
            }
        }
    }

    // ---------------------------------------------------------------
    // Math & Tracking Helpers
    // ---------------------------------------------------------------
    function trackHead(mx, my) {
        if (!root.playful || root.forceState !== "") return
        var dx = (mx - (headItem.x + headItem.width / 2)) / root.width
        var dy = (my - (headItem.y + headItem.height / 2)) / root.height
        // A small tilt towards the pointer; the eyes do most of the following
        root.targetHeadAngle = Math.max(-8, Math.min(8, dx * 6))
        root.lookX = Math.max(-1, Math.min(1, dx * 1.5))
        root.lookY = Math.max(-1, Math.min(1, dy * 1.5))
    }

    function trackArm(mx, my) {
        if (!root.playful || root.forceState !== "") return
        // Reach with the paw on the pointer's side; a dead band in the middle stops it flipping back and forth
        var middle = root.width / 2
        if (mx > middle + root.width * 0.1)
            root.side = "right"
        else if (mx < middle - root.width * 0.1)
            root.side = "left"
        // The arm is drawn for the left side; on the right the same angles are mirrored
        var shoulderX = root.width * 0.08 + pawArmBox.width * 0.75
        var shoulderY = pawArmBox.y + pawArmBox.height * 0.125
        var dx = root.side === "right" ? (root.width - mx) - shoulderX : mx - shoulderX
        var dy = my - shoulderY
        var angleDeg = Math.atan2(dy, dx) * 180 / Math.PI
        // Relative to default arm angle towards floor-left (~ 120°)
        var diff = angleDeg - 120
        while (diff > 180) diff -= 360
        while (diff < -180) diff += 360
        root.targetArmAngle = Math.max(-55, Math.min(55, diff))
    }

    function triggerGrab() {
        reachTimer.stop()
        root.state = "grabbed"
        grabDurationTimer.restart()
    }
}
