import sys
import psutil
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, Property, QRectF, QEasingCurve, QPointF, QSequentialAnimationGroup
from PySide6.QtGui import QPainter, QColor, QPen, QFont, QLinearGradient, QPolygonF
from PySide6.QtWidgets import QApplication, QWidget

class BatteryWidget(QWidget):
 def __init__(self):
     super().__init__()
     self._animated_percent = 0.0
     self._pulse_scale = 1.0
     self._plugged = False

     self.initUI()
     self.initAnimation()
     
     self.update_battery_info() # Initial call
     
     # Timer to update battery info every 1 second
     self.timer = QTimer(self)
     self.timer.timeout.connect(self.update_battery_info)
     self.timer.start(1000)

 def initUI(self):
     self.setFixedSize(120, 120)
     self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnBottomHint | Qt.Tool)
     self.setAttribute(Qt.WA_TranslucentBackground)

     # Positioning
     screen = QApplication.primaryScreen().geometry()
     self.move(screen.width() - self.width() - 20, 30)
     
 def initAnimation(self):
     self.animation = QPropertyAnimation(self, b"animated_percent")
     self.animation.setDuration(1000)
     self.animation.setEasingCurve(QEasingCurve.OutCubic)

     self.pulse_animation_group = QSequentialAnimationGroup(self)
     anim_grow = QPropertyAnimation(self, b"pulse_scale")
     anim_grow.setDuration(150)
     anim_grow.setStartValue(1.0)
     anim_grow.setEndValue(1.1)
     anim_grow.setEasingCurve(QEasingCurve.OutCubic)
     anim_shrink = QPropertyAnimation(self, b"pulse_scale")
     anim_shrink.setDuration(250)
     anim_shrink.setStartValue(1.1)
     anim_shrink.setEndValue(1.0)
     anim_shrink.setEasingCurve(QEasingCurve.InCubic)
     self.pulse_animation_group.addAnimation(anim_grow)
     self.pulse_animation_group.addAnimation(anim_shrink)

 # --- Property for Percentage ---
 def get_animated_percent(self):
     return self._animated_percent

 def set_animated_percent(self, value):
     self._animated_percent = value
     self.update()
 animated_percent = Property(float, get_animated_percent, set_animated_percent)

 # --- Property for Pulse Animation ---
 def get_pulse_scale(self):
     return self._pulse_scale

 def set_pulse_scale(self, value):
     self._pulse_scale = value
     self.update()
 pulse_scale = Property(float, get_pulse_scale, set_pulse_scale)
 
 # --- Property for Plugged Status ---
 def get_plugged(self):
     return self._plugged

 def set_plugged(self, value):
     if self._plugged != value:
      self._plugged = value
      if value: # If status changes to plugged IN, start pulse.
          self.pulse_animation_group.start()
      self.update() # Always repaint when plugged status changes.
 plugged = Property(bool, get_plugged, set_plugged)


 def paintEvent(self, event):
     painter = QPainter(self)
     painter.setRenderHint(QPainter.Antialiasing)
     
     base_rect = self.rect().adjusted(10, 10, -10, -10)
     center = base_rect.center()
     width = base_rect.width() * self._pulse_scale
     height = base_rect.height() * self._pulse_scale
     rect = QRectF(0, 0, width, height)
     rect.moveCenter(center)

     percent = self._animated_percent
     
     if self.plugged:
      color1, color2 = "#69F0AE", "#00C853"
     elif percent < 20:
      color1, color2 = "#F44336", "#D32F2F"
     elif percent < 50:
      color1, color2 = "#FFC107", "#FFA000"
     else:
      color1, color2 = "#00E5FF", "#00B8D4"
      
     gradient = QLinearGradient(rect.topLeft(), rect.bottomRight())
     gradient.setColorAt(0, QColor(color1))
     gradient.setColorAt(1, QColor(color2))

     pen = QPen(QColor(60, 60, 60, 200), 10, Qt.SolidLine, Qt.RoundCap)
     painter.setPen(pen)
     painter.drawArc(rect, 90 * 16, 360 * 16)
     
     pen.setBrush(gradient)
     painter.setPen(pen)
     painter.drawArc(rect, 90 * 16, -percent * 3.6 * 16)

     self.draw_battery_icon(painter, percent, color1, color2)

     font = QFont("Segoe UI", 10, QFont.Bold)
     painter.setFont(font)
     painter.setPen(Qt.white)
     text_rect = self.rect().adjusted(0, 80, 0, -15)
     painter.drawText(text_rect, Qt.AlignCenter, f"{int(percent)}%")
     
 def draw_battery_icon(self, painter, percent, color1, color2):
     body_rect = QRectF(45, 35, 30, 45)
     painter.setBrush(QColor(40, 40, 40, 200))
     painter.setPen(QPen(QColor(200, 200, 200), 1.5))
     painter.drawRoundedRect(body_rect, 3, 3)

     cap_rect = QRectF(51, 31, 18, 4)
     painter.drawRoundedRect(cap_rect, 2, 2)
     
     fill_height = (body_rect.height() - 4) * (percent / 100.0)
     fill_rect = QRectF(
      body_rect.left() + 2, 
      body_rect.bottom() - 2 - fill_height,
      body_rect.width() - 4,
      fill_height
     )
     
     fill_gradient = QLinearGradient(fill_rect.topLeft(), fill_rect.bottomLeft())
     fill_gradient.setColorAt(0, QColor(color1))
     fill_gradient.setColorAt(1, QColor(color2))

     painter.setBrush(fill_gradient)
     painter.setPen(Qt.NoPen)
     painter.drawRoundedRect(fill_rect, 2, 2)

     if self.plugged:
      painter.setBrush(QColor(255, 255, 255, 220))
      painter.setPen(Qt.NoPen)
      points = [
          QPointF(57, 48), QPointF(63, 48), QPointF(60, 57), 
          QPointF(63, 57), QPointF(57, 70), QPointF(60, 61), 
          QPointF(57, 61)
      ]
      polygon = QPolygonF(points)
      painter.drawPolygon(polygon)

 def update_battery_info(self):
     try:
      battery = psutil.sensors_battery()

      if battery is None or battery.percent is None or battery.power_plugged is None:
          return 

      target_percent = int(battery.percent)
      
      # Set the plugged property. The setter will handle updates/animations.
      self.plugged = battery.power_plugged
      
      if int(self._animated_percent) != target_percent:
          self.animation.stop()
          self.animation.setStartValue(self._animated_percent)
          self.animation.setEndValue(target_percent)
          self.animation.start()

     except Exception as e:
      print(f"Error fetching battery info: {e}")

 #def mousePressEvent(self, event):
 #    if event.button() == Qt.RightButton:
 #     self.close()

if __name__ == '__main__':
 app = QApplication(sys.argv)
 widget = BatteryWidget()
 widget.show()
 sys.exit(app.exec())


