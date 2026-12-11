from PySpice.Spice.Netlist import Circuit
from PySpice.Unit import *

from obj.simulation.schemeDraw import SchemeDraw
from obj.simulation.scriptAnalyzer import ScriptAnalyzer
from obj.simulation.pySpiceSimulation import Simulation

# μ - \u03BC, Ω - \u03BC
# jakaś konwersja jednostek

class CircuitModel():
    def __init__(self, parent=None):
        self.parent = parent

        self.elements = {}
        self.analysis = {}

        self.schemeLines = []

        self.scheme = SchemeDraw(self)
        self.simulation = Simulation(self)

    def startCircuitSimulation(self, script = ''):
        self.scriptAnalyzer = ScriptAnalyzer(script, self.parent)
        self.fileName = self.scriptAnalyzer.returnFileName()
        self.parent.fileName  = self.fileName

        self.error = ''

        if self.error == '':
            self.returnSliders()
            self.elements = self.scriptAnalyzer.returnElements()
            self.scheme.drawCircuit()
            self.simulation.update()

    def nameUpdate(self, script = ''):
        self.scriptAnalyzer = ScriptAnalyzer(script, self.parent)
        self.fileName = self.scriptAnalyzer.returnFileName()

        return self.fileName


    def returnSliders(self):
        self.parent.sliders = self.scriptAnalyzer.returnSliders()
                    
if __name__ == '__main__':
    circuit = CircuitModel()