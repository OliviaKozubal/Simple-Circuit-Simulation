from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QScrollArea
from PyQt6.QtCore import Qt

from obj.gui.helpBox import HelpBox

class PopUpWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Help")
        self.resize(640, 480)

        self.scroll = QScrollArea()

        self.popLayout = QVBoxLayout()
        self.helpBox = HelpBox(self)

        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setWidgetResizable(True)
        self.scroll.setWidget(self.helpBox)

        self.popLayout.addWidget(self.scroll)

        self.setLayout(self.popLayout)

if __name__ == "__main__":
    popupwindow = PopUpWindow()
        
        