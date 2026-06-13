// =============================================================================
// SmartExport Inventory — main.js
// Frontend JavaScript: consumo de API Flask, UI dinámica, gestión de estado
// Requisitos académicos: Variables, Funciones, Condicionales, Ciclos, Strings, Listas
// =============================================================================

"use strict";

// -----------------------------------------------------------------------
// VARIABLES GLOBALES DE ESTADO  (Requisito académico: Variables)
// -----------------------------------------------------------------------
const API_BASE    = '';                    // String: base URL de la API
let seccionActual = 'dashboard';           // String: sección visible actual
let inventarioCache = [];                  // Lista: cache de productos
let pedidosCache    = [];                  // Lista: cache de pedidos
let productoEditando = null;               // Variable: código en edición (null si nuevo)
let pedidoEditando   = null;               // Variable: ID pedido en edición

// -----------------------------------------------------------------------
// INICIALIZACIÓN AL CARGAR LA PÁGINA
// -----------------------------------------------------------------------
document.addEventListener('DOMContentLoaded', () => {
  mostrarFechaHora();          // Muestra fecha en topbar
  cargarDashboard();           // Carga datos del dashboard
  cargarInventario();          // Pre-carga inventario en cache

  // Actualiza la fecha cada minuto
  setInterval(mostrarFechaHora, 60000);
});

