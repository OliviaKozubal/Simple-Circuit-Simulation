# text field 
# creating empty textEdit when app is launched - change it to some default circuit
# loading data from json file and displaying it's content in it 
# writing textEdit content to json file

import json
import os
from PyQt6.QtWidgets import QPlainTextEdit

# base = "# write code in Python\n# click help button to read about how to create a circuit\nc = CircuitModel('default')"
savingPath = 'obj/simulation/saved/scripts/'
assetsPath = 'assets/scripts/'

class TextField:
    def __init__(self, parent):
        self.parent = parent
        self.path = assetsPath
        self.file = ''
        self.fileName = self.parent.fileName
        self.textFieldInput = QPlainTextEdit()
        self.read()
        
    def read(self):
        if self.path == assetsPath:
            self.setFile()
            self.path = savingPath
            # metoda dodawania zaimplementowanych skryptów
        else:
            print("file name = ")
            self.fileName = input()
            self.setFile()

        try:
            empty = os.path.getsize(self.file)

            if empty == 0:
                self.text = ''
            else:
                with open(self.file, "r") as f:
                    data = json.load(f)
                    self.text = data["data"]

            self.textFieldInput.clear()
            self.textFieldInput.insertPlainText(self.text)
    
            print(f"{self.fileName} loaded")
                
        except FileNotFoundError as e:
            print("File does not exist: ", self.file)

    def write(self):
        self.fileName = self.parent.nameUpdate()
        self.setFile()

        data = { "data":  self.text }

        with open(self.file, "w") as f:
            json.dump(data, f)
        
        print(f"{self.fileName} saved")

    def simulationStart(self):
        self.fileName = self.parent.fileName
        self.setFile()

    def returnScript(self):
        self.text = self.textFieldInput.toPlainText()
        return self.text

    def setFile(self):
        self.file = self.path + self.fileName + '.json'

    def readOnly(self, simulating):
        self.textFieldInput.setReadOnly(simulating)


if __name__ == '__main__':
    textField = TextField()