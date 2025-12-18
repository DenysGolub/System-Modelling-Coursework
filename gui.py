import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from simulation import Simulation
sns.set_theme(style="darkgrid", palette="viridis")
class App(ttk.Frame):
    def __init__(self, root):
        super().__init__(root)
        root.title("Моделювання реалізації продукції взуттєвої фабрики")
        root.geometry("1600x900")

        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TFrame", background="#ECEFF1")
        style.configure("Side.TFrame", background="#263238")
        style.configure("TLabel", background="#ECEFF1", font=("Segoe UI", 10))
        style.configure("Side.TLabel", background="#263238", foreground="white")
        style.configure("Accent.TButton", background="#00ACC1", foreground="white")

        self.pack(fill="both", expand=True)
        self.build_ui()

    def build_ui(self):
        self.params = {}

        left = ttk.Frame(self, style="Side.TFrame", padding=15)
        left.pack(side="left", fill="y")

        ttk.Label(left, text="Параметри моделі",
                  font=("Segoe UI", 13, "bold"),
                  style="Side.TLabel").pack(anchor="w", pady=(0, 10))

        def add(name, val):
            ttk.Label(left, text=name, style="Side.TLabel").pack(anchor="w")
            e = ttk.Entry(left, width=14)
            e.insert(0, val)
            e.pack(anchor="w", pady=3)
            self.params[name] = e

        add("Дні", 180)
        add("Магазини", 6)
        add("λ попиту", 10)
        add("Поч. запас магазину", 70)
        add("Норматив магазину", 70)
        add("Поч. запас складу", 1920)
        add("Інтервал замовлень", 14)
        add("μ доставки магазину", 5)
        add("σ доставки магазину", 1)
        add("μ фабрики", 90)
        add("σ фабрики", 10)

        ttk.Button(left, text="▶ Запустити моделювання",
                   style="Accent.TButton",
                   command=self.run).pack(fill="x", pady=10)

        ttk.Button(left, text="💾 Експорт в Excel",
                   command=self.export_excel).pack(fill="x", pady=5)

        center = ttk.Notebook(self)
        center.pack(side="left", fill="both", expand=True)

        self.tab_stats = ttk.Frame(center)
        self.tab_strategy = ttk.Frame(center)

        center.add(self.tab_stats, text="Статистичні показники")
        center.add(self.tab_strategy, text="Стратегія управління")

        self.table = ttk.Treeview(
            self.tab_stats,
            columns=("value",),
            show="tree headings",
            height=20
        )
        self.table.heading("#0", text="Показник")
        self.table.heading("value", text="Значення")
        self.table.pack(fill="both", expand=True, padx=10, pady=10)

        self.strategy = tk.Text(self.tab_strategy, wrap="word", font=("Segoe UI", 11))
        self.strategy.pack(fill="both", expand=True, padx=10, pady=10)

        self.graph = ttk.Frame(self, padding=10)
        self.graph.pack(side="right", fill="both", expand=True)

    def run(self):
        p = {
            "days": int(self.params["Дні"].get()),
            "num_stores": int(self.params["Магазини"].get()),
            "lambda": float(self.params["λ попиту"].get()),
            "store_init": int(self.params["Поч. запас магазину"].get()),
            "store_norm": int(self.params["Норматив магазину"].get()),
            "warehouse_init": int(self.params["Поч. запас складу"].get()),
            "req_interval": int(self.params["Інтервал замовлень"].get()),
            "store_mu": float(self.params["μ доставки магазину"].get()),
            "store_sigma": float(self.params["σ доставки магазину"].get()),
            "factory_mu": float(self.params["μ фабрики"].get()),
            "factory_sigma": float(self.params["σ фабрики"].get())
        }

        self.sim = Simulation(p)
        self.sim.run()
        s = self.sim.stats()
        self.last_stats = s

        self.table.delete(*self.table.get_children())

        self.table.insert("", "end",
            text="Рівень запасу в оптовому магазині (середній)",
            values=(f"{s['warehouse_mean']:.2f}",))

        self.table.insert("", "end",
            text="Рівень запасу в оптовому магазині (мінімальний)",
            values=(s["warehouse_min"],))

        self.table.insert("", "end",
            text="Рівень запасу в оптовому магазині (максимальний)",
            values=(s["warehouse_max"],))

        self.table.insert("", "end", values=("",))

        for i, pr in enumerate(s["store_probs"], 1):
            self.table.insert("", "end",
                text=f"Ймовірність невдоволеного запиту торгової точки {i}",
                values=(f"{pr:.5f}",))

        avg = np.mean(s["store_probs"])
        self.table.insert("", "end", values=("",))
        self.table.insert("", "end",
            text="Ймовірність невдоволеного запиту торгової точки (середня)",
            values=(f"{avg:.5f}",))

        self.strategy.delete("1.0", "end")
        self.strategy.insert(
            "1.0",
            "Запропонована стратегія керування:\n\n"
            "1. Підтримувати нормативний запас у кожній торговій точці, "
            "який покриває очікуваний попит між поставками.\n\n"
            "2. Формувати замовлення на фабрику з урахуванням прогнозного "
            "попиту та часу виконання замовлення.\n\n"
            "3. Підтримувати мінімальний рівень запасу в оптовому магазині, "
            "що гарантує нульову ймовірність незадоволеного запиту.\n\n"
            "4. Використовувати імітаційне моделювання для перевірки "
            "ефективності параметрів."
        )

        for w in self.graph.winfo_children():
            w.destroy()

        fig, axs = plt.subplots(2, 2, figsize=(10, 8))

        sns.lineplot(ax=axs[0, 0], data=self.sim.warehouse.daily_stock)
        axs[0, 0].set_title("Запас оптового магазину")

        for st in self.sim.stores:
            sns.lineplot(ax=axs[0, 1], data=st.daily_stock, alpha=0.7)
        axs[0, 1].set_title("Запаси торгових точок")

        sns.barplot(ax=axs[1, 0],
                    x=list(range(1, len(s["store_probs"]) + 1)),
                    y=s["store_probs"])
        axs[1, 0].set_title("Ймовірність незадоволеного попиту")

        mins = [min(st.daily_stock) for st in self.sim.stores]
        sns.barplot(ax=axs[1, 1],
                    x=list(range(1, len(mins) + 1)),
                    y=mins)
        axs[1, 1].set_title("Мінімальні запаси магазинів")

        plt.tight_layout()
        canvas = FigureCanvasTkAgg(fig, self.graph)
        canvas.get_tk_widget().pack(fill="both", expand=True)
        canvas.draw()

    def export_excel(self):
        if not hasattr(self, "sim"):
            messagebox.showwarning("Помилка", "Спочатку запустіть моделювання")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel file", "*.xlsx")]
        )
        if not path:
            return

        sim = self.sim
        stats = self.last_stats

        df_wh = pd.DataFrame({
            "Day": range(1, len(sim.warehouse.daily_stock) + 1),
            "Warehouse stock": sim.warehouse.daily_stock
        })

        df_stores = pd.DataFrame({
            st.name: st.daily_stock for st in sim.stores
        })
        df_stores.insert(0, "Day", range(1, len(sim.stores[0].daily_stock) + 1))

        df_stats = pd.DataFrame({
            "Показник": (
                ["Середній запас складу",
                 "Мінімальний запас складу",
                 "Максимальний запас складу"] +
                [f"P(незадоволеного запиту), магазин {i+1}"
                 for i in range(len(stats["store_probs"]))] +
                ["Середня P(незадоволеного запиту)"]
            ),
            "Значення": (
                [stats["warehouse_mean"],
                 stats["warehouse_min"],
                 stats["warehouse_max"]] +
                stats["store_probs"] +
                [np.mean(stats["store_probs"])]
            )
        })

        with pd.ExcelWriter(path, engine="openpyxl") as writer:
            df_wh.to_excel(writer, sheet_name="WarehouseStock", index=False)
            df_stores.to_excel(writer, sheet_name="StoresStock", index=False)
            df_stats.to_excel(writer, sheet_name="Statistics", index=False)

        messagebox.showinfo("Готово", "Дані успішно експортовано в Excel")
