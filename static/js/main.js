// JavaScript principal para TSP Argentina 

document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // Configurar evento del formulario
    const algoritmoForm = document.getElementById('algoritmoForm');
    if (algoritmoForm) {
        algoritmoForm.addEventListener('submit', handleFormSubmit);
    }

    // Configurar cambio de algoritmo
    const algoritmoSelect = document.getElementById('algoritmo');
    if (algoritmoSelect) {
        algoritmoSelect.addEventListener('change', updateAlgorithmInfo);
        // Inicializar información del algoritmo
        updateAlgorithmInfo();
    }

    // Inicializar funcionalidad interactiva si existe
    initializeInteractiveFeatures();

    // Cargar datos iniciales si es necesario
    loadInitialData();
}

// 🔥 NUEVAS FUNCIONES PARA LA SELECCIÓN INTERACTIVA
function initializeInteractiveFeatures() {
    // Verificar si estamos en la página de selección interactiva
    const citiesContainer = document.getElementById('cities-container');
    if (citiesContainer) {
        setupInteractiveSelection();
    }
}

function setupInteractiveSelection() {
    console.log('Inicializando selección interactiva de ciudades...');
    
    // Configurar eventos para los checkboxes de ciudades
    document.querySelectorAll('input[name="city"]').forEach(checkbox => {
        checkbox.addEventListener('change', updateCityCounter);
    });
    
    // Inicializar contador
    updateCityCounter();
}

function updateCityCounter() {
    const selectedCount = document.querySelectorAll('input[name="city"]:checked').length;
    const counterBadge = document.getElementById('contador-ciudades');
    
    if (counterBadge) {
        counterBadge.textContent = selectedCount;
        
        // Cambiar color según la cantidad seleccionada
        if (selectedCount < 2) {
            counterBadge.style.background = '#dc3545'; // Rojo
        } else if (selectedCount <= 6) {
            counterBadge.style.background = '#28a745'; // Verde
        } else {
            counterBadge.style.background = '#ffc107'; // Amarillo
        }
    }
}

function seleccionarTodas() {
    document.querySelectorAll('input[name="city"]').forEach(checkbox => {
        checkbox.checked = true;
    });
    updateCityCounter();
    showNotification('Todas las ciudades seleccionadas', 'success');
}

function deseleccionarTodas() {
    document.querySelectorAll('input[name="city"]').forEach(checkbox => {
        checkbox.checked = false;
    });
    updateCityCounter();
    showNotification('Selección limpiada', 'info');
}

async function calcularRutaPersonalizada() {
    const ciudadesSeleccionadas = Array.from(document.querySelectorAll('input[name="city"]:checked'))
                                       .map(checkbox => parseInt(checkbox.value));

    // Validaciones
    if (ciudadesSeleccionadas.length < 2) {
        showNotification(' Debes seleccionar al menos 2 ciudades para calcular una ruta.', 'error');
        return;
    }

    if (ciudadesSeleccionadas.length > 10) {
        showNotification(' Máximo puedes seleccionar 10 ciudades.', 'error');
        return;
    }

    // Mostrar loading
    const resultadoDiv = document.getElementById('resultado-ruta');
    resultadoDiv.style.display = 'block';
    resultadoDiv.innerHTML = `
        <div class="text-center">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Calculando...</span>
            </div>
            <p class="mt-2">Calculando la mejor ruta para ${ciudadesSeleccionadas.length} ciudades...</p>
            <small class="text-muted">Algoritmo automático: ${determinarAlgoritmoAutomatico(ciudadesSeleccionadas.length)}</small>
        </div>
    `;

    try {
        const response = await fetch('/calcular_ruta_personalizada', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                ciudades: ciudadesSeleccionadas
            })
        });

        const data = await response.json();

        if (data.success) {
            mostrarResultadoInteractivo(data.resultado);
        } else {
            resultadoDiv.innerHTML = `
                <div class="alert alert-danger">
                    <i class="fas fa-exclamation-triangle me-2"></i>
                    ${data.error}
                </div>
            `;
        }
    } catch (error) {
        resultadoDiv.innerHTML = `
            <div class="alert alert-danger">
                <i class="fas fa-exclamation-triangle me-2"></i>
                Error al calcular la ruta: ${error.message}
            </div>
        `;
    }
}

function determinarAlgoritmoAutomatico(numCiudades) {
    if (numCiudades <= 6) {
        return "Búsqueda Exhaustiva";
    } else if (numCiudades <= 8) {
        return "Vecino Más Cercano + 2-opt";
    } else {
        return "Vecino Más Cercano";
    }
}