// =============================================================================
// FUNCIÓN: mostrarFechaHora
// Muestra la fecha y hora actual en el topbar
// =============================================================================
function mostrarFechaHora() {
  const ahora = new Date();
  // Formato: "Jue 11 Jun 2026 14:32"
  const opciones = { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' };
  const fechaStr = ahora.toLocaleDateString('es-CO', opciones);
  const horaStr  = ahora.toLocaleTimeString('es-CO', { hour: '2-digit', minute: '2-digit' });
  const elemento = document.getElementById('topbar-fecha');
  if (elemento) elemento.textContent = `${fechaStr} ${horaStr}`;  // String concatenado
}

// =============================================================================
// FUNCIÓN: navegarA
// Gestiona la navegación entre secciones del SPA
// Parámetros:
//   seccion (string): ID de la sección destino
//   linkEl (Element): Elemento <a> que activó la navegación
// =============================================================================
function navegarA(seccion, linkEl = null) {
  // Oculta todas las secciones — Ciclo sobre NodeList
  const todasSecciones = document.querySelectorAll('.section');
  todasSecciones.forEach(sec => sec.classList.add('hidden'));

  // Desactiva todos los nav-items — Ciclo
  const todosLinks = document.querySelectorAll('.nav-item');
  todosLinks.forEach(link => link.classList.remove('active'));

  // Muestra la sección seleccionada
  const seccionEl = document.getElementById(`sec-${seccion}`);
  if (seccionEl) seccionEl.classList.remove('hidden');

  // Activa el link correspondiente
  if (linkEl) {
    linkEl.classList.add('active');
  } else {
    // Condicional: busca el link por data-section
    const link = document.querySelector(`[data-section="${seccion}"]`);
    if (link) link.classList.add('active');
  }

  seccionActual = seccion;   // Actualiza variable de estado

  // Actualiza el título del topbar (Requisito: Strings)
  const titulos = {
    'dashboard':    'Dashboard',
    'inventario':   'Inventario',
    'pedidos':      'Pedidos de Exportación',
    'predicciones': 'Smart Prediction Export',
    'reportes':     'Reportes'
  };
  const tituloEl = document.getElementById('topbar-titulo');
  if (tituloEl) tituloEl.textContent = titulos[seccion] || seccion;  // String

  // Carga datos según la sección — Condicionales
  if (seccion === 'dashboard')    cargarDashboard();
  if (seccion === 'inventario')   cargarInventario();
  if (seccion === 'pedidos')      cargarPedidos();
  if (seccion === 'predicciones') cargarPredicciones();
}

// =============================================================================
// FUNCIÓN: llamarAPI
// Realiza peticiones HTTP a la API Flask
// Parámetros:
//   url (string): endpoint de la API
//   metodo (string): GET | POST | PUT | DELETE
//   cuerpo (object|null): datos a enviar en el body
// Retorna: Promise con la respuesta JSON
// =============================================================================
async function llamarAPI(url, metodo = 'GET', cuerpo = null) {
  // Construye las opciones de la petición (Requisito: Variables, Condicionales)
  const opciones = {
    method: metodo,
    headers: { 'Content-Type': 'application/json' }
  };

  // Condicional: solo agrega body si hay datos
  if (cuerpo && metodo !== 'GET') {
    opciones.body = JSON.stringify(cuerpo);   // Serializa el objeto a JSON String
  }

  try {
    const respuesta = await fetch(API_BASE + url, opciones);
    const datos = await respuesta.json();
    return datos;
  } catch (error) {
    console.error(`Error en API [${metodo} ${url}]:`, error);
    return { success: false, message: 'Error de conexión con el servidor' };
  }
}

// =============================================================================
// FUNCIÓN: mostrarToast
// Muestra notificaciones temporales en la pantalla
// Parámetros:
//   mensaje (string): texto a mostrar
//   tipo (string): 'success' | 'error' | 'info'
// =============================================================================
function mostrarToast(mensaje, tipo = 'info') {
  const toast   = document.getElementById('toast');
  const toastMsg = document.getElementById('toast-msg');

  if (!toast || !toastMsg) return;

  toastMsg.textContent = mensaje;           // String: asigna mensaje
  toast.className = `toast ${tipo}`;        // String template: clases CSS

  // Ciclo implícito: limpia clases previas automáticamente
  setTimeout(() => toast.classList.add('hidden'), 3500);   // Oculta tras 3.5s
}

// =============================================================================
// MÓDULO: DASHBOARD
// =============================================================================

/**
 * cargarDashboard
 * Obtiene métricas generales y las renderiza en las tarjetas del dashboard.
 */
async function cargarDashboard() {
  const resultado = await llamarAPI('/api/dashboard');

  // Condicional: verifica que la respuesta sea exitosa
  if (!resultado.success) {
    mostrarToast('Error cargando el dashboard', 'error');
    return;
  }

  const datos = resultado.data;   // Objeto con métricas

  // Actualiza cada tarjeta con su valor — acceso por ID de elemento
  actualizarElemento('m-total-productos',   datos.total_productos);
  actualizarElemento('m-total-stock',       datos.total_stock.toLocaleString('es-CO'));
  actualizarElemento('m-pedidos-activos',   datos.pedidos_activos);
  actualizarElemento('m-productos-criticos',datos.productos_criticos);

  // Renderiza la lista de alertas
  renderizarAlertas(datos.alertas || []);

  // Actualiza el badge del menú Smart Prediction
  const badge = document.getElementById('badge-alertas');
  if (badge) {
    badge.textContent = datos.productos_criticos;
    // Condicional: muestra u oculta el badge
    badge.style.display = datos.productos_criticos > 0 ? 'inline' : 'none';
  }

  // Carga últimos pedidos en la tabla del dashboard
  if (pedidosCache.length === 0) {
    const resPedidos = await llamarAPI('/api/pedidos');
    if (resPedidos.success) pedidosCache = resPedidos.data;
  }
  renderizarUltimosPedidos(pedidosCache.slice(0, 5));   // Muestra solo 5
}

/**
 * actualizarElemento
 * Actualiza el contenido de un elemento HTML por ID.
 */
function actualizarElemento(id, valor) {
  const el = document.getElementById(id);
  if (el) el.textContent = valor;
}

/**
 * renderizarAlertas
 * Genera el HTML para la lista de alertas del dashboard.
 * Parámetros:
 *   alertas (Array<string>): lista de mensajes de alerta
 */
function renderizarAlertas(alertas) {
  const contenedor = document.getElementById('lista-alertas');
  if (!contenedor) return;

  // Condicional: muestra estado vacío si no hay alertas
  if (alertas.length === 0) {
    contenedor.innerHTML = '<div class="empty-state">✅ Sin alertas activas — inventario en orden</div>';
    return;
  }

  let html = '';   // String acumulador de HTML

  // Ciclo: genera una tarjeta por cada alerta (Requisito académico: Ciclos)
  for (const alerta of alertas) {
    const clase = alerta.includes('Crítico') || alerta.includes('crítico')
      ? 'alert-item--critico'
      : 'alert-item--precaucion';
    html += `<div class="alert-item ${clase}">${alerta}</div>`;  // String template
  }

  contenedor.innerHTML = html;
}

/**
 * renderizarUltimosPedidos
 * Llena la tabla de últimos pedidos en el dashboard.
 */
function renderizarUltimosPedidos(pedidos) {
  const tbody = document.querySelector('#tabla-ultimos-pedidos tbody');
  if (!tbody) return;

  if (pedidos.length === 0) {
    tbody.innerHTML = '<tr><td colspan="4" class="loading-row">Sin pedidos registrados</td></tr>';
    return;
  }

  let filas = '';

  // Ciclo: construye filas de la tabla
  for (const ped of pedidos) {
    const badgeClase = obtenerBadgePedido(ped.estado);
    // String template con f-string equivalente en JS
    filas += `
      <tr>
        <td><span class="mono">${ped.id_pedido}</span></td>
        <td>${ped.cliente}</td>
        <td>${ped.pais_destino}</td>
        <td><span class="badge ${badgeClase}">${ped.estado}</span></td>
      </tr>`;
  }

  tbody.innerHTML = filas;
}

// =============================================================================
// MÓDULO: INVENTARIO  (CRUD completo)
// =============================================================================

/**
 * cargarInventario
 * Obtiene el inventario de la API y renderiza la tabla.
 */
async function cargarInventario() {
  const tbody = document.getElementById('tbody-inventario');
  if (tbody) tbody.innerHTML = '<tr><td colspan="8" class="loading-row">Cargando...</td></tr>';

  const resultado = await llamarAPI('/api/inventario');

  if (!resultado.success) {
    mostrarToast('Error cargando inventario', 'error');
    return;
  }

  inventarioCache = resultado.data;   // Actualiza la lista en cache
  renderizarTablaInventario(inventarioCache);
}

/**
 * renderizarTablaInventario
 * Genera el HTML de la tabla de inventario.
 * Parámetros:
 *   productos (Array<Object>): lista de productos a renderizar
 */
function renderizarTablaInventario(productos) {
  const tbody = document.getElementById('tbody-inventario');
  if (!tbody) return;

  // Condicional: muestra estado vacío si no hay datos
  if (productos.length === 0) {
    tbody.innerHTML = '<tr><td colspan="8" class="loading-row">No hay productos registrados</td></tr>';
    return;
  }

  let filas = '';

  // Ciclo: recorre los productos (Requisito académico: Ciclos)
  for (const prod of productos) {
    const badgeClase = obtenerBadgeInventario(prod.estado);
    // String template con datos del producto
    filas += `
      <tr>
        <td><span class="mono">${prod.codigo}</span></td>
        <td><strong>${prod.nombre}</strong></td>
        <td>${prod.categoria}</td>
        <td><span class="mono">${prod.cantidad.toLocaleString('es-CO')}</span></td>
        <td>${prod.ubicacion}</td>
        <td>${prod.fecha_ingreso}</td>
        <td><span class="badge ${badgeClase}">${prod.estado}</span></td>
        <td>
          <div class="actions-cell">
            <button class="btn btn--ghost btn--sm"
              onclick="editarProducto('${prod.codigo}')" title="Editar">✏️</button>
            <button class="btn btn--ghost btn--sm"
              onclick="abrirSalida('${prod.codigo}', '${prod.nombre}')" title="Registrar salida">📤</button>
            <button class="btn btn--danger btn--sm"
              onclick="eliminarProducto('${prod.codigo}', '${prod.nombre}')" title="Eliminar">🗑️</button>
          </div>
        </td>
      </tr>`;
  }

  tbody.innerHTML = filas;
}

/**
 * filtrarInventario
 * Filtra la tabla de inventario por texto de búsqueda.
 * Parámetros:
 *   textoBusqueda (string): texto ingresado por el usuario
 */
function filtrarInventario(textoBusqueda) {
  const texto = textoBusqueda.toLowerCase().trim();  // String: normaliza a minúsculas

  // Condicional: si no hay texto, muestra todo el cache
  if (!texto) {
    renderizarTablaInventario(inventarioCache);
    return;
  }

  // Ciclo con filter: filtra los productos que contienen el texto (Listas)
  const filtrados = inventarioCache.filter(prod => {
    // Condicional: busca en nombre, código y categoría
    return prod.nombre.toLowerCase().includes(texto)
        || prod.codigo.toLowerCase().includes(texto)
        || prod.categoria.toLowerCase().includes(texto);
  });

  renderizarTablaInventario(filtrados);
}

/**
 * guardarProducto
 * Maneja el submit del formulario de producto (crear o actualizar).
 * Parámetros:
 *   evento (Event): evento del formulario
 */
async function guardarProducto(evento) {
  evento.preventDefault();   // Previene recarga de página (Manejo de formularios)

  // Recopila los datos del formulario (Requisito académico: Manejo de formularios)
  const datos = {
    codigo:        document.getElementById('prod-codigo').value.trim(),
    nombre:        document.getElementById('prod-nombre').value.trim(),
    categoria:     document.getElementById('prod-categoria').value,
    cantidad:      parseInt(document.getElementById('prod-cantidad').value) || 0,
    ubicacion:     document.getElementById('prod-ubicacion').value.trim(),
    fecha_ingreso: document.getElementById('prod-fecha').value,
    estado:        document.getElementById('prod-estado').value
  };

  let resultado;

  // Condicional: determina si es creación o actualización
  if (productoEditando) {
    // Actualización: PUT request
    resultado = await llamarAPI(`/api/inventario/${productoEditando}`, 'PUT', datos);
  } else {
    // Creación: POST request
    resultado = await llamarAPI('/api/inventario', 'POST', datos);
  }

  if (resultado.success) {
    mostrarToast(resultado.message, 'success');
    cerrarModal('modal-producto');
    cargarInventario();          // Recarga la tabla
    if (seccionActual === 'dashboard') cargarDashboard();
  } else {
    mostrarToast(resultado.message || 'Error al guardar', 'error');
  }
}

/**
 * editarProducto
 * Abre el modal de edición precargado con los datos del producto.
 * Parámetros:
 *   codigo (string): código del producto a editar
 */
function editarProducto(codigo) {
  // Ciclo: busca el producto en la lista cache (Requisito: Ciclos, Listas)
  const producto = inventarioCache.find(p => p.codigo === codigo);
  if (!producto) return;

  productoEditando = codigo;   // Guarda el código en la variable de estado

  // Precarga el formulario con los datos actuales
  document.getElementById('prod-edit-codigo').value = codigo;
  document.getElementById('prod-codigo').value      = producto.codigo;
  document.getElementById('prod-nombre').value      = producto.nombre;
  document.getElementById('prod-categoria').value   = producto.categoria;
  document.getElementById('prod-cantidad').value    = producto.cantidad;
  document.getElementById('prod-ubicacion').value   = producto.ubicacion;
  document.getElementById('prod-fecha').value       = producto.fecha_ingreso;
  document.getElementById('prod-estado').value      = producto.estado;

  // Actualiza el título del modal (String)
  document.getElementById('modal-producto-titulo').textContent = `Editar: ${producto.nombre}`;

  abrirModal('modal-producto');
}

/**
 * eliminarProducto
 * Solicita confirmación y elimina un producto del inventario.
 */
async function eliminarProducto(codigo, nombre) {
  // Condicional: solicita confirmación antes de eliminar
  if (!confirm(`¿Eliminar el producto "${nombre}" (${codigo})?\nEsta acción no se puede deshacer.`)) return;

  const resultado = await llamarAPI(`/api/inventario/${codigo}`, 'DELETE');

  if (resultado.success) {
    mostrarToast(`Producto ${codigo} eliminado`, 'success');
    cargarInventario();
  } else {
    mostrarToast(resultado.message, 'error');
  }
}

/**
 * abrirSalida
 * Abre el modal para registrar una salida de producto.
 */
function abrirSalida(codigo, nombre) {
  document.getElementById('salida-codigo').value = codigo;
  document.getElementById('salida-nombre-producto').textContent = `📦 ${nombre} (${codigo})`;
  document.getElementById('salida-cantidad').value = '';
  abrirModal('modal-salida');
}

/**
 * confirmarSalida
 * Confirma y registra la salida de un producto.
 */
async function confirmarSalida(evento) {
  evento.preventDefault();

  const codigo   = document.getElementById('salida-codigo').value;
  const cantidad = parseInt(document.getElementById('salida-cantidad').value);

  // Condicional: valida la cantidad
  if (!cantidad || cantidad <= 0) {
    mostrarToast('Ingresa una cantidad válida', 'error');
    return;
  }

  const resultado = await llamarAPI(`/api/inventario/${codigo}/salida`, 'POST', { cantidad });

  if (resultado.success) {
    mostrarToast(`Salida de ${cantidad} unidades registrada`, 'success');
    cerrarModal('modal-salida');
    cargarInventario();
  } else {
    mostrarToast(resultado.message, 'error');
  }
}

// =============================================================================
// MÓDULO: PEDIDOS (CRUD completo)
// =============================================================================

/**
 * cargarPedidos
 * Obtiene los pedidos de la API y renderiza la tabla.
 */
async function cargarPedidos() {
  const tbody = document.getElementById('tbody-pedidos');
  if (tbody) tbody.innerHTML = '<tr><td colspan="8" class="loading-row">Cargando...</td></tr>';

  const resultado = await llamarAPI('/api/pedidos');
  if (!resultado.success) { mostrarToast('Error cargando pedidos', 'error'); return; }

  pedidosCache = resultado.data;
  renderizarTablaPedidos(pedidosCache);
}

/**
 * renderizarTablaPedidos
 * Genera el HTML de la tabla de pedidos.
 */
function renderizarTablaPedidos(pedidos) {
  const tbody = document.getElementById('tbody-pedidos');
  if (!tbody) return;

  if (pedidos.length === 0) {
    tbody.innerHTML = '<tr><td colspan="8" class="loading-row">No hay pedidos registrados</td></tr>';
    return;
  }

  let filas = '';

  // Ciclo: genera filas de la tabla de pedidos
  for (const ped of pedidos) {
    const badgeClase = obtenerBadgePedido(ped.estado);
    const numProductos = (ped.productos || []).length;   // Lista: cuenta productos
    const totalUnidades = (ped.productos || []).reduce(
      (acc, p) => acc + (parseInt(p.cantidad) || 0), 0   // Reduce: suma unidades
    );

    filas += `
      <tr>
        <td><span class="mono">${ped.id_pedido}</span></td>
        <td><strong>${ped.cliente}</strong></td>
        <td>${ped.pais_destino}</td>
        <td>${ped.fecha_pedido}</td>
        <td>${numProductos} producto${numProductos !== 1 ? 's' : ''}</td>
        <td><span class="mono">${totalUnidades.toLocaleString('es-CO')}</span></td>
        <td><span class="badge ${badgeClase}">${ped.estado}</span></td>
        <td>
          <div class="actions-cell">
            <button class="btn btn--ghost btn--sm"
              onclick="editarPedido('${ped.id_pedido}')" title="Editar">✏️</button>
            <button class="btn btn--danger btn--sm"
              onclick="eliminarPedido('${ped.id_pedido}', '${ped.cliente}')" title="Eliminar">🗑️</button>
          </div>
        </td>
      </tr>`;
  }

  tbody.innerHTML = filas;
}

/**
 * guardarPedido
 * Maneja el submit del formulario de pedido.
 */
async function guardarPedido(evento) {
  evento.preventDefault();

  // Recopila las filas de productos (Lista de objetos)
  const filasProducto = document.querySelectorAll('.producto-pedido-row');
  const productos = [];

  // Ciclo: recorre las filas de productos del formulario
  for (const fila of filasProducto) {
    const cod  = fila.querySelector('[name="prod-codigo"]').value.trim();
    const nom  = fila.querySelector('[name="prod-nombre"]').value.trim();
    const cant = parseInt(fila.querySelector('[name="prod-cantidad"]').value) || 0;

    // Condicional: solo agrega si tiene datos válidos
    if (cod && nom && cant > 0) {
      productos.push({ codigo: cod, nombre: nom, cantidad: cant });
    }
  }

  const datos = {
    cliente:        document.getElementById('ped-cliente').value.trim(),
    pais_destino:   document.getElementById('ped-pais').value,
    fecha_pedido:   document.getElementById('ped-fecha').value,
    estado:         document.getElementById('ped-estado').value,
    observaciones:  document.getElementById('ped-observaciones').value.trim(),
    productos:      productos   // Lista de productos
  };

  let resultado;

  if (pedidoEditando) {
    resultado = await llamarAPI(`/api/pedidos/${pedidoEditando}`, 'PUT', datos);
  } else {
    resultado = await llamarAPI('/api/pedidos', 'POST', datos);
  }

  if (resultado.success) {
    mostrarToast(resultado.message, 'success');
    cerrarModal('modal-pedido');
    cargarPedidos();
  } else {
    mostrarToast(resultado.message || 'Error al guardar pedido', 'error');
  }
}

/**
 * editarPedido
 * Abre el modal de edición precargado con los datos del pedido.
 */
function editarPedido(idPedido) {
  const pedido = pedidosCache.find(p => p.id_pedido === idPedido);
  if (!pedido) return;

  pedidoEditando = idPedido;

  document.getElementById('ped-edit-id').value      = idPedido;
  document.getElementById('ped-cliente').value      = pedido.cliente;
  document.getElementById('ped-pais').value         = pedido.pais_destino;
  document.getElementById('ped-fecha').value        = pedido.fecha_pedido;
  document.getElementById('ped-estado').value       = pedido.estado;
  document.getElementById('ped-observaciones').value = pedido.observaciones || '';

  // Precarga los productos del pedido
  const contenedor = document.getElementById('lista-productos-pedido');
  contenedor.innerHTML = '';

  // Ciclo: crea una fila por cada producto del pedido
  for (const prod of (pedido.productos || [])) {
    agregarFilaProducto(prod.codigo, prod.nombre, prod.cantidad);
  }

  // Condicional: si no tiene productos, agrega una fila vacía
  if ((pedido.productos || []).length === 0) agregarFilaProducto();

  document.getElementById('modal-pedido-titulo').textContent = `Editar Pedido: ${idPedido}`;
  abrirModal('modal-pedido');
}

/**
 * eliminarPedido
 * Solicita confirmación y elimina un pedido.
 */
async function eliminarPedido(idPedido, cliente) {
  if (!confirm(`¿Eliminar el pedido ${idPedido} del cliente "${cliente}"?`)) return;

  const resultado = await llamarAPI(`/api/pedidos/${idPedido}`, 'DELETE');

  if (resultado.success) {
    mostrarToast('Pedido eliminado', 'success');
    cargarPedidos();
  } else {
    mostrarToast(resultado.message, 'error');
  }
}

/**
 * agregarFilaProducto
 * Agrega una nueva fila de producto al formulario de pedido.
 */
function agregarFilaProducto(codigo = '', nombre = '', cantidad = '') {
  const contenedor = document.getElementById('lista-productos-pedido');
  const fila = document.createElement('div');
  fila.className = 'producto-pedido-row';
  fila.innerHTML = `
    <input type="text" class="form-input" placeholder="Código" name="prod-codigo" value="${codigo}" />
    <input type="text" class="form-input" placeholder="Nombre producto" name="prod-nombre" value="${nombre}" />
    <input type="number" class="form-input" placeholder="Cantidad" name="prod-cantidad" min="1" value="${cantidad}" />
    <button type="button" class="btn btn--ghost btn--sm" onclick="eliminarFilaProducto(this)">✕</button>`;
  contenedor.appendChild(fila);
}

/**
 * eliminarFilaProducto
 * Elimina una fila de producto del formulario de pedido.
 */
function eliminarFilaProducto(boton) {
  const fila = boton.closest('.producto-pedido-row');
  if (fila) fila.remove();
}

// =============================================================================
// MÓDULO: SMART PREDICTION  (Diferenciador innovador)
// =============================================================================

/**
 * cargarPredicciones
 * Obtiene el análisis predictivo de la API y renderiza los resultados.
 */
async function cargarPredicciones() {
  const tbody = document.getElementById('tbody-predicciones');
  if (tbody) tbody.innerHTML = '<tr><td colspan="8" class="loading-row">Analizando inventario...</td></tr>';

  const resultado = await llamarAPI('/api/predicciones');
  if (!resultado.success) { mostrarToast('Error cargando predicciones', 'error'); return; }

  const reporte = resultado.data;

  // Actualiza tarjetas resumen de predicciones
  actualizarElemento('p-criticos',       reporte.total_criticos);
  actualizarElemento('p-precaucion',     reporte.precaucion?.length || 0);
  actualizarElemento('p-alta-rotacion',  reporte.alta_rotacion?.length || 0);
  actualizarElemento('p-baja-rotacion',  reporte.baja_rotacion?.length || 0);

  renderizarTablaPredicciones(reporte.predicciones || []);
}

/**
 * renderizarTablaPredicciones
 * Genera el HTML de la tabla de predicciones.
 */
function renderizarTablaPredicciones(predicciones) {
  const tbody = document.getElementById('tbody-predicciones');
  if (!tbody) return;

  if (predicciones.length === 0) {
    tbody.innerHTML = '<tr><td colspan="8" class="loading-row">Sin datos de predicción</td></tr>';
    return;
  }

  let filas = '';

  // Ciclo: genera filas del análisis predictivo
  for (const pred of predicciones) {
    const badgeAlerta = obtenerBadgeAlerta(pred.nivel_alerta);
    const diasTexto   = pred.dias_agotamiento === -1
      ? '<span class="mono">—</span>'
      : `<span class="mono">${pred.dias_agotamiento}</span>`;

    filas += `
      <tr>
        <td><strong>${pred.nombre}</strong><br><span class="mono" style="font-size:11px">${pred.codigo}</span></td>
        <td><span class="mono">${(pred.stock_actual || 0).toLocaleString('es-CO')}</span></td>
        <td><span class="mono">${pred.promedio_diario} u/día</span></td>
        <td>${diasTexto}</td>
        <td><span class="mono">${pred.fecha_agotamiento}</span></td>
        <td><span class="pred-text">${pred.prediccion}</span></td>
        <td><span class="pred-rec">${pred.recomendacion}</span></td>
        <td><span class="pred-badge pred-badge--${pred.nivel_alerta}">${etiquetaAlerta(pred.nivel_alerta)}</span></td>
      </tr>`;
  }

  tbody.innerHTML = filas;
}

// =============================================================================
// FUNCIONES AUXILIARES  (Helpers)
// =============================================================================

/** Retorna la clase CSS del badge según el estado del inventario. */
function obtenerBadgeInventario(estado) {
  // Objeto como diccionario (equivalente a switch con listas)
  const mapa = {
    'Activo':    'badge--activo',
    'Crítico':   'badge--critico',
    'Precaución':'badge--precaucion',
    'Agotado':   'badge--agotado',
    'Inactivo':  'badge--inactivo'
  };
  return mapa[estado] || 'badge--inactivo';   // Condicional implícito
}

/** Retorna la clase CSS del badge según el estado del pedido. */
function obtenerBadgePedido(estado) {
  const mapa = {
    'Pendiente':    'badge--pendiente',
    'En Proceso':   'badge--en-proceso',
    'En Tránsito':  'badge--en-transito',
    'Entregado':    'badge--entregado',
    'Cancelado':    'badge--cancelado'
  };
  return mapa[estado] || 'badge--pendiente';
}

/** Retorna la clase CSS del badge de alerta de predicción. */
function obtenerBadgeAlerta(nivel) {
  const mapa = {
    'critical': 'pred-badge--critical',
    'warning':  'pred-badge--warning',
    'ok':       'pred-badge--ok',
    'unknown':  'pred-badge--unknown'
  };
  return mapa[nivel] || 'pred-badge--unknown';
}

/** Retorna la etiqueta de texto según el nivel de alerta. */
function etiquetaAlerta(nivel) {
  const mapa = {
    'critical': '🔴 Crítico',
    'warning':  '🟡 Precaución',
    'ok':       '🟢 Normal',
    'unknown':  '⚫ Sin datos'
  };
  return mapa[nivel] || nivel;
}

// =============================================================================
// GESTIÓN DE MODALES
// =============================================================================

/**
 * abrirModal
 * Muestra un modal por su ID.
 */
function abrirModal(idModal) {
  const modal = document.getElementById(idModal);
  if (!modal) return;
  modal.classList.remove('hidden');

  // Condicional: resetea el formulario de producto si es un modal de creación
  if (idModal === 'modal-producto' && !productoEditando) {
    document.getElementById('form-producto').reset();
    document.getElementById('modal-producto-titulo').textContent = 'Nuevo Producto';
    // Establece la fecha de hoy por defecto
    document.getElementById('prod-fecha').value = new Date().toISOString().split('T')[0];
  }

  if (idModal === 'modal-pedido' && !pedidoEditando) {
    document.getElementById('form-pedido').reset();
    document.getElementById('modal-pedido-titulo').textContent = 'Nuevo Pedido de Exportación';
    document.getElementById('ped-fecha').value = new Date().toISOString().split('T')[0];
    // Resetea la lista de productos a una fila vacía
    document.getElementById('lista-productos-pedido').innerHTML = '';
    agregarFilaProducto();
  }
}

/**
 * cerrarModal
 * Oculta un modal y limpia el estado de edición.
 */
function cerrarModal(idModal) {
  const modal = document.getElementById(idModal);
  if (!modal) return;
  modal.classList.add('hidden');

  // Limpia variables de edición según el modal
  if (idModal === 'modal-producto') productoEditando = null;
  if (idModal === 'modal-pedido')   pedidoEditando   = null;
}

// Cierra el modal si se hace clic fuera de él
document.addEventListener('click', (e) => {
  if (e.target.classList.contains('modal-overlay')) {
    e.target.classList.add('hidden');
    productoEditando = null;
    pedidoEditando   = null;
  }
});

// =============================================================================
// TOGGLE TEMA OSCURO / CLARO
// =============================================================================
function toggleTema() {
  const html     = document.documentElement;
  const iconEl   = document.getElementById('theme-icon');
  const temaActual = html.getAttribute('data-theme');

  // Condicional: alterna entre temas
  if (temaActual === 'dark') {
    html.setAttribute('data-theme', 'light');
    if (iconEl) iconEl.textContent = '🌙';
  } else {
    html.setAttribute('data-theme', 'dark');
    if (iconEl) iconEl.textContent = '☀️';
  }
}

// =============================================================================
// TOGGLE SIDEBAR (móvil)
// =============================================================================
function toggleSidebar() {
  const sidebar = document.getElementById('sidebar');
  if (sidebar) sidebar.classList.toggle('open');
}
