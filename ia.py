# ==========================================
# ia.py: Niveles con mejora de mate para Profesional
# ==========================================
import random
import math

class IA:
    def __init__(self, color_ia, dificultad='normal'):
        self.color = color_ia
        self.dificultad = dificultad
        self.nodos_evaluados = 0 # Contador para la consola

    def realizar_movimiento(self, logica):
        print(f"\n[{self.dificultad.upper()} - {self.color.upper()}] Analizando...")
        if self.dificultad == 'principiante':
            self.mover_principiante(logica)
        elif self.dificultad == 'normal':
            self.mover_normal(logica)
        elif self.dificultad == 'avanzado':
            self.mover_avanzado(logica)
        elif self.dificultad == 'profesional':
            self.mover_profesional(logica)

    def obtener_movimientos_color(self, logica, color):
        movs = []
        for f in range(8):
            for c in range(8):
                p = logica.tablero.matriz[f][c]
                if p and p.color == color:
                    legales = logica.obtener_movimientos_legales(f, c)
                    for mf, mc in legales:
                        pd = logica.tablero.matriz[mf][mc]
                        val = pd.valor if pd else 0
                        movs.append({
                            'inicio': (f, c), 'fin': (mf, mc),
                            'captura': pd is not None, 'valor_captura': val
                        })
        
        # OPTIMIZACIÓN: Move Ordering (Ordenamiento de movimientos)
        # Analizar primero las capturas hace que la Poda Alfa-Beta sea muchísimo más rápida
        movs.sort(key=lambda m: m['valor_captura'], reverse=True)
        return movs

    # --- MÉTODOS DE MOVIMIENTO ---
    def mover_principiante(self, logica):
        movs = self.obtener_movimientos_color(logica, self.color)
        if not movs: return
        capturas = [m for m in movs if m['captura']]
        if capturas:
            fila_base = 0 if self.color == 'negro' else 7
            capturas.sort(key=lambda m: abs(m['fin'][0] - fila_base))
            mejor_mov = capturas[0]
        else:
            mejor_mov = random.choice(movs)
        logica.ejecutar_movimiento(mejor_mov['inicio'][0], mejor_mov['inicio'][1], mejor_mov['fin'][0], mejor_mov['fin'][1])

    def mover_normal(self, logica):
        movs = self.obtener_movimientos_color(logica, self.color)
        if not movs: return
        capturas = [m for m in movs if m['captura']]
        if capturas:
            capturas.sort(key=lambda m: m['valor_captura'], reverse=True)
            mejor_mov = capturas[0]
        else:
            mejor_mov = random.choice(movs)
        logica.ejecutar_movimiento(mejor_mov['inicio'][0], mejor_mov['inicio'][1], mejor_mov['fin'][0], mejor_mov['fin'][1])

    def mover_avanzado(self, logica):
        movs = self.obtener_movimientos_color(logica, self.color)
        if not movs: return
        mejor_mov = None
        max_score = -9999
        for m in movs:
            score = 0
            if m['captura']:
                score += m['valor_captura'] * 10
                pd = logica.tablero.matriz[m['fin'][0]][m['fin'][1]]
                if pd and pd.nombre == 'Peon':
                    avance = (7 - m['fin'][0]) if pd.color == 'blanco' else m['fin'][0]
                    score += avance * 5 
            if score > max_score:
                max_score = score
                mejor_mov = m
            elif score == max_score:
                if random.choice([True, False]): mejor_mov = m
        logica.ejecutar_movimiento(mejor_mov['inicio'][0], mejor_mov['inicio'][1], mejor_mov['fin'][0], mejor_mov['fin'][1])

    # ==========================================
    # NIVEL 4: PROFESIONAL (Con Logs y Optimización)
    # ==========================================
    def mover_profesional(self, logica):
        movs = self.obtener_movimientos_color(logica, self.color)
        if not movs: return
        
        mejor_mov = None
        mejor_valor = -math.inf
        self.nodos_evaluados = 0
        
        oponente_color = 'blanco' if self.color == 'negro' else 'negro'
        piezas_oponente = [p for f in logica.tablero.matriz for p in f if p and p.color == oponente_color]
        valor_total_oponente = sum(p.valor for p in piezas_oponente)
        modo_caceria = valor_total_oponente <= 8 or len(piezas_oponente) <= 3
        
        if modo_caceria:
            print(" -> [MODO CACERÍA ACTIVADO] Oponente débil. Ajustando algoritmo para acorralar al Rey...")

        print(f" -> Iniciando escaneo Minimax (Profundidad 3)... Evaluando {len(movs)} ramas principales.")

        for m in movs:
            p, pd = self.simular_mov(logica.tablero, m)
            # Llamada recursiva Minimax
            valor = self.minimax(logica, 3, False, -math.inf, math.inf, modo_caceria)
            self.deshacer_mov(logica.tablero, m, p, pd)
            
            # Mostramos en consola el cálculo matemático de las ramas
            if valor > -10000: # Evitar mostrar movimientos que llevan a un mate inmediato en contra
                print(f"  ├─ Rama evaluada: {m['inicio']}->{m['fin']} | Valor Matemático: {valor:.1f}")

            if valor > mejor_valor:
                mejor_valor = valor
                mejor_mov = m
            elif valor == mejor_valor:
                if random.choice([True, False]): mejor_mov = m
        
        print(f"  └─> [RESULTADO] Nodos de futuros posibles evaluados: {self.nodos_evaluados}")
        print(f"  └─> Decisión Profesional: {mejor_mov['inicio']}->{mejor_mov['fin']} (Score: {mejor_valor:.1f})")
        logica.ejecutar_movimiento(mejor_mov['inicio'][0], mejor_mov['inicio'][1], mejor_mov['fin'][0], mejor_mov['fin'][1])

    def minimax(self, logica, profundidad, maximizando, alfa, beta, modo_caceria):
        self.nodos_evaluados += 1 # Contamos este cálculo

        if profundidad == 0:
            return self.evaluar_tablero(logica.tablero, modo_caceria)
            
        color_actual = self.color if maximizando else ('blanco' if self.color == 'negro' else 'negro')
        
        turno_original = logica.turno_actual
        logica.turno_actual = color_actual
        movs = self.obtener_movimientos_color(logica, color_actual)
        logica.turno_actual = turno_original
        
        if not movs:
            if logica.esta_en_jaque(color_actual):
                return -20000 if maximizando else 20000
            return 0
            
        if maximizando:
            max_eval = -math.inf
            for m in movs:
                p, pd = self.simular_mov(logica.tablero, m)
                ev = self.minimax(logica, profundidad - 1, False, alfa, beta, modo_caceria)
                self.deshacer_mov(logica.tablero, m, p, pd)
                max_eval = max(max_eval, ev)
                alfa = max(alfa, ev)
                if beta <= alfa: break # Poda Alfa-Beta funcionando a tope
            return max_eval
        else:
            min_eval = math.inf
            for m in movs:
                p, pd = self.simular_mov(logica.tablero, m)
                ev = self.minimax(logica, profundidad - 1, True, alfa, beta, modo_caceria)
                self.deshacer_mov(logica.tablero, m, p, pd)
                min_eval = min(min_eval, ev)
                beta = min(beta, ev)
                if beta <= alfa: break
            return min_eval

    def evaluar_tablero(self, tablero, modo_caceria):
        score = 0
        f_rey_ia, c_rey_ia = 0, 0
        f_rey_en, c_rey_en = 0, 0

        for f in range(8):
            for c in range(8):
                p = tablero.matriz[f][c]
                if p:
                    val = p.valor
                    if p.color == self.color:
                        score += val
                        if p.nombre == 'Rey': f_rey_ia, c_rey_ia = f, c
                    else:
                        score -= val
                        if p.nombre == 'Rey': f_rey_en, c_rey_en = f, c

        if modo_caceria:
            dist_centro_en = max(abs(f_rey_en - 3.5), abs(c_rey_en - 3.5))
            score += dist_centro_en * 2
            dist_entre_reyes = abs(f_rey_ia - f_rey_en) + abs(c_rey_ia - c_rey_en)
            score += (14 - dist_entre_reyes) * 1.5

        return score

    def simular_mov(self, tablero, mov):
        f_ini, c_ini = mov['inicio']
        f_fin, c_fin = mov['fin']
        p = tablero.matriz[f_ini][c_ini]
        pd = tablero.matriz[f_fin][c_fin]
        tablero.matriz[f_fin][c_fin] = p
        tablero.matriz[f_ini][c_ini] = None
        return p, pd

    def deshacer_mov(self, tablero, mov, p, pd):
        f_ini, c_ini = mov['inicio']
        f_fin, c_fin = mov['fin']
        tablero.matriz[f_ini][c_ini] = p
        tablero.matriz[f_fin][c_fin] = pd