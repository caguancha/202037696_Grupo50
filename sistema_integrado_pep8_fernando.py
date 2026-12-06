"""Sistema Integrado de Monitoreo y Control Industrial (Grupo 50).

Integra control de bombeo hidroeléctrico, consulta de registros SCADA
Eastron SDM630 y validación rápida de frecuencia en inversores solares.
"""

REGISTROS_SDM630 = {
    "0x00": {
        "phase": "L1",
        "data_format": "Float32",
        "alarm_threshold": 250.0,
        "unit": "V",
    },
    "0x06": {
        "phase": "L1",
        "data_format": "Float32",
        "alarm_threshold": 100.0,
        "unit": "A",
    },
    "0x46": {
        "phase": "System",
        "data_format": "Float32",
        "alarm_threshold": 52.0,
        "unit": "Hz",
    },
}


def simular_bombeo_hidroelectrico(nivel_inicial=10, max_ciclos=15):
    """Simula el control de nivel del tanque con sensor ultrasónico."""
    nivel = nivel_inicial
    monitoreo = True
    ciclos = 0

    print("\n--- INICIANDO SIMULACIÓN DE BOMBEO HIDROELÉCTRICO ---")
    while monitoreo and ciclos < max_ciclos:
        ciclos += 1
        print(f"[Ciclo {ciclos}] Lectura sensor de nivel: {nivel}%")

        if nivel == 0 or nivel == 100:
            print("ERROR: Falla crítica de lectura del sensor.")
            monitoreo = False
        elif nivel < 15:
            print("Control: Bomba encendida - Nivel bajo.")
            nivel += 5
        elif 15 <= nivel <= 85:
            print("Control: Operación hidráulica normal.")
            nivel += 2
        else:
            print("Control: Bomba apagada - Tanque lleno.")
            nivel -= 4


def consultar_registro_scada():
    """Consulta segura de registros del analizador Eastron SDM630."""
    intentos_fallidos = 0
    max_intentos = 3

    print("\n--- INTERFAZ SCADA: CONSULTA DE REGISTROS (SDM630) ---")
    while intentos_fallidos < max_intentos:
        prompt = "Ingrese dirección hexadecimal (0x00, 0x06, 0x46): "
        direccion = input(prompt).strip()
        datos = REGISTROS_SDM630.get(direccion)

        if datos is not None:
            print(f"Fase: {datos['phase']} | Formato: {datos['data_format']}")
            print(
                f"Umbral alarma: {datos['alarm_threshold']} {datos['unit']}"
            )
            return

        intentos_fallidos += 1
        print(f"ALERTA: Dirección '{direccion}' no encontrada.")

    print("TERMINAL BLOQUEADA: Exceso de intentos erróneos.")


def validar_frecuencia_red(frecuencias_nodo):
    """Valida frecuencias de inversores solares con complejidad O(1)."""
    for frecuencia in frecuencias_nodo:
        if frecuencia < 59.5 or frecuencia > 60.5:
            print("DESFASE DETECTADO EN EL INVERSOR SOLAR")
            return True
    return False


if __name__ == "__main__":
    simular_bombeo_hidroelectrico()
    historial_frecuencia = [60.1, 59.9, 60.0, 59.6, 60.4] * 800
    validar_frecuencia_red(historial_frecuencia)
    consultar_registro_scada()
