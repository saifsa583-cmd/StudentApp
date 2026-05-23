import sqlite3
import openpyxl
from database import DB_NAME

def export_to_excel(output_path):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        wb = openpyxl.Workbook()
        
        # --- صفحة بيانات الطلاب ---
        ws1 = wb.active
        ws1.title = "بيانات الطلاب"
        # كتابة العناوين
        ws1.append(["id", "name", "class_name", "section", "age", "guardian_phone", "student_id_number", "record_number", "photo_path"])
        
        # جلب البيانات من قاعدة البيانات
        cursor.execute("SELECT id, name, class_name, section, age, guardian_phone, student_id_number, record_number, photo_path FROM students")
        for row in cursor.fetchall():
            ws1.append(row)
            
        # --- صفحة مستويات الطلاب ---
        ws2 = wb.create_sheet(title="مستويات الطلاب")
        ws2.append(["id", "student_id", "month", "level"])
        
        cursor.execute("SELECT id, student_id, month, level FROM monthly_levels")
        for row in cursor.fetchall():
            ws2.append(row)
            
        wb.save(output_path)
        conn.close()
        return True, "تم التصدير بنجاح"
    except Exception as e:
        return False, f"خطأ في التصدير: {str(e)}"

def import_from_excel(input_path):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        wb = openpyxl.load_workbook(input_path)
        
        # استيراد بيانات الطلاب
        if "بيانات الطلاب" in wb.sheetnames:
            ws1 = wb["بيانات الطلاب"]
            # تخطي الصف الأول (العناوين) وقراءة البيانات
            for row in ws1.iter_rows(min_row=2, values_only=True):
                if row[1]: # إذا كان اسم الطالب موجوداً
                    cursor.execute('''INSERT OR IGNORE INTO students 
                                   (id, name, class_name, section, age, guardian_phone, student_id_number, record_number, photo_path) 
                                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''', row)
        
        # استيراد مستويات الطلاب
        if "مستويات الطلاب" in wb.sheetnames:
            ws2 = wb["مستويات الطلاب"]
            for row in ws2.iter_rows(min_row=2, values_only=True):
                if row[1]: # إذا كان معرف الطالب موجوداً
                    cursor.execute('''INSERT OR IGNORE INTO monthly_levels 
                                   (id, student_id, month, level) 
                                   VALUES (?, ?, ?, ?)''', row)
        
        conn.commit()
        conn.close()
        return True, "تم الاستيراد بنجاح"
    except Exception as e:
        return False, f"خطأ في الاستيراد: {str(e)}"
