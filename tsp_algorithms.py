import itertools
import math
from typing import List, Tuple, Dict, Any

def fuerza_bruta_tsp(distancias: List[List[float]], ciudades: Dict) -> Tuple[List[int], float, List[Dict]]:
    """
    Algoritmo exhaustivo que encuentra la ruta óptima para 10 ciudades
    Optimizado: usa ciudad fija (Buenos Aires) para reducir permutaciones
    """
    n = len(ciudades)
    ciudad_inicio = 1  # Buenos Aires como inicio fijo
    otras_ciudades = [i for i in range(2, n + 1)]  # Ciudades 2-10
    
    mejor_ruta = None
    mejor_distancia = 999999.0  # Evitar Infinity
    historial = []
    
    total_permutaciones = math.factorial(len(otras_ciudades))
    permutaciones_procesadas = 0
    
    print(f"🔍 Evaluando {total_permutaciones:,} rutas posibles...")
    
    for perm in itertools.permutations(otras_ciudades):
        ruta_actual = [ciudad_inicio] + list(perm) + [ciudad_inicio]
        distancia_actual = calcular_distancia_ruta(ruta_actual, distancias)
        
        permutaciones_procesadas += 1
        
        # Mostrar progreso cada 10,000 permutaciones
        if permutaciones_procesadas % 10000 == 0:
            progreso = (permutaciones_procesadas / total_permutaciones) * 100
            print(f"📊 Progreso: {progreso:.1f}% ({permutaciones_procesadas:,}/{total_permutaciones:,})")
            
            historial.append({
                'ruta_actual': ruta_actual.copy(),
                'distancia_actual': distancia_actual,
                'mejor_ruta_hasta_ahora': mejor_ruta.copy() if mejor_ruta else [],
                'mejor_distancia_hasta_ahora': mejor_distancia,
                'progreso': progreso,
                'permutaciones_procesadas': permutaciones_procesadas,
                'mejora': False,
                'explicacion_detallada': f"Evaluando permutación {permutaciones_procesadas:,} de {total_permutaciones:,}. Progreso: {progreso:.1f}%"
            })
        
        if distancia_actual < mejor_distancia:
            mejor_distancia = distancia_actual
            mejor_ruta = ruta_actual
            
            # Guardar mejora significativa
            progreso = (permutaciones_procesadas / total_permutaciones) * 100
            historial.append({
                'ruta_actual': ruta_actual.copy(),
                'distancia_actual': distancia_actual,
                'mejor_ruta_hasta_ahora': mejor_ruta.copy(),
                'mejor_distancia_hasta_ahora': mejor_distancia,
                'progreso': progreso,
                'permutaciones_procesadas': permutaciones_procesadas,
                'mejora': True,
                'explicacion_detallada': f"🎉 NUEVA MEJORA ENCONTRADA!\n• Permutación: {permutaciones_procesadas:,}\n• Distancia anterior: {mejor_distancia:.4f}\n• Nueva distancia: {distancia_actual:.4f}\n• Mejora: {mejor_distancia - distancia_actual:.4f}"
            })
    
    # Resultado final
    historial.append({
        'ruta_actual': mejor_ruta.copy(),
        'distancia_actual': mejor_distancia,
        'mejor_ruta_hasta_ahora': mejor_ruta.copy(),
        'mejor_distancia_hasta_ahora': mejor_distancia,
        'progreso': 100.0,
        'permutaciones_procesadas': permutaciones_procesadas,
        'final': True,
        'explicacion_detallada': f"✅ BÚSQUEDA EXHAUSTIVA COMPLETADA\n• Total de permutaciones evaluadas: {permutaciones_procesadas:,}\n• Mejor distancia encontrada: {mejor_distancia:.4f}\n• Ruta óptima garantizada encontrada"
    })
    
    print(f"✅ Búsqueda exhaustiva completada. Mejor distancia: {mejor_distancia:.4f}")
    return mejor_ruta, mejor_distancia, historial

