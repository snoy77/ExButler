import os
import shutil
import json
import datetime # Китайский Брат 2026-12-06 для динамических параметров <YY>, <MM>, <DD> в destination
import loggers


class Transporer:
    def __init__(self, _name = '', _ruleSetList = [], _executionPermission = False, _fileName = ''):
        self.name = _name
        self.fileName = _fileName
        self.ruleSetList = _ruleSetList
        self.fileExtractor = FileExtractor()
        self.fileProcessor = FileProcessor(_executionPermission)


    def execute(self):
        print("start process...")
        for ruleSet in self.ruleSetList:
            self.RuleSetProcess(ruleSet)
        print('end process.')

    def RuleSetProcess(self, _ruleSet):

        #Собираем файлы для распределения
        fileList = self.fileExtractor.execute(_ruleSet.sources)

        for _file in fileList:
            #Определяем правило для каждого файла
            rule = self.findRuleForFile(_ruleSet, _file)

            #Отправляем файл на выполнение
            if rule:
                self.fileProcessor.execute(rule, _file)

    def findRuleForFile(self, _ruleSet, _file):
        rule = _ruleSet.getRuleForFile(_file)
        return rule
    def printObj(self):
        print(f'file name: {self.fileName}')
        print(f'Config name: {self.name}')
        print(f'Execution permission: {self.fileProcessor.ExecutionPermission}')
        for i in self.ruleSetList:
            print(f'Rule \'{i.name}\':')
            print(f'\t- sources: {i.sources}')
            print(f'\t- rules:')
            for j in i.rules:
                print(f'\t\t-----------------------')
                print(f'\t\t- destination: {j.destination}')
                print(f'\t\t- action: {j.action}')
                print(f'\t\t- filter: {j.filter.extension}')

class Filter:
    def __init__(self, _extension = []):
        self.extension = _extension

    def checkForFile(self, _file):
        return self.checkExtension(_file)
        
    def checkExtension(self, _file):
        if len(self.extension) == 0:
            return True
        else:
            _, ext = os.path.splitext(_file)
            return ext.lower() in [ext.lower() for ext in self.extension]

class Rule:
    def __init__(self, _action = 'move', _destination = '', _filter = None, _id = 0):
        self.action = _action
        self.destination = self.buildDestinationFromString(_destination)
        self.filter = _filter
        self.id = _id
    def fileForThisRule(self, _file):
        return self.filter.checkForFile(_file)
    def buildDestinationFromString(self, _destination):
        resultDestination = _destination

        # Китайский Брат 2026-12-06 <<ручной проход по строке вместо re.sub с вложенной функцией-обработчиком
        position = 0
        while position < len(resultDestination):
            openIndex = resultDestination.find('<', position)
            if openIndex == -1:
                break
            closeIndex = resultDestination.find('>', openIndex + 1)
            parameter = None
            if closeIndex != -1:
                parameter = resultDestination[openIndex + 1:closeIndex]
            value = self.getDynamicParameterValue(parameter)
            if value is None:
                position = openIndex + 1
                continue
            resultDestination = resultDestination[:openIndex] + value + resultDestination[closeIndex + 1:]
            position = openIndex + len(value)
        # >> Китайский Брат 2026-12-06

        return resultDestination

    # Китайский Брат 2026-12-06 <<значение динамического параметра destination; _parameter = None - тег <...> не закрыт
    def getDynamicParameterValue(self, _parameter):
        if _parameter is None:
            return None
        parameter = _parameter.upper()
        if parameter == 'YYYY':
            return f'{datetime.datetime.now().year:04d}'
        if parameter == 'YY':
            return f'{datetime.datetime.now().year % 100:02d}'
        if parameter == 'MM':
            return f'{datetime.datetime.now().month:02d}'
        if parameter == 'DD':
            return f'{datetime.datetime.now().day:02d}'
        loggers.ComposeLogger().warning(f'Неизвестный динамический параметр <{_parameter}>, оставлен без изменений.')
        return None
    # >> Китайский Брат 2026-12-06

    
class RuleSet:
    def __init__(self, _name = 'Igor', _sources = [], _rules = []):
        self.name = _name
        self.sources = _sources
        self.rules = _rules

    def getRuleForFile(self, _file):
        for rule in self.rules:
            if rule.fileForThisRule(_file):
                return rule
        return False
    

#Собирает и возвращает файлы по указанным правилам раздела sources
class FileExtractor:
    def __init__(self):
        pass
    def execute(self, _sources):
        fileList = []
        for sourceRule in _sources:
            newfile = self.getAllFilesInDirectory(sourceRule)
            fileList = fileList + newfile
        return fileList
        
    def getAllFilesInDirectory(self, dirName):
        fileList = []
        try:
            for file in os.listdir(dirName):
                fileList.append(os.path.join(dirName, file))
        except FileNotFoundError:
            print(f'Source folder {dirName} not found.')
        return fileList
    
