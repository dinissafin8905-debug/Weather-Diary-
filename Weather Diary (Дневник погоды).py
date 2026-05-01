
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

class WeatherApp:
    def __init__(self, r):
        self.r = r
        self.r.title("Weather Diary")
        self.r.geometry("700x500")
        
        self.d = []  # список записей
        
        self.load_data()
        self.create_widgets()
        self.update_list()
    
    def create_widgets(self):
        # рамка для ввода
        f = ttk.LabelFrame(self.r, text="Новая запись", padding=10)
        f.pack(fill="x", padx=10, pady=5)
        
        # поля ввода
        ttk.Label(f, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky="w")
        self.e_date = ttk.Entry(f, width=15)
        self.e_date.grid(row=0, column=1, padx=5)
        
        ttk.Label(f, text="Температура (°C):").grid(row=0, column=2, sticky="w", padx=(10,0))
        self.e_temp = ttk.Entry(f, width=10)
        self.e_temp.grid(row=0, column=3, padx=5)
        
        ttk.Label(f, text="Описание:").grid(row=1, column=0, sticky="w", pady=5)
        self.e_desc = ttk.Entry(f, width=30)
        self.e_desc.grid(row=1, column=1, columnspan=3, padx=5, pady=5, sticky="w")
        
        ttk.Label(f, text="Осадки:").grid(row=2, column=0, sticky="w")
        self.v_rain = tk.StringVar(value="нет")
        ttk.Radiobutton(f, text="Да", variable=self.v_rain, value="да").grid(row=2, column=1)
        ttk.Radiobutton(f, text="Нет", variable=self.v_rain, value="нет").grid(row=2, column=2)
        
        # кнопка добавить
        ttk.Button(f, text="Добавить запись", command=self.add_record).grid(row=3, column=0, columnspan=4, pady=10)
        
        # рамка для фильтров
        f2 = ttk.LabelFrame(self.r, text="Фильтры", padding=10)
        f2.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(f2, text="Фильтр по дате:").grid(row=0, column=0)
        self.f_date = ttk.Entry(f2, width=12)
        self.f_date.grid(row=0, column=1, padx=5)
        
        ttk.Label(f2, text="Температура выше:").grid(row=0, column=2, padx=(10,0))
        self.f_temp = ttk.Entry(f2, width=8)
        self.f_temp.grid(row=0, column=3, padx=5)
        
        ttk.Button(f2, text="Применить фильтр", command=self.apply_filter).grid(row=0, column=4, padx=10)
        ttk.Button(f2, text="Сбросить фильтр", command=self.reset_filter).grid(row=0, column=5)
        
        # таблица для записей
        self.tree = ttk.Treeview(self.r, columns=("date", "temp", "desc", "rain"), show="headings", height=12)
        self.tree.heading("date", text="Дата")
        self.tree.heading("temp", text="Температура")
        self.tree.heading("desc", text="Описание")
        self.tree.heading("rain", text="Осадки")
        self.tree.column("date", width=100)
        self.tree.column("temp", width=80)
        self.tree.column("desc", width=250)
        self.tree.column("rain", width=80)
        
        scroll = ttk.Scrollbar(self.r, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(10,0), pady=10)
        scroll.pack(side="left", fill="y", pady=10)
        
        # кнопки сохранения/загрузки
        b_frame = ttk.Frame(self.r)
        b_frame.pack(pady=10)
        ttk.Button(b_frame, text="Сохранить в JSON", command=self.save_json).pack(side="left", padx=5)
        ttk.Button(b_frame, text="Загрузить из JSON", command=self.load_json).pack(side="left", padx=5)
    
    def add_record(self):
        # получаем данные
        d = self.e_date.get().strip()
        t = self.e_temp.get().strip()
        desc = self.e_desc.get().strip()
        r = self.v_rain.get()
        
        # проверки
        if not d or not t or not desc:
            messagebox.showerror("Ошибка", "Заполните все поля!")
            return
        
        # проверка даты
        try:
            datetime.strptime(d, "%Y-%m-%d")
        except:
            messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ГГГГ-ММ-ДД")
            return
        
        # проверка температуры
        try:
            tt = float(t)
        except:
            messagebox.showerror("Ошибка", "Температура должна быть числом!")
            return
        
        # добавляем запись
        self.d.append({
            "date": d,
            "temp": tt,
            "desc": desc,
            "rain": r
        })
        
        # очищаем поля
        self.e_date.delete(0, tk.END)
        self.e_temp.delete(0, tk.END)
        self.e_desc.delete(0, tk.END)
        self.v_rain.set("нет")
        
        self.update_list()
        messagebox.showinfo("Успех", "Запись добавлена!")
    
    def update_list(self, f_list=None):
        # очищаем таблицу
        for i in self.tree.get_children():
            self.tree.delete(i)
        
        # показываем все записи или отфильтрованные
        show = f_list if f_list is not None else self.d
        
        for rec in show:
            self.tree.insert("", tk.END, values=(rec["date"], rec["temp"], rec["desc"], rec["rain"]))
    
    def apply_filter(self):
        f_date = self.f_date.get().strip()
        f_temp = self.f_temp.get().strip()
        
        res = self.d.copy()
        
        # фильтр по дате
        if f_date:
            try:
                datetime.strptime(f_date, "%Y-%m-%d")
                res = [x for x in res if x["date"] == f_date]
            except:
                messagebox.showerror("Ошибка", "Неверный формат даты фильтра!")
                return
        
        # фильтр по температуре выше
        if f_temp:
            try:
                tt = float(f_temp)
                res = [x for x in res if x["temp"] > tt]
            except:
                messagebox.showerror("Ошибка", "Температура фильтра должна быть числом!")
                return
        
        self.update_list(res)
    
    def reset_filter(self):
        self.f_date.delete(0, tk.END)
        self.f_temp.delete(0, tk.END)
        self.update_list()
    
    def save_json(self):
        try:
            with open("weather.json", "w", encoding="utf-8") as f:
                json.dump(self.d, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Успех", "Данные сохранены в weather.json")
        except:
            messagebox.showerror("Ошибка", "Не удалось сохранить файл!")
    
    def load_json(self):
        if not os.path.exists("weather.json"):
            messagebox.showerror("Ошибка", "Файл weather.json не найден!")
            return
        
        try:
            with open("weather.json", "r", encoding="utf-8") as f:
                self.d = json.load(f)
            self.update_list()
            messagebox.showinfo("Успех", "Данные загружены из weather.json")
        except:
            messagebox.showerror("Ошибка", "Ошибка при загрузке файла!")
    
    def load_data(self):
        if os.path.exists("weather.json"):
            try:
                with open("weather.json", "r", encoding="utf-8") as f:
                    self.d = json.load(f)
            except:
                self.d = []

if __name__ == "__main__":
    r = tk.Tk()
    app = WeatherApp(r)
    r.mainloop()
