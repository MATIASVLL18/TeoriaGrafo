import math

def calcular_distancia_euclidiana(ciudad1, ciudad2):
    """
    Calcula distancia euclidiana entre dos ciudades
    Usando coordenadas geográficas (lat, lon)
    """
    lat1, lon1 = ciudad1["lat"], ciudad1["lon"]
    lat2, lon2 = ciudad2["lat"], ciudad2["lon"]
    
    # Calcular diferencia en coordenadas
    diff_lat = lat2 - lat1
    diff_lon = lon2 - lon1
    
    # Distancia euclidiana
    distancia = math.sqrt(diff_lon**2 + diff_lat**2)
    
    return distancia

def calcular_matriz_distancias(ciudades):
    """
    Calcula la matriz completa de distancias entre todas las ciudades
    """
    n = len(ciudades)
    # Crear matriz (n+1) x (n+1) para índices 1-based
    matriz = [[0.0] * (n + 1) for _ in range(n + 1)]
    
    for i in range(1, n + 1):
        for j in range(1, n + 1):
            if i == j:
                matriz[i][j] = 0.0
            else:
                distancia = calcular_distancia_euclidiana(ciudades[i], ciudades[j])
                matriz[i][j] = round(distancia, 4)
    
    return matriz

def convertir_a_kilometros(distancia_euclidiana):
    """
    Convierte distancia euclidiana a kilómetros aproximados
    Factor de conversión estimado para Argentina
    """
    return distancia_euclidiana * 111

def calcular_tiempos_viaje(distancia_km):
    """
    Calcula tiempos estimados de viaje para diferentes medios de transporte
    """
    # Velocidades promedio en km/h
    velocidades = {
        'caminando': 5,      # 5 km/h
        'bicicleta': 15,     # 15 km/h  
        'auto': 80,          # 80 km/h (promedio con tráfico)
        'colectivo': 60,     # 60 km/h (interurbano)
        'avion': 500,        # 500 km/h (velocidad crucero)
    }
    
    tiempos = {}
    for medio, velocidad in velocidades.items():
        horas = distancia_km / velocidad
        tiempos[medio] = format_tiempo_viaje(horas)
    
    return tiempos

def format_tiempo_viaje(horas):
    """Formatea el tiempo de viaje en formato legible"""
    if horas < 1:
        minutos = int(horas * 60)
        return f"{minutos} min"
    elif horas < 24:
        horas_enteras = int(horas)
        minutos = int((horas - horas_enteras) * 60)
        if minutos > 0:
            return f"{horas_enteras}h {minutos}min"
        else:
            return f"{horas_enteras} horas"
    else:
        dias = int(horas / 24)
        horas_restantes = int(horas % 24)
        if horas_restantes > 0:
            return f"{dias}d {horas_restantes}h"
        else:
            return f"{dias} días"

def generar_explicacion_recorrido(ruta, ciudades_subset, matriz_subset):
    """Genera una explicación detallada paso a paso del recorrido"""
    explicaciones = []
    distancia_total = 0
    
    for i in range(len(ruta) - 1):
        ciudad_actual_id = ruta[i]
        ciudad_siguiente_id = ruta[i + 1]
        
        ciudad_actual = ciudades_subset[ciudad_actual_id]
        ciudad_siguiente = ciudades_subset[ciudad_siguiente_id]
        
        distancia_segmento = matriz_subset[ciudad_actual_id][ciudad_siguiente_id]
        distancia_km = convertir_a_kilometros(distancia_segmento)
        distancia_total += distancia_segmento
        
        # Determinar tipo de segmento por distancia
        if distancia_km < 50:
            tipo_viaje = "viaje corto"
            emoji = "✨"
        elif distancia_km < 200:
            tipo_viaje = "viaje medio" 
            emoji = "🚗"
        else:
            tipo_viaje = "viaje largo"
            emoji = "🛣️"
        
        # Calcular tiempo en auto para este segmento
        tiempo_auto = format_tiempo_viaje(distancia_km / 80)
        
        explicacion = {
            'desde': ciudad_actual['nombre'],
            'hacia': ciudad_siguiente['nombre'],
            'distancia': distancia_segmento,
            'distancia_km': round(distancia_km, 2),
            'tipo_viaje': tipo_viaje,
            'emoji': emoji,
            'tiempo_auto': tiempo_auto,
            'explicacion': f"{emoji} De {ciudad_actual['nombre']} a {ciudad_siguiente['nombre']} ({distancia_km:.1f} km) - {tipo_viaje}"
        }
        
        explicaciones.append(explicacion)
    
    return {
        'segmentos': explicaciones,
        'distancia_total': distancia_total,
        'distancia_total_km': convertir_a_kilometros(distancia_total),
        'num_segmentos': len(explicaciones),
        'promedio_segmento_km': convertir_a_kilometros(distancia_total) / len(explicaciones) if explicaciones else 0
    }

def imprimir_matriz_distancias(matriz):
    """Imprime la matriz de distancias de forma legible"""
    n = len(matriz) - 1  # -1 porque es 1-based
    
    print("Matriz de Distancias:")
    print("     ", end="")
    for i in range(1, n + 1):
        print(f"{i:>7}", end="")
    print()
    
    for i in range(1, n + 1):
        print(f"{i:>2} |", end="")
        for j in range(1, n + 1):
            print(f"{matriz[i][j]:>7.2f}", end="")
        print()

def get_distancia_entre_ciudades(ciudad1_id, ciudad2_id, matriz_distancias):
    """Obtiene la distancia entre dos ciudades específicas"""
    return matriz_distancias[ciudad1_id][ciudad2_id]

# Ejemplo de uso
if __name__ == "__main__":
    from data_manager import load_ciudades
    ciudades = load_ciudades()
    matriz = calcular_matriz_distancias(ciudades)
    imprimir_matriz_distancias(matriz)
    
    # Probar nueva funcionalidad
    print("\n" + "="*50)
    print("PRUEBA DE EXPLICACIÓN DE RECORRIDO")
    print("="*50)
    
    # Simular una ruta de prueba
    ruta_prueba = [1, 2, 3, 1]  # Buenos Aires -> La Plata -> Mar del Plata -> Buenos Aires
    explicacion = generar_explicacion_recorrido(ruta_prueba, ciudades, matriz)
    
    print(f"📊 Resumen del viaje:")
    print(f"   • Distancia total: {explicacion['distancia_total_km']:.1f} km")
    print(f"   • Segmentos: {explicacion['num_segmentos']}")
    print(f"   • Promedio por segmento: {explicacion['promedio_segmento_km']:.1f} km")
    
    print(f"\n🗺️ Desglose del recorrido:")
    for i, segmento in enumerate(explicacion['segmentos'], 1):
        print(f"   {i}. {segmento['explicacion']}")
        print(f"      ⏱️ Tiempo en auto: {segmento['tiempo_auto']}")