import math
import tkinter as tk
from tkinter import messagebox, scrolledtext


class TabulationApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Табулювання функції")
        root.geometry("760x480")

        self.var_screen, self.var_file, self.var_array, self.var_deriv = (
            tk.BooleanVar(value=v) for v in (True, False, True, False)
        )
        self.results_array: list[float] = []
        self._build_menu()
        self._build_ui()

    def _build_menu(self):
        actions = [("Протабулювати", self.tabulate), ("Очистити поле виведення", self.clear_output)]
        menubar = tk.Menu(self.root)

        calc_menu = tk.Menu(menubar, tearoff=0)
        end_menu = tk.Menu(menubar, tearoff=0)
        self.popup_menu = tk.Menu(self.root, tearoff=0)
        for label, cmd in actions:
            calc_menu.add_command(label=label, command=cmd)
            self.popup_menu.add_command(label=label, command=cmd)
        end_menu.add_command(label="Про програму", command=self.show_about)
        end_menu.add_separator()
        end_menu.add_command(label="Вийти", command=self.root.quit)

        menubar.add_cascade(label="Обчислення", menu=calc_menu)
        menubar.add_cascade(label="Кінець", menu=end_menu)
        self.root.config(menu=menubar)
        self.root.bind("<Button-3>", lambda e: self.popup_menu.tk_popup(e.x_root, e.y_root))

    def _build_ui(self):
        tk.Label(self.root, text="y = sin(x) + 1", font=("Arial", 16, "bold")).pack(pady=(10, 5))
        main = tk.Frame(self.root)
        main.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)

        self.memo = scrolledtext.ScrolledText(main, width=48, height=20, font=("Consolas", 10))
        self.memo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        right = tk.Frame(main)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=(12, 0))

        group = tk.LabelFrame(right, text="Виведення", padx=8, pady=6)
        group.pack(fill=tk.X, pady=(0, 10))
        for text, var in [("На екран", self.var_screen), ("У файл", self.var_file),
                          ("У масив", self.var_array), ("Похідна", self.var_deriv)]:
            tk.Checkbutton(group, text=text, variable=var).pack(anchor=tk.W)

        inputs = tk.Frame(right)
        inputs.pack(fill=tk.X)
        self.entries = []
        for text, default, pad in [("Ліва межа:", "0", 6), ("Права межа:", "3.14", 6), ("Крок:", "0.1", 10)]:
            tk.Label(inputs, text=text).pack(anchor=tk.W)
            entry = tk.Entry(inputs)
            entry.insert(0, default)
            entry.pack(fill=tk.X, pady=(0, pad))
            self.entries.append(entry)

        tk.Button(inputs, text="Протабулювати", command=self.tabulate).pack(fill=tk.X, pady=(0, 4))
        tk.Button(inputs, text="Очистити", command=self.clear_output).pack(fill=tk.X)

    def _read_inputs(self):
        names = ("Ліва межа", "Права межа", "Крок")
        try:
            a, b, h = (float(e.get().strip().replace(",", ".")) for e in self.entries)
        except ValueError:
            raise ValueError("Некоректне значення в одному з полів вводу.")
        if h <= 0:
            raise ValueError("Крок має бути більшим за 0.")
        return min(a, b), max(a, b), h

    def tabulate(self):
        try:
            a, b, h = self._read_inputs()
        except ValueError as exc:
            return messagebox.showerror("Помилка вводу", str(exc))

        cols = [("y=sin(x)+1", lambda x: math.sin(x) + 1)] + [("y'=cos(x)", math.cos)] * self.var_deriv.get()
        xs = [a + i * h for i in range(int((b - a) / h + 1e-9) + 1)]
        self.results_array = arr = [math.sin(x) + 1 for x in xs]

        lines = ["x\t\t" + "\t\t".join(name for name, _ in cols)]
        lines += [f"{x:.2f}\t\t" + "\t\t".join(f"{f(x):.4f}" for _, f in cols) for x in xs]
        lines += [
            "",
            f"Min y: {min(arr):.4f}",
            f"Max y: {max(arr):.4f}",
            f"Кількість y у (0.5; 1): {sum(0.5 < y < 1.0 for y in arr)}",
        ]
        lines += ["Масив y: " + ", ".join(f"{v:.4f}" for v in arr)] * self.var_array.get()
        report = "\n".join(lines)

        outputs = [
            (self.var_screen, lambda: (self.memo.delete("1.0", tk.END), self.memo.insert(tk.END, report))),
            (self.var_file, lambda: open("tabulation_result.txt", "w", encoding="utf-8").write(report + "\n")),
        ]
        for var, handler in outputs:
            var.get() and handler()

    def clear_output(self):
        self.memo.delete("1.0", tk.END)

    def show_about(self):
        messagebox.showinfo("Про програму", "Практична робота №9: Табулювання функції y = sin(x) + 1")


if __name__ == "__main__":
    root = tk.Tk()
    TabulationApp(root)
    root.mainloop()