import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import sys
from datetime import datetime

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class ScheduleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Расписание занятий")
        self.root.geometry("900x650")
        
        try:
            icon_path = resource_path("icons8-spreadsheet-48.ico")
            self.root.iconbitmap(icon_path)
        except:
            try:
                icon_path = resource_path("icon.ico")
                self.root.iconbitmap(icon_path)
            except:
                pass
        
        self.root.configure(bg='#f0f8ff')
        self.setup_styles()
        
        main_frame = ttk.Frame(root, padding="15", style='Card.TFrame')
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        title_label = ttk.Label(main_frame, 
                               text="📚 Меню расписания занятий",
                               font=("Arial", 16, "bold"),
                               foreground='#2c3e50',
                               style='Title.TLabel')
        title_label.grid(row=0, column=0, columnspan=4, pady=(0, 25))
        
        input_frame = ttk.LabelFrame(main_frame, text="➕ Добавить занятие", 
                                   padding="15", style='Card.TLabelframe')
        input_frame.grid(row=1, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 15))
        
        ttk.Label(input_frame, text="Название:", 
                 style='Bold.TLabel').grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.name_entry = ttk.Entry(input_frame, width=30, font=('Arial', 10))
        self.name_entry.grid(row=0, column=1, padx=(0, 15))
        
        ttk.Label(input_frame, text="День недели:", 
                 style='Bold.TLabel').grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.day_var = tk.StringVar()
        days = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота"]
        self.day_combo = ttk.Combobox(input_frame, textvariable=self.day_var, 
                                     values=days, width=15, font=('Arial', 10))
        self.day_combo.grid(row=0, column=3, padx=(0, 10))
        
        ttk.Label(input_frame, text="Время начала:", 
                 style='Bold.TLabel').grid(row=1, column=0, sticky=tk.W, padx=(0, 5))
        self.start_time_entry = ttk.Entry(input_frame, width=10, font=('Arial', 10))
        self.start_time_entry.grid(row=1, column=1, padx=(0, 15))
        
        ttk.Label(input_frame, text="Время окончания:", 
                 style='Bold.TLabel').grid(row=1, column=2, sticky=tk.W, padx=(0, 5))
        self.end_time_entry = ttk.Entry(input_frame, width=10, font=('Arial', 10))
        self.end_time_entry.grid(row=1, column=3, padx=(0, 10))
        
        ttk.Label(input_frame, text="Аудитория:", 
                 style='Bold.TLabel').grid(row=2, column=0, sticky=tk.W, padx=(0, 5))
        self.room_entry = ttk.Entry(input_frame, width=15, font=('Arial', 10))
        self.room_entry.grid(row=2, column=1, padx=(0, 15))
        
        button_frame = ttk.Frame(input_frame, style='Card.TFrame')
        button_frame.grid(row=3, column=0, columnspan=4, pady=(15, 0))
        
        ttk.Button(button_frame, text="✅ Добавить", 
                  command=self.add_lesson, style='Accent.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="🔍 Проверить пересечения", 
                  command=self.check_conflicts, style='Secondary.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="💾 Сохранить", 
                  command=self.save_schedule, style='Secondary.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="📂 Загрузить", 
                  command=self.load_schedule, style='Secondary.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="🗑️ Очистить", 
                  command=self.clear_entries, style='Danger.TButton').pack(side=tk.LEFT)
        
        table_frame = ttk.LabelFrame(main_frame, text="📅 Расписание занятий", 
                                   padding="15", style='Card.TLabelframe')
        table_frame.grid(row=2, column=0, columnspan=4, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(15, 0))
        
        columns = ("Название", "День", "Время начала", "Время окончания", "Аудитория")
        self.schedule_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.schedule_tree.heading(col, text=col, anchor=tk.CENTER)
            self.schedule_tree.column(col, width=150, anchor=tk.CENTER)
        
        style = ttk.Style()
        style.configure("Treeview", 
                       background="#ffffff",
                       foreground="#2c3e50",
                       rowheight=25,
                       fieldbackground="#ffffff",
                       font=('Arial', 9))
        
        style.configure("Treeview.Heading",
                      font=('Arial', 10, 'bold'),
                      background='#3498db',
                      foreground='white')
        
        style.map('Treeview.Heading',
                 background=[('active', '#2980b9')])
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.schedule_tree.yview)
        self.schedule_tree.configure(yscrollcommand=scrollbar.set)
        
        self.schedule_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        self.create_context_menu()
        
        self.schedule_data = []
        
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        
        self.name_entry.focus()
    
    def create_context_menu(self):
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Удалить занятие", command=self.delete_selected_lesson)
        self.context_menu.add_command(label="Редактировать занятие", command=self.edit_selected_lesson)
        self.schedule_tree.bind("<Button-3>", self.show_context_menu)
    
    def show_context_menu(self, event):
        item = self.schedule_tree.identify_row(event.y)
        if item:
            self.schedule_tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)
    
    def delete_selected_lesson(self):
        selected_item = self.schedule_tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "❌ Выберите занятие для удаления!")
            return
        
        if messagebox.askyesno("Подтверждение", "🗑️ Вы уверены, что хотите удалить выбранное занятие?"):
            for item in selected_item:
                index = self.schedule_tree.index(item)
                if 0 <= index < len(self.schedule_data):
                    self.schedule_data.pop(index)
                self.schedule_tree.delete(item)
            
            self.refresh_table_display()
            messagebox.showinfo("Успех", "✅ Занятие удалено!")
    
    def edit_selected_lesson(self):
        selected_item = self.schedule_tree.selection()
        if not selected_item or len(selected_item) > 1:
            messagebox.showwarning("Предупреждение", "❌ Выберите одно занятие для редактирования!")
            return
        
        item = selected_item[0]
        values = self.schedule_tree.item(item, 'values')
        index = self.schedule_tree.index(item)
        
        self.clear_entries()
        self.name_entry.insert(0, values[0])
        self.day_var.set(values[1])
        self.start_time_entry.insert(0, values[2])
        self.end_time_entry.insert(0, values[3])
        self.room_entry.insert(0, values[4])
        
        self.schedule_tree.delete(item)
        if 0 <= index < len(self.schedule_data):
            self.schedule_data.pop(index)
        
        messagebox.showinfo("Редактирование", "✏️ Отредактируйте данные и нажмите 'Добавить'")
    
    def refresh_table_display(self):
        for item in self.schedule_tree.get_children():
            self.schedule_tree.delete(item)
        
        for i, lesson_data in enumerate(self.schedule_data):
            tags = ('evenrow',) if i % 2 == 0 else ('oddrow',)
            self.schedule_tree.insert("", tk.END, values=lesson_data, tags=tags)
    
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Card.TFrame', background='#ffffff', relief='solid', borderwidth=1)
        style.configure('Card.TLabelframe', background='#ffffff', relief='solid', borderwidth=1)
        style.configure('Card.TLabelframe.Label', background='#ffffff', font=('Arial', 10, 'bold'))
        
        style.configure('Title.TLabel', background='#ffffff')
        style.configure('Bold.TLabel', background='#ffffff', font=('Arial', 9, 'bold'))
        
        style.configure('Accent.TButton', 
                       background='#27ae60', 
                       foreground='white',
                       font=('Arial', 9, 'bold'),
                       padding=(10, 5))
        
        style.configure('Secondary.TButton', 
                       background='#3498db', 
                       foreground='white',
                       font=('Arial', 9),
                       padding=(8, 5))
        
        style.configure('Danger.TButton', 
                       background='#e74c3c', 
                       foreground='white',
                       font=('Arial', 9),
                       padding=(8, 5))
        
        style.map('Accent.TButton',
                 background=[('active', '#219653')])
        
        style.map('Secondary.TButton',
                 background=[('active', '#2980b9')])
        
        style.map('Danger.TButton',
                 background=[('active', '#c0392b')])
    
    def add_lesson(self):
        name = self.name_entry.get().strip()
        day = self.day_var.get().strip()
        start_time = self.start_time_entry.get().strip()
        end_time = self.end_time_entry.get().strip()
        room = self.room_entry.get().strip()
        
        if not name or not day or not start_time or not end_time or not room:
            messagebox.showerror("Ошибка", "❌ Все поля должны быть заполнены!")
            return
        
        if not self.is_valid_time(start_time) or not self.is_valid_time(end_time):
            messagebox.showerror("Ошибка", "❌ Неверный формат времени!\nИспользуйте формат ЧЧ:ММ")
            return
        
        lesson_data = (name, day, start_time, end_time, room)
        self.schedule_data.append(lesson_data)
        
        tags = ('evenrow',) if len(self.schedule_tree.get_children()) % 2 == 0 else ('oddrow',)
        self.schedule_tree.insert("", tk.END, values=lesson_data, tags=tags)
        
        self.schedule_tree.tag_configure('evenrow', background='#f8f9fa')
        self.schedule_tree.tag_configure('oddrow', background='#ffffff')
        
        self.clear_entries()
        
        messagebox.showinfo("Успех", "✅ Занятие добавлено в расписание!")
    
    def is_valid_time(self, time_str):
        try:
            if ':' in time_str:
                hours, minutes = time_str.split(':')
                return 0 <= int(hours) <= 23 and 0 <= int(minutes) <= 59
            return False
        except:
            return False
    
    def check_conflicts(self):
        if not self.schedule_data:
            messagebox.showinfo("Проверка", "📝 Расписание пусто!")
            return
        
        conflicts = []
        
        for i in range(len(self.schedule_data)):
            for j in range(i + 1, len(self.schedule_data)):
                lesson1 = self.schedule_data[i]
                lesson2 = self.schedule_data[j]
                
                if lesson1[1] == lesson2[1] and lesson1[4] == lesson2[4]:
                    conflicts.append(f"⚡ Конфликт: {lesson1[0]} и {lesson2[0]} в {lesson1[1]}, аудитория {lesson1[4]}")
        
        if conflicts:
            conflict_text = "\n\n".join(conflicts)
            messagebox.showwarning("Обнаружены пересечения", 
                                 f"🚨 Найдены пересечения:\n\n{conflict_text}")
        else:
            messagebox.showinfo("Проверка завершена", "✅ Пересечений не обнаружено!")
    
    def save_schedule(self):
        if not self.schedule_data:
            messagebox.showerror("Ошибка", "❌ Нет данных для сохранения!")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Сохранить расписание как..."
        )
        
        if not file_path:
            return
        
        try:
            schedule_to_save = {
                "metadata": {
                    "saved_at": datetime.now().isoformat(),
                    "total_lessons": len(self.schedule_data),
                    "version": "1.0"
                },
                "schedule": [
                    {
                        "name": lesson[0],
                        "day": lesson[1],
                        "start_time": lesson[2],
                        "end_time": lesson[3],
                        "room": lesson[4]
                    }
                    for lesson in self.schedule_data
                ]
            }
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(schedule_to_save, f, ensure_ascii=False, indent=2)
            
            messagebox.showinfo("Успех", f"💾 Расписание сохранено!\n\nФайл: {os.path.basename(file_path)}\nЗанятий: {len(self.schedule_data)}")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"❌ Не удалось сохранить файл:\n{str(e)}")
    
    def load_schedule(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Выберите файл расписания"
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if "schedule" not in data:
                messagebox.showerror("Ошибка", "❌ Неверный формат файла расписания!")
                return
            
            self.schedule_data.clear()
            for item in self.schedule_tree.get_children():
                self.schedule_tree.delete(item)
            
            for lesson in data["schedule"]:
                lesson_data = (
                    lesson.get("name", ""),
                    lesson.get("day", ""),
                    lesson.get("start_time", ""),
                    lesson.get("end_time", ""),
                    lesson.get("room", "")
                )
                self.schedule_data.append(lesson_data)
            
            self.refresh_table_display()
            
            metadata = data.get("metadata", {})
            total_lessons = len(self.schedule_data)
            saved_at = metadata.get("saved_at", "неизвестно")
            
            messagebox.showinfo("Успех", 
                              f"📂 Расписание загружено!\n\n"
                              f"Файл: {os.path.basename(file_path)}\n"
                              f"Занятий: {total_lessons}\n"
                              f"Сохранено: {saved_at[:10]}")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"❌ Не удалось загрузить файл:\n{str(e)}")
    
    def clear_entries(self):
        self.name_entry.delete(0, tk.END)
        self.day_combo.set('')
        self.start_time_entry.delete(0, tk.END)
        self.end_time_entry.delete(0, tk.END)
        self.room_entry.delete(0, tk.END)
        self.name_entry.focus()

def main():
    root = tk.Tk()
    app = ScheduleApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()