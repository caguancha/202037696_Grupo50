# -*- coding: utf-8 -*-
"""Sistema Integrado - Grupo 50 (Tarea 5)."""

# --- Bloque 1: Control de presion (Escenario 2) ---
# Probamos 10 lecturas seguidas para ver como reacciona la presion
presion = 1.5

for _ in range(10):
    if presion >= 6.0:
        print("CRÍTICO: Ruptura inminente. Abortar.")
        break
    elif presion < 2.0:
        print("Acción: Inyectando presión a la red")
        presion += 0.5
    elif 2.0 <= presion <= 4.5:
        print("Acción: Flujo nominal estabilizado")
        presion += 0.1
    else:
        print("Acción: Purga de emergencia abierta")
        presion -= 0.8


# --- Bloque 2: Diccionario MPPT Phocos ---
# Guardamos datos basicos de cada canal en un diccionario
mppt_phocos = {
    "0x10": {
        "hardware_source": "PV_ARRAY",
        "max_safe_value": 150.0,
        "system_flag": True,
    },
    "0x11": {
        "hardware_source": "BATTERY",
        "max_safe_value": 60.0,
        "system_flag": True,
    },
    "0x15": {
        "hardware_source": "LOAD_RELAY",
        "max_safe_value": 20.0,
        "system_flag": False,
    },
}
print(mppt_phocos)


# --- Bloque 3: Control de caudal en bioetanol (Tarea 2) ---
def simular_control_caudal(caudal_inicial: float, max_ciclos: int = 50) -> list:
    """Simula el control de caudal para destilacion de bioetanol."""
    caudal = float(caudal_inicial)
    historial_control = []

    for ciclo in range(1, max_ciclos + 1):
        # Si pasa de 25 cortamos de una para evitar problemas
        if caudal > 25.0:
            estado = "PARO DE EMERGENCIA: Turbulencia destructiva (> 25 L/min)"
            accion = "VALVULAS_ALIVIO_ABIERTAS"
            historial_control.append((ciclo, caudal, estado, accion))
            break
        elif caudal < 12.0:
            caudal += 1.5
            estado = "Subcaudal en linea. Abriendo electrovalvula (+1.5 L/min)"
            accion = "ABRIR_ELECTROVALVULA"
        elif 12.0 <= caudal <= 18.0:
            # Pequeno ajuste para no mover brusco la valvula
            caudal += 0.1
            estado = "Zona de operacion optima. Microajuste fino (+0.1 L/min)"
            accion = "ZONA_ESTABLE_NOMINAL"
        else:
            caudal -= 2.0
            estado = "Sobrecaudal en linea. Cierre progresivo compuerta (-2.0 L/min)"
            accion = "CERRAR_COMPUERTA"

        historial_control.append((ciclo, round(caudal, 2), estado, accion))

    return historial_control


# --- Bloque 4: Mapa y consulta Modbus TUF-2000M (Tarea 3) ---
MAPA_MODBUS_TUF2000M = {
    "0x01": {
        "variable": "Caudal Instantaneo",
        "unit": "m3/h",
        "multiplier": 0.1,
        "modbus_type": "Holding Register",
    },
    "0x03": {
        "variable": "Velocidad del Fluido",
        "unit": "m/s",
        "multiplier": 0.01,
        "modbus_type": "Input Register",
    },
    "0x09": {
        "variable": "Totalizador Positivo",
        "unit": "m3",
        "multiplier": 1.0,
        "modbus_type": "Holding Register",
    },
}


def consultar_registro_modbus(direccion_hex: str) -> dict:
    """Consulta un registro del mapa Modbus usando .get()."""
    registro = MAPA_MODBUS_TUF2000M.get(direccion_hex)

    if registro is None:
        return {
            "exito": False,
            "direccion": direccion_hex,
            "mensaje": (
                f"Direccion '{direccion_hex}' no existe en mapa Modbus "
                "(Sistema estable)"
            ),
        }

    return {
        "exito": True,
        "direccion": direccion_hex,
        "variable": registro.get("variable", "N/D"),
        "unidad": registro.get("unit", "N/D"),
        "multiplicador": registro.get("multiplier", 1.0),
        "tipo_modbus": registro.get("modbus_type", "N/D"),
    }


