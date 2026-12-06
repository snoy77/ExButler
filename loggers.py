

#Интерфейс логгеров
class Logger():
    def info(self, _text):
        pass
    def warning(self, _text):
        pass
    def processInfo(self, _text):
        pass
    def error(self, _text):
        pass

class ConsoleLogger(Logger):
    def info(self, _text):
        print(f'[INFO]:{_text}')
    def warning(self, _text):
        print(f'[WARNING]:{_text}')
    def processInfo(self, _text):
        print(f'{_text}')
    def error(self, _text):
        print(f'[ERROR]:{_text}')

#Объединяет все логгеры в один класс
class ComposeLogger(Logger):
    def __init__(self):
        self.loggers = [ConsoleLogger()]
        pass
    
    def info(self):
        for logger in self.loggers:
            logger.info()
    def warning(self, _text):
        for logger in self.loggers:
            logger.warning(_text)
    def processInfo(self, _text):
        for logger in self.loggers:
            logger.processInfo(_text)
    def error(self, _text):
        for logger in self.loggers:
            logger.error(_text)