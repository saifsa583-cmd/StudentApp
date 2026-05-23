import pandas as pd
import sqlite3
from database import DB_NAME

def export_to_excel(output_path):
    try:
        conn = sqlite3.connect(DB_NAME)
        # قراءة البيانات من الجداول
        df_students = pd.read_sql_query("SELECT * FROM students", conn)
        df_levels = pd.read_sql_query("SELECT * FROM monthly_levels", conn)
        
        # تصدير إلى ملف إكسل بصفحات متعددة
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            df_students.to_excel(writer, sheet_name="بيانات الطلاب", index=False)
            df_levels.to_excel(writer, sheet_name="مستويات الطلاب", index=False)
        
        conn.close()
        return True, "تم التصدير بنجاح"
    except Exception as e:
        return False, str(e)

def import_from_excel(input_path):
    try:
        conn = sqlite3.connect(DB_NAME)
        
        # قراءة الإكسل ودمجه مع قاعدة البيانات
        df_students = pd.read_excel(input_path, sheet_name="بيانات الطلاب")
        df_students.to_sql('students', conn, if_exists='append', index=False)
        
        try:
            df_levels = pd.read_excel(input_path, sheet_name="مستويات الطلاب")
            df_levels.to_sql('monthly_levels', conn, if_exists='append', index=False)
        except:
            pass # في حال لم تكن صفحة المستويات موجودة
            
        conn.close()
        return True, "تم الاستيراد بنجاح"
    except Exception as e:
        return False, str(e)
