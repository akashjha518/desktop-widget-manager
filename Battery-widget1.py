import sys
import psutil
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, Property, QRectF, QEasingCurve, QPointF, QSequentialAnimationGroup
from PySide6.QtGui import QPainter, QColor, QPen, QFont, QLinearGradient, QPolygonF, QPainterPath, QRegion
from PySide6.QtWidgets import QApplication, QWidget

class BatteryWidget(QWidget):

    def __init__(self):
        super().__init__()
        # Initializing variables with safe defaults
        self._animated_percent = 0.0
        self._pulse_scale = 1.0
        self._plugged = False
        self._is_available = False

        self.initUI()
        self.initAnimation()
        
        # Immediate first check
        self.update_battery_info()
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_battery_info)
        self.timer.start(2000) # Increased interval to reduce overhead

    def initUI(self):
        self.setFixedSize(200, 200)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnBottomHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # Precise Moon Knight Chest Coordinates
        screen = QApplication.primaryScreen().geometry()
        # Adjusted X and Y to sit deeper in the chest piece
        self.move(screen.width() - self.width() - 788, 362)
        
    def initAnimation(self):
        self.animation = QPropertyAnimation(self, b"animated_percent")
        self.animation.setDuration(1200)
        self.animation.setEasingCurve(QEasingCurve.OutExpo)

    # --- Property Fixed for PySide6 Compatibility ---
    def get_animated_percent(self): return self._animated_percent
    def set_animated_percent(self, value):
        self._animated_percent = value
        self.update()
    animated_percent = Property(float, get_animated_percent, set_animated_percent)

    def get_pulse_scale(self): return self._pulse_scale
    def set_pulse_scale(self, value):
        self._pulse_scale = value
        self.update()
    pulse_scale = Property(float, get_pulse_scale, set_pulse_scale)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Center the coordinate system
        painter.translate(self.width()/2, self.height()/2)
        
        # PERSPECTIVE: Tilt to match Moon Knight's chest angle
        painter.rotate(-7) 
        
        # ELLIPSE: (x, y, width, height) - Taller than wide
        rect = QRectF(-52, -60, 104, 120) 
        
        percent = self._animated_percent
        
        # Colors based on charge
        if not self._is_available:
            c1, c2 = "#444444", "#222222"
        elif self._plugged:
            c1, c2 = "#00FFC3", "#008F6B"
        elif percent < 25:
            c1, c2 = "#FF3D00", "#B71C1C"
        else:
            c1, c2 = "#FFB300", "#F57C00" # Golden Amber

        # 1. Background Groove
        painter.setPen(QPen(QColor(0, 0, 0, 150), 10))
        painter.drawEllipse(rect)

        if self._is_available:
            # 2. Glow / Bloom
            glow_pen = QPen(QColor(c1))
            glow_pen.setWidth(12)
            glow_pen.setCapStyle(Qt.RoundCap)
            g_col = QColor(c1); g_col.setAlpha(35)
            glow_pen.setColor(g_col)
            painter.setPen(glow_pen)
            painter.drawArc(rect, 90 * 16, -percent * 3.6 * 16)

            # 3. Main Progress Arc
            main_pen = QPen(QColor(c1), 6)
            main_pen.setCapStyle(Qt.RoundCap)
            painter.setPen(main_pen)
            painter.drawArc(rect, 90 * 16, -percent * 3.6 * 16)

        # 4. Icon & Text (Un-rotate so they are upright)
        painter.rotate(7) 
        self.draw_content(painter, percent, c1)

    def draw_content(self, painter, percent, color):
        # Battery Icon
        icon_w, icon_h = 24, 38
        body_rect = QRectF(-icon_w/2, -icon_h/2 - 6, icon_w, icon_h)
        
        painter.setBrush(QColor(15, 15, 15, 200))
        painter.setPen(QPen(QColor(255, 255, 255, 40), 1))
        painter.drawRoundedRect(body_rect, 4, 4)

        if self._is_available:
            pad = 3
            fill_h = (body_rect.height() - pad*2) * (percent / 100.0)
            fill_rect = QRectF(body_rect.left()+pad, body_rect.bottom()-pad-fill_h, body_rect.width()-pad*2, fill_h)
            painter.setBrush(QColor(color))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(fill_rect, 2, 2)

        # Percentage Text
        painter.setPen(QColor(255, 255, 255, 200))
        painter.setFont(QFont("Segoe UI Variable Display", 10, QFont.Bold))
        text_val = f"{int(percent)}%" if self._is_available else "N/A"
        painter.drawText(QRectF(-50, 28, 100, 20), Qt.AlignCenter, text_val)

    def update_battery_info(self):
        try:
            battery = psutil.sensors_battery()
            if battery is not None:
                self._is_available = True
                self._plugged = battery.power_plugged
                target = float(battery.percent)
                
                if abs(self._animated_percent - target) > 0.1:
                    # Guard against animation calling on NoneType
                    if self.animation:
                        self.animation.stop()
                        self.animation.setStartValue(self._animated_percent)
                        self.animation.setEndValue(target)
                        self.animation.start()
            else:
                self._is_available = False
        except Exception:
            self._is_available = False

if __name__ == '__main__':
    app = QApplication(sys.argv)
    w = BatteryWidget()
    w.show()
    sys.exit(app.exec())
