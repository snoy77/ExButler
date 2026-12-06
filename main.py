import model
import progInfo

JSON_FILE = 'data.json'

progInfo.print_welcome()


#===============================
transporer = model.TransporterCreaterFromJSON().execute(JSON_FILE)
print()
transporer.printObj()

while input('\nExecute? 1 - yes >> ') == '1':
    transporer.execute()