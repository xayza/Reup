pragma Singleton
import QtQuick

QtObject {
    property bool motionEnabled: true

    readonly property string fontFamily: "Segoe UI Variable"

    // Surfaces and the interactive accent both follow the Windows
    // wallpaper color, tinted dark like the Windows Settings theme.
    property color wallpaperAccent: "#C4915E"

    function _linearChannel(value) {
        return value <= 0.03928 ? value / 12.92 : Math.pow((value + 0.055) / 1.055, 2.4);
    }

    function _luminance(colorValue) {
        return 0.2126 * _linearChannel(colorValue.r)
            + 0.7152 * _linearChannel(colorValue.g)
            + 0.0722 * _linearChannel(colorValue.b);
    }

    function _blend(first, second, amount) {
        return Qt.rgba(
            first.r + (second.r - first.r) * amount,
            first.g + (second.g - first.g) * amount,
            first.b + (second.b - first.b) * amount,
            1
        );
    }
    function _blendAlpha(first, second, amount, alpha) {
        return Qt.rgba(
            first.r + (second.r - first.r) * amount,
            first.g + (second.g - first.g) * amount,
            first.b + (second.b - first.b) * amount,
            alpha
        );
    }
    readonly property color window: _blendAlpha("#14141C", wallpaperAccent, 0.34, 0.45)
    readonly property color surface: _blendAlpha("#1B1B25", wallpaperAccent, 0.30, 0.62)
    readonly property color surfaceElevated: _blendAlpha("#21212D", wallpaperAccent, 0.30, 0.70)
    readonly property color surfaceMuted: _blendAlpha("#282836", wallpaperAccent, 0.32, 0.66)
    readonly property color surfaceStrong: _blendAlpha("#313142", wallpaperAccent, 0.34, 0.72)
    readonly property color input: _blendAlpha("#17171F", wallpaperAccent, 0.26, 0.60)
    readonly property color sidebar: _blendAlpha("#17171F", wallpaperAccent, 0.30, 0.55)
    readonly property color sidebarHover: _blendAlpha("#22222F", wallpaperAccent, 0.30, 0.62)
    readonly property color sidebarSelected: _blend(surface, wallpaperAccent, 0.24)
    readonly property color topBar: _blendAlpha("#17171F", wallpaperAccent, 0.30, 0.55)
    readonly property color windowCaptionHover: _blendAlpha("#282836", wallpaperAccent, 0.32, 0.66)
    readonly property color windowCaptionPressed: _blendAlpha("#313142", wallpaperAccent, 0.34, 0.72)
    readonly property color windowCloseHover: "#c42b1c"
    readonly property color windowClosePressed: "#a4262c"
    readonly property color outline: _blend("#3A3A48", wallpaperAccent, 0.38)
    readonly property color outlineStrong: _blend("#55556A", wallpaperAccent, 0.40)
    readonly property color divider: _blend("#262633", wallpaperAccent, 0.30)

    readonly property color text: "#F2EFE9"
    readonly property color textMuted: "#B8B1A6"
    readonly property color textSubtle: "#91897D"
    readonly property color textDisabled: "#797268"
    readonly property color textOnAccent: _luminance(wallpaperAccent) > 0.22 ? "#17120D" : "#FFFFFF"
    readonly property color textOnDark: "#F2EFE9"
    readonly property color textOnDarkMuted: "#B8B1A6"

    readonly property color interactive: wallpaperAccent
    readonly property color interactiveHover: Qt.lighter(wallpaperAccent, 1.12)
    readonly property color interactivePressed: Qt.darker(wallpaperAccent, 1.18)
    readonly property color interactiveMuted: _blend(surface, wallpaperAccent, 0.20)
    readonly property color interactiveOutline: Qt.darker(wallpaperAccent, 1.35)
    readonly property color focus: Qt.lighter(wallpaperAccent, 1.28)
    // Neutral keyboard focus for controls; the wallpaper accent marks selected content.
    readonly property color controlFocus: "#B8B1A6"

    readonly property color amber: "#C29A57"
    readonly property color amberMuted: "#3B3020"
    readonly property color warmSurface: _blend(surface, wallpaperAccent, 0.08)
    readonly property color danger: "#C96F68"
    readonly property color dangerMuted: "#3D2421"
    readonly property color success: "#76A58A"
    readonly property color successMuted: "#22352A"
    readonly property color warning: "#C29A57"
    readonly property color warningMuted: "#3B3020"
    readonly property color scrim: "#b8000000"
    readonly property color video: "#080706"
    readonly property color codeSurface: "#0D0C0B"
    readonly property color codeText: "#D0CAC1"
    readonly property color captionOverlay: "#DC11100F"
    readonly property color captionText: "#FFFFFF"

    readonly property int radius: 12
    readonly property int radiusSmall: 8
    readonly property int radiusTiny: 6

    readonly property int space4: 4
    readonly property int space8: 8
    readonly property int space12: 12
    readonly property int space16: 16
    readonly property int space20: 20
    readonly property int space24: 24
    readonly property int space32: 32
    readonly property int gap: space20

    readonly property int label: TypeScale.metadata
    readonly property int caption: TypeScale.label
    readonly property int body: TypeScale.control
    readonly property int bodyLarge: TypeScale.body
    readonly property int h3: TypeScale.section
    readonly property int h2: TypeScale.title
    readonly property int h1: TypeScale.pageTitle
    readonly property int display: TypeScale.display

    readonly property int iconSmall: 14
    readonly property int icon: 16
    readonly property int iconLarge: 20
    readonly property string iconFont: "Segoe Fluent Icons"

    readonly property int motionFast: motionEnabled ? Motion.fast : 0
    readonly property int motionStandard: motionEnabled ? Motion.standard : 0
    readonly property int motionSlow: motionEnabled ? Motion.slow : 0
    readonly property int navigationExpanded: UiMetrics.navigationExpanded
    readonly property int navigationCompact: UiMetrics.navigationCompact
    readonly property int commandBarHeight: 48
}
