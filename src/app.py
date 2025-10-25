from flask import Flask, request, jsonify
from .bot_logic import DentalBot

app = Flask(__name__)
bot = DentalBot()

@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Endpoint principal para la interacción con el bot.
    Espera un JSON con el campo 'message'.
    """
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({"error": "Falta el campo 'message' en la solicitud JSON."}), 400

        user_message = data['message']
        bot_response = bot.get_response(user_message)

        # La respuesta del bot ya incluye formato Markdown (negritas)
        return jsonify({
            "response": bot_response,
            "status": "success"
        })

    except Exception as e:
        # En caso de error inesperado en el servidor
        return jsonify({
            "error": f"Ocurrió un error interno: {str(e)}",
            "status": "error"
        }), 500

@app.route('/api/diagnostico', methods=['POST'])
def diagnostico_directo():
    """
    Endpoint directo para diagnóstico con el módulo difuso.
    Espera un JSON con los campos 'dolor', 'inflamacion' y 'sangrado' (0-10).
    """
    try:
        data = request.get_json()
        dolor = data.get('dolor')
        inflamacion = data.get('inflamacion')
        sangrado = data.get('sangrado')

        if not all(isinstance(v, (int, float)) and 0 <= v <= 10 for v in [dolor, inflamacion, sangrado]):
            return jsonify({"error": "Los campos 'dolor', 'inflamacion' y 'sangrado' son obligatorios y deben ser números entre 0 y 10."}), 400

        # Se utiliza la función de procesamiento de síntomas del bot para reutilizar la lógica de fuzzy_logic.py
        # Se simula el mensaje para que el bot_logic extraiga los valores (aunque ya los tenemos)
        # Una forma más limpia sería llamar directamente a calcular_severidad, pero para mantener la coherencia
        # y la respuesta personalizada del bot, se usa una simulación de mensaje.
        # Mejor: Llamar directamente a calcular_severidad para un endpoint de diagnóstico puro.
        from src.fuzzy_logic import calcular_severidad # Importación local para evitar circular

        resultado_fuzzy = calcular_severidad(dolor, inflamacion, sangrado)

        if resultado_fuzzy.get("error"):
             return jsonify({"error": f"Error en el cálculo difuso: {resultado_fuzzy['error']}"}), 500

        return jsonify({
            "severidad_valor": resultado_fuzzy['severidad_valor'],
            "severidad_etiqueta": resultado_fuzzy['severidad_etiqueta'],
            "mensaje": f"El diagnóstico directo indica una severidad **{resultado_fuzzy['severidad_etiqueta']}** (Valor: {resultado_fuzzy['severidad_valor']})."
        })

    except Exception as e:
        return jsonify({
            "error": f"Ocurrió un error interno: {str(e)}",
            "status": "error"
        }), 500

if __name__ == '__main__':
    # Flask se ejecuta en el puerto 5000 por defecto
    # Se utiliza 0.0.0.0 para que sea accesible desde fuera del contenedor
    app.run(host='0.0.0.0', port=5000, debug=True)

