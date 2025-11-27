from flask import Flask, render_template, request, jsonify, send_file
import json
import os
import time
import math
from data_manager import load_ciudades, get_ciudad_data, save_results, clean_json_data
from distance_calculator import (calcular_matriz_distancias, convertir_a_kilometros, 
                               calcular_tiempos_viaje, generar_explicacion_recorrido)
from tsp_algorithms import fuerza_bruta_tsp, vecino_mas_cercano, two_opt_mejorado, calcular_distancia_ruta
from visualization_generator import generar_mapa_ruta, generar_animacion_nn, generar_animacion_2opt, generar_comparacion_grafica
from json_fix import safe_jsonify, SafeJSONEncoder

app = Flask(__name__)
app.config['SECRET_KEY'] = 'tsp_argentina_secret_key_10_ciudades'

# Cargar datos iniciales (10 ciudades)
ciudades = load_ciudades()
matriz_distancias = calcular_matriz_distancias(ciudades)

# Variables globales para almacenar resultados
resultados_globales = {}

@app.route('/')
def index():
    """Página principal con selección de algoritmos"""
    return render_template('index.html', ciudades=ciudades)

@app.route('/seleccion_interactiva')
def seleccion_interactiva():
    """Página de selección interactiva de ciudades"""
    return render_template('seleccion_interactiva.html', ciudades=ciudades)

