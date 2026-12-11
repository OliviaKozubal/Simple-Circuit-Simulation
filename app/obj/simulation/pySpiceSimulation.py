import PySpice.Logging.Logging as Logging
logger = Logging.setup_logging()

from obj.simulation.element import Element
from PySpice.Spice.Netlist import Circuit
from PySpice.Unit import u_V, u_Ohm, u_F, u_H

class Simulation():
    def __init__(self, parent):
        self.parent = parent
        self.elements = {}

    def update(self):
        self.elements = self.parent.elements
        self.circuitName = self.parent.fileName

        circuit = Circuit(self.circuitName)

        nodes = []
        for i in self.elements:
            elem = self.elements[i]
            type, name, input, output, value = elem.returnSimulationValues()
            
            if not type == 'line':
                if output == 'gnd' or output == '0':
                    output = circuit.gnd
                if not output in nodes:
                    nodes.append(output)

                value = int(value)

                if type == 'vsource':
                    circuit.V(name, input, output, value@u_V)
                elif type == 'resistor':
                    circuit.R(name, input, output, value@u_Ohm)
                elif type == 'capacitor':
                    circuit.C(name, input, output, value@u_F)
                elif type == 'inductor':
                    circuit.L(name, input, output, value@u_H)
        
        simulator = circuit.simulator(temperature=25, nominal_temperature=25)
        analysis = simulator.operating_point()

        print('Nodes values:')
        # nodes tags to remake
        for node in analysis.nodes:
            val = analysis[node].item()
            print('Node {}: {:5.2f} V'.format(node, val))