
import tkinter as tk
from tkinter import ttk
import threading
import random
import time
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.animation import FuncAnimation

# =====================================================
# PROYECTO 2 - NETWORK PROTOCOL SIMULATOR
# Integra:
# - Canal con ruido y pérdida de paquetes
# - Simulación de comunicación con threads
# - Enrutamiento Mesh 3D
# - Monitor de latencia en tiempo real
# =====================================================

class NetworkProtocolSimulator:

    def __init__(self, root):
        self.root = root
        self.root.title("Network Protocol Simulator")
        self.root.geometry("1300x800")

        self.latencias = []
        self.num_nodes = 12

        self.crear_interfaz()

        threading.Thread(target=self.generar_ping, daemon=True).start()
        self.calcular_topologia()

    # -------------------------------------------------
    # INTERFAZ
    # -------------------------------------------------
    def crear_interfaz(self):

        panel_superior = tk.Frame(self.root)
        panel_superior.pack(fill="x", padx=10, pady=5)

        tk.Label(panel_superior, text="Mensaje").pack(side="left")

        self.entrada = tk.Entry(panel_superior, width=50)
        self.entrada.pack(side="left", padx=5)

        tk.Button(
            panel_superior,
            text="Enviar Paquete",
            command=self.enviar_mensaje
        ).pack(side="left")

        tk.Button(
            panel_superior,
            text="Recalcular Red",
            command=self.calcular_topologia
        ).pack(side="left", padx=5)

        self.estado = tk.StringVar(value="Sistema listo")

        tk.Label(
            self.root,
            textvariable=self.estado,
            font=("Arial", 10, "bold")
        ).pack()

        contenido = tk.Frame(self.root)
        contenido.pack(fill="both", expand=True)

        # ---------- Comunicación ----------
        frame_com = tk.LabelFrame(contenido, text="Canal de Comunicación")
        frame_com.pack(side="left", fill="both", expand=True, padx=5, pady=5)

        tk.Label(frame_com, text="EMISOR").pack()

        self.salida_emisor = tk.Text(frame_com, height=8)
        self.salida_emisor.pack(fill="x", padx=5)

        tk.Label(frame_com, text="RECEPTOR").pack()

        self.salida_receptor = tk.Text(frame_com, height=8)
        self.salida_receptor.pack(fill="x", padx=5)

        self.log_red = tk.Text(frame_com, height=15)
        self.log_red.pack(fill="both", expand=True, padx=5, pady=5)

        # ---------- Gráfica Latencia ----------
        frame_ping = tk.LabelFrame(contenido, text="Monitor de Latencia")
        frame_ping.pack(side="left", fill="both", expand=True, padx=5)

        self.fig_ping, self.ax_ping = plt.subplots(figsize=(5, 3))
        self.canvas_ping = FigureCanvasTkAgg(self.fig_ping, frame_ping)
        self.canvas_ping.get_tk_widget().pack(fill="both", expand=True)

        self.ani = FuncAnimation(
            self.fig_ping,
            self.actualizar_ping,
            interval=500,
            cache_frame_data=False
        )

        # ---------- Topología 3D ----------
        frame_topo = tk.LabelFrame(contenido, text="Routing Mesh 3D")
        frame_topo.pack(side="left", fill="both", expand=True, padx=5)

        self.fig3d = plt.figure(figsize=(6, 5))
        self.ax3d = self.fig3d.add_subplot(111, projection='3d')

        self.canvas3d = FigureCanvasTkAgg(self.fig3d, frame_topo)
        self.canvas3d.get_tk_widget().pack(fill="both", expand=True)

        self.reporte = tk.Text(frame_topo, height=10)
        self.reporte.pack(fill="x")

    # -------------------------------------------------
    # ENVÍO DE PAQUETES
    # -------------------------------------------------
    def enviar_mensaje(self):

        mensaje = self.entrada.get().strip()

        if not mensaje:
            self.estado.set("No hay mensaje.")
            return

        self.salida_emisor.insert(tk.END, mensaje + "\n")
        self.entrada.delete(0, tk.END)

        threading.Thread(
            target=self.simular_red,
            args=(mensaje,),
            daemon=True
        ).start()

    def simular_red(self, mensaje):

        self.estado.set("Transmitiendo paquete...")

        delay = random.uniform(0.5, 2.0)
        time.sleep(delay)

        perdida = random.random() < 0.30

        if perdida:
            self.estado.set("Paquete perdido")
            self.log_red.insert(
                tk.END,
                f"[DROP] '{mensaje}'\n"
            )
        else:
            ruido = random.random() < 0.20

            recibido = mensaje

            if ruido and len(mensaje) > 0:
                pos = random.randint(0, len(mensaje)-1)
                recibido = (
                    mensaje[:pos] +
                    "*" +
                    mensaje[pos+1:]
                )

            self.salida_receptor.insert(
                tk.END,
                recibido + "\n"
            )

            self.log_red.insert(
                tk.END,
                f"[OK] {mensaje} -> {recibido} | "
                f"{delay:.2f}s\n"
            )

            self.estado.set("Paquete recibido")

    # -------------------------------------------------
    # LATENCIA
    # -------------------------------------------------
    def generar_ping(self):

        while True:
            self.latencias.append(
                random.randint(5, 150)
            )

            if len(self.latencias) > 50:
                self.latencias.pop(0)

            time.sleep(0.5)

    def actualizar_ping(self, _):

        self.ax_ping.clear()

        self.ax_ping.plot(self.latencias)

        self.ax_ping.set_title("Latencia (ms)")
        self.ax_ping.set_ylim(0, 200)

    # -------------------------------------------------
    # ROUTING MESH 3D
    # -------------------------------------------------
    def distancia(self, p1, p2):
        return np.sqrt(np.sum((p1 - p2) ** 2))

    def calcular_topologia(self):

        self.ax3d.clear()
        self.reporte.delete(1.0, tk.END)

        nodos = np.random.rand(
            self.num_nodes, 3
        ) * 100

        conexiones = []

        for i in range(self.num_nodes):
            for j in range(i + 1, self.num_nodes):

                d = self.distancia(
                    nodos[i],
                    nodos[j]
                )

                if d < 60:
                    conexiones.append((i, j, d))

        self.ax3d.scatter(
            nodos[:, 0],
            nodos[:, 1],
            nodos[:, 2],
            s=80
        )

        for i in range(self.num_nodes):
            self.ax3d.text(
                nodos[i,0],
                nodos[i,1],
                nodos[i,2],
                f"N{i}"
            )

        for i, j, _ in conexiones:

            self.ax3d.plot(
                [nodos[i,0], nodos[j,0]],
                [nodos[i,1], nodos[j,1]],
                [nodos[i,2], nodos[j,2]]
            )

        actual = 0
        destino = self.num_nodes - 1

        ruta = [actual]
        visitados = {actual}

        latencia_total = 0

        while actual != destino:

            vecinos = [
                e for e in conexiones
                if actual in (e[0], e[1])
            ]

            mejor = None
            mejor_dist = float("inf")

            for v in vecinos:

                vecino = (
                    v[1] if v[0] == actual
                    else v[0]
                )

                if vecino not in visitados:

                    if v[2] < mejor_dist:
                        mejor_dist = v[2]
                        mejor = vecino

            if mejor is None:
                break

            self.ax3d.plot(
                [nodos[actual,0], nodos[mejor,0]],
                [nodos[actual,1], nodos[mejor,1]],
                [nodos[actual,2], nodos[mejor,2]],
                linewidth=3
            )

            latencia_total += mejor_dist * 0.5

            actual = mejor
            ruta.append(actual)
            visitados.add(actual)

        self.canvas3d.draw()

        reporte = f"""
===== NETWORK REPORT =====

Nodos activos: {self.num_nodes}
Topología: Mesh 3D

Ruta:
{' -> '.join(map(str,ruta))}

Latencia estimada:
{latencia_total:.2f} ms

Conexiones:
{len(conexiones)}

Estado:
Operativo
"""

        self.reporte.insert(tk.END, reporte)


if __name__ == "__main__":
    root = tk.Tk()
    app = NetworkProtocolSimulator(root)
    root.mainloop()
