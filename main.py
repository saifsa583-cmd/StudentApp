import flet as ft
from database import add_student, search_students, DB_NAME
import sqlite3
import os
import shutil
import zipfile
from excel_handler import import_from_excel, export_to_excel

def main(page: ft.Page):
    page.title = "نظام شؤون الطلاب الشامل"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 10
    page.window_width = 450
    page.window_height = 800

    selected_photo_path = [""]
    current_edit_id = [None]
    iraqi_months = ["تشرين الأول", "تشرين الثاني", "كانون الأول", "نصف السنة", "آذار", "نيسان"]
    evaluation_options = ["ضعيف", "متوسط", "جيد", "جيد جداً", "ممتاز"]

    # ==================== ( أدوات عامة ) ====================
    def show_snack(text, color="green"):
        page.snack_bar = ft.SnackBar(ft.Text(text, color="white"), bgcolor=color)
        page.snack_bar.open = True
        page.update()

    def on_dialog_result(e: ft.FilePickerResultEvent):
        if e.files and len(e.files) > 0:
            source_path = e.files[0].path
            filename = os.path.basename(source_path)
            dest_path = os.path.join("students_photos", filename)
            if not os.path.exists("students_photos"): os.makedirs("students_photos")
            shutil.copy(source_path, dest_path)
            selected_photo_path[0] = dest_path
            img_preview.src = dest_path
            img_preview.update()

    file_picker = ft.FilePicker(on_result=on_dialog_result)
    
    def on_excel_import(e: ft.FilePickerResultEvent):
        if e.files:
            success, msg = import_from_excel(e.files[0].path)
            show_snack(msg, "green" if success else "red")
            update_list(None)

    excel_picker = ft.FilePicker(on_result=on_excel_import)
    page.overlay.extend([file_picker, excel_picker])

    # ==================== ( التبويب الأول: شؤون الطلاب ) ====================
    img_preview = ft.Image(src="assets/default.png", width=100, height=100, border_radius=50, fit=ft.ImageFit.COVER)
    pick_image_btn = ft.ElevatedButton("صورة الطالب", icon=ft.icons.CAMERA_ALT, on_click=lambda _: file_picker.pick_files())

    name_field = ft.TextField(label="اسم الطالب *", text_align=ft.TextAlign.RIGHT)
    class_field = ft.TextField(label="الصف", text_align=ft.TextAlign.RIGHT)
    section_field = ft.TextField(label="الشعبة", text_align=ft.TextAlign.RIGHT)
    age_field = ft.TextField(label="العمر", keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.RIGHT)
    phone_field = ft.TextField(label="رقم هاتف ولي الأمر", keyboard_type=ft.KeyboardType.PHONE, text_align=ft.TextAlign.RIGHT)
    id_field = ft.TextField(label="رقم هوية الطالب", text_align=ft.TextAlign.RIGHT)
    rec_field = ft.TextField(label="رقم القيد", text_align=ft.TextAlign.RIGHT)

    student_list = ft.ListView(expand=True, spacing=5)

    def load_student_for_edit(student_data):
        current_edit_id[0] = student_data[0]
        name_field.value = student_data[1]
        class_field.value = student_data[2]
        section_field.value = student_data[3]
        age_field.value = student_data[4]
        phone_field.value = student_data[5]
        id_field.value = student_data[6]
        rec_field.value = student_data[7]
        selected_photo_path[0] = student_data[8]
        img_preview.src = student_data[8] if student_data[8] and os.path.exists(student_data[8]) else "assets/default.png"
        save_btn.text = "حفظ التعديلات"
        profile_dialog.open = False
        tabs_menu.selected_index = 0
        page.update()

    def delete_single_student(student_id):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM monthly_levels WHERE student_id=?", (student_id,))
        cursor.execute("DELETE FROM students WHERE id=?", (student_id,))
        conn.commit()
        conn.close()
        show_snack("تم حذف الطالب بنجاح!", "red")
        profile_dialog.open = False
        update_list(None)
        page.update()

    profile_dialog = ft.AlertDialog(title=ft.Text("ملف الطالب", text_align=ft.TextAlign.CENTER))
    
    def open_profile(student):
        img = student[8] if student[8] and os.path.exists(student[8]) else "assets/default.png"
        
        # تصميم أوضح لملف الطالب مع أزرار بارزة
        profile_content = ft.Column([
            ft.Image(src=img, width=120, height=120, border_radius=60, fit=ft.ImageFit.COVER),
            ft.Text(f"{student[1]}", weight=ft.FontWeight.BOLD, size=20),
            ft.Text(f"الصف: {student[2]} | الشعبة: {student[3]}"),
            ft.Text(f"الهاتف: {student[5]}"),
            ft.Divider(),
            ft.Row([
                # زر التعديل هنا واضح جداً
                ft.ElevatedButton("تعديل بيانات الطالب", icon=ft.icons.EDIT, on_click=lambda _: load_student_for_edit(student), expand=True),
            ]),
            ft.Row([
                ft.ElevatedButton("حذف نهائي", icon=ft.icons.DELETE, style=ft.ButtonStyle(bgcolor="red", color="white"), on_click=lambda _: delete_single_student(student[0]), expand=True)
            ])
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, tight=True)
        
        profile_dialog.content = ft.Container(content=profile_content, padding=10)
        profile_dialog.open = True
        page.update()

    page.dialog = profile_dialog

    def update_list(e):
        students = search_students(search_bar.value)
        student_list.controls.clear()
        for s in students:
            img = s[8] if s[8] and os.path.exists(s[8]) else "assets/default.png"
            student_list.controls.append(
                ft.Card(content=ft.ListTile(
                    leading=ft.Image(src=img, width=40, height=40, border_radius=20, fit=ft.ImageFit.COVER),
                    title=ft.Text(s[1], weight=ft.FontWeight.BOLD),
                    subtitle=ft.Text(f"{s[2]} - {s[3]}"),
                    trailing=ft.Icon(ft.icons.TOUCH_APP, color="grey"), # أيقونة تدل على إمكانية الضغط
                    on_click=lambda e, student=s: open_profile(student)
                ))
            )
        page.update()

    search_bar = ft.TextField(label="بحث أوتوماتيكي عن الطالب...", on_change=update_list, prefix_icon=ft.icons.SEARCH)

    def save_data(e):
        if not name_field.value:
            show_snack("يرجى إدخال اسم الطالب!", "red")
            return

        if current_edit_id[0] is None:
            add_student(name_field.value, class_field.value, section_field.value, age_field.value, phone_field.value, id_field.value, rec_field.value, selected_photo_path[0])
            show_snack("تم الحفظ بنجاح!")
        else:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute('''UPDATE students SET name=?, class_name=?, section=?, age=?, guardian_phone=?, student_id_number=?, record_number=?, photo_path=? WHERE id=?''', 
                           (name_field.value, class_field.value, section_field.value, age_field.value, phone_field.value, id_field.value, rec_field.value, selected_photo_path[0], current_edit_id[0]))
            conn.commit()
            conn.close()
            show_snack("تم تعديل البيانات بنجاح!")
            current_edit_id[0] = None
            save_btn.text = "حفظ بيانات الطالب"

        for field in [name_field, class_field, section_field, age_field, phone_field, id_field, rec_field]: field.value = ""
        img_preview.src = "assets/default.png"
        selected_photo_path[0] = ""
        update_list(None)

    save_btn = ft.ElevatedButton(text="حفظ بيانات الطالب", icon=ft.icons.SAVE, on_click=save_data, style=ft.ButtonStyle(bgcolor="blue", color="white"))

    tab_students = ft.Tab(text="شؤون الطلاب", icon=ft.icons.PEOPLE, content=ft.Column([
        ft.Row([img_preview, pick_image_btn], alignment=ft.MainAxisAlignment.CENTER),
        name_field, ft.Row([class_field, section_field]), ft.Row([age_field, phone_field]), ft.Row([id_field, rec_field]),
        ft.Row([save_btn], alignment=ft.MainAxisAlignment.CENTER), ft.Divider(), search_bar, student_list
    ], scroll=ft.ScrollMode.AUTO))

    # ==================== ( التبويب الثاني: مستويات الطلاب - التصميم الجدولي ) ====================
    level_class_filter = ft.TextField(label="الصف (للفلترة)", expand=True, on_change=lambda _: update_levels_list())
    level_section_filter = ft.TextField(label="الشعبة", expand=True, on_change=lambda _: update_levels_list())
    level_search = ft.TextField(label="بحث بالاسم...", on_change=lambda _: update_levels_list(), prefix_icon=ft.icons.SEARCH)
    
    # حاوية الجدول، استخدمنا التمرير الأفقي والعمودي لأن الجدول سيكون عريضاً
    levels_table_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)

    def save_all_student_levels(student_id, dropdowns_dict):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        for month, dropdown in dropdowns_dict.items():
            if dropdown.value: # إذا تم اختيار تقييم
                # تحقق إذا كان هناك تقييم سابق لهذا الشهر لتحديثه بدلاً من إضافته مرة أخرى
                cursor.execute("SELECT id FROM monthly_levels WHERE student_id=? AND month=?", (student_id, month))
                existing_record = cursor.fetchone()
                if existing_record:
                    cursor.execute("UPDATE monthly_levels SET level=? WHERE id=?", (dropdown.value, existing_record[0]))
                else:
                    cursor.execute("INSERT INTO monthly_levels (student_id, month, level) VALUES (?, ?, ?)", (student_id, month, dropdown.value))
        conn.commit()
        conn.close()
        show_snack("تم حفظ التقييمات للطالب بنجاح!")

    def update_levels_list():
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        query = "SELECT id, name FROM students WHERE name LIKE ? AND class_name LIKE ? AND section LIKE ?"
        cursor.execute(query, (f"%{level_search.value}%", f"%{level_class_filter.value}%", f"%{level_section_filter.value}%"))
        students = cursor.fetchall()
        
        levels_table_container.controls.clear()
        
        # إنشاء رأس الجدول (أسماء الأشهر)
        header_row = ft.Row([ft.Container(content=ft.Text("اسم الطالب", weight=ft.FontWeight.BOLD), width=150, alignment=ft.alignment.center)])
        for month in iraqi_months:
            header_row.controls.append(ft.Container(content=ft.Text(month, weight=ft.FontWeight.BOLD), width=100, alignment=ft.alignment.center))
        header_row.controls.append(ft.Container(content=ft.Text("إجراء", weight=ft.FontWeight.BOLD), width=80, alignment=ft.alignment.center))
        
        levels_table_container.controls.append(header_row)
        levels_table_container.controls.append(ft.Divider())

        # إنشاء صفوف الطلاب
        for s in students:
            student_id = s[0]
            # جلب التقييمات السابقة للطالب (إن وجدت) لوضعها كقيمة افتراضية
            cursor.execute("SELECT month, level FROM monthly_levels WHERE student_id=?", (student_id,))
            saved_levels = dict(cursor.fetchall())
            
            row = ft.Row([ft.Container(content=ft.Text(s[1], no_wrap=True), width=150)])
            dropdowns = {}
            
            for month in iraqi_months:
                dd = ft.Dropdown(
                    options=[ft.dropdown.Option(opt) for opt in evaluation_options],
                    width=100,
                    value=saved_levels.get(month, None), # وضع التقييم المحفوظ إذا وجد
                    hint_text="التقييم"
                )
                dropdowns[month] = dd
                row.controls.append(dd)
                
            # زر الحفظ الخاص بهذا الطالب (يأخذ قواميس الدرجات)
            save_row_btn = ft.IconButton(
                icon=ft.icons.SAVE, 
                icon_color="blue", 
                tooltip="حفظ تقييمات هذا الطالب",
                on_click=lambda e, sid=student_id, dds=dropdowns: save_all_student_levels(sid, dds)
            )
            row.controls.append(ft.Container(content=save_row_btn, width=80, alignment=ft.alignment.center))
            
            levels_table_container.controls.append(row)
            levels_table_container.controls.append(ft.Divider(height=1, color="transparent")) # مسافة بسيطة بين الصفوف

        conn.close()
        page.update()

    # وضع الجدول داخل حاوية تمرير أفقية لأن شاشة الهاتف ضيقة والأعمدة كثيرة
    horizontal_scroll_area = ft.Row([levels_table_container], scroll=ft.ScrollMode.AUTO, expand=True)

    tab_levels = ft.Tab(text="سجل الدرجات", icon=ft.icons.TABLE_CHART, content=ft.Column([
        ft.Row([level_class_filter, level_section_filter]),
        level_search,
        ft.Divider(),
        horizontal_scroll_area # عرض الجدول هنا
    ]))

    # ==================== ( التبويب الثالث: البيانات والنسخ الشامل ) ====================
    del_class_field = ft.TextField(label="اسم الصف", text_align=ft.TextAlign.RIGHT)
    del_section_field = ft.TextField(label="اسم الشعبة", text_align=ft.TextAlign.RIGHT)

    def confirm_delete_section(e):
        if not del_class_field.value or not del_section_field.value:
            show_snack("يرجى إدخال الصف والشعبة بشكل صحيح!", "red")
            return
            
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM students WHERE class_name=? AND section=?", (del_class_field.value, del_section_field.value))
        student_ids = cursor.fetchall()
        
        if not student_ids:
            show_snack("لم يتم العثور على طلاب في هذه الشعبة!", "red")
        else:
            cursor.execute("DELETE FROM monthly_levels WHERE student_id IN (SELECT id FROM students WHERE class_name=? AND section=?)", (del_class_field.value, del_section_field.value))
            cursor.execute("DELETE FROM students WHERE class_name=? AND section=?", (del_class_field.value, del_section_field.value))
            conn.commit()
            show_snack("تم حذف الشعبة وجميع تقييماتها بالكامل!", "red")
            
        conn.close()
        delete_section_dialog.open = False
        del_class_field.value = ""
        del_section_field.value = ""
        update_list(None)
        page.update()

    delete_section_dialog = ft.AlertDialog(
        title=ft.Text("تحذير: مسح شعبة بالكامل"),
        content=ft.Column([
            ft.Text("أدخل اسم الصف والشعبة ليتم مسح جميع طلابها وتقييماتهم نهائياً:"),
            del_class_field, del_section_field
        ], tight=True),
        actions=[
            ft.TextButton("إلغاء", on_click=lambda e: setattr(delete_section_dialog, 'open', False) or page.update()),
            ft.TextButton("تأكيد الحذف", on_click=confirm_delete_section, style=ft.ButtonStyle(color="red"))
        ]
    )
    page.overlay.append(delete_section_dialog)

    def do_export(e):
        success, msg = export_to_excel("Students_Export.xlsx")
        show_snack("تم التصدير بنجاح" if success else msg, "green" if success else "red")

    def do_backup(e):
        backup_filename = "StudentApp_Backup.zip"
        try:
            with zipfile.ZipFile(backup_filename, 'w') as zipf:
                zipf.write(DB_NAME)
                if os.path.exists("students_photos"):
                    for root, dirs, files in os.walk("students_photos"):
                        for file in files:
                            zipf.write(os.path.join(root, file))
            show_snack(f"تم إنشاء ({backup_filename}) شامل الصور والبيانات!", "blue")
        except Exception as ex:
            show_snack(f"حدث خطأ أثناء النسخ: {str(ex)}", "red")

    def do_restore(e):
        backup_filename = "StudentApp_Backup.zip"
        if os.path.exists(backup_filename):
            try:
                with zipfile.ZipFile(backup_filename, 'r') as zipf:
                    zipf.extractall(".")
                show_snack("تم استيراد البيانات والصور بالكامل بنجاح!", "green")
                update_list(None)
            except Exception as ex:
                show_snack(f"فشل الاستخراج: {str(ex)}", "red")
        else:
            show_snack(f"لم يتم العثور على ملف ({backup_filename})", "red")

    tab_settings = ft.Tab(text="البيانات", icon=ft.icons.SETTINGS, content=ft.Column([
        ft.Text("إدارة البيانات", size=20, weight=ft.FontWeight.BOLD),
        ft.Divider(),
        ft.ElevatedButton("استيراد من إكسل", icon=ft.icons.UPLOAD_FILE, on_click=lambda _: excel_picker.pick_files(allowed_extensions=["xlsx"])),
        ft.ElevatedButton("تصدير إلى إكسل", icon=ft.icons.DOWNLOAD, on_click=do_export),
        ft.Divider(),
        ft.ElevatedButton("تصدير شامل (بيانات + صور)", icon=ft.icons.ARCHIVE, on_click=do_backup, style=ft.ButtonStyle(bgcolor="blue", color="white")),
        ft.ElevatedButton("استيراد شامل (بيانات + صور)", icon=ft.icons.UNARCHIVE, on_click=do_restore, style=ft.ButtonStyle(bgcolor="green", color="white")),
        ft.Divider(),
        ft.Text("منطقة الخطر:", color="red", weight=ft.FontWeight.BOLD),
        ft.ElevatedButton("حذف شعبة بالكامل", icon=ft.icons.WARNING, style=ft.ButtonStyle(bgcolor="red", color="white"), on_click=lambda e: setattr(delete_section_dialog, 'open', True) or page.update())
    ], spacing=15, scroll=ft.ScrollMode.AUTO))

    # ==================== ( التجميع والتشغيل ) ====================
    tabs_menu = ft.Tabs(selected_index=0, expand=True, tabs=[tab_students, tab_levels, tab_settings])
    page.add(tabs_menu)
    update_list(None)
    update_levels_list()

ft.app(target=main)
