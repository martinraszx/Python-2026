TEMP_MIN = -50.0
TEMP_MAX = 60.0


# === FUNCIONES DE ENTRADA Y VALIDACIÓN ===

def leer_cantidad_dias() -> int:
    """Solicita y valida que el mes tenga 28, 30 o 31 días."""
    while True:
        try:
            dias = int(input("Ingrese la cantidad de días del mes (28, 30 o 31): "))
            if dias in (28, 30, 31):
                return dias
            print("Cantidad inválida. Debe ingresar 28, 30 o 31.")
        except ValueError:
            print("Entrada inválida. Por favor, ingrese un número entero.")


def leer_temperatura_valida(dia: int) -> float:
    """Solicita una temperatura para un día y valida que esté entre -50 °C y 60 °C."""
    while True:
        try:
            entrada = input(
                f"Ingrese temperatura del día {dia} ({TEMP_MIN:.0f} a {TEMP_MAX:.0f} °C): "
            ).strip().replace(",", ".")
            temp = float(entrada)
            if TEMP_MIN <= temp <= TEMP_MAX:
                return temp
            print(f"Valor inválido. Ingrese un número entre {TEMP_MIN:.0f} y {TEMP_MAX:.0f} °C.")
        except ValueError:
            print("Entrada inválida. Por favor, ingrese un número válido.")


def leer_dia_valido(max_dias: int) -> int:
    """Solicita un número de día y valida que esté entre 1 y max_dias."""
    while True:
        try:
            dia = int(input(f"Ingrese un día (1-{max_dias}): "))
            if 1 <= dia <= max_dias:
                return dia
            print(f"Día inválido. Debe estar entre 1 y {max_dias}.")
        except ValueError:
            print("Entrada inválida. Por favor, ingrese un número entero.")


# === FUNCIONES PRINCIPALES DEL SISTEMA ===

def cargar_temperaturas(cant_dias: int) -> list[float]:
    """Carga todas las temperaturas del mes y las devuelve en una lista."""
    print("\n--- CARGA DE TEMPERATURAS ---")
    temperaturas = []
    for dia in range(1, cant_dias + 1):
        temperaturas.append(leer_temperatura_valida(dia))
    return temperaturas


def mostrar_temperaturas(temperaturas: list[float]) -> None:
    """Muestra cada día junto con su temperatura registrada."""
    print("\n--- TEMPERATURAS DEL MES ---")
    for indice, temp in enumerate(temperaturas, start=1):
        print(f"Día {indice:2d}: {temp:6.2f} °C")


def calcular_promedio(temperaturas: list[float]) -> float:
    """Calcula y retorna el promedio mensual de temperaturas."""
    return sum(temperaturas) / len(temperaturas)


def buscar_max_min(temperaturas: list[float]) -> tuple[float, int, float, int]:
    """
    Busca la temperatura máxima y mínima junto con el día en que ocurrieron.
    Retorna una tupla: (max_temp, dia_max, min_temp, dia_min).
    """
    max_temp = temperaturas[0]
    dia_max = 1
    min_temp = temperaturas[0]
    dia_min = 1

    for i in range(1, len(temperaturas)):
        if temperaturas[i] > max_temp:
            max_temp = temperaturas[i]
            dia_max = i + 1
        if temperaturas[i] < min_temp:
            min_temp = temperaturas[i]
            dia_min = i + 1

    return max_temp, dia_max, min_temp, dia_min


def clasificar_temperaturas(temperaturas: list[float]) -> tuple[int, int, int]:
    """
    Cuenta cuántos días fueron bajo cero, templados y calurosos.
    Retorna una tupla: (bajo_cero, templados, calurosos).
    """
    bajo_cero = 0
    templados = 0
    calurosos = 0

    for temp in temperaturas:
        if temp < 0:
            bajo_cero += 1
        elif temp <= 25:
            templados += 1
        else:
            calurosos += 1

    return bajo_cero, templados, calurosos


def copiar_lista(origen: list[float]) -> list[float]:
    """Devuelve una copia independiente de la lista para no alterar la original."""
    return origen.copy()


def ordenar_lista_burbuja(lista: list[float]) -> None:
    """Ordena una lista de menor a mayor usando el método de la burbuja (Bubble Sort)."""
    n = len(lista)
    for i in range(n - 1):
        for j in range(n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]


