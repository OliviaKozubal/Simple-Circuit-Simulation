class Element():
    def __init__(self, type, name, input, output, inNode, outNode, value, ACparams, directionChange):
        # both
        self.type = type
        self.name = name
        self.value = value

        # scheme only
        self.inNode = inNode
        self.outNode = outNode
        self.directionChange = directionChange

        # pyspice only
        
        self.params = ACparams
        self.input = input
        self.output = output

    def updateValue(self, value):
        self.value = value

    def returnSchemeValues(self):
        return self.name, self.type, self.value, self.inNode, self.outNode, self.directionChange

    def returnSimulationValues(self):
        if self.type == 'vsource':
            return self.type, self.name, self.output, self.input, self.value
        
        return self.type, self.name, self.input, self.output, self.value

    def returnOutput(self):
        return self.output

    def returnInput(self):
        return self.input
    