@app.route('/calcular_ruta_personalizada', methods=['POST'])
def calcular_ruta_personalizada():
    """Calcula ruta para ciudades seleccionadas por el usuario"""
    try:
        data = request.json
        ciudades_seleccionadas = data.get('ciudades', [])
        
        # Validaciones
        if len(ciudades_seleccionadas) < 2:
            return jsonify({
                'success': False, 
                'error': '❌ Debes seleccionar al menos 2 ciudades para calcular una ruta.'
            })
        
        if len(ciudades_seleccionadas) > 10:
            return jsonify({
                'success': False, 
                'error': '❌ Máximo puedes seleccionar 10 ciudades.'
            })
        
        # Determinar algoritmo automáticamente
        algoritmo_usado = determinar_algoritmo_automatico(len(ciudades_seleccionadas))
        
        # Crear subconjunto de ciudades y matriz de distancias
        ciudades_subset, matriz_subset = crear_subconjunto_ciudades(ciudades_seleccionadas)
        
        # Calcular ruta
        start_time = time.time()
        resultado = ejecutar_algoritmo_personalizado(ciudades_subset, matriz_subset, algoritmo_usado)
        tiempo_ejecucion = time.time() - start_time
        
        #  explicación detallada del recorrido
        explicacion_recorrido = generar_explicacion_recorrido(
            resultado['ruta'], 
            ciudades_subset, 
            matriz_subset
        )
        
        distancia_km = convertir_a_kilometros(resultado['distancia'])
        tiempos_viaje = calcular_tiempos_viaje(distancia_km)
        
        resultado.update({
            'algoritmo_usado': algoritmo_usado,
            'tiempo_ejecucion': float(tiempo_ejecucion),
            'num_ciudades': len(ciudades_seleccionadas),
            'explicacion_algoritmo': obtener_explicacion_algoritmo(algoritmo_usado, len(ciudades_seleccionadas)),
            'distancia_km': round(distancia_km, 2),
            'tiempos_viaje': tiempos_viaje,
            'explicacion_recorrido': explicacion_recorrido  
        })
        
        return jsonify({
            'success': True,
            'resultado': resultado
        })
        
    except Exception as e:
        print(f"Error en cálculo personalizado: {e}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/calcular', methods=['POST'])
def calcular_ruta():
    """Endpoint para calcular rutas con diferentes algoritmos - MEJORADO para 10 ciudades"""
    data = request.json
    algoritmo = data.get('algoritmo')
    ciudad_inicio = data.get('ciudad_inicio', 1)  # Por defecto Buenos Aires
    
    try:
        start_time = time.time()
        resultado = None
        
        if algoritmo == 'exhaustivo':
            print("🔍 Iniciando búsqueda exhaustiva para 10 ciudades...")
            ruta, distancia, historial = fuerza_bruta_tsp(matriz_distancias, ciudades)
            tiempo_ejecucion = time.time() - start_time
            
            # Limpiar el historial de valores no serializables
            historial_limpio = clean_json_data(historial)
            
            #  explicación del recorrido
            explicacion_recorrido = generar_explicacion_recorrido(ruta, ciudades, matriz_distancias)
            distancia_km = convertir_a_kilometros(distancia)
            tiempos_viaje = calcular_tiempos_viaje(distancia_km)
            
            resultado = {
                'algoritmo': 'Búsqueda Exhaustiva',
                'ruta': ruta,
                'distancia': float(distancia),
                'tiempo_ejecucion': float(tiempo_ejecucion),
                'ciudades_nombres': [get_ciudad_data(ciudad_id, ciudades) for ciudad_id in ruta],
                'historial': historial_limpio,
                'distancia_km': round(distancia_km, 2),  
                'tiempos_viaje': tiempos_viaje, 
                'explicacion_recorrido': explicacion_recorrido 
            }
            print(f" Búsqueda exhaustiva completada en {tiempo_ejecucion:.2f}s")
            
        elif algoritmo == 'vecino_cercano':
            print(" Ejecutando Vecino Más Cercano...")
            ruta, distancia, historial = vecino_mas_cercano(matriz_distancias, ciudad_inicio)
            tiempo_ejecucion = time.time() - start_time
            
            #  Generar explicación del recorrido
            explicacion_recorrido = generar_explicacion_recorrido(ruta, ciudades, matriz_distancias)
            distancia_km = convertir_a_kilometros(distancia)
            tiempos_viaje = calcular_tiempos_viaje(distancia_km)
            
            resultado = {
                'algoritmo': 'Vecino Más Cercano',
                'ruta': ruta,
                'distancia': float(distancia),
                'tiempo_ejecucion': float(tiempo_ejecucion),
                'ciudades_nombres': [get_ciudad_data(ciudad_id, ciudades) for ciudad_id in ruta],
                'historial': historial,
                'distancia_km': round(distancia_km, 2),  
                'tiempos_viaje': tiempos_viaje,  
                'explicacion_recorrido': explicacion_recorrido  
            }
            print(f" Vecino Más Cercano completado en {tiempo_ejecucion:.3f}s")
            
        elif algoritmo == 'two_opt':
            print(" Ejecutando 2-opt...")
            # Primero obtener ruta con NN
            ruta_nn, distancia_nn, _ = vecino_mas_cercano(matriz_distancias, ciudad_inicio)
            # Luego aplicar 2-opt
            ruta, distancia, historial = two_opt_mejorado(ruta_nn, matriz_distancias)
            tiempo_ejecucion = time.time() - start_time
            
            #  Generar explicación del recorrido
            explicacion_recorrido = generar_explicacion_recorrido(ruta, ciudades, matriz_distancias)
            distancia_km = convertir_a_kilometros(distancia)
            tiempos_viaje = calcular_tiempos_viaje(distancia_km)
            
            resultado = {
                'algoritmo': '2-opt (Mejora)',
                'ruta': ruta,
                'distancia': float(distancia),
                'tiempo_ejecucion': float(tiempo_ejecucion),
                'ciudades_nombres': [get_ciudad_data(ciudad_id, ciudades) for ciudad_id in ruta],
                'historial': historial,
                'distancia_inicial_nn': float(distancia_nn),
                'distancia_km': round(distancia_km, 2),  
                'tiempos_viaje': tiempos_viaje,  
                'explicacion_recorrido': explicacion_recorrido  
            }
            print(f" 2-opt completado en {tiempo_ejecucion:.3f}s")
        
        if resultado:
            # Guardar resultado global para comparaciones
            resultados_globales[algoritmo] = resultado
            save_results(algoritmo, resultado)
            
            # Usar safe_jsonify para evitar problemas con Infinity/NaN
            response_data = {'success': True, 'resultado': resultado}
            return app.response_class(
                response=safe_jsonify(response_data),
                status=200,
                mimetype='application/json'
            )
        else:
            return jsonify({'success': False, 'error': 'Algoritmo no reconocido'})
        
    except Exception as e:
        print(f" Error en cálculo: {e}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/comparar')
def comparar_algoritmos():
    """Página de comparación de todos los algoritmos"""
    # Calcular gaps si tenemos resultados exhaustivos
    if 'exhaustivo' in resultados_globales:
        distancia_optima = resultados_globales['exhaustivo']['distancia']
        
        for algo, resultado in resultados_globales.items():
            if algo != 'exhaustivo':
                gap = ((resultado['distancia'] - distancia_optima) / distancia_optima) * 100
                resultados_globales[algo]['gap'] = gap
    
    return render_template('results.html', resultados=resultados_globales)

@app.route('/visualizar/<algoritmo>')
def visualizar_algoritmo(algoritmo):
    """Página de visualizaciones para cada algoritmo"""
    if algoritmo in resultados_globales:
        resultado = resultados_globales[algoritmo]
        
        # Generar visualizaciones
        try:
            if algoritmo == 'exhaustivo':
                mapa_file = generar_mapa_ruta(ciudades, resultado['ruta'], 
                                            f"Ruta Óptima - {resultado['algoritmo']}", 
                                            f"ruta_{algoritmo}.png")
            elif algoritmo == 'vecino_cercano':
                mapa_file = generar_mapa_ruta(ciudades, resultado['ruta'],
                                            f"Ruta - {resultado['algoritmo']}",
                                            f"ruta_{algoritmo}.png")
                anim_file = generar_animacion_nn(ciudades, resultado['historial'],
                                               f"animacion_{algoritmo}.gif")
            elif algoritmo == 'two_opt':
                mapa_file = generar_mapa_ruta(ciudades, resultado['ruta'],
                                            f"Ruta - {resultado['algoritmo']}",
                                            f"ruta_{algoritmo}.png")
                anim_file = generar_animacion_2opt(ciudades, resultado['historial'],
                                                 f"animacion_{algoritmo}.gif")
            
            return render_template('visualizations.html', 
                                 algoritmo=algoritmo, 
                                 resultado=resultado,
                                 mapa_file=mapa_file,
                                 anim_file=anim_file if 'anim_file' in locals() else None)
        except Exception as e:
            print(f"Error generando visualizaciones: {e}")
            return render_template('visualizations.html', algoritmo=algoritmo, resultado=resultado)
    
    return render_template('visualizations.html', algoritmo=algoritmo)

@app.route('/generar_comparacion')
def generar_comparacion():
    """Genera gráfica comparativa de todos los algoritmos"""
    if len(resultados_globales) >= 2:
        try:
            comparacion_file = generar_comparacion_grafica(resultados_globales, "comparacion_algoritmos.png")
            return jsonify({'success': True, 'file': comparacion_file})
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)})
    return jsonify({'success': False, 'error': 'No hay suficientes resultados'})

