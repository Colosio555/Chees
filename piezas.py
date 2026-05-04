# ==========================================
# piezas.py: Define el comportamiento de cada pieza
# ==========================================

class Pieza:
    def __init__(self, color, nombre, valor):
        self.color = color
        self.nombre = nombre
        self.valor = valor
        self.movimientos_realizados = 0

    def obtener_movimientos_posibles(self, tablero, fila, col):
        return []

class Peon(Pieza):
    def __init__(self, color):
        super().__init__(color, 'Peon', 1)

    def obtener_movimientos_posibles(self, tablero, fila, col):
        movimientos = []
        direccion = -1 if self.color == 'blanco' else 1
        
        if 0 <= fila + direccion < 8 and tablero.matriz[fila + direccion][col] is None:
            movimientos.append((fila + direccion, col))
            if self.movimientos_realizados == 0 and 0 <= fila + 2*direccion < 8 and tablero.matriz[fila + 2*direccion][col] is None:
                movimientos.append((fila + 2*direccion, col))
        
        para_capturar = [(fila + direccion, col - 1), (fila + direccion, col + 1)]
        for f, c in para_capturar:
            if 0 <= f < 8 and 0 <= c < 8:
                pieza_destino = tablero.matriz[f][c]
                if pieza_destino is not None and pieza_destino.color != self.color:
                    movimientos.append((f, c))
        return movimientos

class Caballo(Pieza):
    def __init__(self, color):
        super().__init__(color, 'Caballo', 2) # Valor actualizado a 2

    def obtener_movimientos_posibles(self, tablero, fila, col):
        movimientos = []
        saltos = [(-2,-1), (-2,1), (-1,-2), (-1,2), (1,-2), (1,2), (2,-1), (2,1)]
        for df, dc in saltos:
            f, c = fila + df, col + dc
            if 0 <= f < 8 and 0 <= c < 8:
                destino = tablero.matriz[f][c]
                if destino is None or destino.color != self.color:
                    movimientos.append((f, c))
        return movimientos

def obtener_movimientos_deslizantes(pieza, tablero, fila, col, direcciones):
    movimientos = []
    for df, dc in direcciones:
        f, c = fila + df, col + dc
        while 0 <= f < 8 and 0 <= c < 8:
            destino = tablero.matriz[f][c]
            if destino is None:
                movimientos.append((f, c))
            elif destino.color != pieza.color:
                movimientos.append((f, c))
                break
            else:
                break
            f += df
            c += dc
    return movimientos

class Torre(Pieza):
    def __init__(self, color):
        super().__init__(color, 'Torre', 3) # Valor actualizado a 3

    def obtener_movimientos_posibles(self, tablero, fila, col):
        direcciones = [(-1,0), (1,0), (0,-1), (0,1)]
        return obtener_movimientos_deslizantes(self, tablero, fila, col, direcciones)

class Alfil(Pieza):
    def __init__(self, color):
        super().__init__(color, 'Alfil', 3) # Valor actualizado a 3

    def obtener_movimientos_posibles(self, tablero, fila, col):
        direcciones = [(-1,-1), (-1,1), (1,-1), (1,1)]
        return obtener_movimientos_deslizantes(self, tablero, fila, col, direcciones)

class Reina(Pieza):
    def __init__(self, color):
        super().__init__(color, 'Reina', 4) # Valor actualizado a 4

    def obtener_movimientos_posibles(self, tablero, fila, col):
        direcciones = [(-1,0), (1,0), (0,-1), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)]
        return obtener_movimientos_deslizantes(self, tablero, fila, col, direcciones)

class Rey(Pieza):
    def __init__(self, color):
        super().__init__(color, 'Rey', 5) # Valor actualizado a 5

    def obtener_movimientos_posibles(self, tablero, fila, col):
        movimientos = []
        direcciones = [(-1,0), (1,0), (0,-1), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)]
        for df, dc in direcciones:
            f, c = fila + df, col + dc
            if 0 <= f < 8 and 0 <= c < 8:
                destino = tablero.matriz[f][c]
                if destino is None or destino.color != self.color:
                    movimientos.append((f, c))
        return movimientos