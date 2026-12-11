from PyQt6.QtWidgets import QLabel
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
import os

class SchemeDisplay:
    def __init__(self, parent=None):
        self.label = QLabel(parent)
        self.parent = parent
        self.launchName = self.parent.fileName
        self.pixmap = None

    def update(self, name):
        self.name = name
        path = f'obj/simulation/saved/scheme/{self.name}.png'
        if os.path.isfile(path):
            self.pixmap = QPixmap(path)
            self.resizePixmap()
        else:
            print("Image: File does not exist: ", path)

        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)  

    def resizePixmap(self):
        if self.pixmap is None:
            print('there is no default start image')
            return

        width = int (self.parent.width() * 2 / 3)
        height = int(self.parent.height() / 2)

        new = self.pixmap.scaled(
            width,
            height,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ) 

        self.label.setPixmap(new)       

if __name__ == '__main__':
    schemedisplay = SchemeDisplay()
