import os
import shutil
import json


class Transporer:
    def __init__(self, _name = '', _ruleSetList = [], _executionPermission = False):
        self.name = _name
        self.ruleSetList = _ruleSetList
        self.fileExtractor = FileExtractor()
        self.fileProcessor = FileProcessor(_executionPermission)


    def execute(self):
        print("start process...")
        for ruleSet in self.ruleSetList:
            self.RuleSetProcess(ruleSet)

    def RuleSetProcess(self, _ruleSet):

        #Собираем файлы для распределения
        fileList = self.fileExtractor.execute(_ruleSet.sources)

        for _file in fileList:
            #Определяем правило для каждого файла и отправляем в работу
            rule = self.findRuleForFile(_ruleSet, _file)

            #Отправляем файл на выполнение
            if rule:
                self.fileProcessor.execute(rule, _file)

    def findRuleForFile(self, _ruleSet, _file):
        rule = _ruleSet.getRuleForFile(_file)
        return rule
    def printObj(self):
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
        _, ext = os.path.splitext(_file)
        return ext.lower() in [ext.lower() for ext in self.extension]

class Rule:
    def __init__(self, _action = 'move', _destination = '', _filter = None, _id = 0):
        self.action = _action
        self.destination = _destination
        self.filter = _filter
        self.id = _id
    def fileForThisRule(self, _file):
        return self.filter.checkForFile(_file)

    
class RuleSet:
    def __init__(self, _name = 'Igor', _sources = [], _rules = []):
        self.name = _name
        self.sources = _sources
        self.rules = _rules

    def printObj(self):
        return ''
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
        self.ExecutionPermission = _executionPermission
        self.actions = {
            'move': self.moveAction,
            'copy': self.copyAction,
            'delete': self.deleteFile
        }

    def execute(self, _rule, _file):
        self.actions[_rule.action](_rule.destination, _file)
        pass    

    def moveAction(self, _destination, _file):
        print(f'file "{_file}" move to {_destination}...')
        if not self.ExecutionPermission:
            return
        if not os.path.exists(_destination):
            os.makedirs(_destination)        
        destinationPath = self.getNewCopyNameFile(_destination, _file)
        shutil.move(os.path.abspath(_file), destinationPath)

    def copyAction(self, _destination, _file):
        print(f'file "{_file}" copy to {_destination}...')
        if not self.ExecutionPermission:
            return        
        if not os.path.exists(_destination):
            os.makedirs(_destination)
        destinationPath = self.getNewCopyNameFile(_destination, _file)
        shutil.copy2(_file, destinationPath)
        
    def deleteFile(self, _destination, _file):
        print(f'file "{_file}" delete...')
        if not self.ExecutionPermission:
            return
        try:
            os.remove(_file)
        except Exception as e:
            print(f"Error deleting file '{_file}': {e}")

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
        pass

    def execute(self, _JSONFileName):
        #Получаем объект JSON
        config = self.getObjectFromFile(_JSONFileName)
        transporterObject = self.createTranporterWithConfig(config)
        return transporterObject

    def getObjectFromFile(self, _JSONFileName):
        # jsonObject = json.load(_JSONFileName)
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
            sourceList.append(configSource)
        return sourceList

    def getRulesFromConfig(self, _configRules):
        ruleList = []
        i = 0
        for configRule in _configRules:
            newRule = Rule(configRule['action'], configRule['destination'], None, i)
            newRule.filter = self.getFilterFromConfig(configRule['filter'])
            i += 1
            ruleList.append(newRule)
        return ruleList
    
    def getFilterFromConfig(self, _configFilter):
        filterObj = Filter(_configFilter['extension'])
        return filterObj

