from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app import app, db, login_manager, socketio
from models import User, Student, Teacher, Schedule, Homework, Event, Attendance, ChatMessage
from flask_socketio import emit
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ===== AUTH =====
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user, remember=True)
            return redirect(url_for('dashboard'))
        flash('Неверный email или пароль!', 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        if User.query.filter_by(email=email).first():
            flash('Email уже используется!', 'error')
            return render_template('register.html')
        user = User(name=name, email=email, password=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        login_user(user, remember=True)
        return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    students = Student.query.all()
    teachers = Teacher.query.all()
    schedule = Schedule.query.filter_by(group='CS 13-25').all()
    homework = Homework.query.filter_by(group='CS 13-25').order_by(Homework.created_at.desc()).all()
    events = Event.query.filter_by(group='CS 13-25').all()
    messages = ChatMessage.query.order_by(ChatMessage.created_at.desc()).limit(50).all()
    messages = list(reversed(messages))

    today = datetime.now().strftime('%A').lower()
    day_map = {
        'monday': 'понедельник', 'tuesday': 'вторник',
        'wednesday': 'среда', 'thursday': 'четверг',
        'friday': 'пятница', 'saturday': 'суббота', 'sunday': 'воскресенье'
    }
    today_ru = day_map.get(today, 'понедельник')
    today_schedule = Schedule.query.filter_by(group='CS 13-25', day=today_ru).all()

    attendance_today = {}
    today_str = datetime.now().strftime('%Y-%m-%d')
    for a in Attendance.query.filter_by(date=today_str).all():
        attendance_today[a.student_id] = a.status

    return render_template('dashboard.html',
        students=students, teachers=teachers, schedule=schedule,
        homework=homework, events=events, messages=messages,
        today_schedule=today_schedule, attendance_today=attendance_today,
        today_str=today_str
    )

# ===== STUDENTS =====
@app.route('/api/students', methods=['GET'])
@login_required
def get_students():
    students = Student.query.all()
    return jsonify([{
        'id': s.id, 'name': s.name, 'group': s.group,
        'course': s.course, 'email': s.email, 'phone': s.phone,
        'address': s.address, 'birth': s.birth,
        'citizen': s.citizen, 'status': s.status
    } for s in students])

@app.route('/api/students', methods=['POST'])
@login_required
def add_student():
    data = request.get_json()
    student = Student(
        name=data.get('name'), group=data.get('group', 'CS 13-25'),
        course=data.get('course', 1), email=data.get('email'),
        phone=data.get('phone'), address=data.get('address'),
        birth=data.get('birth'), citizen=data.get('citizen', 'Кыргызстан'),
        status=data.get('status', 'Учится')
    )
    db.session.add(student)
    db.session.commit()
    return jsonify({'success': True, 'id': student.id})

@app.route('/api/students/<int:id>', methods=['PUT'])
@login_required
def update_student(id):
    student = Student.query.get_or_404(id)
    data = request.get_json()
    student.name = data.get('name', student.name)
    student.group = data.get('group', student.group)
    student.course = data.get('course', student.course)
    student.email = data.get('email', student.email)
    student.phone = data.get('phone', student.phone)
    student.address = data.get('address', student.address)
    student.birth = data.get('birth', student.birth)
    student.status = data.get('status', student.status)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/students/<int:id>', methods=['DELETE'])
@login_required
def delete_student(id):
    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()
    return jsonify({'success': True})

# ===== TEACHERS =====
@app.route('/api/teachers', methods=['GET'])
@login_required
def get_teachers():
    teachers = Teacher.query.all()
    return jsonify([{
        'id': t.id, 'name': t.name, 'subjects': t.subjects,
        'room': t.room, 'email': t.email, 'phone': t.phone,
        'birth': t.birth, 'citizen': t.citizen,
        'experience': t.experience, 'status': t.status
    } for t in teachers])

@app.route('/api/teachers', methods=['POST'])
@login_required
def add_teacher():
    data = request.get_json()
    teacher = Teacher(
        name=data.get('name'), subjects=data.get('subjects'),
        room=data.get('room'), email=data.get('email'),
        phone=data.get('phone'), birth=data.get('birth'),
        citizen=data.get('citizen', 'Кыргызстан'),
        experience=data.get('experience'), status=data.get('status', 'Активен')
    )
    db.session.add(teacher)
    db.session.commit()
    return jsonify({'success': True, 'id': teacher.id})

@app.route('/api/teachers/<int:id>', methods=['PUT'])
@login_required
def update_teacher(id):
    teacher = Teacher.query.get_or_404(id)
    data = request.get_json()
    teacher.name = data.get('name', teacher.name)
    teacher.subjects = data.get('subjects', teacher.subjects)
    teacher.room = data.get('room', teacher.room)
    teacher.email = data.get('email', teacher.email)
    teacher.phone = data.get('phone', teacher.phone)
    teacher.experience = data.get('experience', teacher.experience)
    teacher.status = data.get('status', teacher.status)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/teachers/<int:id>', methods=['DELETE'])
@login_required
def delete_teacher(id):
    teacher = Teacher.query.get_or_404(id)
    db.session.delete(teacher)
    db.session.commit()
    return jsonify({'success': True})

# ===== SCHEDULE =====
@app.route('/api/schedule', methods=['GET'])
@login_required
def get_schedule():
    schedule = Schedule.query.filter_by(group='CS 13-25').all()
    return jsonify([{
        'id': s.id, 'day': s.day, 'time_start': s.time_start,
        'time_end': s.time_end, 'subject': s.subject,
        'teacher': s.teacher, 'room': s.room
    } for s in schedule])

@app.route('/api/schedule', methods=['POST'])
@login_required
def add_schedule():
    data = request.get_json()
    lesson = Schedule(
        day=data.get('day'), time_start=data.get('time_start'),
        time_end=data.get('time_end'), subject=data.get('subject'),
        teacher=data.get('teacher'), room=data.get('room'),
        group='CS 13-25'
    )
    db.session.add(lesson)
    db.session.commit()
    return jsonify({'success': True, 'id': lesson.id})

@app.route('/api/schedule/<int:id>', methods=['DELETE'])
@login_required
def delete_schedule(id):
    lesson = Schedule.query.get_or_404(id)
    db.session.delete(lesson)
    db.session.commit()
    return jsonify({'success': True})

# ===== HOMEWORK =====
@app.route('/api/homework', methods=['GET'])
@login_required
def get_homework():
    hw = Homework.query.filter_by(group='CS 13-25').order_by(Homework.created_at.desc()).all()
    return jsonify([{
        'id': h.id, 'subject': h.subject, 'title': h.title,
        'description': h.description, 'deadline': h.deadline, 'status': h.status
    } for h in hw])

@app.route('/api/homework', methods=['POST'])
@login_required
def add_homework():
    data = request.get_json()
    hw = Homework(
        subject=data.get('subject'), title=data.get('title'),
        description=data.get('description'), deadline=data.get('deadline'),
        status=data.get('status', 'В процессе'), group='CS 13-25'
    )
    db.session.add(hw)
    db.session.commit()
    return jsonify({'success': True, 'id': hw.id})

@app.route('/api/homework/<int:id>', methods=['PUT'])
@login_required
def update_homework(id):
    hw = Homework.query.get_or_404(id)
    data = request.get_json()
    hw.status = data.get('status', hw.status)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/homework/<int:id>', methods=['DELETE'])
@login_required
def delete_homework(id):
    hw = Homework.query.get_or_404(id)
    db.session.delete(hw)
    db.session.commit()
    return jsonify({'success': True})

# ===== EVENTS =====
@app.route('/api/events', methods=['GET'])
@login_required
def get_events():
    events = Event.query.filter_by(group='CS 13-25').all()
    return jsonify([{
        'id': e.id, 'title': e.title, 'type': e.type,
        'date': e.date, 'time': e.time, 'teacher': e.teacher,
        'room': e.room, 'description': e.description
    } for e in events])

@app.route('/api/events', methods=['POST'])
@login_required
def add_event():
    data = request.get_json()
    event = Event(
        title=data.get('title'), type=data.get('type'),
        date=data.get('date'), time=data.get('time'),
        teacher=data.get('teacher'), room=data.get('room'),
        description=data.get('description'), group='CS 13-25'
    )
    db.session.add(event)
    db.session.commit()
    return jsonify({'success': True, 'id': event.id})

@app.route('/api/events/<int:id>', methods=['DELETE'])
@login_required
def delete_event(id):
    event = Event.query.get_or_404(id)
    db.session.delete(event)
    db.session.commit()
    return jsonify({'success': True})

# ===== ATTENDANCE =====
@app.route('/api/attendance', methods=['POST'])
@login_required
def save_attendance():
    data = request.get_json()
    date = data.get('date', datetime.now().strftime('%Y-%m-%d'))
    for item in data.get('records', []):
        existing = Attendance.query.filter_by(
            student_id=item['student_id'], date=date
        ).first()
        if existing:
            existing.status = item['status']
        else:
            a = Attendance(
                student_id=item['student_id'],
                date=date, status=item['status']
            )
            db.session.add(a)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/attendance/<date>', methods=['GET'])
@login_required
def get_attendance(date):
    records = Attendance.query.filter_by(date=date).all()
    return jsonify([{
        'student_id': a.student_id, 'status': a.status
    } for a in records])

# ===== AI CHAT =====
@app.route('/ai-chat', methods=['POST'])
@login_required
def ai_chat():
    data = request.get_json()
    user_message = data.get('message', '').lower().strip()

    students = Student.query.all()
    teachers = Teacher.query.all()
    schedule_all = Schedule.query.filter_by(group='CS 13-25').all()
    homework = Homework.query.filter_by(group='CS 13-25').all()
    events = Event.query.filter_by(group='CS 13-25').all()

    days = ['понедельник','вторник','среда','четверг','пятница','суббота','воскресенье']
    today_ru = days[datetime.now().weekday()]

    # ===== БЕКБОЛОТ АГАЙ =====
    bekbolot_keywords = [
        'бекболот', 'зайрбеков', 'zairbekov', 'bekbolot',
        'кто такой бекболот', 'бекболот агай', 'кто агай'
    ]
    if any(w in user_message for w in bekbolot_keywords):
        reply = (
            "👨‍💻 Бекболот Заирбеков — Frontend Developer\n\n"
            "Коммерческий опыт разработки отказоустойчивых веб-приложений уровня Enterprise, E-commerce и Web3.\n"
            "Специализируется на проектировании архитектуры больших SPA/SSR-приложений на React и Next.js. "
            "Превращает бизнес-требования в чистый, типизированный и поддерживаемый код по принципам SOLID "
            "и методологии Feature-Sliced Design (FSD).\n\n"
            "🚀 Ключевые результаты:\n"
            "• Вывел Telegram Mini App TowerTon (Web3/TON) на 100 000+ активных пользователей\n"
            "• Снизил время загрузки страниц на 40% за счёт SSR/SSG, ленивой загрузки и code splitting\n"
            "• Сократил время онбординга новых инженеров на 50% за счёт миграции на Next.js 14/15 и архитектуру FSD\n"
            "• Разработал с нуля интранет-мессенджер на React + WebSockets с real-time чатами и уведомлениями\n"
            "• Запустил ERP/CRM-систему (BigBee) для автоматизации бизнес-процессов и логистики\n\n"
            "💡 Что умеет:\n"
            "✔️ Архитектура больших SPA/SSR-приложений (React, Next.js, FSD)\n"
            "✔️ Web3-интеграции: TON Connect SDK, Jetton-токены, смарт-контракты\n"
            "✔️ Real-time: WebSockets, оптимистичные обновления, синхронизация состояния\n"
            "✔️ Performance: Core Web Vitals, lazy loading, code splitting, кэширование (React Query)\n"
            "✔️ Лидерство: code review, менторинг, декомпозиция задач, CI/CD\n\n"
            "📌 Стек:\n"
            "JavaScript (ES6+), TypeScript, React, Next.js, Vue.js, Redux Toolkit, React Query, "
            "WebSockets, TON Connect SDK, FSD, Docker, GitHub Actions, Nginx, Sentry, Jest, SCSS, Tailwind CSS.\n\n"
            "🌐 Языки: Русский (C2), Английский (B2), Кыргызский (родной)\n"
            "📁 Портфолио: zairbekov.vercel.app\n"
            "💬 Telegram: @Bekbolot_Zairbekov"
        )
        return jsonify({'reply': reply})

    # ===== РАСПИСАНИЕ =====
    if any(w in user_message for w in ['расписание','урок','занятие','пара']):
        target_day = today_ru
        for d in days:
            if d in user_message:
                target_day = d
                break
        lessons = [s for s in schedule_all if s.day == target_day]
        if lessons:
            text = f"📅 Расписание на {target_day.capitalize()}:\n\n"
            for l in lessons:
                text += f"⏰ {l.time_start}-{l.time_end} — {l.subject}\n   👨‍🏫 {l.teacher} • {l.room}\n\n"
            reply = text.strip()
        else:
            reply = f"В {target_day} занятий нет. Отдыхай! 😊"

    elif any(w in user_message for w in ['домашн','задание','дз','что задали']):
        if homework:
            reply = "📝 Домашние задания CS 13-25:\n\n"
            for h in homework[:5]:
                reply += f"📌 {h.subject} — {h.title}\n⏰ Дедлайн: {h.deadline} • {h.status}\n\n"
        else:
            reply = "Домашних заданий пока нет! 🎉"

    elif any(w in user_message for w in ['экзамен','зачёт']):
        exams = [e for e in events if e.type == 'exam']
        if exams:
            reply = "📝 Ближайшие экзамены:\n\n"
            for e in sorted(exams, key=lambda x: x.date):
                reply += f"🔴 {e.title}\n📅 {e.date} в {e.time}\n🚪 {e.room} • 👨‍🏫 {e.teacher}\n\n"
            reply += "Готовься заранее! 💪"
        else:
            reply = "Экзаменов пока нет в календаре!"

    elif any(w in user_message for w in ['студент','одногруппник','сколько нас']):
        reply = f"👥 Группа CS 13-25\nВсего студентов: {len(students)}\n\n"
        for s in students[:5]:
            reply += f"• {s.name}\n"
        if len(students) > 5:
            reply += f"...и ещё {len(students)-5} студентов"

    elif any(w in user_message for w in ['преподаватель','учитель','препод']):
        reply = "👨‍🏫 Преподаватели:\n\n"
        for t in teachers:
            reply += f"• {t.name} — {t.subjects} ({t.room})\n"

    elif any(w in user_message for w in ['привет','салам','hello','hi']):
        reply = (
            f"Салам, {current_user.name.split()[0]}! 👋\n\n"
            "Я UniCore AI помощник.\n\n"
            "Спроси меня о:\n"
            "📅 Расписании\n"
            "📝 Домашних заданиях\n"
            "🔴 Экзаменах\n"
            "👥 Студентах\n"
            "👨‍🏫 Преподавателях\n"
            "👨‍💻 Бекболот агай"
        )

    else:
        reply = (
            "Салам! 🤖 Не понял вопрос.\n\n"
            "Попробуй спросить:\n"
            "• 'Расписание на среду'\n"
            "• 'Какие домашние задания?'\n"
            "• 'Когда экзамены?'\n"
            "• 'Сколько студентов?'\n"
            "• 'Кто такой Бекболот агай?'"
        )

    return jsonify({'reply': reply})

# ===== SOCKET.IO =====
@socketio.on('send_message')
def handle_message(data):
    msg = ChatMessage(
        user_name=current_user.name,
        text=data['text'],
        time=data['time']
    )
    db.session.add(msg)
    db.session.commit()
    emit('receive_message', {
        'user': current_user.name,
        'text': data['text'],
        'time': data['time'],
        'avatar': current_user.name[0].upper()
    }, broadcast=True)