def calcular_mediana(temperaturas: list[float]) -> float:
    """Calcula la mediana ordenando una copia auxiliar de las temperaturas."""
    copia = copiar_lista(temperaturas)
    ordenar_lista_burbuja(copia)
    n = len(copia)
    mitad = n // 2

    if n % 2 == 0:
        # Mes con cantidad par de días (28 o 30): promedio de los dos valores centrales
        return (copia[mitad - 1] + copia[mitad]) / 2
    else:
        # Mes con cantidad impar de días (31): valor exacto del centro
        return copia[mitad]


def consultar_dia(temperaturas: list[float]) -> None:
    """Permite consultar la temperatura de un día específico."""
    dia = leer_dia_valido(len(temperaturas))
    print(f"La temperatura del día {dia} fue: {temperaturas[dia - 1]:.2f} °C")


def mostrar_dias_sobre_promedio(temperaturas: list[float]) -> None:
    """Muestra todos los días cuya temperatura superó el promedio mensual."""
    promedio = calcular_promedio(temperaturas)
    print(f"\n--- DÍAS SOBRE EL PROMEDIO ({promedio:.2f} °C) ---")

    hay_dias = False
    for dia, temp in enumerate(temperaturas, start=1):
        if temp > promedio:
            print(f"Día {dia:2d}: {temp:6.2f} °C")
            hay_dias = True

    if not hay_dias:
        print("Ningún día superó la temperatura promedio.")


def modificar_temperatura(temperaturas: list[float]) -> None:
    """Permite modificar la temperatura registrada de un día en particular."""
    dia = leer_dia_valido(len(temperaturas))
    print(f"Temperatura actual del día {dia}: {temperaturas[dia - 1]:.2f} °C")
    temperaturas[dia - 1] = leer_temperatura_valida(dia)
    print(f"Temperatura del día {dia} actualizada correctamente.")


# === MENÚ PRINCIPAL ===

def main() -> None:
    print("=== REGISTRO DE TEMPERATURAS MENSUALES ===\n")

    cant_dias = leer_cantidad_dias()
    temperaturas = cargar_temperaturas(cant_dias)

    while True:
        print("\n=== MENÚ DE OPCIONES ===")
        print("1. Mostrar todas las temperaturas")
        print("2. Ver promedio, máxima, mínima y mediana")
        print("3. Clasificación de temperaturas")
        print("4. Consultar temperatura de un día")
        print("5. Mostrar temperaturas ordenadas (menor a mayor)")
        print("6. Mostrar días que superaron el promedio")
        print("7. Modificar la temperatura de un día")
        print("8. Salir")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            mostrar_temperaturas(temperaturas)

        elif opcion == "2":
            promedio = calcular_promedio(temperaturas)
            max_temp, dia_max, min_temp, dia_min = buscar_max_min(temperaturas)
            mediana = calcular_mediana(temperaturas)

            print("\n--- ESTADÍSTICAS DEL MES ---")
            print(f"Temperatura promedio: {promedio:.2f} °C")
            print(f"Temperatura máxima:   {max_temp:.2f} °C (Día {dia_max})")
            print(f"Temperatura mínima:   {min_temp:.2f} °C (Día {dia_min})")
            print(f"Temperatura mediana:  {mediana:.2f} °C")

        elif opcion == "3":
            bajo_cero, templados, calurosos = clasificar_temperaturas(temperaturas)

            print("\n--- CLASIFICACIÓN DE TEMPERATURAS ---")
            print(f"Días bajo cero (< 0 °C):      {bajo_cero}")
            print(f"Días templados (0 a 25 °C):   {templados}")
            print(f"Días calurosos (> 25 °C):     {calurosos}")

        elif opcion == "4":
            consultar_dia(temperaturas)

        elif opcion == "5":
            copia_ordenada = copiar_lista(temperaturas)
            ordenar_lista_burbuja(copia_ordenada)

            print("\n--- TEMPERATURAS ORDENADAS (MENOR A MAYOR) ---")
            texto_ordenado = " | ".join(f"{t:.2f} °C" for t in copia_ordenada)
            print(texto_ordenado)

        elif opcion == "6":
            mostrar_dias_sobre_promedio(temperaturas)

        elif opcion == "7":
            modificar_temperatura(temperaturas)

        elif opcion == "8":
            print("\nSaliendo del programa...")
            break

        else:
            print("\nOpción inválida. Ingrese un número entre 1 y 8.")


if __name__ == "__main__":
    main()