import schemdraw
import schemdraw.elements as elm

import matplotlib.pyplot as plt

import darkdetect as theme

from obj.simulation.element import Element

path = 'obj/simulation/saved/scheme/'

class SchemeDraw:
    def __init__(self, parent=None):
        self.parent = parent
        self.elements = {}
        self.nodes = {}

    # textField script to scheme
    def drawCircuit(self):
        # labelDir = ''
        ground = [None, 'gnd', 0]
        self.elements = self.parent.elements

        if theme.isDark():
            schemdraw.theme('dark')
        else:
            schemdraw.theme('default')

        self.name = self.parent.fileName

        if self.elements:
            with schemdraw.Drawing(show = False) as d:
                d.config(fontsize=12)
                for elem in self.elements:
                    name, type, value, inNode, outNode, setDir = self.elements[elem].returnSchemeValues()
                    unit = ''
                    if type == 'resistor' :
                        e = elm.Resistor()
                        unit = '\u03A9'
                    elif type == 'capacitor':
                        e = elm.Capacitor()
                        unit = 'F'
                    elif type == 'inductor':
                        e = elm.Inductor()
                        unit = 'C'
                    elif type == 'vsource':
                        if True:
                            e = elm.SourceV()
                            value = ''
                        else:
                            e = elm.SourceV().label(f'{name} {value} V') # Direct maybe
                            unit = 'V'
                    elif type == 'line':
                        e = elm.Line()

                    if not type == 'line': 
                        e = e.label(f'{name} {value} {unit}')

                    if setDir:
                        if setDir == 'up':
                            e.up()
                        elif setDir == 'left':
                            e.left()
                        elif setDir == 'down':
                            e.down()
                        elif setDir == 'right':
                            e.right()

                    if inNode not in ground and outNode not in ground:
                        start = self.getNode(inNode)
                        end = self.getNode(outNode)

                        e.endpoints(start, end)

                    elif inNode not in ground:
                        e.at(self.getNode(inNode))

                    elif outNode not in ground:
                        e.to(self.getNode(outNode))

                    self.nodes[name] = e
            
            d.save(f'{path}{self.name}.svg')
            d.save(f'{path}{self.name}.png') 

            plt.close('all')
        else:
            print('Scheme - no elements to add')

    def getNode(self, node):
        tName, tNode = node.split('.')
        if tNode == 'in':
            return self.nodes[tName].start
        elif tNode == 'out':
            return self.nodes[tName].end