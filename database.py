import sqlite3
import os

DB_NAME = "students_data.db"
PHOTOS_DIR = "students_photos"

# تأكد من وجود مجلد الصور
if not os.path.exists(PHOTOS_DIR):
    os.makedirs(PHOTOS_DIR)

def connect():
    return sqlite3.connect(DB_NAME)

def create_tables():
    conn = connect()
    cursor = conn.cursor()
    
    # جدول الطلاب
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        class_name TEXT,
        section TEXT,
        age INTEGER,
        guardian_phone TEXT,
        student_id_number TEXT,
        record_number TEXT,
        photo_path TEXT
    )
    ''')
    
    # فهرس لتسريع البحث اللحظي عن الأسماء
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_student_name ON students(name)')

    # جدول مستويات الطلاب الشهري
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS monthly_levels (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        month TEXT,
        level TEXT,
        FOREIGN KEY(student_id) REFERENCES students(id)
    )
    ''')
    
    conn.commit()
    conn.close()

def add_student(name, class_name, section, age, phone, id_num, rec_num, photo_path):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO students (name, class_name, section, age, guardian_phone, student_id_number, record_number, photo_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (name, class_name, section, age, phone, id_num, rec_num, photo_path))
    conn.commit()
    conn.close()

def search_students(search_term=""):
    conn = connect()
    cursor = conn.cursor()
    # البحث بأي حرف يتم كتابته
    query = "SELECT * FROM students WHERE name LIKE ? ORDER BY name LIMIT 50"
    cursor.execute(query, (f'%{search_term}%',))
    results = cursor.fetchall()
    conn.close()
    return results

# إنشاء الجداول عند تشغيل الملف لأول مرة
create_tables()
