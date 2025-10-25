import spacy
import re
from typing import Dict, Tuple, List

class DentalNLProcessor:
    """
    Procesador de lenguaje natural especializado en síntomas dentales.
    Convierte descripciones cualitativas a valores numéricos para el sistema difuso.
    """
    
    def __init__(self):
        # Cargar modelo de spaCy
        try:
            self.nlp = spacy.load("es_core_news_sm")
        except OSError:
            raise Exception("Modelo spaCy 'es_core_news_sm' no encontrado. Ejecuta: python -m spacy download es_core_news_sm")
        
        # Diccionario de intensidades con sinónimos y valores
        self.intensidad_map = {
            "leve": {
                "sinonimos": ["leve", "ligero", "ligera", "poco", "poca", "suave", "pequeño", "pequeña", 
                             "insignificante", "mínimo", "mínima", "algo", "un poco", "levemente"],
                "valor": 2.5,
                "rango": (1, 4)
            },
            "moderado": {
                "sinonimos": ["moderado", "moderada", "molesto", "molesta", "regular", "medio", "media",
                             "aceptable", "tolerable", "considerable", "notable", "bastante"],
                "valor": 5.5,
                "rango": (4, 7)
            },
            "fuerte": {
                "sinonimos": ["fuerte", "intenso", "intensa", "grave", "severa", "severo", "mucho", "mucha",
                             "insoportable", "terrible", "horrible", "agudo", "aguda", "extremo", "extrema",
                             "inmenso", "inmensa", "excesivo", "excesiva"],
                "valor": 8.5,
                "rango": (7, 10)
            }
        }
        
        # Términos dentales específicos y sus relaciones
        self.sintomas_dentales = {
            "dolor": ["dolor", "duele", "doliendo", "dolorido", "dolores", "molestia", "punzada"],
            "inflamacion": ["inflamacion", "inflamada", "inflamado", "hinchazon", "hinchado", "hinchada", 
                           "bulto", "chichon", "tumor", "abultamiento"],
            "sangrado": ["sangrado", "sangra", "sangrando", "sangre", "hemorragia", "sangrante"]
        }
        
        # Negaciones
        self.negaciones = ["no", "sin", "nada", "ningún", "ninguna", "tampoco"]
        
        # Modificadores de intensidad
        self.intensificadores = {
            "extremo": ["muchisimo", "extremadamente", "súper", "super", "demasiado", 
                       "increíblemente", "terriblemente", "horriblemente"],
            "fuerte": ["muy", "bastante", "realmente", "totalmente", "completamente", "sumamente"],
            "leve": ["algo", "un poco", "medio"]
        }
        
        self.atenuadores = ["poco", "levemente", "ligeramente", "apenas", "casi nada"]

    def _es_negacion(self, token: str, doc) -> bool:
        """Detecta si un token está negado en el contexto."""
        for child in doc:
            if child.text.lower() == token.lower():
                # Verificar dependencias para negación
                for ancestor in child.ancestors:
                    if ancestor.text.lower() in self.negaciones:
                        return True
                # Verificar tokens vecinos
                start = max(0, child.i - 3)
                end = min(len(doc), child.i + 3)
                for i in range(start, end):
                    if doc[i].text.lower() in self.negaciones:
                        return True
        return False

    def _buscar_intensificador(self, texto_contexto: str) -> float:
        """
        Busca intensificadores en el contexto y devuelve un multiplicador.
        Retorna: multiplicador (1.0 = sin cambio, >1.0 = más intenso, <1.0 = menos intenso)
        """
        texto_lower = texto_contexto.lower()
        
        # Buscar intensificadores extremos
        for palabra in self.intensificadores["extremo"]:
            if palabra in texto_lower:
                return 1.8  # Incremento muy grande
        
        # Buscar intensificadores fuertes
        for palabra in self.intensificadores["fuerte"]:
            if palabra in texto_lower:
                return 1.3  # Incremento moderado
        
        # Buscar intensificadores leves
        for palabra in self.intensificadores["leve"]:
            if palabra in texto_lower:
                return 0.9  # Leve reducción
        
        # Buscar atenuadores
        for palabra in self.atenuadores:
            if palabra in texto_lower:
                return 0.6  # Reducción significativa
        
        return 1.0  # Sin modificación
    
    def _obtener_intensidad(self, texto: str, doc) -> float:
        """Determina la intensidad basada en palabras clave y contexto."""
        texto_lower = texto.lower()
        
        # Buscar palabras de intensidad directa
        for nivel, info in self.intensidad_map.items():
            for sinonimo in info["sinonimos"]:
                if sinonimo in texto_lower:
                    # Verificar si está negado
                    if not self._es_negacion(sinonimo, doc):
                        valor_base = info["valor"]
                        
                        # Aplicar modificador de intensidad
                        multiplicador = self._buscar_intensificador(texto)
                        valor_ajustado = valor_base * multiplicador
                        
                        # Asegurar que esté en el rango [0, 10]
                        return min(10, max(0, valor_ajustado))
        
        # Si no se detecta intensidad explícita, buscar intensificadores solos
        multiplicador = self._buscar_intensificador(texto)
        if multiplicador > 1.2:  # Intensificador extremo o fuerte sin palabra base
            return 7.5  # Valor alto por defecto
        elif multiplicador > 1.0:  # Intensificador moderado
            return 5.5  # Valor medio por defecto
        
        # Intensidad por defecto si no se detecta nada específico
        return 3.0

    def _detectar_sintoma(self, token: str, doc) -> str:
        """Detecta a qué síntoma se refiere el token."""
        token_text = token.text.lower()
        
        for sintoma, palabras in self.sintomas_dentales.items():
            if token_text in palabras:
                return sintoma
                
        # Buscar en lemas
        for sintoma, palabras in self.sintomas_dentales.items():
            if token.lemma_ in [p.lower() for p in palabras]:
                return sintoma
                
        return None

    def procesar_descripcion(self, texto: str) -> Dict[str, float]:
        """Procesa una descripción cualitativa y extrae valores numéricos para cada síntoma."""
        # Valores por defecto
        resultados = {
            "dolor": 0.0,
            "inflamacion": 0.0,
            "sangrado": 0.0
        }
        
        # Procesar con spaCy
        doc = self.nlp(texto.lower())
        
        # Buscar síntomas mencionados
        sintomas_mencionados = set()
        
        for token in doc:
            sintoma = self._detectar_sintoma(token, doc)
            if sintoma and not self._es_negacion(token.text, doc):
                sintomas_mencionados.add(sintoma)
                
                # Obtener intensidad para este contexto
                inicio = max(0, token.i - 5)
                fin = min(len(doc), token.i + 5)
                contexto = " ".join([t.text for t in doc[inicio:fin]])
                
                intensidad = self._obtener_intensidad(contexto, doc)
                resultados[sintoma] = max(resultados[sintoma], intensidad)
        
        # Si no se detectaron síntomas específicos pero hay palabras de dolor general
        if not sintomas_mencionados:
            palabras_dolor_general = ["duele", "dolor", "molestia", "molesto"]
            if any(palabra in texto.lower() for palabra in palabras_dolor_general):
                intensidad = self._obtener_intensidad(texto, doc)
                resultados["dolor"] = intensidad
        
        return resultados

    def extraer_valores_numericos(self, texto: str) -> Dict[str, float]:
        """
        Método principal que extrae valores tanto de descripciones cualitativas
        como de menciones numéricas explícitas.
        """
        resultados = self.procesar_descripcion(texto)
        
        # También buscar números explícitos (backward compatibility)
        numeros_explicitos = re.findall(r'(\w+)\s*(\d+)', texto.lower())
        for sintoma, valor in numeros_explicitos:
            valor_num = min(10, max(0, int(valor)))
            if sintoma in ["dolor", "duele"]:
                resultados["dolor"] = max(resultados["dolor"], valor_num)
            elif sintoma in ["inflamacion", "inflamación"]:
                resultados["inflamacion"] = max(resultados["inflamacion"], valor_num)
            elif sintoma == "sangrado":
                resultados["sangrado"] = max(resultados["sangrado"], valor_num)
        
        return resultados