import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

# 1. Definición de las Variables del Universo de Discurso
# El rango es de 0 a 10, con 11 puntos para incluir el 0 y el 10.
rango_sintoma = np.arange(0, 11, 1)
rango_severidad = np.arange(0, 11, 1)

# Variables de Entrada (Antecedentes)
dolor = ctrl.Antecedent(rango_sintoma, 'dolor')
inflamacion = ctrl.Antecedent(rango_sintoma, 'inflamacion')
sangrado = ctrl.Antecedent(rango_sintoma, 'sangrado')

# Variable de Salida (Consecuente)
severidad = ctrl.Consequent(rango_severidad, 'severidad')

# 2. Definición de las Funciones de Pertenencia (trimf)

# Funciones de Pertenencia para las Entradas (Dolor, Inflamacion, Sangrado)
# Bajo: [0, 0, 5], Medio: [0, 5, 10], Alto: [5, 10, 10]
dolor['Bajo'] = fuzz.trimf(rango_sintoma, [0, 0, 5])
dolor['Medio'] = fuzz.trimf(rango_sintoma, [0, 5, 10])
dolor['Alto'] = fuzz.trimf(rango_sintoma, [5, 10, 10])

inflamacion['Bajo'] = fuzz.trimf(rango_sintoma, [0, 0, 5])
inflamacion['Medio'] = fuzz.trimf(rango_sintoma, [0, 5, 10])
inflamacion['Alto'] = fuzz.trimf(rango_sintoma, [5, 10, 10])

sangrado['Bajo'] = fuzz.trimf(rango_sintoma, [0, 0, 5])
sangrado['Medio'] = fuzz.trimf(rango_sintoma, [0, 5, 10])
sangrado['Alto'] = fuzz.trimf(rango_sintoma, [5, 10, 10])

# Funciones de Pertenencia para la Salida (Severidad)
# Leve: [0, 0, 4], Moderada: [2, 5, 8], Grave: [6, 10, 10]
severidad['Leve'] = fuzz.trimf(rango_severidad, [0, 0, 4])
severidad['Moderada'] = fuzz.trimf(rango_severidad, [2, 5, 8])
severidad['Grave'] = fuzz.trimf(rango_severidad, [6, 10, 10])

# 3. Definición de las Reglas Inferenciales (Basadas en la fundamentación)
# Regla 1 (Normalidad): Si dolor es Bajo AND inflamacion es Bajo AND sangrado es Bajo, entonces severidad es Leve.
regla1 = ctrl.Rule(dolor['Bajo'] & inflamacion['Bajo'] & sangrado['Bajo'], severidad['Leve'])

# Regla 2 (Alarma Baja): Si dolor es Medio OR inflamacion es Medio OR sangrado es Medio, entonces severidad es Moderada.
regla2 = ctrl.Rule(dolor['Medio'] | inflamacion['Medio'] | sangrado['Medio'], severidad['Moderada'])

# Regla 3 (Alarma Alta): Si dolor es Alto OR inflamacion es Alto OR sangrado es Alto, entonces severidad es Grave.
regla3 = ctrl.Rule(dolor['Alto'] | inflamacion['Alto'] | sangrado['Alto'], severidad['Grave'])

# Regla 4 (Ajuste por Inflamación): Si dolor es Bajo AND inflamacion es Alto, entonces severidad es Grave.
regla4 = ctrl.Rule(dolor['Bajo'] & inflamacion['Alto'], severidad['Grave'])

# Regla 5 (Ajuste por Dolor Agudo): Si dolor es Alto AND inflamacion es Bajo, entonces severidad es Moderada.
regla5 = ctrl.Rule(dolor['Alto'] & inflamacion['Bajo'], severidad['Moderada'])

# 4. Creación del Sistema de Control y Simulación
control_sistema = ctrl.ControlSystem([regla1, regla2, regla3, regla4, regla5])
simulador_severidad = ctrl.ControlSystemSimulation(control_sistema)

def calcular_severidad(dolor_val, inflamacion_val, sangrado_val):
    """
    Calcula el nivel de severidad del cuadro clínico utilizando el sistema experto difuso.

    :param dolor_val: Nivel de dolor (0-10).
    :param inflamacion_val: Nivel de inflamación (0-10).
    :param sangrado_val: Nivel de sangrado (0-10).
    :return: Diccionario con la severidad calculada (valor crisp) y la etiqueta.
    """
    try:
        # Asignar los valores de entrada al simulador
        simulador_severidad.input['dolor'] = dolor_val
        simulador_severidad.input['inflamacion'] = inflamacion_val
        simulador_severidad.input['sangrado'] = sangrado_val

        # Computar el resultado
        simulador_severidad.compute()

        # Obtener el valor de salida (defuzzificado)
        severidad_crisp = simulador_severidad.output['severidad']

        # Determinar la etiqueta de severidad (Leve, Moderada, Grave)
        if severidad_crisp < 3.5:
            etiqueta = 'Leve'
        elif severidad_crisp < 6.5:
            etiqueta = 'Moderada'
        else:
            etiqueta = 'Grave'

        return {
            "severidad_valor": round(severidad_crisp, 2),
            "severidad_etiqueta": etiqueta
        }
    except Exception as e:
        return {
            "error": str(e),
            "severidad_valor": None,
            "severidad_etiqueta": "Error en el cálculo"
        }

if __name__ == '__main__':
    # Ejemplo 1: Caso Leve (Poco o ningún síntoma)
    resultado1 = calcular_severidad(dolor_val=1, inflamacion_val=0, sangrado_val=1)
    print(f"Caso 1 (Dolor: 1, Inflamación: 0, Sangrado: 1): {resultado1}")
    # Resultado esperado: Leve (~2.0)

    # Ejemplo 2: Caso Moderado (Síntomas medios)
    resultado2 = calcular_severidad(dolor_val=5, inflamacion_val=3, sangrado_val=0)
    print(f"Caso 2 (Dolor: 5, Inflamación: 3, Sangrado: 0): {resultado2}")
    # Resultado esperado: Moderado (~5.0)

    # Ejemplo 3: Caso Grave (Síntomas altos)
    resultado3 = calcular_severidad(dolor_val=8, inflamacion_val=9, sangrado_val=7)
    print(f"Caso 3 (Dolor: 8, Inflamación: 9, Sangrado: 7): {resultado3}")
    # Resultado esperado: Grave (~8.0)

    # Ejemplo 4: Caso de Ajuste (Dolor bajo, Inflamación alta) - Regla 4
    resultado4 = calcular_severidad(dolor_val=1, inflamacion_val=9, sangrado_val=0)
    print(f"Caso 4 (Dolor: 1, Inflamación: 9, Sangrado: 0): {resultado4}")
    # Resultado esperado: Grave

    # Ejemplo 5: Caso de Ajuste (Dolor alto, Inflamación baja) - Regla 5
    resultado5 = calcular_severidad(dolor_val=9, inflamacion_val=1, sangrado_val=0)
    print(f"Caso 5 (Dolor: 9, Inflamación: 1, Sangrado: 0): {resultado5}")
    # Resultado esperado: Moderado

