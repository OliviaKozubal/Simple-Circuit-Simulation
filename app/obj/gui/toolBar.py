from PyQt6.QtWidgets import QToolBar
from PyQt6.QtCore import QSize
from PyQt6.QtGui import QAction, QIcon
    
class MainToolBar:
    def __init__(self, parent):
        self.parent = parent
        toolbar = QToolBar("Main ToolBar")
        toolbar.setIconSize(QSize(24, 24))

        helpButton = QAction(QIcon("assets/help.png"), "Help", self.parent)
        helpButton.triggered.connect(self.parent.showPopUpWindow)
        toolbar.addAction(helpButton)

        self.toolbarObject = toolbar

        parent.addToolBar(self.toolbarObject)

if __name__ == '__main__':
    maintoolbar = MainToolBar()
        