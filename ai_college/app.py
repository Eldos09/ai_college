from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_socketio import SocketIO
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'unicore_secret_2025')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URI', 'sqlite:///college.db')
app.config['REMEMBER_COOKIE_DURATION'] = 2592000
app.config['SESSION_PERMANENT'] = True

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
socketio = SocketIO(app, cors_allowed_origins="*")

from routes import *

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Заполняем начальными данными если БД пустая
        from models import Student, Teacher, Schedule, Event
        if Student.query.count() == 0:
            students = [
                Student(name='Абдукаюмов Абубакир', email='abubakir@su.edu.kg', phone='+996 700 100 001', address='Бишкек, ул. Манаса 45', birth='2008', citizen='Кыргызстан'),
                Student(name='Абдылдаев Атай', email='vaauukajf@gmail.com', phone='+996 700 323 845', address='Бишкек, Джал', birth='04.06.2010', citizen='Кыргызстан'),
                Student(name='Абсаламов Марсел', email='absalamov.marsel@mail.ru', phone='+996 703 666 909', address='Бишкек, Филармония', birth='10.09.2009', citizen='Кыргызстан'),
                Student(name='Азаматов Рамазан', email='ramazan@su.edu.kg', phone='+996 700 100 004', address='Бишкек, ул. Юнусалиева 5', birth='2009', citizen='Кыргызстан'),
                Student(name='Акбаралиев Маруф', email='marufakbaraliev21@gmail.com', phone='+996 500 725 263', address='Бишкек, Рухий Мурас', birth='31.01.2009', citizen='Кыргызстан'),
                Student(name='Анарбеков Акылбек', email='aanarbekov888@gmail.com', phone='+996 703 014 242', address='Бишкек, Кок-Джар', birth='06.05.2009', citizen='Кыргызстан'),
                Student(name='Асанбекова Үмүтай', email='umutajasanbekova@gmail.com', phone='+996 501 100 220', address='Бишкек, аэрофлот 97', birth='20.02.2010', citizen='Кыргызстан', status='Отчисление'),
                Student(name='Бейшенбеков Эмир', email='kntbkvch2705@gmail.com', phone='+996 995 998 050', address='Бишкек, Исакеева 18/1', birth='27.05.2009', citizen='Кыргызстан'),
                Student(name='Джолдасбеков Нурсултан', email='nursultan@su.edu.kg', phone='+996 700 100 009', address='Кант, ул. Центральная 2', birth='2009', citizen='Кыргызстан'),
                Student(name='Ишенбеков Эльдар', email='eldar@su.edu.kg', phone='+996 700 100 010', address='Бишкек, ул. Ахунбаева 77', birth='2009', citizen='Кыргызстан'),
                Student(name='Каныбеков Барсбек', email='barsbek@su.edu.kg', phone='+996 700 100 011', address='Бишкек, ул. Горького 15', birth='2009', citizen='Кыргызстан'),
                Student(name='Каниетов Элдар', email='eldarkanietov@gmail.com', phone='+996 997 998 063', address='Бишкек, Кырман 101/3', birth='21.07.2009', citizen='Кыргызстан'),
                Student(name='Койлубаев Билал', email='denlove.32.09@gmail.com', phone='+996 509 776 644', address='Бишкек, Красный строитель 32', birth='2010', citizen='Кыргызстан'),
                Student(name='Кулмамбетов Нурдин', email='nurdin@su.edu.kg', phone='+996 700 100 013', address='Бишкек, ул. Фрунзе 88', birth='2009', citizen='Кыргызстан'),
                Student(name='Орозбаев Оомат', email='oomat@su.edu.kg', phone='+996 700 100 014', address='Бишкек, ул. Московская 22', birth='2009', citizen='Кыргызстан'),
                Student(name='Сапаркулова Айназик', email='ainazik@su.edu.kg', phone='+996 700 100 015', address='Бишкек, ул. Панфилова 55', birth='2009', citizen='Кыргызстан'),
                Student(name='Шукурбекова Сезим', email='sezim@su.edu.kg', phone='+996 500 271 313', address='Бишкек, Ак Ордо 2', birth='12.06.2009', citizen='Кыргызстан'),
                Student(name='Турусбеков Элдос', email='eldos@su.edu.kg', phone='+996 700 100 017', address='Бишкек, ул. Салымбекова 1', birth='2009', citizen='Кыргызстан'),
            ]
            db.session.add_all(students)

        if Teacher.query.count() == 0:
            teachers = [
                Teacher(name='Мазекова Н.Ж.', subjects='Кыргыз тили, Адабият', room='302', email='mazekova@su.edu.kg', phone='+996 700 200 001', birth='1978', experience='15 лет'),
                Teacher(name='Тологон к М.', subjects='История, ЧиО', room='102', email='tologon@su.edu.kg', phone='+996 700 200 002', birth='1980', experience='12 лет'),
                Teacher(name='Заирбеков Б.', subjects='Веб-разработка', room='102', email='zairbekov@su.edu.kg', phone='+996 700 200 003', birth='2005', experience='2 года', status='Отпуск'),
                Teacher(name='Моне Р.', subjects='English', room='101', email='mone@su.edu.kg', phone='+996 700 200 004', birth='2002', experience='3 года'),
                Teacher(name='Макешова А.Д.', subjects='Химия, Биология', room='102', email='makeshova@su.edu.kg', phone='+996 700 200 005', birth='1979', experience='14 лет'),
                Teacher(name='Келдибеков Э.', subjects='ДПМ, Физкультура', room='302', email='keldib@su.edu.kg', phone='+996 700 200 006', birth='1983', experience='9 лет'),
                Teacher(name='Кошуев А.Ж.', subjects='Физика, Астрономия, Математика', room='202', email='koshuev@su.edu.kg', phone='+996 700 200 007', birth='1977', experience='16 лет'),
                Teacher(name='Бактыбаевна А.', subjects='Алгебра, Геометрия', room='102', email='baktybay@su.edu.kg', phone='+996 700 200 008', birth='1981', experience='11 лет'),
            ]
            db.session.add_all(teachers)

        if Schedule.query.count() == 0:
            lessons = [
                Schedule(day='понедельник', time_start='09:00', time_end='10:20', subject='История', teacher='Тологон к М.', room='Каб. 102'),
                Schedule(day='понедельник', time_start='10:30', time_end='11:50', subject='ЧиО', teacher='Тологон к М.', room='Каб. 102'),
                Schedule(day='понедельник', time_start='12:00', time_end='13:20', subject='Веб-разработка', teacher='Заирбеков Б.', room='Чит.зал'),
                Schedule(day='понедельник', time_start='14:00', time_end='15:20', subject='Математика для вычислений', teacher='Кошуев А.Ж.', room='Каб. 202'),
                Schedule(day='понедельник', time_start='15:30', time_end='16:50', subject='Кыргыз тили', teacher='Мазекова Н.Ж.', room='Каб. 302'),
                Schedule(day='вторник', time_start='09:00', time_end='10:20', subject='Адабият', teacher='Мазекова Н.Ж.', room='Каб. 302'),
                Schedule(day='вторник', time_start='10:30', time_end='11:50', subject='Алгебра', teacher='Бактыбаевна А.', room='Каб. 102'),
                Schedule(day='вторник', time_start='12:00', time_end='13:20', subject='Проектная работа', teacher='-', room='-'),
                Schedule(day='вторник', time_start='14:00', time_end='15:20', subject='English', teacher='Моне Р.', room='Каб. 101'),
                Schedule(day='среда', time_start='09:00', time_end='10:20', subject='Химия', teacher='Макешова А.Д.', room='Каб. 102'),
                Schedule(day='среда', time_start='10:30', time_end='11:50', subject='Биология', teacher='Макешова А.Д.', room='Каб. 102'),
                Schedule(day='среда', time_start='12:00', time_end='13:20', subject='Веб-разработка', teacher='Заирбеков Б.', room='Каб. 102'),
                Schedule(day='среда', time_start='14:30', time_end='15:20', subject='Геометрия', teacher='Бактыбаевна А.', room='Каб. 102'),
                Schedule(day='среда', time_start='15:30', time_end='16:50', subject='English', teacher='Моне Р.', room='Каб. 101'),
                Schedule(day='четверг', time_start='09:00', time_end='10:20', subject='ДПМ', teacher='Келдибеков Э.', room='Каб. 302'),
                Schedule(day='четверг', time_start='10:30', time_end='11:50', subject='Веб-разработка', teacher='Заирбеков Б.', room='Каб. 102'),
                Schedule(day='четверг', time_start='12:00', time_end='13:20', subject='English', teacher='Моне Р.', room='Каб. 101'),
                Schedule(day='четверг', time_start='14:00', time_end='15:20', subject='Физкультура', teacher='Келдибеков Э.', room='Каб. 302'),
                Schedule(day='пятница', time_start='09:00', time_end='10:20', subject='Проектная работа', teacher='-', room='-'),
                Schedule(day='пятница', time_start='10:30', time_end='11:50', subject='Астрономия', teacher='Кошуев А.Ж.', room='Каб. 102'),
                Schedule(day='пятница', time_start='12:00', time_end='13:20', subject='Физика', teacher='Кошуев А.Ж.', room='Каб. 102'),
                Schedule(day='пятница', time_start='14:00', time_end='15:20', subject='English', teacher='Моне Р.', room='Каб. 101'),
                Schedule(day='пятница', time_start='15:30', time_end='16:50', subject='English', teacher='Моне Р.', room='Каб. 101'),
            ]
            db.session.add_all(lessons)

        if Event.query.count() == 0:
            events_data = [
                Event(title='Экзамен по Алгебре', type='exam', date='2025-05-20', time='09:00', teacher='Бактыбаевна А.', room='Каб. 102', description='Итоговый экзамен по Алгебре. Материалы: темы 1-12.'),
                Event(title='День открытых дверей', type='event', date='2025-05-22', time='14:00', teacher='Администрация', room='Актовый зал', description='Ежегодный день открытых дверей Salymbekov University.'),
                Event(title='Экзамен по English', type='exam', date='2025-05-25', time='10:00', teacher='Моне Р.', room='Каб. 101', description='Итоговый экзамен по английскому языку.'),
                Event(title='Олимпиада по программированию', type='event', date='2025-05-28', time='09:00', teacher='Заирбеков Б.', room='Лаб. 1', description='Олимпиада по программированию на Python.'),
                Event(title='Экзамен по Физике', type='exam', date='2025-06-02', time='09:00', teacher='Кошуев А.Ж.', room='Каб. 202', description='Итоговый экзамен по физике.'),
                Event(title='Экзамен по Химии', type='exam', date='2025-06-05', time='11:00', teacher='Макешова А.Д.', room='Лаб. 2', description='Итоговый экзамен по химии.'),
                Event(title='Спортивный турнир', type='event', date='2025-05-30', time='10:00', teacher='Келдибеков Э.', room='Спортивный зал', description='Межгрупповой спортивный турнир.'),
                Event(title='Выпускной вечер 4-го курса', type='event', date='2025-06-10', time='18:00', teacher='Администрация', room='Актовый зал', description='Торжественная церемония вручения дипломов.'),
            ]
            db.session.add_all(events_data)

        db.session.commit()
    socketio.run(app, debug=True)