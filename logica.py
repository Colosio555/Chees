# ==========================================
# logica.py: Reglas, turnos, validaciones y coronación
# ==========================================
from piezas import Torre, Reina, Caballo, Alfil
import random

class LogicaJuego:
    def __init__(self, tablero):
        self.tablero = tablero
        self.turno_actual = 'blanco'
        self.contador_movimientos = 1
        
        # Dificultades predeterminadas (se actualizan desde la interfaz)
        self.dificultad_blancas = 'profesional'
        self.dificultad_negras = 'normal'

    def cambiar_turno(self):
        self.turno_actual = 'negro' if self.turno_actual == 'blanco' else 'blanco'
        if self.turno_actual == 'blanco':
            self.contador_movimientos += 1

    def encontrar_rey(self, color):
        for f in range(8):
            for c in range(8):
                pieza = self.tablero.matriz[f][c]
                if pieza and pieza.nombre == 'Rey' and pieza.color == color:
                    return f, c
        return None

    def esta_en_jaque(self, color):
        pos_rey = self.encontrar_rey(color)
        if not pos_rey:
            return False
        f_rey, c_rey = pos_rey
        color_rival = 'negro' if color == 'blanco' else 'blanco'
        
        for f in range(8):
            for c in range(8):
                pieza = self.tablero.matriz[f][c]
                if pieza and pieza.color == color_rival:
                    movs = pieza.obtener_movimientos_posibles(self.tablero, f, c)
                    if (f_rey, c_rey) in movs:
                        return True
        return False

    def es_jaque_mate(self, color):
        if not self.esta_en_jaque(color):
            return False
        for f in range(8):
            for c in range(8):
                pieza = self.tablero.matriz[f][c]
                if pieza and pieza.color == color:
                    if len(self.obtener_movimientos_legales(f, c)) > 0:
                        return False
        return True

    def es_ahogado(self, color):
        if self.esta_en_jaque(color):
            return False
        for f in range(8):
            for c in range(8):
                pieza = self.tablero.matriz[f][c]
                if pieza and pieza.color == color:
                    if len(self.obtener_movimientos_legales(f, c)) > 0:
                        return False
        return True

    def obtener_movimientos_legales(self, fila, col):
        pieza = self.tablero.matriz[fila][col]
        if not pieza or pieza.color != self.turno_actual:
            return []

        movimientos_crudos = pieza.obtener_movimientos_posibles(self.tablero, fila, col)
        movimientos_legales = []

        for mf, mc in movimientos_crudos:
            pieza_destino_temp = self.tablero.matriz[mf][mc]
            self.tablero.matriz[mf][mc] = pieza
            self.tablero.matriz[fila][col] = None
            
            if not self.esta_en_jaque(self.turno_actual):
                movimientos_legales.append((mf, mc))
            
            self.tablero.matriz[fila][col] = pieza
            self.tablero.matriz[mf][mc] = pieza_destino_temp

        if pieza.nombre == 'Rey' and pieza.movimientos_realizados == 0:
            torre_der = self.tablero.matriz[fila][7]
            if isinstance(torre_der, Torre) and torre_der.movimientos_realizados == 0:
                if self.tablero.matriz[fila][5] is None and self.tablero.matriz[fila][6] is None:
                    movimientos_legales.append((fila, 6))
        
        return movimientos_legales

    def ejecutar_movimiento(self, f_inicio, c_inicio, f_fin, c_fin):
        pieza = self.tablero.matriz[f_inicio][c_inicio]
        
        if pieza and pieza.nombre == 'Rey' and abs(c_fin - c_inicio) == 2:
            if c_fin == 6: 
                self.tablero.mover_pieza(f_inicio, 7, f_inicio, 5)

        self.tablero.mover_pieza(f_inicio, c_inicio, f_fin, c_fin)
        
        # --- REGLA DE CORONAR BASADA EN DIFICULTAD ---
        pieza_movida = self.tablero.matriz[f_fin][c_fin]
        if pieza_movida and pieza_movida.nombre == 'Peon':
            if (pieza_movida.color == 'blanco' and f_fin == 0) or (pieza_movida.color == 'negro' and f_fin == 7):
                dificultad = self.dificultad_blancas if pieza_movida.color == 'blanco' else self.dificultad_negras
                nueva_pieza = self.obtener_pieza_promocion(pieza_movida.color, dificultad)
                self.tablero.matriz[f_fin][c_fin] = nueva_pieza

        self.cambiar_turno()

    def obtener_pieza_promocion(self, color, dificultad):
        # Principiante: Completamente aleatorio
        if dificultad == 'principiante':
            return random.choice([Caballo, Alfil, Torre, Reina])(color)
            
        # Normal: Cualquier pieza que haya perdido (o azar si tiene todas)
        elif dificultad == 'normal':
            piezas_actuales = [p.nombre for fila in self.tablero.matriz for p in fila if p and p.color == color]
            faltantes = []
            if piezas_actuales.count('Caballo') < 2: faltantes.append(Caballo)
            if piezas_actuales.count('Alfil') < 2: faltantes.append(Alfil)
            if piezas_actuales.count('Torre') < 2: faltantes.append(Torre)
            if piezas_actuales.count('Reina') < 1: faltantes.append(Reina)
            
            if faltantes:
                return random.choice(faltantes)(color)
            else:
                return random.choice([Caballo, Alfil, Torre, Reina])(color)
                
        # Avanzado y Profesional (y humano por defecto): Siempre Reina
        else:
            return Reina(color)