def vecino_mas_cercano(distancias: List[List[float]], ciudad_inicio: int = 1) -> Tuple[List[int], float, List[Dict]]:
    """
    Heurística del Vecino Más Cercano para 10 ciudades
    Con explicaciones detalladas de cada elección
    """
    n = len(distancias) - 1  # -1 porque la matriz es 1-based
    visitadas = set([ciudad_inicio])
    ruta = [ciudad_inicio]
    ciudad_actual = ciudad_inicio
    distancia_total = 0.0
    historial = []
    
    # Paso inicial
    historial.append({
        'ruta_actual': ruta.copy(),
        'ciudad_actual': ciudad_actual,
        'visitadas': list(visitadas),
        'distancia_actual': 0.0,
        'paso': 0,
        'descripcion': f'🏁 INICIO: Comenzando en ciudad {ciudad_inicio}',
        'explicacion_detallada': '📍 El algoritmo comienza desde la ciudad seleccionada como punto de partida. Esta será nuestra base para construir la ruta completa.'
    })
    
    paso = 1
    while len(visitadas) < n:
        mas_cercana = None
        distancia_minima = 999999.0  # Evitar Infinity
        candidatos = []
        
        # Buscar vecino más cercano
        for vecino in range(1, n + 1):
            if vecino not in visitadas:
                distancia = distancias[ciudad_actual][vecino]
                candidatos.append({
                    'ciudad': vecino,
                    'distancia': distancia,
                    'distancia_km': distancia * 111
                })
                if distancia < distancia_minima:
                    distancia_minima = distancia
                    mas_cercana = vecino
        
        # Generar explicación de por qué se eligió esta ciudad
        explicacion_eleccion = generar_explicacion_eleccion(ciudad_actual, mas_cercana, distancia_minima, candidatos)
        
        # Mover a la ciudad más cercana
        ruta.append(mas_cercana)
        visitadas.add(mas_cercana)
        distancia_total += distancia_minima
        ciudad_anterior = ciudad_actual
        ciudad_actual = mas_cercana
        
        # Guardar paso para visualización
        historial.append({
            'ruta_actual': ruta.copy(),
            'ciudad_actual': ciudad_actual,
            'ciudad_anterior': ciudad_anterior,
            'visitadas': list(visitadas),
            'distancia_actual': distancia_total,
            'candidatos': candidatos,
            'seleccionado': mas_cercana,
            'distancia_seleccionada': distancia_minima,
            'paso': paso,
            'descripcion': f'📍 PASO {paso}: De {ciudad_anterior} a {mas_cercana} (distancia: {distancia_minima:.4f})',
            'explicacion_detallada': explicacion_eleccion
        })
        
        paso += 1
    
    # Regresar al inicio
    distancia_regreso = distancias[ciudad_actual][ciudad_inicio]
    ruta.append(ciudad_inicio)
    distancia_total += distancia_regreso
    
    historial.append({
        'ruta_actual': ruta.copy(),
        'ciudad_actual': ciudad_inicio,
        'visitadas': list(visitadas),
        'distancia_actual': distancia_total,
        'paso': paso,
        'descripcion': f'🏁 FINAL: Regreso al inicio {ciudad_inicio} (distancia: {distancia_regreso:.4f})',
        'explicacion_detallada': f'✅ RECORRIDO COMPLETADO\n• Se visitaron todas las {n} ciudades\n• Distancia total del recorrido: {distancia_total:.4f} unidades\n• Regreso al punto de partida completando el circuito'
    })
    
    return ruta, distancia_total, historial

