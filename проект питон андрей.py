import tkinter as tk
from tkinter import ttk, messagebox, filedialog

class ScheduleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Расписание занятий")
        self.root.geometry("900x650")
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
        