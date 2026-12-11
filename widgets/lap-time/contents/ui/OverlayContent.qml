pragma ComponentBehavior: Bound
// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: techonerd
// Lap Time break overlay: one full-screen dimmed layout for every break. Casper acts in the
// middle of the screen (EyeStage or StretchStage) and the text sits below him from about 60 %.

import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PlasmaComponents3

Item {
    id: overlayContent

    property string breakType: "stretch"
    readonly property bool isEye: breakType === "eye"

    // Break definitions: texts, Casper picture and default behavior
    readonly property var breaks: ({
        "eye": {
            title: i18n("Eye break"),
            message: i18n("Casper is hunting a moth. You look at something about 6 metres (20 feet) away until the timer ends."),
            tip: i18n("Blink slowly a few times; it rewets your eyes.")
        },
        "stretch": {
            title: i18n("Time to stretch"),
            message: i18n("Casper has claimed your lap. Stand up, stretch and take a breather."),
            tip: i18n("Roll your shoulders back 5 times, unclench your jaw and stretch your spine upward.")
        }
    })
    readonly property var current: breaks[breakType] || breaks["stretch"]
    // What you do while Casper holds each stretch (keys are the poses in poses.js)
    readonly property var stretches: ({
        "walk": i18n("Stand up and walk a few steps with Casper."),
        "bow": i18n("Front stretch, like Casper: hands on the desk, step back and let your chest sink between your arms."),
        "rear": i18n("Back-leg stretch: hold the desk, step one foot back and press the heel down. Swap legs halfway."),
        "hump": i18n("Hump up: round your back and tuck your chin, then slowly roll up tall again."),
        "reach": i18n("Reach one arm up high, then the other, like Casper reaching for a toy.")
    })
    property int remainingSec: 20
    property int totalSec: 20
    property int snoozeCount: 0
    property int maxSnoozes: 3
    property int snoozeMin: 5
    // Colours come from the active colour scheme's named roles (Window set), so the same
    // names give the right light or dark value; nothing is hard-coded per variant.
    Kirigami.Theme.colorSet: Kirigami.Theme.Window
    Kirigami.Theme.inherit: false
    function tint(c, a) { return Qt.rgba(c.r, c.g, c.b, a) }
    property bool isDark: (0.2126 * Kirigami.Theme.backgroundColor.r + 0.7152 * Kirigami.Theme.backgroundColor.g
                           + 0.0722 * Kirigami.Theme.backgroundColor.b) < 0.5
    readonly property color monoBg: Kirigami.Theme.backgroundColor
    readonly property color monoFg: Kirigami.Theme.textColor
    readonly property color monoFgMuted: Kirigami.Theme.disabledTextColor
    readonly property color monoOverlay: tint(Kirigami.Theme.backgroundColor, 0.75)
    readonly property color monoRim: tint(Kirigami.Theme.textColor, 0.12)
    readonly property color amberAccent: Kirigami.Theme.highlightColor

    signal snoozeRequested()
    signal skipRequested()
    signal completed()

    implicitWidth: Screen.width
    implicitHeight: Screen.height

    Keys.onEscapePressed: overlayContent.skipRequested()
    Keys.onReturnPressed: overlayContent.completed()
    Keys.onEnterPressed: overlayContent.completed()

    Rectangle {
        id: backdrop
        anchors.fill: parent
        color: overlayContent.tint(overlayContent.monoBg, 0.85)
    }

    // Casper's stage: the middle band of the screen, above the text
    Item {
        id: stageArea
        anchors.left: parent.left
        anchors.right: parent.right
        y: parent.height * 0.06
        height: parent.height * 0.5

        EyeStage {
            anchors.fill: parent
            visible: overlayContent.isEye
            totalSec: overlayContent.totalSec
            remainingSec: overlayContent.remainingSec
            running: overlayContent.isEye && overlayContent.visible
            dark: overlayContent.isDark
            animate: Kirigami.Units.longDuration > 0
        }
        StretchStage {
            id: stretchStage
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            height: Math.min(parent.height * 0.72, Kirigami.Units.gridUnit * 20)
            visible: !overlayContent.isEye
            totalSec: overlayContent.totalSec
            remainingSec: overlayContent.remainingSec
            running: !overlayContent.isEye && overlayContent.visible
            dark: overlayContent.isDark
            animate: Kirigami.Units.longDuration > 0
        }
    }

    ColumnLayout {
        id: textColumn
        anchors.horizontalCenter: parent.horizontalCenter
        y: parent.height * 0.6
        width: Math.min(parent.width - Kirigami.Units.gridUnit * 4,
                        Math.max(Kirigami.Units.gridUnit * 28, buttonRow.implicitWidth))
        spacing: Kirigami.Units.largeSpacing

        ColumnLayout {
            Layout.fillWidth: true
            spacing: Kirigami.Units.smallSpacing

            Kirigami.Heading {
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                horizontalAlignment: Text.AlignHCenter
                text: overlayContent.current.title
                color: overlayContent.monoFg
                level: 1
            }

            PlasmaComponents3.Label {
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                horizontalAlignment: Text.AlignHCenter
                text: overlayContent.isEye ? overlayContent.current.message
                                           : overlayContent.stretches[stretchStage.activity] || overlayContent.current.message
                color: overlayContent.monoFgMuted
            }
        }

        // Countdown
        PlasmaComponents3.Label {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            text: {
                var m = Math.floor(overlayContent.remainingSec / 60)
                var s = overlayContent.remainingSec % 60
                return (m < 10 ? "0" : "") + m + ":" + (s < 10 ? "0" : "") + s
            }
            color: overlayContent.monoFg
            font.pointSize: Kirigami.Theme.defaultFont.pointSize * 3.5
            font.weight: Font.DemiBold
        }

        PlasmaComponents3.Label {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            horizontalAlignment: Text.AlignHCenter
            text: i18n("Tip: %1", overlayContent.current.tip)
            color: overlayContent.monoFgMuted
            font.pointSize: Kirigami.Theme.smallFont.pointSize
            font.italic: true
        }

        RowLayout {
            id: buttonRow
            Layout.alignment: Qt.AlignHCenter
            Layout.topMargin: Kirigami.Units.largeSpacing
            spacing: Kirigami.Units.largeSpacing

            PlasmaComponents3.Button {
                icon.name: "alarm-symbolic"
                text: i18nc("@action:button %1 is minutes, %2 is count left", "Snooze (%1 min, %2 left)",
                            overlayContent.snoozeMin,
                            Math.max(0, overlayContent.maxSnoozes - overlayContent.snoozeCount))
                enabled: overlayContent.snoozeCount < overlayContent.maxSnoozes
                onClicked: overlayContent.snoozeRequested()
            }
            PlasmaComponents3.Button {
                icon.name: "media-skip-forward"
                text: i18n("Skip (Esc)")
                onClicked: overlayContent.skipRequested()
            }
            PlasmaComponents3.Button {
                icon.name: "dialog-ok"
                text: i18n("I'm on it")
                highlighted: true
                focus: true
                onClicked: overlayContent.completed()
            }
        }
    }
}
