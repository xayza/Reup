import QtQuick
import "."

AppTextField {
    id: root

    leftPadding: 38
    rightPadding: root.text.length > 0 ? 36 : 12
    placeholderText: qsTr("Tìm kiếm")

    FluentIcon {
        anchors.left: parent.left
        anchors.leftMargin: 12
        anchors.verticalCenter: parent.verticalCenter
        width: Theme.icon
        height: Theme.icon
        name: "search"
        iconColor: root.activeFocus ? Theme.interactive : Theme.textSubtle
        iconSize: Theme.iconSmall
    }

    FluentIcon {
        anchors.right: parent.right
        anchors.rightMargin: 10
        anchors.verticalCenter: parent.verticalCenter
        width: Theme.icon
        height: Theme.icon
        visible: root.text.length > 0
        name: "close"
        iconColor: clearHover.hovered ? Theme.text : Theme.textSubtle
        iconSize: Theme.iconSmall

        HoverHandler { id: clearHover; cursorShape: Qt.PointingHandCursor }
        TapHandler {
            onTapped: {
                root.clear();
                root.forceActiveFocus(Qt.MouseFocusReason);
            }
        }
    }
}
