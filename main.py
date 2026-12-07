import os # Китайский Брат 2026-12-06 стандартная библиотека, нужна для чтения файлов .json по пути direction
import model
import progInfo

# << Китайский Брат 2026-12-06 <<чтение возможных файлов .json по пути direction, возвращает список имён файлов без расширения
def ReadRoolesFiles(directory):
    """Возвращает список имён файлов .json (без расширения) по пути direction."""
    # << Китайский Брат 2026-12-08 <<проверка наличия каталога directory, при отсутствии - создаём его
    if not os.path.isdir(directory):
        try:
            os.makedirs(directory, exist_ok=True)
        except OSError:
            return []
    # >> Китайский Брат 2026-12-08
    try:
        return [os.path.splitext(name)[0] for name in os.listdir(directory)
                if name.lower().endswith('.json')
                and os.path.isfile(os.path.join(directory, name))]
    except OSError:
        return []
# >> Китайский Брат 2026-12-06

JSON_DIRECTORY = 'rules'
JSON_FILES = ReadRoolesFiles(JSON_DIRECTORY) # Китайский Брат 2026-12-06 список доступных файлов правил .json в текущей папке

progInfo.print_welcome()


#===============================

while True:
    print('\n' + progInfo.returnLenguageWords(1))
    c = 1
    for i in JSON_FILES:
        print(str(c) + '. ' + i)
        c = c + 1

    answer = int(input('\n' + progInfo.returnLenguageWords(2)))

    while 1:
        if answer == 0:
            exit()
        if answer > c or answer <= 0:
            answer = int(input(progInfo.returnLenguageWords(4)))
            continue
        break

    jsonFile = os.path.join(JSON_DIRECTORY, JSON_FILES[answer - 1]) + '.json'


    transporer = model.TransporterCreaterFromJSON().execute(jsonFile)
    transporer.printObj()
    
    answer = int(input('\n' + progInfo.returnLenguageWords(3)))
    if answer == 1:
        transporer.execute()
    elif answer == 0:
        exit()