function mostrarResultadoInteractivo(resultado) {
    const resultadoDiv = document.getElementById('resultado-ruta');
    
    resultadoDiv.innerHTML = `
        <div class="row">
            <div class="col-12">
                <h4 class="text-primary">
                    <i class="fas fa-route me-2"></i>
                    Resultados para ${resultado.num_ciudades} ciudades
                </h4>
                
                <div class="info-algoritmo">
                    <i class="fas fa-info-circle me-2"></i>
                    ${resultado.explicacion_algoritmo}
                </div>
                
                <div class="metricas">
                    <div class="metrica">
                        <span class="label">📍 Mejor Ruta:</span>
                        <span class="valor">${resultado.ruta_nombres.join(' → ')}</span>
                    </div>
                    <div class="metrica">
                        <span class="label">📏 Distancia Total:</span>
                        <span class="valor">${resultado.distancia.toFixed(4)} unidades</span>
                    </div>
                    <div class="metrica">
                        <span class="label">⏱️ Tiempo de Cálculo:</span>
                        <span class="valor">${resultado.tiempo_ejecucion.toFixed(3)} segundos</span>
                    </div>
                    <div class="metrica">
                        <span class="label">🔄 Algoritmo Usado:</span>
                        <span class="valor algorithm-badge">${resultado.algoritmo_usado}</span>
                    </div>
                </div>
                
                <div class="explicacion-tiempo">
                    <strong><i class="fas fa-clock me-1"></i>¿Por qué este tiempo?</strong><br>
                    ${obtenerExplicacionTiempo(resultado.num_ciudades, resultado.algoritmo_usado)}
                </div>
                
                <div class="text-center mt-4">
                    <button class="btn btn-outline-primary me-2" onclick="calcularOtraRuta()">
                        <i class="fas fa-redo me-1"></i>Calcular Otra Ruta
                    </button>
                    <button class="btn btn-outline-success" onclick="irAComparacion()">
                        <i class="fas fa-chart-bar me-1"></i>Ver Comparación Completa
                    </button>
                </div>
            </div>
        </div>
    `;
    
    // Scroll suave a los resultados
    resultadoDiv.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function obtenerExplicacionTiempo(numCiudades, algoritmo) {
    const permutaciones = factorial(numCiudades - 1) / 2;
    
    switch(algoritmo) {
        case "Búsqueda Exhaustiva":
            return `Se evaluaron ${permutaciones} rutas posibles para encontrar la solución óptima garantizada.`;
        case "Vecino Más Cercano + 2-opt":
            return `Combinación eficiente: construcción rápida (O(n²)) + mejora local para acercarse al óptimo.`;
        case "Vecino Más Cercano":
            return `Algoritmo greedy muy rápido (O(n²)) ideal para muchas ciudades, aunque no garantiza optimalidad.`;
        default:
            return `Algoritmo optimizado para ${numCiudades} ciudades.`;
    }
}

function factorial(n) {
    return n <= 1 ? 1 : n * factorial(n - 1);
}

function calcularOtraRuta() {
    const resultadoDiv = document.getElementById('resultado-ruta');
    resultadoDiv.style.display = 'none';
    
    // Scroll al inicio de la sección de selección
    document.querySelector('.city-selector').scrollIntoView({ 
        behavior: 'smooth', 
        block: 'start' 
    });
}

function irAComparacion() {
    window.location.href = '/comparar';
}

function handleFormSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const algoritmo = formData.get('algoritmo');
    const ciudadInicio = parseInt(formData.get('ciudad_inicio'));
    
    calcularRuta(algoritmo, ciudadInicio);
}

function updateAlgorithmInfo() {
    const algoritmoSelect = document.getElementById('algoritmo');
    const calcularBtn = document.getElementById('calcularBtn');
    const algoritmoHelp = document.getElementById('algoritmoHelp');
    
    if (!algoritmoSelect || !calcularBtn) return;
    
    const algoritmo = algoritmoSelect.value;
    const info = getAlgorithmInfo(algoritmo);
    
    // Actualizar texto de ayuda
    if (algoritmoHelp) {
        algoritmoHelp.textContent = info.descripcion;
    }
    
    // Actualizar botón
    calcularBtn.innerHTML = `<i class="fas fa-${info.icono} me-2"></i>${info.textoBoton}`;
    calcularBtn.className = `btn btn-${info.color} w-100 py-2 fw-bold`;
    
    // Mostrar/ocultar advertencia para exhaustivo
    const warningElement = document.getElementById('exhaustivoWarning');
    if (algoritmo === 'exhaustivo') {
        if (!warningElement) {
            showExhaustiveWarning();
        }
    } else if (warningElement) {
        warningElement.remove();
    }
}