class FileProcessor:
    def __init__(self, _executionPermission):
        self.logger = loggers.ComposeLogger()
        self.ExecutionPermission = _executionPermission
        self.actions = {
            'move': self.moveAction,
            'copy': self.copyAction,
            'delete': self.deleteFile
        }

    def execute(self, _rule, _file):
        self.actions[_rule.action](_rule, _file)
        pass    

    def moveAction(self, _rule, _file):
        self.logger.processInfo(f'file "{_file}" move to {_rule.destination}...')

        if not self.ExecutionPermission:
            return
        if not os.path.exists(_rule.destination):
            os.makedirs(_rule.destination)        
        destinationPath = self.getNewCopyNameFile(_rule.destination, _file)
        shutil.move(os.path.abspath(_file), destinationPath)

    def copyAction(self, _rule, _file):
        self.logger.processInfo(f'\tfile "{_file}" copy to {_rule.destination}...')
        if not self.ExecutionPermission:
            return        
        if not os.path.exists(_rule.destination):
            os.makedirs(_rule.destination)
        destinationPath = self.getNewCopyNameFile(_rule.destination, _file)
        shutil.copy2(_file, destinationPath)
        
    def deleteFile(self, _rule, _file):
        self.logger.processInfo(f'\tfile "{_file}" delete...')
        if not self.ExecutionPermission:
            return
        try:
            os.remove(_file)
        except Exception as e:
            self.logger.error(f"\tError deleting file '{_file}': {e}")

    def getNewCopyNameFile(self, _destination, _file):
        fileName = os.path.split(_file)[1]
        destinationPath = os.path.join(_destination, fileName)
        if not os.path.exists(destinationPath):
            return destinationPath
        
        baseName, extension = os.path.splitext(fileName)
        newBaseName = f"{baseName} — копия"
        i = 2
        destinationPath = os.path.join(_destination, newBaseName + extension)
        while os.path.exists(destinationPath):
            newCopyName = f"{newBaseName} ({i})"
            destinationPath = os.path.join(_destination, newCopyName + extension)
            i += 1
        return destinationPath

class TransporterCreaterFromJSON():
    def __init__(self):
        self.logger = loggers.ComposeLogger()
        self.noneEmptyDestinationActions = ['move', 'copy']
        pass

    def execute(self, _JSONFileName):
        #Получаем объект JSON
        config = self.getObjectFromFile(_JSONFileName)
        transporterObject = self.createTranporterWithConfig(config)
        transporterObject.fileName = _JSONFileName
        return transporterObject

    def getObjectFromFile(self, _JSONFileName):
        jsonObject = None
        with open(_JSONFileName, 'r', encoding='utf-8') as file:
            jsonObject = json.load(file)
        return jsonObject

    def createTranporterWithConfig(self, _config):
        transporerObj = Transporer(_config['configName'])
        transporerObj.fileProcessor.ExecutionPermission = _config['ExecutionPermission']
        transporerObj.ruleSetList = self.getRuleSetsFromConfig(_config)
        return transporerObj

    def getRuleSetsFromConfig(self, _config):
        ruleSetsList = []
        for configRuleSet in _config['ruleSets']:
            newRuleSet = RuleSet(configRuleSet['name'])
            newRuleSet.sources = self.getSourcesFromConfig(configRuleSet['sources'])
            newRuleSet.rules = self.getRulesFromConfig(configRuleSet['rules'])
            ruleSetsList.append(newRuleSet)
        return ruleSetsList

    def getSourcesFromConfig(self, _configSources):
        sourceList = []
        for configSource in _configSources:
            if not os.path.exists(configSource):
                self.logger.warning(f'При загрузке конфигурации источник {configSource} не обнаружен и не будет добавлен в источники!')
                continue
            sourceList.append(configSource)
        return sourceList

    def getRulesFromConfig(self, _configRules):
        ruleList = []
        i = 0
        for configRule in _configRules:
            i += 1
            if configRule['destination'] == '' and (configRule['action'] in self.noneEmptyDestinationActions):
                self.logger.warning(f'При загрузке правила пустой параметр destination с действием {configRule['action']}. Правило не будет загружено!')
                continue
            newRule = Rule(configRule['action'], configRule['destination'], None, i)
            newRule.filter = self.getFilterFromConfig(configRule['filter'])
            
            ruleList.append(newRule)
        return ruleList
    
    def getFilterFromConfig(self, _configFilter):
        filterObj = Filter(_configFilter['extension'])
        return filterObj
