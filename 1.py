import math
import tkinter as tk
from tkinter import messagebox, scrolledtext


class TabulationApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Табулювання функції")
        self.root.geometry("760x480")

        self.var_screen = tk.BooleanVar(value=True)
        self.var_file = tk.BooleanVar(value=False)
        self.var_array = tk.BooleanVar(value=True)
        self.var_deriv = tk.BooleanVar(value=False)

        self.results_array: list[float] = []

        self._build_menu()
        self._build_ui()

    def _build_menu(self):
        menubar = tk.Menu(self.root)

        calc_menu = tk.Menu(menubar, tearoff=0)
        calc_menu.add_command(label="Протабулювати", command=self.tabulate)
        calc_menu.add_command(label="Очистити поле виведення", command=self.clear_output)
        menubar.add_cascade(label="Обчислення", menu=calc_menu)

        end_menu = tk.Menu(menubar, tearoff=0)
        end_menu.add_command(label="Про програму", command=self.show_about)
        end_menu.add_separator()
        end_menu.add_command(label="Вийти", command=self.root.quit)
        menubar.add_cascade(label="Кінець", menu=end_menu)

        self.root.config(menu=menubar)

        self.popup_menu = tk.Menu(self.root, tearoff=0)
        self.popup_menu.add_command(label="Протабулювати", command=self.tabulate)
        self.popup_menu.add_command(label="Очистити поле виведення", command=self.clear_output)
        self.root.bind("<Button-3>", self._show_popup)

    def _show_popup(self, event):
        self.popup_menu.tk_popup(event.x_root, event.y_root)

    def _build_ui(self):
        title_label = tk.Label(self.root, text="y = sin(x) + 1", font=("Arial", 16, "bold"))
        title_label.pack(pady=(10, 5))

        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)

        self.memo = scrolledtext.ScrolledText(main_frame, width=48, height=20, font=("Consolas", 10))
        self.memo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        right_panel = tk.Frame(main_frame)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(12, 0))

        group_box = tk.LabelFrame(right_panel, text="Виведення", padx=8, pady=6)
        group_box.pack(fill=tk.X, pady=(0, 10))

        tk.Checkbutton(group_box, text="На екран", variable=self.var_screen).pack(anchor=tk.W)
        tk.Checkbutton(group_box, text="У файл", variable=self.var_file).pack(anchor=tk.W)
        tk.Checkbutton(group_box, text="У масив", variable=self.var_array).pack(anchor=tk.W)
        tk.Checkbutton(group_box, text="Похідна", variable=self.var_deriv).pack(anchor=tk.W)

        inputs_frame = tk.Frame(right_panel)
        inputs_frame.pack(fill=tk.X)

        tk.Label(inputs_frame, text="Ліва межа:").pack(anchor=tk.W)
        self.entry_a = tk.Entry(inputs_frame)
        self.entry_a.insert(0, "0")
        self.entry_a.pack(fill=tk.X, pady=(0, 6))

        tk.Label(inputs_frame, text="Права межа:").pack(anchor=tk.W)
        self.entry_b = tk.Entry(inputs_frame)
        self.entry_b.insert(0, "3.14")
        self.entry_b.pack(fill=tk.X, pady=(0, 6))

        tk.Label(inputs_frame, text="Крок:").pack(anchor=tk.W)
        self.entry_h = tk.Entry(inputs_frame)
        self.entry_h.insert(0, "0.1")
        self.entry_h.pack(fill=tk.X, pady=(0, 10))

        tk.Button(inputs_frame, text="Протабулювати", command=self.tabulate).pack(fill=tk.X, pady=(0, 4))
        tk.Button(inputs_frame, text="Очистити", command=self.clear_output).pack(fill=tk.X)

    def _parse_float(self, raw: str, name: str) -> float:
        cleaned = raw.strip().replace(",", ".")
        try:
            return float(cleaned)
        except ValueError:
            raise ValueError(f"Некоректне значення поля «{name}».")

    def tabulate(self):
        try:
            a = self._parse_float(self.entry_a.get(), "Ліва межа")
            b = self._parse_float(self.entry_b.get(), "Права межа")
            h = self._parse_float(self.entry_h.get(), "Крок")
        except ValueError as exc:
            messagebox.showerror("Помилка вводу", str(exc))
            return

        if h <= 0:
            messagebox.showerror("Помилка вводу", "Крок має бути більшим за 0.")
            return

        if a > b:
            a, b = b, a

        self.results_array.clear()
        lines: list[str] = []
        with_deriv = self.var_deriv.get()

        header = "x\t\ty=sin(x)+1" + ("\t\ty'=cos(x)" if with_deriv else "")
        lines.append(header)

        steps = int(math.floor((b - a) / h + 1e-9))
        min_y = None
        max_y = None
        count_in_range = 0

        for i in range(steps + 1):
            x = a + i * h
            y = math.sin(x) + 1.0
            self.results_array.append(y)

            if min_y is None or y < min_y:
                min_y = y
            if max_y is None or y > max_y:
                max_y = y

            if 0.5 < y < 1.0:
                count_in_range += 1

            if with_deriv:
                dy = math.cos(x)
                lines.append(f"{x:.2f}\t\t{y:.4f}\t\t{dy:.4f}")
            else:
                lines.append(f"{x:.2f}\t\t{y:.4f}")

        lines.append("")
        lines.append(f"Min y: {min_y:.4f}" if min_y is not None else "Min y: -")
        lines.append(f"Max y: {max_y:.4f}" if max_y is not None else "Max y: -")
        lines.append(f"Кількість y у (0.5; 1): {count_in_range}")

        if self.var_array.get():
            lines.append("Масив y: " + ", ".join(f"{v:.4f}" for v in self.results_array))

        report_text = "\n".join(lines)

        if self.var_screen.get():
            self.memo.delete("1.0", tk.END)
            self.memo.insert(tk.END, report_text)

        if self.var_file.get():
            with open("tabulation_result.txt", "w", encoding="utf-8") as f:
                f.write(report_text + "\n")

    def clear_output(self):
        self.memo.delete("1.0", tk.END)

    def show_about(self):
        messagebox.showinfo("Про програму", "Практична робота №9: Табулювання функції y = sin(x) + 1")


if __name__ == "__main__":
    root = tk.Tk()
    app = TabulationApp(root)
    root.mainloop()