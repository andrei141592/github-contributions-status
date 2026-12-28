import QtQuick
import Quickshell.Io
import qs.Commons
import qs.Commons as C
import qs.Ui

BarWidget {
  id: root
  moduleName: "andrei.github-contributions"
  implicitWidth: button.implicitWidth
  implicitHeight: button.implicitHeight
  property bool popupOpen: false
  property var days: []
  property string problem: ""
  readonly property var locale: Qt.locale(C.I18n.formatLocale)
  readonly property int offset: days.length ? (dateAt(0).getDay() + 6) % 7 : 0
  readonly property int peak: days.reduce((max, d) => Math.max(max, d.count), 1)
  readonly property string script: decodeURIComponent(Qt.resolvedUrl("contributions.py").toString().replace(/^file:\/\//, ""))

  function open() {
    popupOpen = true
    if (!days.length) refresh()
  }
  function close() { popupOpen = false }
  function dateAt(i) { return new Date(days[i].date + "T12:00:00") }
  function number(n) { return C.I18n.formatNumber(n) }
  function refresh() {
    if (!request.running) request.running = true
  }
  function receive(raw) {
    let result
    try { result = JSON.parse(raw) } catch (_) { result = null }
    if (Array.isArray(result) && result.length === 30 && result.every(d =>
        d && /^\d{4}-\d{2}-\d{2}$/.test(d.date) && Number.isInteger(d.count)
        && d.count >= 0 && d.count <= 2147483647)) {
      days = result
      problem = ""
    } else {
      problem = ["missing", "auth"].includes(result) ? result : "failed"
    }
  }

  C.Translations { id: strings; directory: Qt.resolvedUrl("i18n") }
  Process {
    id: request
    command: ["timeout", "20", "python3", "-I", root.script]
    stdout: StdioCollector { onStreamFinished: root.receive(text) }
  }
  Timer {
    interval: 600000
    repeat: true
    running: root.setting("autoRefresh", true)
    onTriggered: root.refresh()
  }
  Component.onCompleted: if (setting("autoRefresh", true)) refresh()

  C.ShellIpc {
    target: root.moduleName
    function open(): void { root.open() }
    function close(): void { root.close() }
  }

  WidgetButton {
    id: button
    anchors.fill: parent
    bar: root.bar
    text: " " + (root.days.length ? root.days.slice(-3).map(d => root.number(d.count)).join(root.vertical ? "\n" : " · ")
                                       : root.problem ? "—" : "…") + (root.problem ? " !" : "")
    tooltipText: strings.t("hint")
    onPressed: function(mouseButton) {
      if (mouseButton === Qt.RightButton) root.refresh()
      else if (mouseButton === Qt.LeftButton) {
        if (root.popupOpen) root.close()
        else root.open()
      }
    }
  }

  component LabelText: Text {
    textFormat: Text.PlainText
    color: C.Color.popups.text
    font.family: Style.font.family
    font.pixelSize: Style.font.body
  }

  PopupCard {
    id: card
    anchorItem: root
    bar: root.bar
    owner: root
    open: root.popupOpen
    contentWidth: fittedContentWidth(Style.space(386))
    contentHeight: fittedContentHeight(column.implicitHeight)

    Column {
      id: column
      width: parent.width
      spacing: Style.space(10)
      Item {
        width: parent.width
        implicitHeight: Math.max(title.implicitHeight, refreshButton.implicitHeight)
        LabelText {
          id: title
          anchors.left: parent.left
          anchors.right: refreshButton.left
          anchors.rightMargin: Style.space(6)
          anchors.verticalCenter: parent.verticalCenter
          elide: Text.ElideRight
          text: strings.t("title")
          font.bold: true
          font.pixelSize: Style.font.subtitle
        }
        Button {
          id: refreshButton
          anchors.right: parent.right
          anchors.verticalCenter: parent.verticalCenter
          bordered: true
          focusable: true
          iconText: "󰑐"
          iconSpinning: request.running
          text: strings.t("refresh")
          enabled: !request.running
          opacity: enabled ? 1 : 0.65
          onClicked: root.refresh()
        }
      }
      LabelText {
        visible: root.days.length > 0
        opacity: 0.8
        text: visible ? root.dateAt(0).toLocaleDateString(root.locale, "d MMM") + " – "
                      + root.dateAt(29).toLocaleDateString(root.locale, "d MMM yyyy") : ""
      }
      Grid {
        id: grid
        visible: root.days.length > 0
        columns: 7
        spacing: Style.space(4)
        readonly property real cell: Math.floor((column.width - spacing * 6) / 7)
        Repeater {
          model: 7
          LabelText {
            required property int index
            width: grid.cell
            horizontalAlignment: Text.AlignHCenter
            opacity: 0.75
            text: root.locale.dayName((index + 1) % 7, Locale.ShortFormat)
          }
        }
        Repeater {
          model: root.offset + root.days.length
          Rectangle {
            required property int index
            readonly property int day: index - root.offset
            readonly property var entry: root.days[day]
            width: grid.cell
            height: Style.space(46)
            radius: Style.space(5)
            opacity: entry ? 1 : 0
            color: entry && entry.count ? Qt.alpha(C.Color.accent, 0.12 + 0.36 * Math.sqrt(Math.min(1, entry.count / root.peak)))
                                        : Qt.alpha(C.Color.popups.text, 0.055)
            border.width: day === 29 ? 2 : 0
            border.color: C.Color.accent
            Column {
              anchors.centerIn: parent
              LabelText {
                anchors.horizontalCenter: parent.horizontalCenter
                text: entry ? root.number(root.dateAt(day).getDate()) : ""
                font.pixelSize: Style.font.body * 0.8
                opacity: 0.75
              }
              LabelText {
                width: grid.cell - 4
                horizontalAlignment: Text.AlignHCenter
                fontSizeMode: Text.HorizontalFit
                minimumPixelSize: 7
                font.bold: true
                text: entry ? root.number(entry.count) : ""
              }
            }
          }
        }
      }
      LabelText {
        visible: root.days.length > 0
        width: parent.width
        text: strings.t("total")
        LabelText {
          anchors.right: parent.right
          font.bold: true
          text: root.number(root.days.reduce((sum, d) => sum + d.count, 0))
        }
      }
      LabelText {
        visible: !!root.problem || !root.days.length
        width: parent.width
        wrapMode: Text.Wrap
        text: root.problem ? strings.t(root.problem) + "\n" + strings.t("retry") : strings.t("loading")
      }
    }
  }
}
