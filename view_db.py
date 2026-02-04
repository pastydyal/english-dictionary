# view_db.py - просмотр базы данных
import sqlite3

conn = sqlite3.connect('dictionary.db')
cursor = conn.cursor()

# Показать все таблицы
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("Таблицы в базе данных:", tables)

# Показать все слова
cursor.execute("SELECT * FROM words")
words = cursor.fetchall()

print("\n=== ВСЕ СЛОВА В БАЗЕ ДАННЫХ ===")
print(f"Всего слов: {len(words)}")
print("-" * 60)
print("ID | Английский | Русский | Транскрипция | Категория")
print("-" * 60)

for word in words:
    print(f"{word[0]:2} | {word[1]:10} | {word[2]:10} | {word[3] or '-':12} | {word[4]}")
    
conn.close()