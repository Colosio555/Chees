# ==========================================
# tablero.py: Maneja la matriz y posición inicial
# ==========================================
from piezas import Peon, Torre, Caballo, Alfil, Reina, Rey

class Tablero:
    def __init__(self):
        self.matriz = [[None for _ in range(8)] for _ in range(8)]
        self.configurar_inicio()

    def configurar_inicio(self):
        for c in range(8):
            self.matriz[1][c] = Peon('negro')
            self.matriz[6][c] = Peon('blanco')
        
        orden = [Torre, Caballo, Alfil, Reina, Rey, Alfil, Caballo, Torre]
        for c in range(8):
            self.matriz[0][c] = orden[c]('negro')
            self.matriz[7][c] = orden[c]('blanco')

    def mover_pieza(self, f_inicio, c_inicio, f_fin, c_fin):
        pieza = self.matriz[f_inicio][c_inicio]
        self.matriz[f_fin][c_fin] = pieza
        self.matriz[f_inicio][c_inicio] = None
        if pieza:
            pieza.movimientos_realizados += 1