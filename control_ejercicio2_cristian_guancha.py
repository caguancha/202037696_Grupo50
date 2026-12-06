# ESCENARIO 2: Refactorizado
presion = 1.5

for lectura in range(10):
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
