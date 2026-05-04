# ==========================================
# interfaz.py: Dibuja la ventana, tablero, relojes y detecta clicks
# ==========================================
import tkinter as tk
from tkinter import messagebox
import sys
from tablero import Tablero
from logica import LogicaJuego
from ia import IA

# Clase para redirigir los print() a la ventana de texto
class ConsolaRedireccion:
    def __init__(self, text_widget):
        self.text_widget = text_widget

    def write(self, mensaje):
        self.text_widget.insert(tk.END, mensaje)
        self.text_widget.see(tk.END) # Auto-scroll hacia abajo

    def flush(self):
        pass

class InterfazGrafica:
    def __init__(self, master):
        self.master = master
        self.master.title("Ajedrez con IA Básica")
        self.master.geometry("950x700") # Ventana más ancha para incluir los paneles
        self.master.configure(bg="#2C3E50") # Color de fondo elegante
        
        self.frame_actual = None
        self.mostrar_menu_principal()

    def cerrar_logs(self):
        # Destruye la ventana de logs si existe y restaura la consola normal
        if hasattr(self, 'ventana_logs') and self.ventana_logs.winfo_exists():
            self.ventana_logs.destroy()
        sys.stdout = sys.__stdout__

    def limpiar_pantalla(self):
        self.cerrar_logs() # Limpiar consola al cambiar de pantalla
        
        # CANCELAR BUCLES ANTERIORES PARA EVITAR QUE SE ACELERE EL JUEGO
        if hasattr(self, 'loop_reloj'):
            self.master.after_cancel(self.loop_reloj)
        if hasattr(self, 'loop_ia_vs_ia'):
            self.master.after_cancel(self.loop_ia_vs_ia)
            
        if self.frame_actual:
            self.frame_actual.destroy()
        self.frame_actual = tk.Frame(self.master, bg="#2C3E50")
        self.frame_actual.pack(expand=True, fill='both')

    def mostrar_menu_principal(self):
        self.limpiar_pantalla()

        # Contenedor centralizado
        contenedor = tk.Frame(self.frame_actual, bg="#2C3E50")
        contenedor.place(relx=0.5, rely=0.5, anchor="center")

        titulo = tk.Label(contenedor, text="AJEDREZ PRO", font=("Helvetica", 36, "bold"), fg="white", bg="#2C3E50")
        titulo.pack(pady=40)

        btn_iniciar = tk.Button(contenedor, text="Iniciar Juego", font=("Helvetica", 18), width=20, bg="#27AE60", fg="white", command=self.mostrar_dificultad)
        btn_iniciar.pack(pady=15)

        btn_ia_vs_ia = tk.Button(self.frame_actual, text="⭐ IA vs IA", font=("Helvetica", 12, "bold"), bg="#E67E22", fg="white", command=self.mostrar_menu_ia_vs_ia)
        btn_ia_vs_ia.place(relx=0.95, rely=0.95, anchor="se")

    def mostrar_dificultad(self):
        self.limpiar_pantalla()

        contenedor = tk.Frame(self.frame_actual, bg="#2C3E50")
        contenedor.place(relx=0.5, rely=0.5, anchor="center")

        titulo = tk.Label(contenedor, text="Selecciona la Dificultad", font=("Helvetica", 28, "bold"), fg="white", bg="#2C3E50")
        titulo.pack(pady=30)

        tk.Button(contenedor, text="Principiante", font=("Helvetica", 16), width=20, bg="#2980B9", fg="white", command=lambda: self.iniciar_juego("humano_vs_ia", dif_negras="principiante")).pack(pady=5)
        tk.Button(contenedor, text="Normal", font=("Helvetica", 16), width=20, bg="#2980B9", fg="white", command=lambda: self.iniciar_juego("humano_vs_ia", dif_negras="normal")).pack(pady=5)
        tk.Button(contenedor, text="Avanzado", font=("Helvetica", 16), width=20, bg="#2980B9", fg="white", command=lambda: self.iniciar_juego("humano_vs_ia", dif_negras="avanzado")).pack(pady=5)
        tk.Button(contenedor, text="Profesional", font=("Helvetica", 16), width=20, bg="#8E44AD", fg="white", command=lambda: self.iniciar_juego("humano_vs_ia", dif_negras="profesional")).pack(pady=5)
        
        btn_volver = tk.Button(contenedor, text="Volver", font=("Helvetica", 14), width=20, bg="#7F8C8D", fg="white", command=self.mostrar_menu_principal)
        btn_volver.pack(pady=25)

    def mostrar_menu_ia_vs_ia(self):
        self.limpiar_pantalla()

        contenedor = tk.Frame(self.frame_actual, bg="#2C3E50")
        contenedor.place(relx=0.5, rely=0.5, anchor="center")

        titulo = tk.Label(contenedor, text="Configurar Duelo de IA", font=("Helvetica", 28, "bold"), fg="white", bg="#2C3E50")
        titulo.pack(pady=30)

        opciones = ["Principiante", "Normal", "Avanzado", "Profesional"]
        
        self.var_ia_blanca = tk.StringVar(value="Normal")
        self.var_ia_negra = tk.StringVar(value="Normal")

        frame_selectores = tk.Frame(contenedor, bg="#2C3E50")
        frame_selectores.pack(pady=10)

        tk.Label(frame_selectores, text="Dificultad Blancas:", font=("Helvetica", 16), fg="white", bg="#2C3E50").grid(row=0, column=0, padx=10, pady=15, sticky="e")
        opt_blanca = tk.OptionMenu(frame_selectores, self.var_ia_blanca, *opciones)
        opt_blanca.config(font=("Helvetica", 14), width=15, bg="#ECF0F1")
        opt_blanca.grid(row=0, column=1, padx=10, pady=15)

        tk.Label(frame_selectores, text="Dificultad Negras:", font=("Helvetica", 16), fg="white", bg="#2C3E50").grid(row=1, column=0, padx=10, pady=15, sticky="e")
        opt_negra = tk.OptionMenu(frame_selectores, self.var_ia_negra, *opciones)
        opt_negra.config(font=("Helvetica", 14), width=15, bg="#ECF0F1")
        opt_negra.grid(row=1, column=1, padx=10, pady=15)

        btn_iniciar = tk.Button(contenedor, text="Comenzar Duelo", font=("Helvetica", 18, "bold"), width=20, bg="#E67E22", fg="white", 
                                command=lambda: self.iniciar_juego("ia_vs_ia", dif_blancas=self.var_ia_blanca.get().lower(), dif_negras=self.var_ia_negra.get().lower()))
        btn_iniciar.pack(pady=30)

        btn_volver = tk.Button(contenedor, text="Volver", font=("Helvetica", 14), width=20, bg="#7F8C8D", fg="white", command=self.mostrar_menu_principal)
        btn_volver.pack(pady=10)

    def iniciar_juego(self, modo="humano_vs_ia", dif_blancas="profesional", dif_negras="normal"):
        self.modo = modo
        self.limpiar_pantalla()
        
        # --- VENTANA DE CONSOLA IA ---
        self.ventana_logs = tk.Toplevel(self.master)
        self.ventana_logs.title("Terminal de IA")
        self.ventana_logs.geometry("450x600")
        self.ventana_logs.configure(bg="#0C0C0C")
        self.ventana_logs.protocol("WM_DELETE_WINDOW", lambda: None) # Evita que la cierren manualmente
        
        lbl_consola = tk.Label(self.ventana_logs, text="[ CÁLCULOS DEL MOTOR DE AJEDREZ ]", bg="#0C0C0C", fg="#00FF00", font=("Consolas", 12, "bold"))
        lbl_consola.pack(pady=5)
        
        self.txt_logs = tk.Text(self.ventana_logs, bg="#000000", fg="#00FF00", font=("Consolas", 10))
        self.txt_logs.pack(expand=True, fill='both', padx=10, pady=10)
        
        # Redirigir prints a la nueva ventana
        sys.stdout = ConsolaRedireccion(self.txt_logs)
        print("=== Partida Iniciada ===")
        print(f"Modo: {modo.upper()}")
        print("-" * 40)

        # --- VARIABLES DE ESTADO Y TIEMPO ---
        self.juego_activo = True
        self.tiempo_blancas = 600 # 10 minutos en segundos
        self.tiempo_negras = 600  # 10 minutos en segundos
        
        # --- LAYOUT PRINCIPAL DEL JUEGO ---
        self.frame_tablero = tk.Frame(self.frame_actual, bg="#2C3E50")
        self.frame_tablero.pack(side="left", padx=30, pady=30, expand=True)
        
        self.tamano_casilla = 80
        self.canvas = tk.Canvas(self.frame_tablero, width=self.tamano_casilla*8, height=self.tamano_casilla*8, highlightthickness=0)
        self.canvas.pack()

        self.frame_info = tk.Frame(self.frame_actual, bg="#34495E", width=250, relief="ridge", bd=4)
        self.frame_info.pack(side="right", fill="y", padx=20, pady=20)
        self.frame_info.pack_propagate(False) 
        
        # --- PANEL DE INFORMACIÓN ---
        tk.Label(self.frame_info, text=f"NEGRAS ({dif_negras.capitalize()})", font=("Helvetica", 16, "bold"), bg="#34495E", fg="white").pack(pady=(20, 5))
        self.lbl_reloj_negras = tk.Label(self.frame_info, text="10:00", font=("Helvetica", 36, "bold"), bg="#22313F", fg="#E74C3C", width=6)
        self.lbl_reloj_negras.pack(pady=5)
        
        tk.Frame(self.frame_info, height=2, bg="#7F8C8D").pack(fill="x", padx=15, pady=30)
        
        self.lbl_turno = tk.Label(self.frame_info, text="TURNO: BLANCAS", font=("Helvetica", 14, "bold"), bg="#34495E", fg="#2ECC71")
        self.lbl_turno.pack(pady=10)
        
        self.lbl_movimientos = tk.Label(self.frame_info, text="Movimiento: 1", font=("Helvetica", 14), bg="#34495E", fg="white")
        self.lbl_movimientos.pack(pady=10)
        
        tk.Frame(self.frame_info, height=2, bg="#7F8C8D").pack(fill="x", padx=15, pady=30)
        
        texto_blancas = f"BLANCAS ({dif_blancas.capitalize()})" if modo == "ia_vs_ia" else "BLANCAS (Tú)"
        tk.Label(self.frame_info, text=texto_blancas, font=("Helvetica", 16, "bold"), bg="#34495E", fg="white").pack(pady=(5, 5))
        self.lbl_reloj_blancas = tk.Label(self.frame_info, text="10:00", font=("Helvetica", 36, "bold"), bg="#22313F", fg="#2ECC71", width=6)
        self.lbl_reloj_blancas.pack(pady=5)

        tk.Button(self.frame_info, text="Abandonar Partida", font=("Helvetica", 12, "bold"), bg="#C0392B", fg="white", command=self.abandonar_partida).pack(side="bottom", pady=30)

        # --- INICIALIZACIÓN LÓGICA ---
        self.tablero = Tablero()
        self.logica = LogicaJuego(self.tablero)
        self.logica.dificultad_negras = dif_negras
        self.logica.dificultad_blancas = dif_blancas
        
        if self.modo == "ia_vs_ia":
            self.ia_blanca = IA('blanco', dif_blancas)
            self.ia_negra = IA('negro', dif_negras)
            self.master.after(1000, self.turno_ia_vs_ia)
        else:
            self.ia = IA('negro', dif_negras)
        
        self.casilla_seleccionada = None
        self.movimientos_validos_actuales = []

        self.usar_imagenes = False 
        self.imagenes = {}
        if self.usar_imagenes:
            self.cargar_imagenes()

        self.canvas.bind("<Button-1>", self.al_hacer_click)
        self.dibujar_estado()
        self.actualizar_reloj()

    def actualizar_reloj(self):
        if not getattr(self, 'juego_activo', False):
            return 
            
        if self.logica.turno_actual == 'blanco':
            self.tiempo_blancas -= 1
        else:
            self.tiempo_negras -= 1
            
        min_b, sec_b = divmod(self.tiempo_blancas, 60)
        self.lbl_reloj_blancas.config(text=f"{min_b:02d}:{sec_b:02d}")
        
        min_n, sec_n = divmod(self.tiempo_negras, 60)
        self.lbl_reloj_negras.config(text=f"{min_n:02d}:{sec_n:02d}")
        
        if self.tiempo_blancas <= 0:
            self.terminar_juego("¡Tiempo agotado! Ganan las Negras.")
            return
        elif self.tiempo_negras <= 0:
            self.terminar_juego("¡Tiempo agotado! Ganan las Blancas.")
            return
            
        # GUARDAR LA REFERENCIA DEL BUCLE PARA PODER CANCELARLO LUEGO
        self.loop_reloj = self.master.after(1000, self.actualizar_reloj)

    def terminar_juego(self, mensaje):
        self.juego_activo = False
        self.dibujar_estado()
        print(f"\n=== FIN DEL JUEGO: {mensaje} ===")
        messagebox.showinfo("Fin del Juego", mensaje)

    def abandonar_partida(self):
        self.juego_activo = False
        self.mostrar_menu_principal()

    def cargar_imagenes(self):
        try:
            piezas_nombres = ['Peon', 'Torre', 'Caballo', 'Alfil', 'Reina', 'Rey']
            colores = ['blanco', 'negro']
            for c in colores:
                for p in piezas_nombres:
                    nombre_archivo = f"{p}_{c}.png"
            print("Imágenes cargadas correctamente.")
        except Exception as e:
            print("Error cargando imágenes:", e)
            self.usar_imagenes = False

    def dibujar_estado(self):
        self.canvas.delete("all")
        
        if self.usar_imagenes and hasattr(self, 'img_tablero'):
            self.canvas.create_image(0, 0, image=self.img_tablero, anchor="nw")
        else:
            colores_casillas = ["#EEEED2", "#769656"]
            for f in range(8):
                for c in range(8):
                    color = colores_casillas[(f + c) % 2]
                    x1, y1 = c * self.tamano_casilla, f * self.tamano_casilla
                    x2, y2 = x1 + self.tamano_casilla, y1 + self.tamano_casilla
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=color)

        if self.casilla_seleccionada:
            f, c = self.casilla_seleccionada
            x1, y1 = c * self.tamano_casilla, f * self.tamano_casilla
            self.canvas.create_rectangle(x1, y1, x1+self.tamano_casilla, y1+self.tamano_casilla, fill="#F6F669", outline="")
            
            for mf, mc in self.movimientos_validos_actuales:
                mx, my = mc * self.tamano_casilla + self.tamano_casilla/2, mf * self.tamano_casilla + self.tamano_casilla/2
                self.canvas.create_oval(mx-10, my-10, mx+10, my+10, fill="gray")

        simbolos = {
            'Rey_blanco': '♔', 'Reina_blanco': '♕', 'Torre_blanco': '♖', 'Alfil_blanco': '♗', 'Caballo_blanco': '♘', 'Peon_blanco': '♙',
            'Rey_negro': '♚', 'Reina_negro': '♛', 'Torre_negro': '♜', 'Alfil_negro': '♝', 'Caballo_negro': '♞', 'Peon_negro': '♟'
        }

        for f in range(8):
            for c in range(8):
                pieza = self.tablero.matriz[f][c]
                if pieza:
                    llave = f"{pieza.nombre}_{pieza.color}"
                    x = c * self.tamano_casilla + self.tamano_casilla / 2
                    y = f * self.tamano_casilla + self.tamano_casilla / 2
                    
                    if self.usar_imagenes and llave in self.imagenes:
                        self.canvas.create_image(x, y, image=self.imagenes[llave])
                    else:
                        color_texto = "white" if pieza.color == "blanco" else "black"
                        self.canvas.create_text(x, y, text=simbolos[llave], font=("Arial", 40), fill=color_texto)

        if hasattr(self, 'lbl_turno'):
            turno_texto = "BLANCAS" if self.logica.turno_actual == 'blanco' else "NEGRAS"
            color_texto = "#2ECC71" if self.logica.turno_actual == 'blanco' else "#E74C3C"
            self.lbl_turno.config(text=f"TURNO: {turno_texto}", fg=color_texto)
            self.lbl_movimientos.config(text=f"Movimiento: {self.logica.contador_movimientos}")

    def al_hacer_click(self, evento):
        if not getattr(self, 'juego_activo', False): return
        if getattr(self, 'modo', 'humano_vs_ia') == "ia_vs_ia": return
        if self.logica.turno_actual == self.ia.color: return

        col = evento.x // self.tamano_casilla
        fila = evento.y // self.tamano_casilla

        if self.casilla_seleccionada and (fila, col) in self.movimientos_validos_actuales:
            f_inicio, c_inicio = self.casilla_seleccionada
            print(f"\n[Jugador] Movimiento: {f_inicio},{c_inicio} -> {fila},{col}")
            self.logica.ejecutar_movimiento(f_inicio, c_inicio, fila, col)
            self.casilla_seleccionada = None
            self.movimientos_validos_actuales = []
            self.dibujar_estado()
            
            if self.logica.es_jaque_mate(self.logica.turno_actual):
                self.terminar_juego(f"¡Jaque Mate! Ganan las {'Negras' if self.logica.turno_actual == 'blanco' else 'Blancas'}.")
                return
            elif self.logica.es_ahogado(self.logica.turno_actual):
                self.terminar_juego("¡Tablas! El juego ha terminado en ahogado.")
                return

            self.master.after(500, self.turno_ia)
            return

        pieza = self.tablero.matriz[fila][col]
        if pieza and pieza.color == self.logica.turno_actual:
            self.casilla_seleccionada = (fila, col)
            self.movimientos_validos_actuales = self.logica.obtener_movimientos_legales(fila, col)
        else:
            self.casilla_seleccionada = None
            self.movimientos_validos_actuales = []
            
        self.dibujar_estado()

    def turno_ia(self):
        if not getattr(self, 'juego_activo', False): return

        if self.logica.turno_actual == self.ia.color:
            self.ia.realizar_movimiento(self.logica)
            self.dibujar_estado()
            
            if self.logica.es_jaque_mate(self.logica.turno_actual):
                self.terminar_juego(f"¡Jaque Mate! Ganan las {'Negras' if self.logica.turno_actual == 'blanco' else 'Blancas'}.")
                return
            elif self.logica.es_ahogado(self.logica.turno_actual):
                self.terminar_juego("¡Tablas! El juego ha terminado en ahogado.")
                return

    def turno_ia_vs_ia(self):
        if not getattr(self, 'juego_activo', False): return
            
        if self.logica.es_jaque_mate(self.logica.turno_actual):
            self.terminar_juego(f"¡Jaque Mate! Ganan las {'Negras' if self.logica.turno_actual == 'blanco' else 'Blancas'}.")
            return
        elif self.logica.es_ahogado(self.logica.turno_actual):
            self.terminar_juego("¡Tablas! El juego ha terminado en ahogado.")
            return
            
        if self.logica.turno_actual == 'blanco':
            self.ia_blanca.realizar_movimiento(self.logica)
        else:
            self.ia_negra.realizar_movimiento(self.logica)
            
        self.dibujar_estado()
        
        if self.logica.es_jaque_mate(self.logica.turno_actual):
            ganador = 'Negras' if self.logica.turno_actual == 'blanco' else 'Blancas'
            self.terminar_juego(f"¡Jaque Mate! Ganan las {ganador}.")
            return
        elif self.logica.es_ahogado(self.logica.turno_actual):
            self.terminar_juego("¡Tablas! El juego ha terminado en ahogado.")
            return
            
        # GUARDAR LA REFERENCIA DEL BUCLE PARA PODER CANCELARLO LUEGO
        self.loop_ia_vs_ia = self.master.after(500, self.turno_ia_vs_ia)