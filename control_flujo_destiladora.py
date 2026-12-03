# -*- coding: utf-8 -*-
"""
Modulo de Control de Caudal en Destiladora de Bioetanol (Tarea 2)
Autor: Franklin Hernan Guerrero Tapasco
Curso: Lenguajes Interpretados - UNAD (Grupo 50)
Estandar: PEP 8
"""


def simular_control_caudal(caudal_inicial: float, max_ciclos: int = 50) -> list:
    """
    Simula el lazo de control de caudal para destilacion de bioetanol.
    Aplica la jerarquia estricta de condiciones de seguridad de hardware.
    """
    caudal = float(caudal_inicial)
    historial_control = []

    for ciclo in range(1, max_ciclos + 1):
        # 1. Condicion critica de maxima prioridad: Watchdog de turbulencia
        if caudal > 25.0:
            estado = "PARO DE EMERGENCIA: Turbulencia destructiva (> 25 L/min)"
            accion = "VALVULAS_ALIVIO_ABIERTAS"
            historial_control.append((ciclo, caudal, estado, accion))
            break

        # 2. Control corrector por debajo del rango optimo (< 12.0 L/min)
        elif caudal < 12.0:
            caudal += 1.5
            estado = "Subcaudal en linea. Abriendo electrovalvula (+1.5 L/min)"
            accion = "ABRIR_ELECTROVALVULA"

        # 3. Operacion nominal en zona muerta estable (12.0 a 18.0 L/min)
        elif 12.0 <= caudal <= 18.0:
            caudal += 0.1  # Microajuste fino para preservar la vida util del actuador
            estado = "Zona de operacion optima. Microajuste fino (+0.1 L/min)"
            accion = "ZONA_ESTABLE_NOMINAL"

        # 4. Control corrector por sobrecaudal (> 18.0 L/min)
        else:
            caudal -= 2.0
            estado = "Sobrecaudal en linea. Cierre progresivo compuerta (-2.0 L/min)"
            accion = "CERRAR_COMPUERTA"

        historial_control.append((ciclo, round(caudal, 2), estado, accion))

    return historial_control


if __name__ == "__main__":
    print("=== TEST INDEPENDIENTE MODULO TAREA 2 ===")
    trazas = simular_control_caudal(10.5, max_ciclos=6)
    for c, q, est, acc in trazas:
        print(f"Ciclo {c:02d} | Caudal: {q:5.2f} L/min | {acc}")
