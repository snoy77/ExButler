import model
import progInfo

JSON_FILE = 'data.json'

progInfo.print_welcome()


#===============================
transporer = model.TransporterCreaterFromJSON().execute(JSON_FILE)
transporer.printObj()
# print('-' * 60)
# a = input('start program > ')
transporer.execute()