def generar_explicacion_eleccion(ciudad_actual, ciudad_elegida, distancia_elegida, candidatos):
    """Genera una explicación detallada de por qué se eligió una ciudad"""
    distancia_km = distancia_elegida * 111
    
    explicacion = f"🔍 Desde la ciudad {ciudad_actual}, se evaluaron {len(candidatos)} ciudades posibles:\n\n"
    
    # Ordenar candidatos por distancia
    candidatos_ordenados = sorted(candidatos, key=lambda x: x['distancia'])
    
    for i, cand in enumerate(candidatos_ordenados, 1):
        estado = "✅ **SELECCIONADA**" if cand['ciudad'] == ciudad_elegida else "❌ No seleccionada"
        ranking = f"#{i}" if i <= 3 else f"#{i}"
        explicacion += f"  {ranking} • Ciudad {cand['ciudad']}: {cand['distancia']:.4f} ({cand['distancia_km']:.1f} km) - {estado}\n"
    
    explicacion += f"\n📌 **DECISIÓN TOMADA:** Se eligió la ciudad {ciudad_elegida} porque es la más cercana "
    explicacion += f"({distancia_elegida:.4f} unidades, aproximadamente {distancia_km:.1f} km)"
    
    # Agregar clasificación del viaje
    if distancia_km < 50:
        explicacion += " - ✨ **Viaje corto ideal** (menos de 50 km)"
    elif distancia_km < 200:
        explicacion += " - 🚗 **Viaje medio** (50-200 km)"
    else:
        explicacion += " - 🛣️ **Viaje largo** (más de 200 km)"
    
    # Tiempo estimado en auto
    tiempo_auto = distancia_km / 80
    if tiempo_auto < 1:
        explicacion += f"\n⏱️ Tiempo estimado en auto: {int(tiempo_auto * 60)} minutos"
    else:
        explicacion += f"\n⏱️ Tiempo estimado en auto: {tiempo_auto:.1f} horas"
    
    return explicacion

def two_opt_mejorado(ruta: List[int], distancias: List[List[float]]) -> Tuple[List[int], float, List[Dict]]:
    """
    Algoritmo 2-opt para mejorar una ruta existente
    Con explicaciones detalladas de cada intercambio
    """
    ruta_trabajo = ruta[:-1]  # Remover último nodo (duplicado del inicio)
    n = len(ruta_trabajo)
    mejor_distancia = calcular_distancia_ruta(ruta, distancias)
    historial = []
    
    mejora = True
    iteracion = 0
    
    distancia_inicial = mejor_distancia
    historial.append({
        'ruta_actual': ruta_trabajo + [ruta_trabajo[0]],
        'distancia_actual': mejor_distancia,
        'iteracion': iteracion,
        'descripcion': '🔄 INICIO 2-OPT: Ruta inicial antes de optimizaciones',
        'explicacion_detallada': f'🔄 COMIENZA OPTIMIZACIÓN 2-OPT\n• Ruta inicial con distancia: {mejor_distancia:.4f}\n• Se buscarán intercambios de segmentos que reduzcan la distancia total\n• Algoritmo: Evaluar todos los pares posibles de aristas no adyacentes'
    })
    
    while mejora:
        mejora = False
        iteracion += 1
        
        for i in range(1, n - 1):
            for j in range(i + 1, n):
                if j - i == 1:  # Ciudades consecutivas
                    continue
                
                # Calcular cambio en distancia
                old_dist = (distancias[ruta_trabajo[i - 1]][ruta_trabajo[i]] +
                          distancias[ruta_trabajo[j]][ruta_trabajo[(j + 1) % n]])
                new_dist = (distancias[ruta_trabajo[i - 1]][ruta_trabajo[j]] +
                          distancias[ruta_trabajo[i]][ruta_trabajo[(j + 1) % n]])
                
                # Si mejora, realizar intercambio
                if new_dist < old_dist:
                    # Realizar intercambio 2-opt
                    segmento_original = ruta_trabajo[i:j + 1].copy()
                    ruta_trabajo[i:j + 1] = reversed(ruta_trabajo[i:j + 1])
                    
                    nueva_distancia_total = calcular_distancia_ruta(ruta_trabajo + [ruta_trabajo[0]], distancias)
                    mejora = True
                    
                    reduccion = mejor_distancia - nueva_distancia_total
                    mejora_km = reduccion * 111
                    reduccion_porcentaje = (reduccion / mejor_distancia) * 100
                    
                    explicacion = f"🔄 **INTERCAMBIO 2-OPT REALIZADO** (Iteración {iteracion})\n\n"
                    explicacion += f"• **Segmento intercambiado:** Posiciones {i} a {j}\n"
                    explicacion += f"• **Antes:** {segmento_original} → **Después:** {ruta_trabajo[i:j + 1]}\n"
                    explicacion += f"• **Reducción de distancia:** {reduccion:.4f} unidades ({mejora_km:.1f} km)\n"
                    explicacion += f"• **Mejora porcentual:** {reduccion_porcentaje:.2f}%\n"
                    explicacion += f"• **Nueva distancia total:** {nueva_distancia_total:.4f}\n"
                    explicacion += f"• **Distancia anterior:** {mejor_distancia:.4f}"
                    
                    historial.append({
                        'ruta_actual': ruta_trabajo + [ruta_trabajo[0]],
                        'distancia_actual': nueva_distancia_total,
                        'iteracion': iteracion,
                        'mejora_i': i,
                        'mejora_j': j,
                        'reduccion': reduccion,
                        'descripcion': f'Iteración {iteracion}: Intercambio ({i},{j}) - Reducción: {reduccion:.4f}',
                        'explicacion_detallada': explicacion
                    })
                    
                    mejor_distancia = nueva_distancia_total
                    break  # Salir del loop interno
            
            if mejora:
                break  # Salir del loop externo y reiniciar búsqueda
    
    ruta_final = ruta_trabajo + [ruta_trabajo[0]]
    mejora_total = distancia_inicial - mejor_distancia
    mejora_total_km = mejora_total * 111
    mejora_porcentual = (mejora_total / distancia_inicial) * 100
    
    historial.append({
        'ruta_actual': ruta_final,
        'distancia_actual': mejor_distancia,
        'iteracion': iteracion,
        'descripcion': '✅ OPTIMIZACIÓN COMPLETADA',
        'explicacion_detallada': f'✅ **OPTIMIZACIÓN 2-OPT FINALIZADA**\n\n• **Iteraciones totales:** {iteracion}\n• **Distancia inicial:** {distancia_inicial:.4f}\n• **Distancia final:** {mejor_distancia:.4f}\n• **Mejora total:** {mejora_total:.4f} unidades ({mejora_total_km:.1f} km)\n• **Mejora porcentual:** {mejora_porcentual:.2f}%\n• **Ruta optimizada lista para usar**'
    })
    
    return ruta_final, mejor_distancia, historial

