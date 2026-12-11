from obj.gui.slider import Slider
from obj.simulation.element import Element

from enum import Enum

# 'function', min, max, args
class FunctionArgs(Enum):
    start = ['start(name=Temp)', 0, 1, ['name']]
    turn = ['turn(dir)', 1, 1, ['directionChange']]
    additional = ['add_{}(name=None, in=None, out=None)', 0, 3, ['name', 'in', 'out']]
    basic = ['add_{}(name, value, in=None, out=None)', 2, 4, ['name', 'value', 'in', 'out']]
    source = ['add_{}(name, value, in=None, out=None, params=None)', 2, 5, ['name', 'value', 'in', 'out', 'params']]
    slider = ['sliderName(min=1, max=1000, power=0)', 0, 3, ['min', 'max', 'power']]

class ScriptAnalyzer():
    def __init__(self, script, mainWindow=None):
        self.mainWindow = mainWindow
        self.sliders = []
        self.circuitName = ''

        self.check = ''

        self.elements = {}
        self.analysis = {}

        self.setDir = ''

        self.tempNameCnt = 0
        self.pySpiceLines = []

        self.multiLineComment = False

        self.circuitInitiated = False

        self.unbalanced = False
        self.collecting = False

        lines = script.split('\n')

        self.circuitOpened = False
        self.openedNodes = set()

        self.nextInput = ''

        tempErrorLine = ''
        self.error = ''

        for line in lines:
            if not self.error:
                if line.strip():
                    self.lineCheck(line.strip())
            else:
                self.returnError(tempErrorLine)
                return
            tempErrorLine = line

        if self.error:
            self.returnError(tempErrorLine)
            self.elements = {}
            return

        if self.openedNodes:
            self.error = 'output of'
            print(self.openedNodes)
            for i in self.openedNodes:
                self.error += ' ' + i
            self.error += ' not specified, tip: maybe use gnd'
            self.returnError()
            self.elements = {}
            return
        self.resolveNodes()
            

    def returnError(self, line=''):
        if line:
            print(self.error, ', in line:', line)
        else:
            print(self.error)

    def lineCheck(self, line):
        self.check += line
        self.unbalanced = not self.checkParenthesesBalance(self.check)

        if self.unbalanced:
            if line.startswith("add") or line.startswith("turn") or line.startswith("start"):
                if self.collecting:
                    self.error = f'error in function: {self.check}'
                    return
                else:
                    return
            else:
                self.collecting = True # ?
                return

        if self.check.startswith('start'):
            self.startCommand(self.check.split('start', 1)[1])

        elif not self.circuitInitiated:
            pass

        elif self.check.startswith('"""'):
            self.multiLineComment = True
        
        elif self.check.endswith('"""'):
            self.multiLineComment = False

        elif self.multiLineComment or self.check.startswith('#'):
            pass

        elif self.check.startswith('add'):
            self.addElement(self.check.split('add', 1)[1])
            self.pySpiceLines.append(self.check)

        elif self.check.startswith('turn'):
            if 'up' in line:
                self.setDir = 'up'
            elif 'left' in line:
                self.setDir = 'left'
            elif 'down' in line:
                self.setDir = 'down'
            elif 'right' in line:
                self.setDir = 'right'
        else:
            self.error = 'Line not recognized => '
            return
           

        if not self.unbalanced:
            self.check = ''
            self.collecting = False


    def checkParenthesesBalance(self, line):
            st = []  
            for c in line:
                if c in '({[': 
                    st.append(c)
                elif c in ')}]':  
                    if not st or (c == ')' and st[-1] != '(') or (c == '}' and st[-1] != '{') or (c == ']' and st[-1] != '['):
                        break
                    st.pop()

            return True if not st else False





    def startCommand(self, line):
        if not self.circuitInitiated:
            self.circuitInitiated = True
            self.circuitName = self.getArgs(line, 'start')
            if self.circuitName is None:
                self.circuitName = 'temp'
            self.pySpiceLines.append(line) # remove
        else:
            self.error = 'Second circuit initiated - breaking\n'
            return


        

    def addElement(self, line):
        insert = ['type', 'name', 'in', 'out', 'input', 'output', 'value', 'ACparams', 'directionChange']
        
        elemArgs = self.getArgs(line, 'add')
        if self.setDir:
            elemArgs.update({'directionChange': self.setDir})
            self.setDir = ''

        params = {}

        if not self.error:
            for i in insert:
                if i in elemArgs:
                    if i == 'in':
                        params['inNode'] = elemArgs[i]
                    elif i == 'out':
                        params['outNode'] = elemArgs[i]
                    else:   
                        params[i] = elemArgs[i]
                else:
                    if i == 'in':
                        params['inNode'] = None
                    elif i == 'out':
                        params['outNode'] = None
                    else:  
                        params[i] = None

            name = elemArgs['name']

            value = elemArgs.get('value')

            if isinstance(value, dict):
                item = next(iter(value))
                sliderParams = self.getArgs(value[item], 'slider')

                if not self.error:
                    slider = Slider(self.mainWindow, name, **sliderParams)

                    params['value'] = slider.getValue()

                    slider.sliderReleased.connect(self.updateElementValue)
                    self.sliders.append(slider)

                else:
                    return    
            element = Element(**params)
            self.elements[name] = element

            print(params)


    
    def updateElementValue(self, name, value):
        if name in self.elements:
            self.elements[name].updateValue(value)
            self.mainWindow.updateForSliderValue()
        else:
            return

    def addAnalysis(self):
        pass




    def getArgs(self, line, mode):
        tempLine = line
        self.args = {}
        if '(' in tempLine:
            elemType, tempLine = tempLine.split('(', 1)

            elemType = elemType.strip(' _ ')

            self.args.update(self.parseFunctionBracket(tempLine.strip(), 1))
            if mode == 'add':
                if elemType:
                    if self.checkFunctionArgs(elemType):
                        return self.args
                else:
                    self.error = f'element type not specified\n'
                    return {}
                
            elif mode == 'start':
                if not elemType:
                    if self.checkFunctionArgs('start'):
                        return self.args['name']
                    else:
                        return ''
                else:
                    self.error = 'function not recognized'
                    return ''

            else:
                print('unknown mode')

        elif mode == 'slider':
            self.args.update(self.parseFunctionBracket(tempLine.strip(), 1))

            if self.checkFunctionArgs('slider'):
                return self.args
            else:
                self.error ='error in slider'
                return ''          
        else:
            self.error = 'missing ('


    def checkFunctionArgs(self, type):
        additional = ['line', 'dot', 'ground']
        basic = ['resistor', 'capacitor', 'inductor']
        source = ['vsource', 'paramsOpt']

        info = ['missing function', -1, -1, []]

        updatedArgs = {}

        cnt = 0
        if type in additional or type in basic or type in source:
            if type in additional:
                info = FunctionArgs.additional.value.copy()
            elif type in basic:
                info = FunctionArgs.basic.value.copy()
            elif type in source:
                info = FunctionArgs.source.value.copy()
            else:
                return False
            info[0] = info[0].format(type)

        elif type == 'start':
            info = FunctionArgs.start.value 
        elif type == 'slider':
            info = FunctionArgs.slider.value
        else:
            self.error = f'function not recognized: {type}'
            return False

        if info[0] == 'missing function':
            print('mistake in enum')
            return False

        keyword = False

        for i in self.args:
            if keyword:
                if i in updatedArgs:
                    self.error = f'overwriting argument = {i}'
                    return False
                else:
                    updatedArgs.update({i: self.args[i]})
            else:
                temp = f'temp{cnt}'
                if i == temp:
                    updatedArgs.update({info[3][cnt]: self.args[i]})
                    cnt+=1

                else:
                    keyword = True
                    updatedArgs.update({i: self.args[i]})

        length = len(self.args)
        if type == 'start':
            if length == 0:
                updatedArgs.update({'name': 'temp'})

        if type in additional:
            if not 'name' in updatedArgs:
                # tempname ground1, line1, dot1 etc
                tempName = f'temp{self.tempNameCnt}'
                self.tempNameCnt += 1
                updatedArgs.update({'name': tempName})
        
        
        if self.compareArgs(updatedArgs, info):

            input, output = None, None
            if type in additional or type in basic or type in source:
                updatedArgs.update({'type': type})

                inExist = 'in' in updatedArgs
                outExist = 'out' in updatedArgs
                
                if not self.circuitOpened:
                    # if ground...
                    if not inExist:
                        self.error = 'input of first element must be known, tip: use gnd or 0 to connect it to virtual ground or create one (IMPLEMENT GROUND)'
                        return False

                    if updatedArgs['in'] != 0 and updatedArgs['in'] != 'gnd':
                        self.error = 'input node not recognized'
                        return False

                    input = 'gnd'
                    self.circuitOpened = True

                elif inExist:    
                    actNode = updatedArgs['in']

                    if actNode == 0 or actNode == 'gnd':
                        input = 'gnd'

                    elif isinstance(actNode, str) and len(actNode.split('.')) == 2:
                        name, node = map(str.strip, actNode.split('.')) 

                        if name not in self.elements:
                            self.error = f'element {elem} not recognized'
                            return False

                        if node not in ('in', 'out'):
                            self.error = 'you can refer to element input node - name.in or output node - name.out'
                            return False

                        elem = self.elements[name]
                        input = elem.returnInput() if node == 'in' else elem.returnOutput()                            
                            
                    else:
                        self.error = 'input node not recognized'
                        return False
                else:
                    input = self.nextInput
                    
                if outExist:
                    actNode = updatedArgs['out']

                    if actNode == 0 or actNode == 'gnd':
                        output = 'gnd'
                    elif isinstance(actNode, str) and len(actNode.split('.')) == 2:
                        name, node = map(str.strip, actNode.split('.')) 

                        if name not in self.elements:
                            self.error = f'element {elem} not recognized'
                            return False

                        if node not in ('in', 'out'):
                            self.error = 'you can refer to element input node - name.in or output node - name.out'
                            return False

                        elem = self.elements[name]
                        output = elem.returnInput() if node == 'in' else elem.returnOutput()       

                    else:
                        self.error = 'output node not recognized'
                        return False
                    
                elif type == 'line':
                    output = input

                else:
                    output = updatedArgs['name'] + 'out'

                if not self.circuitOpened:
                    pass
                
                if input in self.openedNodes and type != 'line':
                    self.openedNodes.discard(input)

                if outExist:
                    self.openedNodes.discard(input)
                    self.openedNodes.discard(output)

                elif type != 'line' and output != 'gnd':
                    self.openedNodes.add(output)

                self.nextInput = output

                updatedArgs['input'] = input
                updatedArgs['output'] = output

            self.args = updatedArgs
            return True
        
        else:
            return False

    def compareArgs(self, args, info):
        needed = info[3][0:info[1]]
        opt = info[3][info[1]:info[2]]

        length = len(args)

        compError = ''
        temp = ':'

        if length > info[2]:
            self.error = self.lengthError(length, info[2])
            return False
        elif length < info[1]:
            self.error = self.lengthError(length, info[1]) + ', missing argument'

        for i in needed:  
            if not i in args:
                if compError:
                    temp = 's: '
                compError += ' ' + i

        if compError:
            self.error += temp + compError
            return False

        for i in args:
            if not i in needed and not i in opt:
                self.error = f'argument {i} not recognized'
                return False

        return True

    def lengthError(self, length, num):
        if length == 1:
            return f'{length} argument given when {num} expected'
        else:
            return f'{length} arguments given when {num} expected'
        
    def parseFunctionBracket(self, line, cnt):
        args = {}
        
        counter = cnt
        bracketsIndex = -1

        length = len(line)

        keywordMode = False

        argIndex = [-1, -1]

        subtext = ''
        tempCnt = 0
        keyword = ''

        for i in range(length):
            if not self.error:
                char = line[i]
                if char == '(':
                    counter = counter + 1
                    if counter == cnt + 1:
                        argIndex[1] = i
                        bracketsIndex = i + 1
                elif char == ')':
                    counter = counter - 1
                    if not counter:
                        if argIndex == [-1, -1]:
                            break
                        elif not argIndex[0] == -1:
                            if argIndex[1] == -1:
                                argIndex[1] = i

                            temp = line[argIndex[0]:argIndex[1]].strip()

                            if subtext:
                                t = temp
                                temp = {}
                                temp[t] = subtext
                            if keywordMode:
                                args.update({keyword: temp})
                            else:
                                args.update({f'temp{tempCnt}': temp})
                            break
                        else:
                            self.error = 'input error'
                    elif counter == cnt:
                        subtext = line[bracketsIndex:i+1]
                        if not subtext:
                            subtext = ' '

                elif char != '':
                    if not keywordMode:
                        if char == ',':
                            if argIndex[0] == -1:
                                self.error = 'empty value'
                            else:
                                if argIndex[1] == -1:
                                    argIndex[1] = i

                                if bracketsIndex == -1:
                                    temp = line[argIndex[0]:argIndex[1]].strip()
                                    args.update({f'temp{tempCnt}': temp})
                                    tempCnt+=1
                                    argIndex = [-1, -1]

                        elif char == '=':
                            if argIndex[0] == -1:
                                self.error = 'empty keyword'
                            else:
                                keywordMode = True
                                keyword = line[argIndex[0]:i].strip()
                                argIndex = [-1, -1]

                        elif argIndex[0] == -1:
                            argIndex[0] = i
                        else:
                            continue
                    else:
                        if char == ',':
                            if not keyword and argIndex != [-1, -1]:
                                self.error = 'positional argument after keyword arguments'
                            elif not keyword:
                                self.error = 'missing keyword'
                                
                            elif argIndex[0] == -1:
                                self.error = f'missing {keyword} value'
                            
                            else:
                                if argIndex[1] == -1:
                                    argIndex[1] = i

                                if bracketsIndex == -1:
                                    temp = line[argIndex[0]:argIndex[1]].strip()

                                    args.update({keyword: temp})
                                    argIndex = [-1, -1]
                                    keyword = ''

                        elif char == '=':
                            if not keyword:
                                if argIndex[0] == -1:
                                    self.error = 'missing keyword'
                                elif argIndex[1] == -1:
                                    keyword = line[argIndex[0]:i].strip()
                                    argIndex = [-1, -1]
                                else:
                                    continue
                            elif keyword and argIndex[0] == -1:
                                argIndex[0] = i + 1
                            else:
                                continue

                        else:
                            if argIndex[0] == -1:
                                argIndex[0] = i
                            continue
                else:
                    continue
            else:
                break
        if counter:
            self.error = 'brackets are not closed'
            return []

        if not self.error:
            #print('end: ', args)
            return args
        else:
            return []

    
    def resolveNodes(self):
        parent = {}

        for elem in self.elements.values():

            if elem.type == 'line':
                self.union(elem.input, elem.output, parent)

            elif elem.outNode is not None:
                tempOut = elem.name + 'out'
                self.union(tempOut, elem.output, parent)

        for elem in self.elements.values():
            elem.input = self.find(elem.input, parent)
            elem.output = self.find(elem.output, parent)

        for elem in self.elements.values():
            self.find(elem.input, parent)
            self.find(elem.output, parent)

    def find(self, node, parent):
        if node is None:
            return None

        node = str(node).strip()

        if node in ('gnd', '0'):
            node = 'gnd'

        if node not in parent:
            parent[node] = node

        if parent[node] != node:
            parent[node] = self.find(parent[node], parent)

        return parent[node]

    def union(self, a, b, parent):
        a = self.find(a, parent)
        b = self.find(b, parent)

        if a is None or b is None or a == b:
            return

        if a == 'gnd' or b == 'gnd':
            parent[a] = 'gnd'
            parent[b] = 'gnd'
            parent['gnd'] = 'gnd'
        else:
            parent[b] = a
    
    def returnSliders(self):
        return self.sliders
    
    def returnElements(self):
        return self.elements

    def returnFileName(self):
        return self.circuitName
