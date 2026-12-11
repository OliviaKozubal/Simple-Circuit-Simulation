from PyQt6.QtWidgets import QSlider, QLabel, QWidget, QHBoxLayout
from PyQt6.QtCore import Qt, pyqtSignal

class Slider(QWidget):
    sliderReleased = pyqtSignal(str, int)

    def __init__(self, parent=None, name='test', min=1, max=1000, power=0):
        super(Slider, self).__init__(parent)
        self.setMinimumSize(200, 50)
        self.name = name    
        self.parent = parent
        self.min = int(min)
        self.max = int(max)
        self.power = power
        self.value = self.min                               

        self.labelName = QLabel(self.name, self)
        self.slider = QSlider(Qt.Orientation.Horizontal, self)
        self.slider.setGeometry(50,50, 200, 50)
        self.slider.setMaximum(self.max)
        self.slider.setMinimum(self.min)
        self.slider.setValue(self.value)

        self.slider.setTickInterval(1)
        self.slider.valueChanged.connect(self.changedValue)
        self.slider.sliderReleased.connect(self.onSliderReleased)

        self.labelValue = QLabel(self)
        self.setLabel(self.slider.value())

        self.layout = QHBoxLayout(self)
        self.layout.addWidget(self.labelName)
        self.layout.addWidget(self.slider)
        self.layout.addWidget(self.labelValue)

    def setLabel(self, value):
        self.labelValue.setText(f'{self.name} = {str(value)}')   

    def changedValue(self):
        self.setLabel(self.slider.value())

    def onSliderReleased(self):
        if self.parent.simulating:
            value = self.slider.value()
            self.sliderReleased.emit(self.name, value)           

    def getValue(self):
        return self.slider.value()              

