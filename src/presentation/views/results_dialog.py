"""Ventana flotante con gráfica de convergencia, mejor solución, tiempo y consulta a BD."""
import tkinter as tk
from tkinter import ttk

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class ResultsDialog(tk.Toplevel):
    def __init__(self, parent, best_history, best_route, elapsed_seconds, best_db_record):
        super().__init__(parent)
        self.title("Resultados")
        self.fig = Figure(figsize=(6, 3.6), dpi=100)
        ax = self.fig.add_subplot(111)
        ax.plot(range(1, len(best_history) + 1), best_history)
        ax.set_title("Gráfica de convergencia")
        ax.set_xlabel("Número de generaciones")
        ax.set_ylabel("Aptitud (distancia total)")
        ax.grid(True, alpha=0.3)

        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(padx=8, pady=8)

        info = ttk.Frame(self)
        info.pack(fill="x", padx=8, pady=4)
        ttk.Label(info, text="Tiempo de ejecución:").grid(row=0, column=0, sticky="w")
        ttk.Label(info, text=f"{elapsed_seconds:.3f} seg").grid(row=0, column=1, sticky="w")
        ttk.Label(info, text="Solución:").grid(row=1, column=0, sticky="nw")
        ttk.Label(info, text=", ".join(map(str, best_route)), wraplength=520).grid(row=1, column=1, sticky="w")

        bd = ttk.LabelFrame(self, text="Mejor ejecución histórica (BD)")
        bd.pack(fill="x", padx=8, pady=8)
        if best_db_record:
            gen, mejor, peor, prom, desv = best_db_record
            texto = (f"Generación #{gen}  |  Mejor: {mejor:.2f}  |  Peor: {peor:.2f}  |  "
                     f"Promedio: {prom:.2f}  |  Desv. est.: {desv:.2f}")
        else:
            texto = "Sin datos (no hay conexión a la BD o no hay registros)"
        ttk.Label(bd, text=texto).pack(padx=6, pady=6)

    def destroy(self):
        plt.close(self.fig)
        super().destroy()