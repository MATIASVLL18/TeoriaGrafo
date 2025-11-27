import matplotlib
matplotlib.use('Agg')  # Backend no interactivo
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from typing import List, Dict, Any
import os
import numpy as np

def generar_mapa_ruta(ciudades: Dict, ruta: List[int], titulo: str, filename: str) -> str:
    """Genera un mapa estático con la ruta"""
    try:
        fig, ax = plt.subplots(figsize=(14, 10))
        
        # Extraer coordenadas
        lons = [ciudades[ciudad_id]['lon'] for ciudad_id in ruta]
        lats = [ciudades[ciudad_id]['lat'] for ciudad_id in ruta]
        nombres = [ciudades[ciudad_id]['nombre'] for ciudad_id in ruta]
        
        # Dibujar todas las ciudades como puntos
        for ciudad_id, datos in ciudades.items():
            ax.plot(datos['lon'], datos['lat'], 'o', markersize=8, 
                   color='lightblue', alpha=0.7, markeredgecolor='black')
        
        # Dibujar la ruta
        ax.plot(lons, lats, 'o-', linewidth=3, markersize=10, 
               color='red', alpha=0.8, markerfacecolor='yellow',
               markeredgecolor='red', markeredgewidth=2)
        
        # Dibujar flechas de dirección
        for i in range(len(ruta) - 1):
            ax.annotate('', 
                       xy=(lons[i+1], lats[i+1]), 
                       xytext=(lons[i], lats[i]),
                       arrowprops=dict(arrowstyle='->', 
                                     color='blue', 
                                     lw=2,
                                     alpha=0.7))
        
        # Etiquetar ciudades con números de orden
        for i, (lon, lat, nombre, ciudad_id) in enumerate(zip(lons, lats, nombres, ruta)):
            ax.annotate(f'{i+1}. {nombre} (ID: {ciudad_id})', 
                       (lon, lat), 
                       xytext=(8, 8), 
                       textcoords='offset points',
                       fontsize=10,
                       bbox=dict(boxstyle="round,pad=0.3", facecolor="yellow", alpha=0.7),
                       arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=0"))
        
        # Configurar el gráfico
        ax.set_xlabel('Longitud', fontsize=12, fontweight='bold')
        ax.set_ylabel('Latitud', fontsize=12, fontweight='bold')
        ax.set_title(titulo, fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3)
        
        # Ajustar márgenes
        plt.tight_layout()
        
        # Guardar figura
        os.makedirs('static/generated/plots', exist_ok=True)
        filepath = f'static/generated/plots/{filename}'
        plt.savefig(filepath, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f" Mapa guardado: {filepath}")
        return filepath
        
    except Exception as e:
        print(f" Error generando mapa: {e}")
        return None

def generar_animacion_nn(ciudades: Dict, historial: List[Dict], filename: str) -> str:
    """Genera animación del algoritmo Vecino Más Cercano"""
    try:
        fig, ax = plt.subplots(figsize=(14, 10))
        
        def animate(frame):
            ax.clear()
            if frame < len(historial):
                paso = historial[frame]
                
                # Dibujar todas las ciudades
                for ciudad_id, datos in ciudades.items():
                    color = 'red' if ciudad_id == paso.get('ciudad_actual') else 'lightblue'
                    marker = 'D' if ciudad_id == paso.get('ciudad_actual') else 'o'
                    ax.plot(datos['lon'], datos['lat'], marker, 
                           color=color, alpha=0.8, markersize=10,
                           markeredgecolor='black')
                    ax.annotate(datos['nombre'], (datos['lon'], datos['lat']), 
                               xytext=(5, 5), textcoords='offset points', 
                               fontsize=9, fontweight='bold')
                
                # Dibujar ruta actual
                ruta_actual = paso['ruta_actual']
                lons = [ciudades[ciudad_id]['lon'] for ciudad_id in ruta_actual]
                lats = [ciudades[ciudad_id]['lat'] for ciudad_id in ruta_actual]
                
                if len(ruta_actual) > 1:
                    ax.plot(lons, lats, 'o-', linewidth=2, markersize=8, 
                           color='green', alpha=0.7)
                
                # Resaltar ciudad actual
                if 'ciudad_actual' in paso:
                    ciudad_act = paso['ciudad_actual']
                    ax.plot(ciudades[ciudad_act]['lon'], ciudades[ciudad_act]['lat'], 
                           'D', markersize=15, color='red', alpha=0.8)
                
                # Mostrar candidatos si existen
                if 'candidatos' in paso and paso['candidatos']:
                    for candidato in paso['candidatos']:
                        ciudad_cand = candidato['ciudad']
                        ax.plot(ciudades[ciudad_cand]['lon'], ciudades[ciudad_cand]['lat'],
                               'o', markersize=12, color='orange', alpha=0.6)
                
                titulo = f"Vecino Más Cercano - Paso {paso.get('paso', 0)}"
                titulo += f"\nDistancia Acumulada: {paso.get('distancia_actual', 0):.4f}"
                if 'descripcion' in paso:
                    titulo += f"\n{paso['descripcion']}"
                
                ax.set_title(titulo, fontsize=12, fontweight='bold')
                ax.set_xlabel('Longitud')
                ax.set_ylabel('Latitud')
                ax.grid(True, alpha=0.3)
        
        # Crear animación
        anim = animation.FuncAnimation(fig, animate, frames=len(historial), 
                                     interval=1000, repeat=False)
        
        os.makedirs('static/generated/animations', exist_ok=True)
        filepath = f'static/generated/animations/{filename}'
        
        # Guardar como GIF
        anim.save(filepath, writer='pillow', fps=1, dpi=100)
        plt.close()
        
        print(f" Animación NN guardada: {filepath}")
        return filepath
        
    except Exception as e:
        print(f" Error generando animación NN: {e}")
        return None

def generar_animacion_2opt(ciudades: Dict, historial: List[Dict], filename: str) -> str:
    """Genera animación del algoritmo 2-opt"""
    try:
        fig, ax = plt.subplots(figsize=(14, 10))
        
        def animate(frame):
            ax.clear()
            if frame < len(historial):
                paso = historial[frame]
                
                # Dibujar todas las ciudades
                for ciudad_id, datos in ciudades.items():
                    ax.plot(datos['lon'], datos['lat'], 'o', 
                           color='lightblue', alpha=0.7, markersize=8,
                           markeredgecolor='black')
                    ax.annotate(datos['nombre'], (datos['lon'], datos['lat']), 
                               xytext=(5, 5), textcoords='offset points', 
                               fontsize=9)
                
                # Dibujar ruta actual
                ruta_actual = paso['ruta_actual']
                lons = [ciudades[ciudad_id]['lon'] for ciudad_id in ruta_actual]
                lats = [ciudades[ciudad_id]['lat'] for ciudad_id in ruta_actual]
                
                if len(ruta_actual) > 1:
                    ax.plot(lons, lats, 'o-', linewidth=3, markersize=10, 
                           color='purple', alpha=0.8)
                
                # Resaltar intercambio si existe
                if 'mejora_i' in paso and 'mejora_j' in paso:
                    i, j = paso['mejora_i'], paso['mejora_j']
                    if i < len(lons) and j < len(lons):
                        # Dibujar las aristas que se intercambian
                        ax.plot([lons[i], lons[j]], [lats[i], lats[j]], 
                               'r--', linewidth=4, alpha=0.8, label='Intercambio')
                
                titulo = f"2-opt - Iteración {paso.get('iteracion', 0)}"
                titulo += f"\nDistancia: {paso.get('distancia_actual', 0):.4f}"
                if 'reduccion' in paso:
                    titulo += f" (Mejora: {paso['reduccion']:.4f})"
                if 'descripcion' in paso:
                    titulo += f"\n{paso['descripcion']}"
                
                ax.set_title(titulo, fontsize=12, fontweight='bold')
                ax.set_xlabel('Longitud')
                ax.set_ylabel('Latitud')
                ax.grid(True, alpha=0.3)
                if 'mejora_i' in paso:
                    ax.legend()
        
        anim = animation.FuncAnimation(fig, animate, frames=len(historial), 
                                     interval=1500, repeat=False)
        
        os.makedirs('static/generated/animations', exist_ok=True)
        filepath = f'static/generated/animations/{filename}'
        
        anim.save(filepath, writer='pillow', fps=0.8, dpi=100)
        plt.close()
        
        print(f" Animación 2-opt guardada: {filepath}")
        return filepath
        
    except Exception as e:
        print(f" Error generando animación 2-opt: {e}")
        return None

def generar_comparacion_grafica(resultados: Dict, filename: str) -> str:
    """Genera gráfica comparativa de los algoritmos"""
    try:
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        
        # Usar claves consistentes
        algoritmos_claves = ['exhaustivo', 'vecino_cercano', 'two_opt']
        algoritmos_nombres = {
            'exhaustivo': 'Búsqueda Exhaustiva',
            'vecino_cercano': 'Vecino Más Cercano', 
            'two_opt': '2-opt (Mejora)'
        }
        
        # Filtrar algoritmos que existen en resultados
        algoritmos_presentes = [algo for algo in algoritmos_claves if algo in resultados]
        
        if not algoritmos_presentes:
            print(" No hay resultados para comparar")
            return None
            
        distancias = [resultados[algo]['distancia'] for algo in algoritmos_presentes]
        tiempos = [resultados[algo].get('tiempo_ejecucion', 0) for algo in algoritmos_presentes]
        nombres = [algoritmos_nombres[algo] for algo in algoritmos_presentes]
        
        # Gráfico 1: Comparación de distancias
        bars1 = ax1.bar(nombres, distancias, 
                       color=['#FF6B6B', '#4ECDC4', '#45B7D1'], alpha=0.8)
        ax1.set_ylabel('Distancia Total', fontweight='bold')
        ax1.set_title('Comparación de Distancias de Ruta', fontweight='bold', pad=20)
        ax1.grid(True, alpha=0.3, axis='y')
        
        # Añadir valores en las barras
        for bar in bars1:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                    f'{height:.2f}', ha='center', va='bottom', fontweight='bold')
        
        # Gráfico 2: Comparación de tiempos
        bars2 = ax2.bar(nombres, tiempos, 
                       color=['#FFA07A', '#20B2AA', '#1E90FF'], alpha=0.8)
        ax2.set_ylabel('Tiempo de Ejecución (segundos)', fontweight='bold')
        ax2.set_title('Comparación de Tiempos de Ejecución', fontweight='bold', pad=20)
        ax2.grid(True, alpha=0.3, axis='y')
        
        # Añadir valores en las barras
        for bar in bars2:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                    f'{height:.3f}s', ha='center', va='bottom', fontweight='bold')
        
        # Gráfico 3: Gap de optimalidad
        if 'exhaustivo' in resultados:
            distancia_optima = resultados['exhaustivo']['distancia']
            gaps = []
            algos_sin_exhaustivo = []
            
            for algo in algoritmos_presentes:
                if algo != 'exhaustivo':
                    gap = ((resultados[algo]['distancia'] - distancia_optima) / distancia_optima) * 100
                    gaps.append(gap)
                    algos_sin_exhaustivo.append(algoritmos_nombres[algo])
            
            if algos_sin_exhaustivo:
                bars3 = ax3.bar(algos_sin_exhaustivo, gaps, 
                               color=['#FFD700', '#32CD32'], alpha=0.8)
                ax3.set_ylabel('Gap de Optimalidad (%)', fontweight='bold')
                ax3.set_title('Gap Respecto a la Solución Óptima', fontweight='bold', pad=20)
                ax3.grid(True, alpha=0.3, axis='y')
                
                for bar in bars3:
                    height = bar.get_height()
                    ax3.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                            f'{height:.2f}%', ha='center', va='bottom', fontweight='bold')
        
        # Gráfico 4: Speedup vs exhaustivo
        if 'exhaustivo' in resultados:
            tiempo_exhaustivo = resultados['exhaustivo']['tiempo_ejecucion']
            speedups = []
            algos_sin_exhaustivo = []
            
            for algo in algoritmos_presentes:
                if algo != 'exhaustivo':
                    speedup = tiempo_exhaustivo / max(resultados[algo]['tiempo_ejecucion'], 0.001)
                    speedups.append(speedup)
                    algos_sin_exhaustivo.append(algoritmos_nombres[algo])
            
            if algos_sin_exhaustivo:
                bars4 = ax4.bar(algos_sin_exhaustivo, speedups, 
                               color=['#FF69B4', '#9370DB'], alpha=0.8)
                ax4.set_ylabel('Speedup (veces más rápido)', fontweight='bold')
                ax4.set_title('Speedup vs Búsqueda Exhaustiva', fontweight='bold', pad=20)
                ax4.grid(True, alpha=0.3, axis='y')
                
                for bar in bars4:
                    height = bar.get_height()
                    ax4.text(bar.get_x() + bar.get_width()/2., height + 1,
                            f'{height:.0f}x', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout(pad=3.0)
        
        os.makedirs('static/generated/plots', exist_ok=True)
        filepath = f'static/generated/plots/{filename}'
        plt.savefig(filepath, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close()
        
        print(f" Gráfica comparativa guardada: {filepath}")
        return filepath
        
    except Exception as e:
        print(f" Error generando gráfica comparativa: {e}")
        return None