from PyQt6.QtWidgets import QPushButton, QLabel, QVBoxLayout, QWidget 
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt

import json
import os

class HelpBox(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.source = 'helpScreenText.json'
        self.path = 'assets/' + self.source
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        self.titleFont = QFont('Times', 14)
        self.titleFont.setBold(True)

        self.labelData = ''
        self.content = {}
        self.nestedContent = {}
        self.nestedLayouts = {}
        self.labelLayouts = {}


        if os.path.isfile(self.path):
            with open(self.path, "r") as f:
                self.data = json.load(f)

            for title in self.data:
                layout.addLayout(self.createLayout(title))
        else:
            print("File does not exist")

        layout.addStretch()

    def createLayout(self, title):
        mainButtonTitle = title

        helpLayout = QVBoxLayout()
        helpLayout.setContentsMargins(0, 0, 0, 30)
        
        self.content[mainButtonTitle] = self.data[mainButtonTitle]

        if isinstance(self.content[mainButtonTitle], str):
            helpLayout.addLayout(self.singleHelpBoxLayout(mainButtonTitle))

        elif isinstance(self.content[mainButtonTitle], dict):
                tempNestedContent = self.content[mainButtonTitle]
                nestedLayout = QVBoxLayout()
                nestedLayout.setContentsMargins(20, 0, 20, 30)
                
                for subTitle in tempNestedContent:
                    self.nestedContent[subTitle] = tempNestedContent[subTitle]
                    nestedLayout.addLayout(self.singleHelpBoxLayout(subTitle, False, True)) 

                self.nestedLayouts[mainButtonTitle] = nestedLayout 

                helpLayout.addLayout(self.singleHelpBoxLayout(mainButtonTitle, True))
 
        else:
            print('error in ', self.source)
            helpLayout.addWidget(QLabel(text = 'ERROR'))

        return helpLayout
        
    def singleHelpBoxLayout(self, title='', nested=False, parentNested=False):
        button = QPushButton(text = title)
        button.setFont(self.titleFont)
        button.setCheckable(True)

        buttonLabel = QWidget()
        buttonLabel.setVisible(False)

        contentLayout = QVBoxLayout(buttonLabel)

        if nested:
            buttonLabel.layout().addLayout(self.nestedLayouts[title])
        elif parentNested:
            textLabel = QLabel(self.nestedContent[title].strip())
            textLabel.setWordWrap(True)
            buttonLabel.layout().addWidget(textLabel)
        else:
            textLabel = QLabel(self.content[title].strip())
            textLabel.setWordWrap(True)
            buttonLabel.layout().addWidget(textLabel)

        button.clicked.connect(lambda: self.onClick(button, buttonLabel))

        boxLayout = QVBoxLayout()

        #boxLayout.setSpacing(10)
        #helpLayout.setContentsMargins(10, 0, 10, 10)

        boxLayout.addWidget(button)
        boxLayout.addWidget(buttonLabel)

        return boxLayout

    def onClick(self, clickedButton, buttonLabel):
        button, label = clickedButton, buttonLabel

        if button.isChecked():
            label.setVisible(True)
        else:
            label.setVisible(False)
                         

if __name__ == "__main__":
    helpbox = HelpBox()