# =============================
# MAIN CONTROLLER APP (FINAL + RESET CONFIRMATION)
# =============================

import sys
import json
import os

from PySide6.QtWidgets import (
    QApplication, QWidget, QPushButton, QVBoxLayout,
    QLabel, QSlider, QSystemTrayIcon, QMenu, QMessageBox
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QShortcut, QKeySequence, QAction, QIcon

from Battery_widget import BatteryWidget
from timewidget import TransparentClock
from SearchWidget import DesktopSearchBar

def get_settings_path():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "widget_positions.json")

SETTINGS_FILE = get_settings_path()


class ControlPanel(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Widget Controller")
        self.setGeometry(200, 200, 400, 450)
        self.setWindowFlags(Qt.Window)

        layout = QVBoxLayout()

        # =============================
        # CREATE WIDGETS
        # =============================
        self.battery = BatteryWidget()
        self.clock = TransparentClock()
        self.search = DesktopSearchBar()

        self.battery.hide()
        self.clock.hide()
        self.search.hide()

        self.load_positions()

        self.current_widget = None

        # =============================
        # BUTTONS
        # =============================
        btn_battery = QPushButton("Battery")
        btn_clock = QPushButton("Clock")
        btn_search = QPushButton("Search")

        btn_battery.clicked.connect(lambda: self.toggle_and_select(self.battery))
        btn_clock.clicked.connect(lambda: self.toggle_and_select(self.clock))
        btn_search.clicked.connect(lambda: self.toggle_and_select(self.search))

        layout.addWidget(btn_battery)
        layout.addWidget(btn_clock)
        layout.addWidget(btn_search)

        # RESET BUTTON
        btn_reset = QPushButton("Reset Layout")
        btn_reset.clicked.connect(self.reset_layout)
        layout.addWidget(btn_reset)

        # =============================
        # SLIDERS
        # =============================
        screen = QApplication.primaryScreen().geometry()

        self.x_label = QLabel("X: 0")
        layout.addWidget(self.x_label)

        self.x_slider = QSlider(Qt.Horizontal)
        self.x_slider.setRange(0, screen.width())
        layout.addWidget(self.x_slider)

        self.y_label = QLabel("Y: 0")
        layout.addWidget(self.y_label)

        self.y_slider = QSlider(Qt.Horizontal)
        self.y_slider.setRange(0, screen.height())
        layout.addWidget(self.y_slider)

        self.x_slider.valueChanged.connect(self.update_position)
        self.y_slider.valueChanged.connect(self.update_position)

        # Batch rapid slider updates so dragging does not rewrite the settings file
        # on every single value change.
        self.save_timer = QTimer(self)
        self.save_timer.setSingleShot(True)
        self.save_timer.timeout.connect(self.save_positions)

        self.setLayout(layout)

        # =============================
        # SHORTCUT
        # =============================
        self.shortcut = QShortcut(QKeySequence("Ctrl+Shift+W"), self)
        self.shortcut.activated.connect(self.toggle_panel)

        # =============================
        # SYSTEM TRAY
        # =============================
        icon_path = os.path.abspath("B:/Python_projects/widgets/icon.png")
        self.tray = QSystemTrayIcon(QIcon(icon_path), self)

        tray_menu = QMenu()

        open_action = QAction("Open Controller", self)
        open_action.triggered.connect(self.show_panel)

        hide_action = QAction("Hide Controller", self)
        hide_action.triggered.connect(self.hide)

        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.exit_app)

        tray_menu.addAction(open_action)
        tray_menu.addAction(hide_action)
        tray_menu.addSeparator()
        tray_menu.addAction(exit_action)

        self.tray.setContextMenu(tray_menu)
        self.tray.setToolTip("Widget Manager")
        self.tray.activated.connect(self.tray_clicked)
        self.tray.show()

    # =============================
    # TRAY CLICK
    # =============================
    def tray_clicked(self, reason):
        from PySide6.QtWidgets import QSystemTrayIcon
        if reason == QSystemTrayIcon.Trigger:
            self.toggle_panel()

    # =============================
    # PANEL CONTROL
    # =============================
    def toggle_panel(self):
        if self.isVisible():
            self.hide()
        else:
            self.show_panel()

    def show_panel(self):
        self.show()
        self.raise_()
        self.activateWindow()

    def exit_app(self):
        QApplication.quit()

    # =============================
    # TOGGLE WIDGET
    # =============================
    def toggle_and_select(self, widget):
        if widget.isVisible():
            widget.hide()
            if self.current_widget == widget:
                self.current_widget = None
        else:
            widget.show()
            widget.raise_()

            self.current_widget = widget

            pos = widget.pos()
            self.x_slider.setValue(pos.x())
            self.y_slider.setValue(pos.y())

        self.schedule_save_positions()

    # =============================
    # UPDATE POSITION
    # =============================
    def update_position(self):
        if self.current_widget:
            x = self.x_slider.value()
            y = self.y_slider.value()

            self.current_widget.move(x, y)

            self.x_label.setText(f"X: {x}")
            self.y_label.setText(f"Y: {y}")

            self.schedule_save_positions()

    # =============================
    # RESET LAYOUT WITH CONFIRMATION
    # =============================
    def reset_layout(self):
        reply = QMessageBox.question(
            self,
            "Confirm Reset",
            "Are you sure you want to reset layout?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.save_timer.stop()
            self.battery.move(1330, 40)
            self.clock.move(1050, 460)
            self.search.move(240, 35)

            self.battery.hide()
            self.clock.hide()
            self.search.hide()

            self.current_widget = None

            self.x_slider.setValue(0)
            self.y_slider.setValue(0)
            self.x_label.setText("X: 0")
            self.y_label.setText("Y: 0")

            if os.path.exists(SETTINGS_FILE):
                os.remove(SETTINGS_FILE)

    # =============================
    # SAVE POSITIONS + STATE
    # =============================
    def save_positions(self):
        data = {
            "battery": {
                "pos": [self.battery.x(), self.battery.y()],
                "visible": self.battery.isVisible()
            },
            "clock": {
                "pos": [self.clock.x(), self.clock.y()],
                "visible": self.clock.isVisible()
            },
            "search": {
                "pos": [self.search.x(), self.search.y()],
                "visible": self.search.isVisible()
            }
        }

        with open(SETTINGS_FILE, "w") as f:
            json.dump(data, f, indent=4)

    def schedule_save_positions(self):
        self.save_timer.start(200)

    # =============================
    # LOAD POSITIONS + STATE (FIXED)
    # =============================
    def load_positions(self):
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, "r") as f:
                data = json.load(f)

            b = data.get("battery", {})
            if isinstance(b, list):
                self.battery.move(*b)
            else:
                self.battery.move(*b.get("pos", [1330, 40]))
                if b.get("visible", False):
                    self.battery.show()

            c = data.get("clock", {})
            if isinstance(c, list):
                self.clock.move(*c)
            else:
                self.clock.move(*c.get("pos", [1050, 460]))
                if c.get("visible", False):
                    self.clock.show()

            s = data.get("search", {})
            if isinstance(s, list):
                self.search.move(*s)
            else:
                self.search.move(*s.get("pos", [240, 35]))
                if s.get("visible", False):
                    self.search.show()
        else:
            self.battery.move(1330, 40)
            self.clock.move(1050, 460)
            self.search.move(240, 35)



# =============================
# RUN APP
# =============================
if __name__ == "__main__":
    app = QApplication(sys.argv)

    panel = ControlPanel()
    panel.hide()  # start hidden

    sys.exit(app.exec())
