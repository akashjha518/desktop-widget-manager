import sys
import webbrowser
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QWidget, QLineEdit, QHBoxLayout

# Placeholder text
PLACEHOLDER = "Search..."

class DesktopSearchBar(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        # Make it a desktop widget (stays on the desktop, behind other apps)
        self.setWindowFlags(Qt.Tool | Qt.WindowStaysOnBottomHint | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)  # Transparent background
        
        self.setGeometry(300, 30, 300, 30)  # (x, y, width, height)

        # Layout
        layout = QHBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)  # Padding

        # Search bar
        self.entry = QLineEdit(self)
        self.entry.setPlaceholderText(PLACEHOLDER)
        self.entry.setFont(QFont("Arial", 14))
        self.entry.setFixedHeight(35)
        self.entry.setStyleSheet("""
            QLineEdit {
                background-color: rgba(50, 50, 50, 180);  /* Semi-transparent */
                color: white;
                border: none;
                padding-left: 10px;
                border-radius: 10px;
            }
            QLineEdit:focus {
                background-color: rgba(70, 70, 70, 200);  /* Darker on focus */
                color: white;
            }
        """)

        self.entry.returnPressed.connect(self.search)  # Press Enter to search
        
        layout.addWidget(self.entry)
        self.setLayout(layout)

    def search(self):
        query = self.entry.text().strip()
        if query and query != PLACEHOLDER:
            # Open in Microsoft Edge with Bing search
            webbrowser.open_new_tab(f"https://www.bing.com/search?q={query}")  
            self.entry.clear()  # Clear input after search

# Run the application
if __name__ == "__main__":
    app = QApplication(sys.argv)
    search_bar = DesktopSearchBar()
    search_bar.show()
    sys.exit(app.exec())