@app.route('/api/ciudades')
def api_ciudades():
    """API para obtener datos de las 10 ciudades"""
    return app.response_class(
        response=safe_jsonify(ciudades),
        mimetype='application/json'
    )

@app.route('/api/matriz_distancias')
def api_matriz_distancias():
    """API para obtener matriz de distancias"""
    return app.response_class(
        response=safe_jsonify(matriz_distancias),
        mimetype='application/json'
    )

@app.route('/favicon.ico')
def favicon():
    """Manejar favicon para evitar errores 404"""
    try:
        return send_file('static/favicon.ico', mimetype='image/vnd.microsoft.icon')
    except:
        return '', 404

@app.route('/info')
def info():
    """Página de información sobre las 10 ciudades"""
    info_ciudades = {
        'total_ciudades': len(ciudades),
        'ciudades': ciudades,
        'complejidad_exhaustiva': f"{math.factorial(9):,}",  # 10! = 3,628,800 pero optimizado
        'algoritmos_disponibles': ['Búsqueda Exhaustiva', 'Vecino Más Cercano', '2-opt (Mejora)']
    }
    return render_template('info.html', info=info_ciudades)

#  FUNCIONALIDAD
def determinar_algoritmo_automatico(num_ciudades):
    """Determina automáticamente qué algoritmo usar según el número de ciudades"""
    if num_ciudades <= 6:
        return "Búsqueda Exhaustiva"
    elif num_ciudades <= 8:
        return "Vecino Más Cercano + 2-opt"
    else:
        return "Vecino Más Cercano"

