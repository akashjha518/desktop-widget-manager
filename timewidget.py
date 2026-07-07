from PySide6.QtWidgets import QApplication, QLabel, QWidget
from PySide6.QtGui import QFont, QPalette, QColor
from PySide6.QtCore import Qt, QTimer, QTime, QDate
import sys

class TransparentClock(QWidget):
    def __init__(self):
        super().__init__()

        # Set window properties
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnBottomHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)  # TRUE transparency

        # Create time label
        self.time_label = QLabel(self)
        self.time_label.setFont(QFont("Microsoft Sans Serif", 40, QFont.Bold))
        self.time_label.setAlignment(Qt.AlignCenter)

        # Create date label
        self.date_label = QLabel(self)
        self.date_label.setFont(QFont("Helvetica", 20))
        self.date_label.setAlignment(Qt.AlignCenter)

        # Set text color (white with shadow)
        self.time_label.setStyleSheet("color: white;")
        self.date_label.setStyleSheet("color: white;")

        # Timer to update every second
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)

        self.update_time()
        self.resize(300, 120)
        self.move_to_center()

    def update_time(self):
        """Update time and date display"""
        current_time = QTime.currentTime().toString("HH:mm:ss")
        current_date = QDate.currentDate().toString("yyyy-MM-dd")

        self.time_label.setText(current_time)
        self.date_label.setText(current_date)

        # Reposition labels dynamically
        self.time_label.setGeometry(0, 10, self.width(), 50)
        self.date_label.setGeometry(0, 60, self.width(), 30)

    def move_to_center(self):
        """Position the widget at the center of the screen"""
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()+1100) // 2
        y = (screen.height() - self.height()+205) // 2
        self.move(x, y)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    clock = TransparentClock()
    clock.show()
    sys.exit(app.exec())
