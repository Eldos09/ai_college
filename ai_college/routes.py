from flask import render_template, redirect, url_for, request, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app import app, db, login_manager
from models import User, Schedule, Homework, Attendance
from werkzeug.security import generate_password_hash, check_password_hash

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        password2 = request.form.get('password2')
        role = request.form.get('role')
        group = request.form.get('group')
        course = request.form.get('course')

        if password != password2:
            flash('Пароли не совпадают!', 'error')
            return redirect(url_for('register'))

        if User.query.filter_by(email=email).first():
            flash('Email уже зарегистрирован!', 'error')
            return redirect(url_for('register'))

        hashed = generate_password_hash(password)
        user = User(name=name, email=email, password=hashed,
                    role=role, group=group, course=int(course))
        db.session.add(user)
        db.session.commit()
        flash('Аккаунт создан! Войди в систему.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Неверный email или пароль!', 'error')

    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/ai-chat', methods=['POST'])
@login_required
def ai_chat():
    data = request.get_json()
    user_message = data.get('message', '').lower()

    if any(w in user_message for w in ['расписание', 'урок', 'занятие', 'пара']):
        reply = f"""📅 Расписание на сегодня для группы {current_user.group}:

08:00 — Алгебра (Каб. 201, Мазекова Н.Ж.)
09:30 — Веб-разработка (Лаб. 1, Тологон к М.)
11:00 — English (Каб. 108, Моне Р.)
12:30 — История (Каб. 301, Заирбеков Б.)
14:00 — Физика (Каб. 205, Келдибеков Э.)"""

    elif any(w in user_message for w in ['домашн', 'задание', 'дз', 'homework']):
        reply = """📝 Актуальные домашние задания:

🔴 Срочно — Алгебра: задачи стр.87 №5-12
🔴 Срочно — English: написать эссе на тему Technology
🟡 В процессе — Веб-разработка: сделать адаптивную страницу на HTML/CSS
🟡 В процессе — История: реферат про историю Кыргызстана
🟢 Сдано — ЧиО: конспект главы 3"""

    elif any(w in user_message for w in ['преподаватель', 'учитель', 'препод', 'кто ведёт', 'кто ведет', 'учителя']):
        reply = """👨‍🏫 Преподаватели Salymbekov University:

- Мазекова Н.Ж. — Алгебра, Геометрия
- Тологон к М. — Веб-разработка
- Заирбеков Б. — История, ЧиО
- Моне Р. — English
- Макешова А.Д. — Кыргыз тили, Кыргыз адабияты
- Келдибеков Э. — Физика, Химия, Биология, Астрономия
- Кошуев А.Ж. — ДПМ, Физкультура
- Бактыбаевна А. — Химия"""

    elif any(w in user_message for w in ['дедлайн', 'срок', 'сдать', 'когда']):
        reply = """⏰ Ближайшие дедлайны группы CS 13-25:

📌 Завтра — Эссе по English (Моне Р.)
📌 Среда — Задачи по Алгебре (Мазекова Н.Ж.)
📌 Четверг — Адаптивная страница по Веб-разработке (Тологон к М.)
📌 Пятница — Реферат по Истории (Заирбеков Б.)

Успевай! 💪"""

    elif any(w in user_message for w in ['привет', 'здравствуй', 'салам', 'hi', 'hello', 'салам']):
        reply = f"""Салам, {current_user.name.split()[0]}! 👋

Я твой AI помощник UniCore — Salymbekov University.
Спроси меня о:
📅 Расписании
📝 Домашних заданиях
👨‍🏫 Преподавателях
⏰ Дедлайнах"""

    elif any(w in user_message for w in ['веб', 'web', 'html', 'css', 'javascript']):
        reply = """💻 Веб-разработка — твой основной предмет!

На курсе вы изучаете:
- HTML — структура страниц
- CSS — стили и дизайн
- JavaScript — интерактивность
- Python Flask — бэкенд разработка
- Django — мощный веб-фреймворк

Преподаватель: Тологон к М. (Лаб. 1)
Следующий урок: завтра в 09:30 🚀"""

    elif any(w in user_message for w in ['python', 'питон', 'flask', 'django']):
        reply = """🐍 Python и веб-фреймворки:

Flask — лёгкий фреймворк, идеален для небольших проектов.
Django — мощный фреймворк для больших приложений.

Этот сайт UniCore сделан именно на Flask! 🚀
Создал студент группы CS 13-25 — Турусбеков Элдос и Бейшенбеков Эмир💻
Колледж Salymbekov University """

    elif any(w in user_message for w in ['алгебра', 'геометрия', 'математика', 'мазекова']):
        reply = """📐 Алгебра и Геометрия:

Преподаватель: Мазекова Н.Ж.
Кабинет: 201

Текущие темы:
- Алгебра — Интегралы и производные
- Геометрия — Теорема Пифагора и применение

Домашнее задание: стр.87 №5-12 (сдать в среду!) ⚠️"""

    elif any(w in user_message for w in ['english', 'английский', 'моне']):
        reply = """🇬🇧 English:

Преподаватель: Моне Р.
Кабинет: 108

Текущая тема: Technology and Modern Life
Домашнее задание: написать эссе 200 слов
Дедлайн: завтра! ⚠️"""

    elif any(w in user_message for w in ['кыргыз', 'кыргызча', 'макешова']):
        reply = """🇰🇬 Кыргыз тили жана адабияты:

Преподаватель: Макешова А.Д.
Кабинет: 102

Кыргыз тили — Сөз түркүмдөрү
Кыргыз адабияты — Чыңгыз Айтматовдун чыгармалары"""

    elif any(w in user_message for w in ['физика', 'химия', 'биология', 'астрономия', 'келдибеков']):
        reply = """🔬 Естественные науки:

Преподаватель: Келдибеков Э.
- Физика — Каб. 205
- Химия — Лаб. 2
- Биология — Каб. 206
- Астрономия — Каб. 207

Текущие темы:
- Физика — Законы Ньютона
- Химия — Периодическая таблица
- Биология — Строение клетки"""

    elif any(w in user_message for w in ['история', 'заирбеков', 'чио']):
        reply = """📚 История и ЧиО:

Преподаватель: Заирбеков Б.
Кабинет: 301

История — История Кыргызстана XX века
ЧиО — Права и обязанности гражданина

Домашнее задание по Истории: реферат (сдать в пятницу)"""

    elif any(w in user_message for w in ['физкультура', 'дпм', 'кошуев', 'спорт']):
        reply = """⚽ Физкультура и ДПМ:

Преподаватель: Кошуев А.Ж.
Физкультура — Спортивный зал
ДПМ — Каб. 110

Расписание физкультуры: вторник и четверг 14:00
Форма одежды обязательна! 👟"""

    elif any(w in user_message for w in ['студент', 'группа', 'одногруппник', 'cs']):
        reply = f"""👥 Группа CS 13-25 — Salymbekov University:

Факультет: Информационные технологии
Курс: {current_user.course}
Всего студентов: 18
Присутствуют сегодня: 18
Отсутствуют: 0

Специальность: Программирование"""

    elif any(w in user_message for w in ['университет', 'колледж', 'салымбеков', 'salymbekov']):
        reply = """🏫 Salymbekov University:

Один из ведущих университетов Кыргызстана!
Факультеты: IT, Экономика, Право, Медицина

Твой факультет: Информационные технологии
Группа: CS 13-25
Специальность: Программирование 💻"""

    elif any(w in user_message for w in ['помог', 'помощь', 'что умеешь', 'что ты', 'команды']):
        reply = """🤖 UniCore — умный помощник Salymbekov University!

Я умею отвечать на вопросы о:
📅 Расписании уроков группы CS 13-25
📝 Домашних заданиях и дедлайнах
👨‍🏫 Преподавателях университета
🔬 Предметах — Физика, Химия, Биология и др.
💻 Веб-разработке, Python, Flask, Django
🇰🇬 Кыргыз тили жана адабияты
⏰ Ближайших дедлайнах

Просто спроси! 😊"""

    else:
        reply = f"""Салам, {current_user.name.split()[0]}! 🤖

Я не совсем понял вопрос. Попробуй спросить о:
- 📅 Расписании
- 📝 Домашних заданиях
- 👨‍🏫 Преподавателях
- ⏰ Дедлайнах
- 🏫 Salymbekov University

Напиши точнее и я помогу! 😊"""

    return jsonify({'reply': reply})

from flask_socketio import emit
from app import socketio

@socketio.on('send_message')
def handle_message(data):
    emit('receive_message', {
        'user': current_user.name,
        'text': data['text'],
        'time': data['time'],
        'avatar': current_user.name[0].upper()
    }, broadcast=True)