def calcular_distancia_ruta(ruta: List[int], distancias: List[List[float]]) -> float:
    """Calcula la distancia total de una ruta"""
    distancia_total = 0.0
    for i in range(len(ruta) - 1):
        ciudad_actual = ruta[i]
        ciudad_siguiente = ruta[i + 1]
        distancia_total += distancias[ciudad_actual][ciudad_siguiente]
    return distancia_total

def two_opt_swap(route, i, k):
    """Realiza el intercambio 2-opt en una ruta"""
    new_route = route[0:i] + route[i:k+1][::-1] + route[k+1:]
    return new_route

# Pruebas de los algoritmos
if __name__ == "__main__":
    from data_manager import load_ciudades
    from distance_calculator import calcular_matriz_distancias
    
    ciudades = load_ciudades()
    distancias = calcular_matriz_distancias(ciudades)
    
    print("🧪 Probando algoritmos con 10 ciudades...")
    
    # Probar Vecino Más Cercano
    print("🚀 Probando Vecino Más Cercano...")
    ruta_nn, dist_nn, _ = vecino_mas_cercano(distancias, 1)
    print(f"Ruta NN: {ruta_nn}")
    print(f"Distancia NN: {dist_nn:.4f}")
    
    # Probar 2-opt
    print("\n⚡ Probando 2-opt...")
    ruta_2opt, dist_2opt, _ = two_opt_mejorado(ruta_nn, distancias)
    print(f"Ruta 2-opt: {ruta_2opt}")
    print(f"Distancia 2-opt: {dist_2opt:.4f}")
    print(f"Mejora: {dist_nn - dist_2opt:.4f}")