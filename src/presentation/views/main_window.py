"""Ventana principal: hiperparámetros, configuración del cluster y tabla de estadísticas."""
import tkinter as tk
from tkinter import ttk, messagebox


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Algoritmo Genético - Problema del Viajero")
        self.resizable(False, False)
        self.on_load_matrix = None   # callbacks que asigna el controlador
        self.on_run = None
        self._build()

    def _build(self):
        pad = {"padx": 6, "pady": 3}
        left = ttk.Frame(self)
        left.grid(row=0, column=0, sticky="n", padx=8, pady=8)

        # --- Problema ---
        prob = ttk.LabelFrame(left, text="Problema")
        prob.pack(fill="x", pady=4)
        ttk.Label(prob, text="No. de ciudades:").grid(row=0, column=0, sticky="w", **pad)
        self.var_ciudades = tk.StringVar(value="30")
        ttk.Entry(prob, textvariable=self.var_ciudades, width=6, state="readonly").grid(row=0, column=1, **pad)
        ttk.Button(prob, text="Leer matriz de distancias",
                   command=lambda: self.on_load_matrix and self.on_load_matrix()).grid(row=1, column=0, columnspan=2, **pad)
        self.lbl_matriz = ttk.Label(prob, text="Matriz no cargada", foreground="gray")
        self.lbl_matriz.grid(row=2, column=0, columnspan=2, **pad)

        # --- Hiperparámetros ---
        hp = ttk.LabelFrame(left, text="Hiperparámetros")
        hp.pack(fill="x", pady=4)
        self.var_pob = tk.StringVar(value="100")
        self.var_pc = tk.StringVar(value="0.8")
        self.var_pm = tk.StringVar(value="0.1")
        self.var_gen = tk.StringVar(value="200")
        filas = [("Tamaño de población:", self.var_pob),
                 ("Prob. recombinación:", self.var_pc),
                 ("Prob. mutación:", self.var_pm),
                 ("Número de generaciones:", self.var_gen)]
        for i, (txt, var) in enumerate(filas):
            ttk.Label(hp, text=txt).grid(row=i, column=0, sticky="w", **pad)
            ttk.Entry(hp, textvariable=var, width=10).grid(row=i, column=1, **pad)

        # --- Cluster ---
        cl = ttk.LabelFrame(left, text="Cluster")
        cl.pack(fill="x", pady=4)
        self.var_nodos = tk.StringVar(value="4")
        self.var_procs = tk.StringVar(value="1")
        ttk.Label(cl, text="No. nodos (máx. 4):").grid(row=0, column=0, sticky="w", **pad)
        ttk.Spinbox(cl, from_=1, to=4, textvariable=self.var_nodos, width=5).grid(row=0, column=1, **pad)
        ttk.Label(cl, text="Procesadores por nodo:").grid(row=1, column=0, sticky="w", **pad)
        ttk.Spinbox(cl, from_=1, to=64, textvariable=self.var_procs, width=5).grid(row=1, column=1, **pad)

        self.btn_run = ttk.Button(left, text="Ejecutar AG",
                                  command=lambda: self.on_run and self.on_run())
        self.btn_run.pack(pady=8)

        # --- Tabla de estadísticas ---
        right = ttk.LabelFrame(self, text="Estadísticas")
        right.grid(row=0, column=1, padx=8, pady=8)
        cols = ("generacion", "mejor", "peor", "promedio", "desv")
        heads = ("Generación", "Mejor Apt", "Peor Apt", "Promedio", "Desviación Estándar")
        self.tree = ttk.Treeview(right, columns=cols, show="headings", height=22)
        for c, h in zip(cols, heads):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=110, anchor="center")
        sb = ttk.Scrollbar(right, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left")
        sb.pack(side="right", fill="y")

    # ---------- API para el controlador ----------
    def get_params(self) -> dict:
        return {
            "poblacion": int(self.var_pob.get()),
            "p_cruce": float(self.var_pc.get()),
            "p_mutacion": float(self.var_pm.get()),
            "generaciones": int(self.var_gen.get()),
            "nodos": int(self.var_nodos.get()),
            "procs_por_nodo": int(self.var_procs.get()),
        }

    def set_matrix_status(self, text: str):
        self.lbl_matriz.config(text=text, foreground="green")

    def clear_table(self):
        self.tree.delete(*self.tree.get_children())

    def add_row(self, stats):
        self.tree.insert("", "end", values=(
            stats.generacion, f"{stats.mejor_aptitud:.2f}", f"{stats.peor_aptitud:.2f}",
            f"{stats.promedio:.2f}", f"{stats.desv_estandar:.2f}"))
        self.tree.yview_moveto(1.0)

    def set_running(self, running: bool):
        self.btn_run.config(state="disabled" if running else "normal")

    def show_error(self, msg: str):
        messagebox.showerror("Error", msg)

    def show_info(self, msg: str):
        messagebox.showinfo("Información", msg)
