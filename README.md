# Asistente Virtual Dental Inteligente (Dentalis)

## Descripción General del Proyecto

Este proyecto implementa un prototipo funcional de un **Asistente Virtual Dental Inteligente** expuesto como una API RESTful utilizando el framework Flask de Python. El asistente combina tres módulos principales:

1.  **Módulo Conversacional (basado en reglas):** Maneja interacciones generales con pacientes (saludos, horarios, precios, citas) mediante la detección de intenciones por palabras clave.
2. **Módulo de Procesamiento de Lenguaje Natural (NLP):** Interpreta descripciones cualitativas de síntomas dentales y las convierte a valores numéricos para el sistema experto.
2.  **Módulo Experto Difuso (Fuzzy Expert System):** Evalúa la severidad de un cuadro clínico dental a partir de síntomas subjetivos (dolor, inflamación, sangrado) utilizando la lógica difusa (scikit-fuzzy).

El objetivo es proporcionar una herramienta de triaje inicial que pueda integrarse fácilmente en una página web o aplicación móvil de un centro dental.

## Cómo Ejecutar el Bot

### Requisitos

*   Python 3.x
*   Librerías listadas en `requirements.txt`

### Pasos de Instalación y Ejecución

1.  **Instalar dependencias:**
    ```bash
    pip3 install -r requirements.txt
    ```
2.  **Ejecutar el servidor Flask:**
    ```bash
    python3 run.py
    ```
    El servidor se iniciará en `http://0.0.0.0:5000` (o `http://127.0.0.1:5000` localmente).

## Ejemplo de Solicitud y Respuesta (Endpoint `/api/chat`)

Este endpoint maneja tanto la conversación general como la activación del módulo difuso.

### Solicitud (Usando cURL)

```bash
# Consulta general
curl -X POST http://127.0.0.1:5000/api/chat \
     -H "Content-Type: application/json" \
     -d '{"message": "Hola, ¿cuál es su horario de atencion?"}'

# Consulta de síntomas con lenguaje natural
curl -X POST http://127.0.0.1:5000/api/chat \
     -H "Content-Type: application/json" \
     -d '{"message": "Tengo un dolor leve y un poco de inflamación"}'

# Consulta de síntomas con valores numéricos (formato técnico)
curl -X POST http://127.0.0.1:5000/api/chat \
     -H "Content-Type: application/json" \
     -d '{"message": "Tengo un dolor 8 y un poco de inflamacion 2"}'
```

### Respuesta JSON (Ejemplo de Síntomas con Lenguaje Natural)

**Solicitud:** `{"message": "Tengo un dolor leve y un poco de inflamación"}`

```json
{
    "response": "He interpretado tus síntomas como:\n• Dolor: leve\n• Inflamación: leve\n\nLa severidad de tu cuadro es **Moderada** (Valor: 3.53). Es importante que tomes medidas. Evita alimentos muy fríos o calientes y considera tomar un analgésico de venta libre. Te sugerimos **agendar una cita** lo antes posible para una evaluación profesional. 📅",
    "status": "success"
}
```

### Respuesta JSON (Ejemplo de Síntomas con Valores Numéricos)

**Solicitud:** `{"message": "Tengo un dolor de 8 e inflamacion 9"}`

```json
{
    "response": "He interpretado tus síntomas como:\n• Dolor: leve\n• Inflamación: fuerte\n\nLa severidad de tu cuadro es **Grave** (Valor: 6.54). Tus síntomas indican un problema que requiere atención inmediata. Por favor, **llámanos de urgencia** al +51 987 654 321 o acude a nuestro centro en el horario de atención para ser evaluado por un especialista. 🚨",
    "status": "success"
}
```

## Ejemplo de Solicitud y Respuesta (Endpoint `/api/diagnostico`)

Este endpoint permite el acceso directo al motor de inferencia difusa.

### Solicitud (Usando cURL)

```bash
curl -X POST http://127.0.0.1:5000/api/diagnostico \
     -H "Content-Type: application/json" \
     -d '{"dolor": 1, "inflamacion": 9, "sangrado": 0}'
```

### Respuesta JSON

```json
{
  "severidad_etiqueta": "Grave",
  "severidad_valor": 7.34,
  "mensaje": "El diagnóstico directo indica una severidad **Grave** (Valor: 7.34)."
}
```

## Autores y Propósito Académico

*   **Autor:** FISI - UNMSM 2025
*   **Propósito:** Prototipo académico para demostrar la integración de un módulo conversacional basado en reglas con un sistema experto difuso para la toma de decisiones en un contexto de salud (odontología).

