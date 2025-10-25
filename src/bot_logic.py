import re
from .fuzzy_logic import calcular_severidad
from .config import CLINICA, BOT, HORARIOS, SERVICIOS, MENSAJES_SEVERIDAD, RESPUESTAS
from .nlp_processor import DentalNLProcessor

class DentalBot:
    """
    Módulo conversacional basado en reglas para el asistente virtual dental.
    Detecta intenciones y genera respuestas, activando el módulo difuso para
    preguntas médicas.
    """
    def __init__(self):
        # Inicializar procesador NLP
        self.nlp_processor = DentalNLProcessor()

        # Definición de intenciones y palabras clave
        self.intent_keywords = {
            "SALUDO": ["hola", "buenos dias", "buenas tardes", "que tal"],
            "DESPEDIDA": ["adios", "chao", "hasta luego", "nos vemos"],
            "PRECIOS_SERVICIOS": ["precio", "costo", "servicio", "tratamiento", "cuanto cuesta"],
            "HORARIOS": ["horario", "abre", "cierra", "atencion", "hora"],
            "CITA": ["cita", "agendar", "reservar", "disponibilidad"],
            "SINTOMAS": ["dolor", "inflamacion", "sangrado", "molestia", "duele", "hinchado", "hinchada"],
            "CONTACTO": ["contacto", "telefono", "direccion", "email", "ubicacion", "donde"]
        }

        # Respuestas predefinidas
        self.responses = {
            "SALUDO": RESPUESTAS["saludo"].format(
                saludo_bot=BOT["saludo"].format(
                    nombre_bot=BOT["nombre"],
                    nombre_clinica=CLINICA["nombre"]
                )
            ),
            "DESPEDIDA": BOT["despedida"],
            "PRECIOS_SERVICIOS": RESPUESTAS["precios_servicios"].format(
                limpieza=SERVICIOS["limpieza"],
                blanqueamiento=SERVICIOS["blanqueamiento"],
                extraccion=SERVICIOS["extraccion"],
                calza=SERVICIOS["calza"],
                ortodoncia=SERVICIOS["ortodoncia"],
                sitio_web=CLINICA["sitio_web"],
                telefono=CLINICA["telefono"]
            ),
            "HORARIOS": RESPUESTAS["horarios"].format(
                semana=HORARIOS["semana"],
                fin_semana=HORARIOS["fin_semana"],
                emergencias=HORARIOS["emergencias"],
                nombre_clinica=CLINICA["nombre"]
            ),
            "CITA": RESPUESTAS["cita"].format(
                sitio_web=CLINICA["sitio_web"],
                telefono=CLINICA["telefono"]
            ),
            "CONTACTO": RESPUESTAS["contacto"].format(
                telefono=CLINICA["telefono"],
                email=CLINICA["email"],
                direccion=CLINICA["direccion"],
                sitio_web=CLINICA["sitio_web"]
            ),
            "FALLBACK": BOT["fallback"]
        }

    def _limpiar_texto(self, texto):
        """Limpia el texto para la detección de intenciones."""
        texto = texto.lower()
        # Eliminar acentos (simplificación para el prototipo)
        replacements = {'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u', 'ñ': 'n'}
        for k, v in replacements.items():
            texto = texto.replace(k, v)
        # Eliminar signos de puntuación
        texto = re.sub(r'[^\w\s]', '', texto)
        return texto

    def _detectar_intenciones(self, texto_limpio):
        """Detecta TODAS las intenciones presentes en el mensaje."""
        intenciones_detectadas = []
        
        for intent, keywords in self.intent_keywords.items():
            for keyword in keywords:
                if keyword in texto_limpio:
                    intenciones_detectadas.append(intent)
                    break  # No need to check other keywords for this intent
        
        return intenciones_detectadas if intenciones_detectadas else ["FALLBACK"]

    def _combinar_respuestas(self, intenciones):
        """Combina respuestas cuando hay múltiples intenciones."""
        if len(intenciones) == 1:
            return self.responses.get(intenciones[0], self.responses["FALLBACK"])
        
        # Si hay múltiples intenciones, combinar las respuestas
        respuestas_combinadas = []
        
        for intencion in intenciones:
            if intencion in self.responses and intencion not in ["SALUDO", "DESPEDIDA", "FALLBACK"]:
                respuestas_combinadas.append(self.responses[intencion])
        
        # Eliminar duplicados manteniendo el orden
        respuestas_unicas = []
        for respuesta in respuestas_combinadas:
            if respuesta not in respuestas_unicas:
                respuestas_unicas.append(respuesta)
        
        return "\n\n".join(respuestas_unicas) if respuestas_unicas else self.responses["FALLBACK"]

    def _procesar_sintomas(self, texto_limpio):
        """
        Procesa síntomas usando NLP para interpretar descripciones cualitativas
        y extraer valores numéricos automáticamente.
        """
        try:
            # Usar el procesador NLP para extraer valores
            valores = self.nlp_processor.extraer_valores_numericos(texto_limpio)
            
            dolor_val = valores["dolor"]
            inflamacion_val = valores["inflamacion"] 
            sangrado_val = valores["sangrado"]
            
            # Si no se detectaron síntomas significativos
            if dolor_val == 0 and inflamacion_val == 0 and sangrado_val == 0:
                return (
                    "Para evaluar tus síntomas, puedes describirlos en tus propias palabras. Por ejemplo:\n"
                    "• 'Tengo un dolor leve en la muela'\n"
                    "• 'Siento molestia moderada con inflamación'\n" 
                    "• 'Tengo dolor fuerte y sangrado'\n\n"
                    "¿Podrías describir cómo te sientes?"
                )
            
            # Activar el módulo difuso
            resultado_fuzzy = calcular_severidad(dolor_val, inflamacion_val, sangrado_val)
            
            severidad_etiqueta = resultado_fuzzy.get("severidad_etiqueta", "Error")
            severidad_valor = resultado_fuzzy.get("severidad_valor", "N/A")
            
            if severidad_etiqueta == "Error":
                return "Lo siento, ocurrió un error al procesar tus síntomas."
            
            # Generar respuesta médica personalizada
            if severidad_etiqueta == "Leve":
                respuesta = MENSAJES_SEVERIDAD["leve"].format(
                    dolor=round(dolor_val, 1),
                    inflamacion=round(inflamacion_val, 1),
                    sangrado=round(sangrado_val, 1),
                    severidad_etiqueta=severidad_etiqueta,
                    severidad_valor=severidad_valor
                )
            elif severidad_etiqueta == "Moderada":
                respuesta = MENSAJES_SEVERIDAD["moderada"].format(
                    severidad_etiqueta=severidad_etiqueta,
                    severidad_valor=severidad_valor
                )
            elif severidad_etiqueta == "Grave":
                respuesta = MENSAJES_SEVERIDAD["grave"].format(
                    severidad_etiqueta=severidad_etiqueta,
                    severidad_valor=severidad_valor,
                    telefono=CLINICA["telefono"]
                )
            else:
                respuesta = self.responses["FALLBACK"]
            
            # Agregar explicación de interpretación
            interpretacion = self._generar_interpretacion(valores)
            respuesta = f"{interpretacion}\n\n{respuesta}"
            
            return respuesta
            
        except Exception as e:
            return f"Lo siento, tuve problemas para entender la descripción de tus síntomas. ¿Podrías intentar describirlos de otra manera?"

    def _generar_interpretacion(self, valores):
        """Genera una explicación de cómo se interpretaron los síntomas."""
        partes = []
        
        if valores["dolor"] > 0:
            intensidad = self._clasificar_intensidad(valores["dolor"])
            partes.append(f"• Dolor: {intensidad}")
            
        if valores["inflamacion"] > 0:
            intensidad = self._clasificar_intensidad(valores["inflamacion"])
            partes.append(f"• Inflamación: {intensidad}")
            
        if valores["sangrado"] > 0:
            intensidad = self._clasificar_intensidad(valores["sangrado"])
            partes.append(f"• Sangrado: {intensidad}")
        
        if partes:
            return "He interpretado tus síntomas como:\n" + "\n".join(partes)
        return ""

    def _clasificar_intensidad(self, valor):
        """Clasifica la intensidad en términos cualitativos."""
        if valor <= 3:
            return "leve"
        elif valor <= 7:
            return "moderado"
        else:
            return "fuerte"
        
    def get_response(self, texto_usuario):
        """Función principal para obtener la respuesta del bot."""
        texto_limpio = self._limpiar_texto(texto_usuario)
        
        # Si es sobre síntomas, procesar primero (tiene prioridad)
        if any(keyword in texto_limpio for keyword in self.intent_keywords["SINTOMAS"]):
            return self._procesar_sintomas(texto_limpio)
        
        # Detectar todas las intenciones
        intenciones = self._detectar_intenciones(texto_limpio)
        
        # Combinar respuestas si hay múltiples intenciones
        return self._combinar_respuestas(intenciones)
        

# Ejemplo de uso (opcional, para pruebas internas)
if __name__ == '__main__':
    bot = DentalBot()
    print(f"Usuario: Hola, ¿qué tal?")
    print(f"Bot: {bot.get_response('Hola, ¿qué tal?')}\n")

    print(f"Usuario: Tengo dolor 7 y un poco de inflamacion 3.")
    print(f"Bot: {bot.get_response('Tengo dolor 7 y un poco de inflamacion 3.')}\n")

    print(f"Usuario: ¿Cuál es el precio de una limpieza?")
    print(f"Bot: {bot.get_response('¿Cuál es el precio de una limpieza?')}\n")

    print(f"Usuario: Tengo mucho dolor 9, inflamacion 8 y sangrado 5.")
    print(f"Bot: {bot.get_response('Tengo mucho dolor 9, inflamacion 8 y sangrado 5.')}\n")

    print(f"Usuario: ¿Qué hago si tengo dolor?")
    print(f"Bot: {bot.get_response('¿Qué hago si tengo dolor?')}\n")