def ciclo_consultas_controlado(direcciones: list, max_consultas: int = 5) -> list:
    """Consulta una lista de direcciones con tope de intentos."""
    resultados = []
    contador = 0

    for d in direcciones:
        if contador >= max_consultas:
            break
        res = consultar_registro_modbus(d)
        resultados.append(res)
        contador += 1

    return resultados


# --- Bloque 5: Histeresis de presion hidraulica (Tarea 4) ---
def evaluar_histeresis_presion(
    lectura_actual,
    historico_presiones: list,
    umbral_alerta: float = 15.0,
    umbral_subpresion: float = 12.0,
) -> tuple:
    """Evalua la presion y guarda el dato directo en la lista."""
    try:
        valor_presion = float(lectura_actual)
    except (ValueError, TypeError):
        return "ERROR_TIPO_DATO", False

    # Agregamos directo a la lista para no copiar todo otra vez
    historico_presiones.append(valor_presion)

    if valor_presion > umbral_alerta:
        estado = "ALERTA_SOBREPRESION"
        alerta_activa = True
    elif valor_presion < umbral_subpresion:
        estado = "ALERTA_SUBPRESION"
        alerta_activa = True
    else:
        estado = "ZONA_SEGURA"
        alerta_activa = False

    return estado, alerta_activa


# --- Bloque 6: Bombeo, SCADA SDM630 y frecuencia ---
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
    """Simula el nivel del tanque y el encendido de la bomba."""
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


def consultar_registro_scada(direccion_manual=None):
    """Consulta registros del SDM630 con limite de 3 intentos."""
    intentos_fallidos = 0
    max_intentos = 3

    print("\n--- INTERFAZ SCADA: CONSULTA DE REGISTROS (SDM630) ---")
    while intentos_fallidos < max_intentos:
        # Si no pasan direccion por parametro, pedimos por teclado
        if direccion_manual is None:
            prompt = "Ingrese dirección hexadecimal (0x00, 0x06, 0x46): "
            direccion = input(prompt).strip()
        else:
            direccion = str(direccion_manual).strip()

        datos = REGISTROS_SDM630.get(direccion)

        if datos is not None:
            print(f"Fase: {datos['phase']} | Formato: {datos['data_format']}")
            print(
                f"Umbral alarma: {datos['alarm_threshold']} {datos['unit']}"
            )
            return

        intentos_fallidos += 1
        print(f"ALERTA: Dirección '{direccion}' no encontrada.")
        if direccion_manual is not None:
            break

    print("TERMINAL BLOQUEADA: Exceso de intentos erróneos.")


def validar_frecuencia_red(frecuencias_nodo):
    """Revisa si hay algun desfase fuera del rango 59.5 a 60.5."""
    for frecuencia in frecuencias_nodo:
        if frecuencia < 59.5 or frecuencia > 60.5:
            print("DESFASE DETECTADO EN EL INVERSOR SOLAR")
            return True
    return False


if __name__ == "__main__":
    # Pruebas rapidas de cada modulo sin bloquear ejecuciones automaticas
    trazas = simular_control_caudal(10.5, max_ciclos=6)
    for c, q, _, acc in trazas:
        print(f"Ciclo {c:02d} | Caudal: {q:5.2f} L/min | {acc}")

    for item in ciclo_consultas_controlado(["0x01", "0x03", "0x99"]):
        print(item)

    buffer_presion = [13.5, 14.2]
    est, al = evaluar_histeresis_presion(16.2, buffer_presion)
    print(f"Estado: {est} | Alerta: {al} | Buffer: {buffer_presion}")

    simular_bombeo_hidroelectrico()
    historial_frecuencia = [60.1, 59.9, 60.0, 59.6, 60.4] * 800
    validar_frecuencia_red(historial_frecuencia)

   