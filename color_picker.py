# Color Picker by Sergey Skvortsov
# Licensed under GNU GPL v3
import tkinter as tk
from tkinter import messagebox
import pyperclip
from PIL import ImageGrab
import time

class ColorPicker:
    def __init__(self, master):
        self.master = master
        master.title("Color Picker by Sergey Skvortsov")
        master.geometry("320x250")
        master.resizable(False, False)
        master.attributes('-topmost', True)
        
        self.current_color = "#FFFFFF"
        self.capture_window = None
        
        self.label = tk.Label(master, text="Нажмите 'Захватить цвет' и щелкните\nв любом месте экрана", 
                             font=("Arial", 10), wraplength=280)
        self.label.pack(pady=10)
        
        self.capture_button = tk.Button(master, text="Захватить цвет (Ctrl+Shift+C)", 
                                       command=self.activate_capture, 
                                       bg="#e0e0e0", font=("Arial", 10, "bold"),
                                       width=25, height=2)
        self.capture_button.pack(pady=5)
        
        # Фрейм для цвета
        self.color_frame = tk.Frame(master, relief=tk.SUNKEN, borderwidth=2)
        self.color_frame.pack(pady=10)
        
        # Цветной canvas
        self.color_canvas = tk.Canvas(self.color_frame, width=50, height=50, bg='#ffffff', 
                                     relief=tk.RAISED, borderwidth=1, cursor="hand2")
        self.color_canvas.pack(side=tk.LEFT, padx=5, pady=5)
        self.color_canvas.bind('<Button-1>', self.copy_color)
        
        # Метка с HEX-кодом
        self.color_label = tk.Label(self.color_frame, text="#FFFFFF", 
                                   font=("Courier New", 14, "bold"), width=10,
                                   cursor="hand2", fg="blue")
        self.color_label.pack(side=tk.LEFT, padx=5, pady=5)
        self.color_label.bind('<Button-1>', self.copy_color)
        
        # Подсказка под цветом
        self.copy_hint = tk.Label(master, text="Нажмите на цвет для копирования", 
                                 font=("Arial", 8), fg="gray")
        self.copy_hint.pack()
        
        # Метка для сообщения о копировании
        self.copy_message = tk.Label(master, text="", 
                                    font=("Arial", 9, "bold"), fg="green", height=1)
        self.copy_message.pack(pady=2)
        
        # Статус бар
        self.status_var = tk.StringVar()
        self.status_var.set("Готов")
        self.status_bar = tk.Label(master, textvariable=self.status_var, 
                                  relief=tk.SUNKEN, anchor=tk.W, font=("Arial", 8))
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        master.bind('<Control-Shift-C>', lambda event: self.activate_capture())
        
    def activate_capture(self):
        """Активирует режим захвата цвета с прозрачным окном и прицелом"""
        self.label.config(text="Захват... Кликните на нужный цвет")
        self.status_var.set("Захват: кликните на любой цвет на экране")
        
        # Делаем основное окно полупрозрачным
        self.master.attributes('-alpha', 0.7)
        
        # Создаем окно-прицел
        self.create_crosshair_window()
        
    def create_crosshair_window(self):
        """Создает окно с прицелом для точного выбора цвета"""
        if self.capture_window:
            self.capture_window.destroy()
            
        self.capture_window = tk.Toplevel(self.master)
        self.capture_window.overrideredirect(True)  # Убираем рамку окна
        self.capture_window.attributes('-topmost', True)
        self.capture_window.attributes('-alpha', 0.3)  # ОЧЕНЬ прозрачный черный фон
        self.capture_window.configure(bg='black')
        self.capture_window.geometry('80x80')  # Немного увеличим для лучшей видимости
        
        # Создаем canvas для прицела
        canvas = tk.Canvas(self.capture_window, width=80, height=80, bg='black', 
                          highlightthickness=0, cursor="crosshair")
        canvas.pack()
        
        # Рисуем прицел (крестик) с очень яркими линиями
        canvas.create_line(40, 15, 40, 30, fill='yellow', width=3)  # Верхняя линия
        canvas.create_line(40, 50, 40, 65, fill='yellow', width=3)  # Нижняя линия
        canvas.create_line(15, 40, 30, 40, fill='yellow', width=3)  # Левая линия
        canvas.create_line(50, 40, 65, 40, fill='yellow', width=3)  # Правая линия
        
        # Яркий красный кружок в центре
        canvas.create_oval(37, 37, 43, 43, outline='red', width=3, fill='red')
        
        # Добавляем белый контур для лучшей видимости на темных фонах
        canvas.create_oval(35, 35, 45, 45, outline='white', width=1)
        
        # Привязываем обработчик клика
        canvas.bind('<Button-1>', self.on_crosshair_click)
        
        # Обновляем позицию прицела при движении мыши
        self.update_crosshair_position()
        
    def update_crosshair_position(self):
        """Обновляет позицию окна-прицела вслед за курсором"""
        if self.capture_window and self.capture_window.winfo_exists():
            try:
                import win32api
                x, y = win32api.GetCursorPos()
                self.capture_window.geometry(f'80x80+{x-40}+{y-40}')
                self.master.after(10, self.update_crosshair_position)
            except Exception as e:
                print(f"Ошибка обновления позиции: {e}")
                if self.capture_window:
                    self.capture_window.destroy()
        
    def on_crosshair_click(self, event):
        """Обработчик клика по прицелу"""
        if self.capture_window:
            self.capture_window.destroy()
            self.capture_window = None
            
        # Возвращаем нормальную прозрачность основному окну
        self.master.attributes('-alpha', 1.0)
        
        # Захватываем цвет
        self.capture_color()
        
    def capture_color(self):
        """Захватывает цвет пикселя под курсором"""
        try:
            # Используем простой способ без сложных библиотек
            import win32api
            import win32gui
            
            # Получаем координаты курсора
            x, y = win32api.GetCursorPos()
            
            # Создаем временный DC для всего экрана
            hdc = win32gui.GetDC(0)
            
            # Получаем цвет пикселя
            color_ref = win32gui.GetPixel(hdc, x, y)
            
            # Конвертируем цвет из BGR в RGB
            r = color_ref & 0xff
            g = (color_ref >> 8) & 0xff
            b = (color_ref >> 16) & 0xff
            
            # Форматируем в HEX
            hex_color = '#{:02x}{:02x}{:02x}'.format(r, g, b).upper()
            self.current_color = hex_color
            
            # Обновляем интерфейс
            self.update_color(hex_color)
            
        except Exception as e:
            self.show_error(f"Ошибка захвата: {str(e)}")
        
    def update_color(self, hex_color):
        """Обновление интерфейса"""
        self.color_canvas.config(bg=hex_color)
        self.color_label.config(text=hex_color)
        self.status_var.set(f"Цвет захвачен: {hex_color}")
        self.label.config(text="Цвет успешно захвачен!")
        self.copy_message.config(text="")
        
    def copy_color(self, event=None):
        """Копирует текущий цвет в буфер обмена"""
        if self.current_color != "#FFFFFF":
            pyperclip.copy(self.current_color)
            self.show_copied_message()
        
    def show_copied_message(self):
        """Показывает сообщение о копировании"""
        self.copy_message.config(text="✓ Скопировано!", fg="green")
        self.master.after(2000, lambda: self.copy_message.config(text=""))
        
    def show_error(self, message):
        """Показывает сообщение об ошибке"""
        self.status_var.set("Ошибка")
        self.label.config(text="Ошибка захвата")
        self.copy_message.config(text="")
        messagebox.showerror("Ошибка", message)

if __name__ == "__main__":
    root = tk.Tk()
    app = ColorPicker(root)
    root.mainloop()