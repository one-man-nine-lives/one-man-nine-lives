pragma ComponentBehavior: Bound
// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: techonerd
// Lap Time overlay: every break (eye or stretch) gets the same full-screen dimmed overlay, one
// Dialog per monitor via Qt.application.screens with a shared countdown; dismissing or completing
// on any monitor closes all. PlasmaCore.Dialog because a plain QtQuick Window can't stay on top on
// Wayland (Qt.WindowStaysOnTopHint is ignored there).
// Takes keyboard focus so Esc skips, Return or keypad Enter completes, and does not close on deactivation.

import QtQuick
import QtQuick.Window
import QtQml.Models
import org.kde.plasma.core as PlasmaCore

Item {
    id: overlayWindow

    property string breakType: "stretch" // "eye" or "stretch"
    property int remainingSec: 20
    property int totalSec: 20
    property int snoozeCount: 0
    property int maxSnoozes: 3
    property int snoozeMin: 5

    signal snoozeRequested()
    signal skipRequested()
    signal completed()

    visible: false

    // Every break: a full-screen dimmed dialog on every connected screen
    Instantiator {
        id: stretchInstantiator
        model: Qt.application.screens
        active: overlayWindow.visible

        delegate: PlasmaCore.Dialog {
            id: stretchDialog
            required property var modelData
            required property int index

            visible: overlayWindow.visible
            type: PlasmaCore.Dialog.CriticalNotification
            flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
            location: PlasmaCore.Types.Floating
            backgroundHints: PlasmaCore.Dialog.NoBackground
            hideOnWindowDeactivate: false

            x: stretchDialog.modelData ? stretchDialog.modelData.virtualX : 0
            y: stretchDialog.modelData ? stretchDialog.modelData.virtualY : 0

            onVisibleChanged: {
                if (visible && stretchDialog.index === 0) {
                    requestActivate()
                    stretchContent.forceActiveFocus()
                }
            }

            mainItem: OverlayContent {
                id: stretchContent
                width: stretchDialog.modelData ? stretchDialog.modelData.width : Screen.width
                height: stretchDialog.modelData ? stretchDialog.modelData.height : Screen.height
                breakType: overlayWindow.breakType
                remainingSec: overlayWindow.remainingSec
                totalSec: overlayWindow.totalSec
                snoozeCount: overlayWindow.snoozeCount
                maxSnoozes: overlayWindow.maxSnoozes
                snoozeMin: overlayWindow.snoozeMin
                focus: stretchDialog.index === 0

                onSnoozeRequested: overlayWindow.snoozeRequested()
                onSkipRequested: overlayWindow.skipRequested()
                onCompleted: overlayWindow.completed()
            }
        }
    }
}
