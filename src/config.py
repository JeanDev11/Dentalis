# DATOS DE LA CLÍNICA
CLINICA = {
    "nombre": "Clínica Odontológica VitalDentis",
    "telefono": "+51 987 654 321",
    "email": "info@vitaldentis.com",
    "direccion": "Av. Manuel Cipriano, San Miguel, Lima, Perú",
    "sitio_web": "https://www.vitaldentis.com"
}

# CONFIGURACIÓN DEL BOT
BOT = {
    "nombre": "Dentalis",
    "saludo": "👋 ¡Hola! Soy {nombre_bot}, tu asistente virtual de {nombre_clinica}.",
    "despedida": "¡Adiós! Que tengas un excelente día. 😊 Estamos para servirte.",
    "fallback": "Disculpa, no entendí tu consulta. ¿Puedes reformularla o preguntar por precios, horarios o síntomas? 🤔"
}

# HORARIOS DE ATENCIÓN
HORARIOS = {
    "semana": "Lunes a Viernes de 9:00 a 18:00",
    "fin_semana": "Sábados de 9:00 a 13:00",
    "emergencias": "24/7 para emergencias dentales"
}

# SERVICIOS Y PRECIOS
SERVICIOS = {
    "limpieza": "S/ 100 – S/ 250",
    "blanqueamiento": "S/ 700 – S/ 1,200", 
    "extraccion": "S/ 150 – S/ 450",
    "calza": "S/ 120 – S/ 300",
    "ortodoncia": "Consulta personalizada"
}

# MENSAJES DE SEVERIDAD
MENSAJES_SEVERIDAD = {
    "leve": (
        "Según los síntomas que describes (Dolor: {dolor}, Inflamación: {inflamacion}, Sangrado: {sangrado}), "
        "la severidad de tu cuadro es **{severidad_etiqueta}** (Valor: {severidad_valor}). "
        "Te recomendamos mantener una higiene rigurosa y, si los síntomas persisten, agendar una cita de revisión. 😊"
    ),
    "moderada": (
        "La severidad de tu cuadro es **{severidad_etiqueta}** (Valor: {severidad_valor}). "
        "Es importante que tomes medidas. Evita alimentos muy fríos o calientes y considera tomar un analgésico de venta libre. "
        "Te sugerimos **agendar una cita** lo antes posible para una evaluación profesional. 📅"
    ),
    "grave": (
        "La severidad de tu cuadro es **{severidad_etiqueta}** (Valor: {severidad_valor}). "
        "Tus síntomas indican un problema que requiere atención inmediata. "
        "Por favor, **llámanos de urgencia** al {telefono} o acude a nuestro centro en el horario de atención para ser evaluado por un especialista. 🚨"
    )
}

# RESPUESTAS PREDEFINIDAS
RESPUESTAS = {
    "saludo": "{saludo_bot} ¿En qué puedo ayudarte hoy? 😊",
    "precios_servicios": (
        "Nuestros precios varían según el tratamiento. ¿Te gustaría saber sobre:\n"
        "• Limpieza dental: {limpieza}\n"
        "• Blanqueamiento: {blanqueamiento}\n" 
        "• Extracciones: {extraccion}\n"
        "• Calzas: {calza}\n"
        "• Ortodoncia: {ortodoncia}\n\n"
        "Puedes consultar más detalles en nuestra web {sitio_web} o llamarnos al {telefono}."
    ),
    "horarios": (
        "Nuestro horario de atención es:\n"
        "• {semana}\n"
        "• {fin_semana}\n"
        "• {emergencias}\n\n"
        "¡Te esperamos en {nombre_clinica}! 🦷"
    ),
    "cita": (
        "Para agendar una cita, por favor indícanos tu nombre y un número de contacto. "
        "También puedes hacerlo directamente en nuestra web {sitio_web} o llamándonos al {telefono}. 📞"
    ),
    "contacto": (
        "Puedes contactarnos en:\n"
        "• 📞 Teléfono: {telefono}\n"
        "• 📧 Email: {email}\n" 
        "• 📍 Dirección: {direccion}\n"
        "• 🌐 Web: {sitio_web}"
    )
}