import tkinter as tk
from tkinter import ttk, messagebox
import urllib.request
from PIL import Image, ImageTk
from io import BytesIO
import random
import time
import threading

class Carro:
    def __init__(self, canvas, nombre, url_imagen, posicion_y):
        self.canvas = canvas
        self.nombre = nombre
        self.posicion_y = posicion_y
        self.rondas_completadas = 0
        self.tiempo_final = 0
        self.direccion = 1  # 1 derecha, -1 izquierda QUE NO SE ME OLVIDE
        
        # Cargar Imagen con disfraz (User-Agent)Nicolle arregle porque no me copilaba por la fucking foto
        headers = {'User-Agent': 'Mozilla/5.0'}
        req = urllib.request.Request(url_imagen, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                img = Image.open(BytesIO(response.read())).resize((100, 50))
                self.foto_tk = ImageTk.PhotoImage(img)
        except:
            colores = ["#e74c3c", "#3498db", "#2ecc71", "#f39c12", "#9b59b6", "#1abc9c", "#e67e22", "#e91e63", "#00bcd4", "#8bc34a"]
            img = Image.new("RGB", (100, 50), color=random.choice(colores))
            self.foto_tk = ImageTk.PhotoImage(img)
        self.id_canvas = self.canvas.create_image(50, self.posicion_y, image=self.foto_tk, anchor="nw")

    def correr(self, rondas_req, valor_velocidad_inicial, lista_llegada, lock):
        global tiempo_inicio, corriendo
        self.rondas_completadas = 0
        self.direccion = 1
        
        while self.rondas_completadas < rondas_req:
            if not corriendo: break
            # Movimiento aleatorio
            avance = random.randint(2, 10) * valor_velocidad_inicial
            self.canvas.move(self.id_canvas, avance * self.direccion, 0)
            coords = self.canvas.coords(self.id_canvas)
            if not coords: break
            x_act = coords[0]
            # Que se regrese en la meta
            if x_act >= 500 and self.direccion == 1:
                self.rondas_completadas += 1
                if self.rondas_completadas < rondas_req:
                    self.direccion = -1
            elif x_act <= 10 and self.direccion == -1:
                self.direccion = 1
            
            time.sleep(0.04)

        self.tiempo_final = round(time.time() - tiempo_inicio, 2)
      #Este with lock me costo pero es para que si dos carritos terminan al tiempo no como que agregen el tiempo de llegada al tiempo sino que entre uno y luego el otro para que no se explote el codigo
        with lock:
            lista_llegada.append(self)
            if len(lista_llegada) == 10:
                ventana.after(0, lambda: mostrar_resultados(lista_llegada))

def iniciar_carrera():
    global corriendo, tiempo_inicio, lista_llegada
    if corriendo: 
        return
    lista_llegada = []
    corriendo = True
    tiempo_inicio = time.time()
    btn_start.config(state="disabled")
    try:
        rondas_req = int(spin_rondas.get())
        v_actual = float(slider_velocidad.get())
    except:
        rondas_req = 1
        v_actual = 1.0
#Aqui en este for hacemos un hilo para cada carro para tener los 10 hilos
    for c in lista_carros:
        canvas.coords(c.id_canvas, 50, c.posicion_y)
        hilo = threading.Thread(target=c.correr, args=(rondas_req, v_actual, lista_llegada, lock))
        hilo.daemon = True 
        hilo.start()

def mostrar_resultados(orden):
    global corriendo
    corriendo = False
    btn_start.config(state="normal")
    
    # Ordenar por tiempo de llegada
    orden_final = sorted(orden, key=lambda x: x.tiempo_final)
    ganador = orden_final[0]
    apuesta = combo_apuesta.get()

    if ganador.nombre == combo_apuesta.get():
        prediccion = "Epaaaa Muy Bien"
    else:
        prediccion= "Noooooo todo mal"    
    # Construir lista COMPLETA de posiciones
    tabla = f"{prediccion}\n\nPosiciones:\n"
    tabla += "-" * 30 + "\n"
    for i, c in enumerate(orden):
        tabla += f"{i+1}º - {c.nombre}: {c.tiempo_final} segundos\n"    
    messagebox.showinfo("Carrera Terminada", tabla)

corriendo = False
tiempo_inicio = 0
lista_llegada = []
lock = threading.Lock()

ventana = tk.Tk()
ventana.title("Carrera de Hilos Pro - Guía 4")
ventana.geometry("640x780")

canvas = tk.Canvas(ventana, width=620, height=520, bg="white", highlightthickness=1, highlightbackground="gray")
canvas.pack(pady=10)
canvas.create_line(500, 0, 500, 520, fill="black", dash=(6,4), width=2)
canvas.create_text(535, 10, text="METAAA", fill="black", anchor="w", font=("Arial",8))

urls = [
    ("Rayo", "https://preview.redd.it/can-someone-send-me-the-decals-of-radiator-springs-v0-u3hr0gr2lp6f1.png?width=640&crop=smart&auto=webp&s=2092c891cc6bf9bddf320b7607d99a420c315e74"),
    ("Finn", "https://static.wikia.nocookie.net/el-mundo-de-cars/images/e/e8/Finn_mcmissile.png/revision/latest?cb=20230112034512&path-prefix=es"),
    ("Holley", "https://static.wikia.nocookie.net/el-mundo-de-cars/images/9/9b/Holly_shiftwell.png/revision/latest?cb=20230623024748&path-prefix=es"),
    ("Francesco", "https://images-wixmp-ed30a86b8c4ca887773594c2.wixmp.com/f/f0d9e681-e324-435a-a219-599fbc57e57b/djl2se9-bbfdb127-2ae4-4c2e-8236-3233a760125c.png?token=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ1cm46YXBwOjdlMGQxODg5ODIyNjQzNzNhNWYwZDQxNWVhMGQyNmUwIiwiaXNzIjoidXJuOmFwcDo3ZTBkMTg4OTgyMjY0MzczYTVmMGQ0MTVlYTBkMjZlMCIsIm9iaiI6W1t7InBhdGgiOiIvZi9mMGQ5ZTY4MS1lMzI0LTQzNWEtYTIxOS01OTlmYmM1N2U1N2IvZGpsMnNlOS1iYmZkYjEyNy0yYWU0LTRjMmUtODIzNi0zMjMzYTc2MDEyNWMucG5nIn1dXSwiYXVkIjpbInVybjpzZXJ2aWNlOmZpbGUuZG93bmxvYWQiXX0.XHRVWiHoWV5chAOv7-_fwrP9B8ZOmB-OPdaASWs_7ng"),
    ("Rojo", "https://images-wixmp-ed30a86b8c4ca887773594c2.wixmp.com/f/9c0ea17c-fe19-46dc-af78-2ba4fdcb1f5e/dhu93kr-4fe42bca-7b1d-4193-b75a-d1d72fd8fc8a.png/v1/fill/w_946,h_845/clown_red_cars_png_by_davidgracian_dhu93kr-pre.png?token=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ1cm46YXBwOjdlMGQxODg5ODIyNjQzNzNhNWYwZDQxNWVhMGQyNmUwIiwiaXNzIjoidXJuOmFwcDo3ZTBkMTg4OTgyMjY0MzczYTVmMGQ0MTVlYTBkMjZlMCIsIm9iaiI6W1t7ImhlaWdodCI6Ijw9MTE0NCIsInBhdGgiOiIvZi85YzBlYTE3Yy1mZTE5LTQ2ZGMtYWY3OC0yYmE0ZmRjYjFmNWUvZGh1OTNrci00ZmU0MmJjYS03YjFkLTQxOTMtYjc1YS1kMWQ3MmZkOGZjOGEucG5nIiwid2lkdGgiOiI8PTEyODAifV1dLCJhdWQiOlsidXJuOnNlcnZpY2U6aW1hZ2Uub3BlcmF0aW9ucyJdfQ.-LsgqqJGnyL-e-UV5i9-AUfRV6_apYS-wxqvXLnwVOw"),
    ("Doc", "https://static.wikia.nocookie.net/doblaje/images/d/dd/Doc_Hudson.png/revision/latest?cb=20171011021856&path-prefix=es"),
    ("Mate", "https://static.wikia.nocookie.net/disney/images/3/34/Mate.png/revision/latest?cb=20140131093119&path-prefix=es"),
    ("El Rey", "https://static.wikia.nocookie.net/el-mundo-de-cars/images/1/1e/El_Rey.png/revision/latest?cb=20230917225856&path-prefix=es"),
    ("Guido", "https://e7.pngegg.com/pngimages/537/669/png-clipart-car-lightning-mcqueen-mater-luigi-doc-hudson-car-mode-of-transport-pixar.png"),
    ("Storm", "https://static.wikia.nocookie.net/disney/images/8/85/JacksonStormCars3Artwork.png/revision/latest?cb=20170612002005&path-prefix=es")
]

lista_carros = []
y_pos = 20
for nombre, url in urls:
    c = Carro(canvas, nombre, url, y_pos)
    lista_carros.append(c)
    y_pos += 50

# Opciones de la ventanita
tk.Label(ventana, text="CONFIGURACIÓN DE CARRERA", font=("Arial", 10, "bold")).pack()
frame_control = tk.Frame(ventana)
frame_control.pack(pady=5)

tk.Label(frame_control, text="Hagan sus apuestaaaaaas:").grid(row=0, column=0, padx=5)
combo_apuesta = ttk.Combobox(frame_control, values=[c.nombre for c in lista_carros], state="readonly", width=12)
combo_apuesta.current(0)
combo_apuesta.grid(row=0, column=1, padx=5)

tk.Label(frame_control, text="Rondas:").grid(row=0, column=2, padx=5)
spin_rondas = tk.Spinbox(frame_control, from_=1, to=10, width=5)
spin_rondas.grid(row=0, column=3, padx=5)

tk.Label(frame_control, text="Velocidad:").grid(row=0, column=4, padx=5)
slider_velocidad = tk.Scale(frame_control, from_=0.5, to=4.0, resolution=0.5, orient="horizontal", length=120)
slider_velocidad.set(1.0)
slider_velocidad.grid(row=0, column=5, padx=5)

btn_start = tk.Button(ventana, text="INICIAR", command=iniciar_carrera, bg="#27ae60",fg="white", font=("Arial", 11, "bold"), padx=14, pady=5)
btn_start.pack(pady=8)

ventana.mainloop()