def crear_subconjunto_ciudades(ciudades_seleccionadas):
    """Crea un subconjunto de ciudades y su matriz de distancias"""
    # Crear diccionario de ciudades subset (1-based index)
    ciudades_subset = {}
    for i, ciudad_id in enumerate(ciudades_seleccionadas, 1):
        ciudades_subset[i] = ciudades[ciudad_id]
    
    # Crear matriz de distancias para el subconjunto
    n = len(ciudades_seleccionadas)
    matriz_subset = [[0.0] * (n + 1) for _ in range(n + 1)]
    
    for i, ciudad_i_id in enumerate(ciudades_seleccionadas, 1):
        for j, ciudad_j_id in enumerate(ciudades_seleccionadas, 1):
            matriz_subset[i][j] = matriz_distancias[ciudad_i_id][ciudad_j_id]
    
    return ciudades_subset, matriz_subset

def ejecutar_algoritmo_personalizado(ciudades_subset, matriz_subset, algoritmo):
    """Ejecuta el algoritmo seleccionado en el subconjunto de ciudades"""
    ciudad_inicio = 1  # Siempre empezar por la primera ciudad seleccionada
    
    if algoritmo == "Búsqueda Exhaustiva":
        ruta, distancia, historial = fuerza_bruta_tsp(matriz_subset, ciudades_subset)
    elif algoritmo == "Vecino Más Cercano + 2-opt":
        # Primero obtener ruta con Vecino Más Cercano
        ruta_nn, distancia_nn, _ = vecino_mas_cercano(matriz_subset, ciudad_inicio)
        # Luego aplicar 2-opt
        ruta, distancia, historial = two_opt_mejorado(ruta_nn, matriz_subset)
    else:  # "Vecino Más Cercano"
        ruta, distancia, historial = vecino_mas_cercano(matriz_subset, ciudad_inicio)
    
    # Convertir IDs de ruta a nombres de ciudades
    ciudades_nombres = [get_ciudad_data(ciudad_id, ciudades_subset) for ciudad_id in ruta]
    
    return {
        'ruta': ruta,
        'ruta_nombres': [ciudad['nombre'] for ciudad in ciudades_nombres],
        'distancia': float(distancia),
        'ciudades_seleccionadas': [ciudades_subset[i]['nombre'] for i in range(1, len(ciudades_subset) + 1)],
        'historial': historial
    }

def obtener_explicacion_algoritmo(algoritmo, num_ciudades):
    """Provee una explicación de por qué se usó ese algoritmo"""
    explicaciones = {
        "Búsqueda Exhaustiva": f"🔍 Se usó <strong>Búsqueda Exhaustiva</strong> porque con {num_ciudades} ciudades podemos encontrar la solución óptima garantizada en tiempo razonable.",
        "Vecino Más Cercano + 2-opt": f"⚡ Se usó <strong>Vecino Más Cercano + 2-opt</strong> para balancear velocidad y calidad con {num_ciudades} ciudades.",
        "Vecino Más Cercano": f"🚀 Se usó <strong>Vecino Más Cercano</strong> por ser el más rápido para {num_ciudades} ciudades, ideal para una solución rápida."
    }
    return explicaciones.get(algoritmo, f"Algoritmo: {algoritmo}")

if __name__ == '__main__':
    # Crear directorios necesarios
    os.makedirs('static/generated/plots', exist_ok=True)
    os.makedirs('static/generated/animations', exist_ok=True)
    os.makedirs('data/results', exist_ok=True)
    
    print(" TSP Argentina - Con explicaciones detalladas y tiempos de viaje")
    print(" Nueva funcionalidad: /seleccion_interactiva")
    print(" Incluye: Tiempos de viaje realistas y explicaciones paso a paso")
    print(" Servidor disponible en: http://127.0.0.1:5000")
    
    app.run(debug=True, host='0.0.0.0', port=5000)