function getAlgorithmInfo(algoritmo) {
    const algoritmos = {
        'exhaustivo': {
            descripcion: 'Garantiza la solución óptima pero puede tomar varios minutos para 9 ciudades.',
            textoBoton: 'Calcular Ruta Óptima (Puede ser lento)',
            icono: 'search',
            color: 'warning'
        },
        'vecino_cercano': {
            descripcion: 'Heurística rápida que encuentra una solución buena en segundos.',
            textoBoton: 'Calcular Ruta Rápida',
            icono: 'walking',
            color: 'primary'
        },
        'two_opt': {
            descripcion: 'Mejora una solución inicial usando intercambios locales. Balance entre velocidad y calidad.',
            textoBoton: 'Calcular Ruta Mejorada',
            icono: 'sync-alt',
            color: 'success'
        }
    };
    
    return algoritmos[algoritmo] || algoritmos['vecino_cercano'];
}

function showExhaustiveWarning() {
    const form = document.getElementById('algoritmoForm');
    const warningDiv = document.createElement('div');
    warningDiv.id = 'exhaustivoWarning';
    warningDiv.className = 'alert alert-warning mt-3';
    warningDiv.innerHTML = `
        <i class="fas fa-exclamation-triangle me-2"></i>
        <strong>Advertencia:</strong> La búsqueda exhaustiva para 9 ciudades evaluará 362,880 rutas. 
        Esto puede tomar entre 30-60 segundos dependiendo de tu computadora.
    `;
    form.parentNode.insertBefore(warningDiv, form.nextSibling);
}

async function calcularRuta(algoritmo, ciudadInicio) {
    const resultadosDiv = document.getElementById('resultados');
    const loadingDiv = document.getElementById('loading');
    const calcularBtn = document.getElementById('calcularBtn');
    const progressBar = document.getElementById('progressBar');
    
    // Mostrar loading
    loadingDiv.style.display = 'block';
    resultadosDiv.style.display = 'none';
    calcularBtn.disabled = true;
    
    const loadingText = document.getElementById('loadingText');
    loadingText.textContent = getMensajeLoading(algoritmo);
    
    // Simular progreso para algoritmos largos
    if (algoritmo === 'exhaustivo') {
        simulateProgress(progressBar);
    } else {
        progressBar.style.width = '100%';
    }
    
    try {
        const response = await fetch('/calcular', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                algoritmo: algoritmo,
                ciudad_inicio: ciudadInicio
            })
        });
        
        const data = await response.json();
        
        // Ocultar loading
        loadingDiv.style.display = 'none';
        calcularBtn.disabled = false;
        progressBar.style.width = '0%';
        
        if (data.success) {
            mostrarResultados(data.resultado);
            resultadosDiv.style.display = 'block';
            
            // Scroll suave a resultados
            resultadosDiv.scrollIntoView({ 
                behavior: 'smooth', 
                block: 'start' 
            });
            
            // Mostrar notificación de éxito
            showNotification('¡Cálculo completado!', 'success');
        } else {
            showNotification('Error: ' + data.error, 'error');
        }
        
    } catch (error) {
        loadingDiv.style.display = 'none';
        calcularBtn.disabled = false;
        progressBar.style.width = '0%';
        showNotification('Error de conexión: ' + error, 'error');
    }
}

function getMensajeLoading(algoritmo) {
    const mensajes = {
        'exhaustivo': '🔍 Buscando solución óptima... (Esto puede tomar 30-60 segundos)',
        'vecino_cercano': '🚀 Calculando ruta con Vecino Más Cercano...',
        'two_opt': '⚡ Mejorando ruta con algoritmo 2-opt...'
    };
    return mensajes[algoritmo] || 'Procesando...';
}

function simulateProgress(progressBar) {
    let progress = 0;
    const interval = setInterval(() => {
        progress += Math.random() * 10;
        if (progress >= 90) {
            clearInterval(interval);
            progressBar.style.width = '90%';
        } else {
            progressBar.style.width = progress + '%';
        }
    }, 500);
}

