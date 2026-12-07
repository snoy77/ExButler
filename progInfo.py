VERSION = '1.2.2' #Вариант.Новвоведения.Исправления\Доработки
LENGUAGE = 'ru'

LENGUAGE_WORDS = {
    1: {
        'en': 'Detected rules: ',
        'ru': 'Обнаруженные правила:'
    },
    2: {
        'en': '>> Select a rule to download (0 - Exit): ',
        'ru': '>> Выберите правило для загрузки (0 - Выйти): ',
    },
    3: {
        'en': '>> Execute? (1 - Yes; 2 - Back; 0 - Exit): ',
        'ru': '>> Выполнить? (1 - Да; 2 - Назад; 0 - Выход): '
    },
    4: {
        'en': '>> im gay: ',
        'ru': '>> Введён некорректный номер. Введите снова: '
    }
}

def print_welcome():
    print("\n" + "=" * 60)
    print(" " * 20 + "EXBUTLER")
    print(" " * 22 + f"v{VERSION}")
    print("=" * 60)
    # print("\n  чё?...!")
    # print("  А! Ща!.\n")
    # print("-" * 60 + "\n")

def returnLenguageWords(word_index):
    global LENGUAGE
    return LENGUAGE_WORDS[word_index][LENGUAGE]