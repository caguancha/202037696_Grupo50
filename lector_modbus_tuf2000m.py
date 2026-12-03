# -*- coding: utf-8 -*-
"""
Modulo de Mapeo y Consulta Modbus RTU - Sensor TUF-2000M (Tarea 3)
Autor: Franklin Hernan Guerrero Tapasco
Curso: Lenguajes Interpretados - UNAD (Grupo 50)
Estandar: PEP 8
"""

# Diccionario anidado limpio que modela el mapa de memoria Modbus del sensor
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
    """
    Realiza una consulta no destructiva en el mapa de memoria mediante .get().
    Previene de forma deterministica excepciones de tipo KeyError.
    """
    registro = MAPA_MODBUS_TUF2000M.get(direccion_hex)

    if registro is None:
        return {
            "exito": False,
            "direccion": direccion_hex,
            "mensaje": f"Direccion '{direccion_hex}' no existe en mapa Modbus (Sistema estable)",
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
    """
    Ejecuta un ciclo de consultas con limite numerico para evitar bucles infinitos.
    """
    resultados = []
    contador = 0

    for d in direcciones:
        if contador >= max_consultas:
            break
        res = consultar_registro_modbus(d)
        resultados.append(res)
        contador += 1

    return resultados


if __name__ == "__main__":
    print("=== TEST INDEPENDIENTE MODULO TAREA 3 (TUF-2000M) ===")
    test_dirs = ["0x01", "0x03", "0x99"]
    for item in ciclo_consultas_controlado(test_dirs):
        print(item)
