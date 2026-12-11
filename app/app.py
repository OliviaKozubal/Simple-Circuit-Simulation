from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import QApplication, QMainWindow, QGridLayout, QPushButton, QWidget, QVBoxLayout, QHBoxLayout

from obj.circuit import CircuitModel
from obj.gui.textField import TextField
from obj.gui.schemeDisplay import SchemeDisplay
from obj.gui.toolBar import MainToolBar
from obj.gui.popUpWindow import PopUpWindow


class Color(QWidget):
    def __init__(self, color):
        super().__init__()
        self.setAutoFillBackground(True)

        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor(color))
        self.setPalette(palette)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Simple Circuit Simulation")
        self.resize(960, 640)
        self.setContentsMargins(10, 10, 10, 10) # do it better later

        self.popUp = None

        self.sliders = []

        self.simulating = None

        self.toolBar = MainToolBar(self)

        self.fileName = 'launch'
        self.textField = TextField(self)

        self.script = self.textField

        self.circuitModel = CircuitModel(self)

        self.scheme = SchemeDisplay(self)

        self.boxLayout = QVBoxLayout()
        buttonLayout = QHBoxLayout()
        layout = QGridLayout()
        
        writeButton = QPushButton("Save to json")
        writeButton.clicked.connect(self.writeScript)
        buttonLayout.addWidget(writeButton)

        readButton = QPushButton("Load from json")
        readButton.clicked.connect(self.readScript)
        buttonLayout.addWidget(readButton)

        self.startButton = QPushButton("Start simulation")
        self.startButton.setCheckable(True)
        self.startButton.clicked.connect(self.update)
        buttonLayout.addWidget(self.startButton)

        layout.addWidget(self.textField.textFieldInput, 0, 0, 2, 1)
        layout.addLayout(self.boxLayout, 2, 0)
        layout.addLayout(buttonLayout, 3, 0)
        layout.addWidget(self.scheme.label, 0, 1, 2, 1)
        layout.addWidget(Color("blue"), 2, 1, 2, 1)

        self.update()
        
        widget = QWidget()
        widget.setLayout(layout)
        self.setCentralWidget(widget)

    def update(self):
        if self.simulating == None:
            self.simulating = False
            self.clearLayout(self.boxLayout)
            self.circuitModel.startCircuitSimulation(self.textField.returnScript())
            self.textField.simulationStart()
            self.scheme.update(self.fileName)
        else:
            if self.startButton.isChecked():
                self.simulating = True
                self.clearLayout(self.boxLayout)
                self.circuitModel.startCircuitSimulation(self.textField.returnScript())
                self.textField.simulationStart()
                self.scheme.update(self.fileName)
            else:
                self.simulating = False
            
        self.textField.readOnly(self.simulating)

        for slider in self.sliders:
            self.boxLayout.addWidget(slider)

    def writeScript(self):
        if not self.startButton.isChecked():
            self.textField.write()

    def readScript(self):
        if not self.startButton.isChecked():
            self.textField.read()

    def nameUpdate(self):
        self.fileName = self.circuitModel.nameUpdate(self.textField.returnScript())

        return self.fileName

    def updateForSliderValue(self):
        self.circuitModel.scheme.drawCircuit()
        self.circuitModel.simulation.update()
        self.scheme.update(self.fileName)
        

    # clearing layouts and nested layouts
    def clearLayout(self, layout):
       for i in reversed(range(layout.count())): 
            child = layout.itemAt(i)

            if child.widget() is not None:
                child.widget().deleteLater()
            elif child.layout() is not None:
                self.clearLayout(child.layout())

    def resizeEvent(self, event):
        self.scheme.resizePixmap()

    def showPopUpWindow(self):
        if self.popUp is None:
            self.popUp = PopUpWindow()
            self.popUp.show()

        else:
            self.popUp.close()  # Close window.
            self.popUp = None  # Discard reference.

if __name__ == '__main__':
    app = QApplication([])

    window = MainWindow()
    window.show()

    app.exec()