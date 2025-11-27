import json
import os

def load_ciudades():
    """Carga los datos de las 10 ciudades argentinas incluyendo Buenos Aires"""
    ciudades = {
        1: {"nombre": "Buenos Aires", "lat": -34.6037, "lon": -58.3816},
        2: {"nombre": "La Plata", "lat": -34.9214, "lon": -57.9544},
        3: {"nombre": "Mar del Plata", "lat": -38.0055, "lon": -57.5426},
        4: {"nombre": "Rosario", "lat": -32.9442, "lon": -60.6505},
        5: {"nombre": "Santa Fe", "lat": -31.6333, "lon": -60.7000},
        6: {"nombre": "Córdoba", "lat": -31.4201, "lon": -64.1888},
        7: {"nombre": "Mendoza", "lat": -32.8908, "lon": -68.8272},
        8: {"nombre": "Bahía Blanca", "lat": -38.7196, "lon": -62.2724},
        9: {"nombre": "San Nicolás de los Arroyos", "lat": -33.3347, "lon": -60.2188},
        10: {"nombre": "Pergamino", "lat": -33.8903, "lon": -60.5736}
    }
    return ciudades

def get_ciudad_data(ciudad_id, ciudades):
    """Obtiene datos de una ciudad específica"""
    ciudad = ciudades.get(ciudad_id)
    if ciudad:
        return {
            "id": ciudad_id,
            "nombre": ciudad["nombre"],
            "lat": ciudad["lat"],
            "lon": ciudad["lon"]
        }
    return {"id": ciudad_id, "nombre": "Desconocida", "lat": 0, "lon": 0}

def clean_json_data(data):
    """Limpia datos para serialización JSON segura (maneja Infinity/NaN)"""
    if data is None:
        return None
    elif isinstance(data, (int, float)):
        if data == float('inf'):
            return 999999.0
        elif data == float('-inf'):
            return -999999.0
        elif data != data:  # NaN
            return 0.0
        return data
    elif isinstance(data, list):
        return [clean_json_data(item) for item in data]
    elif isinstance(data, dict):
        return {key: clean_json_data(value) for key, value in data.items()}
    elif isinstance(data, (str, bool)):
        return data
    else:
        return str(data)

def save_results(algoritmo, resultado):
    """Guarda resultados en archivo JSON manejando valores no serializables"""
    filename = f"data/results/{algoritmo}_result.json"
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            resultado_limpio = clean_json_data(resultado)
            json.dump(resultado_limpio, f, indent=2, ensure_ascii=False)
            
    except Exception as e:
        print(f"Error guardando resultados: {e}")

def load_results(algoritmo):
    """Carga resultados desde archivo JSON"""
    filename = f"data/results/{algoritmo}_result.json"
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return None

def get_ciudad_name(ciudad_id, ciudades):
    """Obtiene solo el nombre de la ciudad"""
    ciudad = ciudades.get(ciudad_id)
    return ciudad["nombre"] if ciudad else "Desconocida"