function mostrarResultados(resultado) {
    const contenido = document.getElementById('resultadoContenido');
    
    let html = `
        <div class="row">
            <div class="col-md-6">
                <h6 class="text-primary">
                    <i class="fas fa-${getAlgorithmIcon(resultado.algoritmo)} me-2"></i>
                    ${resultado.algoritmo}
                </h6>
                <p><strong>Distancia Total:</strong> 
                   <span class="badge bg-secondary fs-6">${resultado.distancia.toFixed(4)}</span>
                </p>
                <p><strong>Tiempo de Ejecución:</strong> 
                   <span class="badge bg-info text-dark">${resultado.tiempo_ejecucion.toFixed(3)} segundos</span>
                </p>
            </div>
            <div class="col-md-6">
                <p><strong>Ruta Optimizada:</strong></p>
                <div class="bg-light p-3 rounded">
                    <small>
    `;
    
    resultado.ciudades_nombres.forEach((ciudad, index) => {
        html += `${index + 1}. ${ciudad.nombre}${index < resultado.ciudades_nombres.length - 1 ? ' → ' : ''}`;
    });
    
    html += `
                    </small>
                </div>
            </div>
        </div>
        
        <!-- Botones de acción -->
        <div class="row mt-4">
            <div class="col-md-4">
                <a href="/visualizar/${resultado.algoritmo.toLowerCase().split(' ')[0]}" 
                   class="btn btn-outline-primary w-100">
                   <i class="fas fa-eye me-2"></i>Ver Visualizaciones
                </a>
            </div>
            <div class="col-md-4">
                <a href="/comparar" class="btn btn-outline-success w-100">
                   <i class="fas fa-chart-bar me-2"></i>Comparar Algoritmos
                </a>
            </div>
            <div class="col-md-4">
                <button onclick="ejecutarOtroAlgoritmo()" class="btn btn-outline-warning w-100">
                   <i class="fas fa-redo me-2"></i>Probar Otro
                </button>
            </div>
        </div>
        
        <!-- Información adicional -->
        <div class="mt-3 p-3 bg-light rounded">
            <small class="text-muted">
                <i class="fas fa-info-circle me-1"></i>
                ${getResultInfo(resultado)}
            </small>
        </div>
    `;
    
    contenido.innerHTML = html;
}

function getAlgorithmIcon(algoritmo) {
    const icons = {
        'Búsqueda Exhaustiva': 'search',
        'Vecino Más Cercano': 'walking',
        '2-opt (Mejora)': 'sync-alt'
    };
    return icons[algoritmo] || 'chart-line';
}

function getResultInfo(resultado) {
    if (resultado.algoritmo === 'Búsqueda Exhaustiva') {
        return 'Esta es la solución óptima garantizada. Se evaluaron todas las rutas posibles.';
    } else if (resultado.algoritmo === 'Vecino Más Cercano') {
        return 'Solución heurística rápida. Puede no ser óptima pero es computacionalmente eficiente.';
    } else if (resultado.algoritmo === '2-opt (Mejora)') {
        if (resultado.distancia_inicial_nn) {
            return `Mejora de ${(resultado.distancia_inicial_nn - resultado.distancia).toFixed(4)} sobre la solución inicial del Vecino Más Cercano.`;
        }
        return 'Solución mejorada mediante intercambios locales de aristas.';
    }
    return '';
}

function ejecutarOtroAlgoritmo() {
    document.getElementById('resultados').style.display = 'none';
    document.getElementById('algoritmoForm').scrollIntoView({ 
        behavior: 'smooth', 
        block: 'start' 
    });
}

function showNotification(mensaje, tipo) {
    // Crear notificación toast simple
    const toast = document.createElement('div');
    toast.className = `alert alert-${tipo === 'error' ? 'danger' : 'success'} alert-dismissible fade show`;
    toast.style.position = 'fixed';
    toast.style.top = '20px';
    toast.style.right = '20px';
    toast.style.zIndex = '9999';
    toast.style.minWidth = '300px';
    toast.innerHTML = `
        ${mensaje}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(toast);
    
    // Auto-remover después de 5 segundos
    setTimeout(() => {
        if (toast.parentNode) {
            toast.parentNode.removeChild(toast);
        }
    }, 5000);
}

function loadInitialData() {
    // Cargar datos iniciales si es necesario
    console.log('Aplicación TSP Argentina inicializada - Con funcionalidad interactiva');
}

// Utilidades adicionales
function formatTime(seconds) {
    if (seconds < 1) {
        return (seconds * 1000).toFixed(0) + 'ms';
    } else if (seconds < 60) {
        return seconds.toFixed(2) + 's';
    } else {
        const minutes = Math.floor(seconds / 60);
        const remainingSeconds = seconds % 60;
        return `${minutes}m ${remainingSeconds.toFixed(0)}s`;
    }
}

function formatDistance(distance) {
    return distance.toFixed(4);
}
window.calcularRutaPersonalizada = calcularRutaPersonalizada;
window.seleccionarTodas = seleccionarTodas;
window.deseleccionarTodas = deseleccionarTodas;
window.calcularOtraRuta = calcularOtraRuta;
window.irAComparacion = irAComparacion;

// Exportar funciones existentes para uso global
window.calcularRuta = calcularRuta;
window.ejecutarOtroAlgoritmo = ejecutarOtroAlgoritmo;