from flask import Flask, render_template, abort, request, jsonify
import sqlite3
import os

app = Flask(__name__)

# Категории слов
CATEGORIES = ['food', 'animals', 'verbs', 'adjectives', 'basics', 'home', 'nature', 'education', 'transport', 'technology']

def init_db():
    if not os.path.exists('dictionary.db'):
        conn = sqlite3.connect('dictionary.db')
        cursor = conn.cursor()
        
        cursor.execute('''
        CREATE TABLE words (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            english TEXT NOT NULL,
            translation TEXT NOT NULL,
            transcription TEXT,
            category TEXT,
            part_of_speech TEXT,
            example_en TEXT,
            example_ru TEXT,
            synonyms TEXT,
            image_url TEXT
        )
        ''')
        
        # Тестовые слова с разными категориями
        test_words = [
            # ... (ваши тестовые слова остаются без изменений)
            # Еда
            ('apple', 'яблоко', '[ˈæpl]', 'food', 'noun', 'I eat an apple every day.', 'Я ем яблоко каждый день.', 'fruit, pomaceous fruit', ''),
            ('banana', 'банан', '[bəˈnɑːnə]', 'food', 'noun', 'Bananas are rich in potassium.', 'Бананы богаты калием.', '', ''),
            # ... остальные слова
        ]
        
        cursor.executemany(
            'INSERT INTO words (english, translation, transcription, category, part_of_speech, example_en, example_ru, synonyms, image_url) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
            test_words
        )
        
        conn.commit()
        conn.close()
        print("✅ База данных создана!")

def get_all_words():
    conn = sqlite3.connect('dictionary.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM words ORDER BY english')
    words = cursor.fetchall()
    conn.close()
    return words

def generate_examples(word):
    """Простая генерация примеров"""
    examples = []
    
    # Безопасно получаем значения
    english_word = word.get('english', '')
    translation = word.get('translation', '')
    category = word.get('category', '')
    
    # Если нет английского слова - возвращаем пустой список
    if not english_word:
        return examples
    
    # Приводим к нижнему регистру с проверкой
    try:
        english_lower = english_word.lower() if english_word else ''
        category_lower = category.lower() if category else ''
    except AttributeError:
        # Если что-то не строка - используем пустые значения
        english_lower = ''
        category_lower = ''
    
    # Пример из БД
    example_en = word.get('example_en')
    if example_en and example_en not in ['', 'NULL', None]:
        examples.append({
            'en': example_en,
            'ru': word.get('example_ru', '')
        })
    
    # Простые примеры
    if category_lower == 'food':
        examples.append({'en': f'I like the {english_lower}.', 'ru': f'Мне нравится {translation}.'})
    elif category_lower == 'animals':
        examples.append({'en': f'The {english_lower} is an animal.', 'ru': f'{translation} - это животное.'})
    elif category_lower == 'verbs':
        examples.append({'en': f'I can {english_lower}.', 'ru': f'Я умею {translation}.'})
    else:
        examples.append({'en': f'This is the {english_lower}.', 'ru': f'Это {translation}.'})
    
    return examples

@app.route('/')
def home():
    words = get_all_words()
    return render_template('index.html', words=words)

# ОДНА функция word_detail
@app.route('/word/<int:word_id>')
def word_detail(word_id):
    conn = sqlite3.connect('dictionary.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM words WHERE id = ?', (word_id,))
    word = cursor.fetchone()
    conn.close()
    
    if word is None:
        abort(404, description="Слово не найдено")
    
    word_dict = dict(word)
    
    # Генерируем примеры
    examples = generate_examples(word_dict)
    
    # Получаем связанные слова
    conn = sqlite3.connect('dictionary.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, english, translation 
        FROM words 
        WHERE category = ? AND id != ? 
        ORDER BY english 
        LIMIT 5
    ''', (word_dict['category'], word_id))
    related_words = cursor.fetchall()
    conn.close()
    
    return render_template('word_detail.html', 
                         word=word_dict, 
                         examples=examples,
                         related_words=related_words)

# API для обновления слова (админка)
@app.route('/api/word/<int:word_id>/update', methods=['POST'])
def update_word_details(word_id):
    data = request.json
    
    conn = sqlite3.connect('dictionary.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE words 
        SET part_of_speech = ?, 
            example_en = ?, 
            example_ru = ?, 
            synonyms = ?,
            image_url = ?
        WHERE id = ?
    ''', (
        data.get('part_of_speech'),
        data.get('example_en'),
        data.get('example_ru'),
        data.get('synonyms'),
        data.get('image_url'),
        word_id
    ))
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Слово обновлено'})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)