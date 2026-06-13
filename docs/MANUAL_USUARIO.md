# Manual de Usuario — SmartExport Inventory
## Frunacol Exportaciones S.A.

---

## ¿Qué es SmartExport Inventory?

SmartExport Inventory es un sistema web diseñado para que el equipo de Frunacol gestione el inventario de frutas tropicales y los pedidos de exportación desde cualquier dispositivo con internet. No se necesita instalar ningún programa adicional: solo abrir el navegador.

---

## ACCESO AL SISTEMA

1. Abre tu navegador (Chrome, Firefox, Edge).
2. Escribe en la barra de dirección: **http://localhost:5000**
3. El sistema carga automáticamente el Dashboard.

> **Nota:** Si el sistema está desplegado en un servidor, el administrador te proporcionará la URL correspondiente.

---

## NAVEGACIÓN GENERAL

La pantalla se divide en dos áreas:

**Barra lateral izquierda (Sidebar):**
- 📊 Dashboard
- 📦 Inventario
- 🚢 Pedidos
- 🤖 Smart Prediction
- 📄 Reportes

Haz clic en cualquier opción para cambiar de módulo. En dispositivos móviles, toca el ícono ☰ para abrir el menú.

**Botón de tema (esquina inferior izquierda):**  
Presiona ☀️ / 🌙 para cambiar entre modo claro y modo oscuro.

---

## MÓDULO 1 — DASHBOARD

El Dashboard es la pantalla de inicio. Muestra un resumen en tiempo real:

| Tarjeta              | Descripción                                    |
|----------------------|------------------------------------------------|
| 📦 Total Productos   | Número de productos registrados en inventario  |
| 🏷️ Unidades en Stock | Total de unidades disponibles en todas las bodegas |
| 🚢 Pedidos Activos   | Pedidos en estado Pendiente, En Proceso o En Tránsito |
| ⚠️ Productos Críticos | Productos con stock bajo o agotado             |

**Alertas activas:** Debajo de las tarjetas aparece la lista de productos que requieren atención inmediata.

**Últimos pedidos:** Tabla con los 5 pedidos más recientes.

---

## MÓDULO 2 — INVENTARIO

### Consultar el inventario
1. Haz clic en **📦 Inventario** en el menú lateral.
2. Se carga la tabla con todos los productos.
3. Usa el campo **🔍 Buscar producto** para filtrar por nombre, código o categoría.

### Registrar un nuevo producto
1. Haz clic en el botón **+ Nuevo Producto**.
2. Completa el formulario:

| Campo         | Descripción                              | Ejemplo              |
|---------------|------------------------------------------|----------------------|
| Código *      | Identificador único (se convierte a mayúsculas) | BAN-001         |
| Nombre *      | Nombre comercial del producto            | Banano Premium       |
| Categoría *   | Tipo de producto                         | Frutas Tropicales    |
| Cantidad *    | Unidades disponibles en stock            | 250                  |
| Ubicación     | Bodega y estante donde se almacena       | Bodega A - Estante 1 |
| Fecha ingreso | Fecha en que ingresó al inventario       | 2024-01-10           |
| Estado        | Estado actual del producto               | Activo               |

3. Haz clic en **Guardar Producto**.
4. Aparecerá una notificación verde confirmando el registro.

> Los campos marcados con * son obligatorios.

### Editar un producto
1. En la tabla, haz clic en el ícono ✏️ del producto que deseas editar.
2. El formulario se abre con los datos actuales precargados.
3. Modifica los campos que necesites.
4. Haz clic en **Guardar Producto**.

### Eliminar un producto
1. Haz clic en el ícono 🗑️ del producto.
2. El sistema pedirá confirmación: haz clic en **Aceptar** para confirmar.
3. El producto se elimina permanentemente.

> ⚠️ La eliminación no se puede deshacer.

### Registrar una salida de stock
Cuando se despachan productos del almacén, registra la salida para mantener el inventario actualizado y alimentar las predicciones:

1. Haz clic en el ícono 📤 del producto.
2. Ingresa la **cantidad** de unidades que salen.
3. Haz clic en **Registrar Salida**.
4. El stock se actualiza automáticamente y el historial queda guardado para las predicciones.

---

## MÓDULO 3 — PEDIDOS DE EXPORTACIÓN

### Ver todos los pedidos
1. Haz clic en **🚢 Pedidos** en el menú.
2. La tabla muestra todos los pedidos con: ID, cliente, país, fecha, número de productos, unidades totales y estado.

### Crear un nuevo pedido
1. Haz clic en **+ Nuevo Pedido**.
2. Completa el formulario:

| Campo          | Descripción                               | Ejemplo                |
|----------------|-------------------------------------------|------------------------|
| Cliente *      | Nombre del importador                     | FreshFruits GmbH       |
| País Destino * | País al que se exporta                    | Alemania               |
| Fecha          | Fecha del pedido                          | 2024-01-15             |
| Estado         | Estado actual del pedido                  | Pendiente              |
| Observaciones  | Notas adicionales                         | Entrega urgente        |

3. En la sección **Productos del Pedido**, ingresa cada producto:
   - Código (ej: BAN-001)
   - Nombre del producto
   - Cantidad

4. Para agregar más productos, haz clic en **+ Agregar producto**.
5. Para quitar una fila, haz clic en el ✕ de esa fila.
6. Haz clic en **Guardar Pedido**.

### Actualizar el estado de un pedido
Los estados posibles son:

| Estado       | Significado                                    |
|--------------|------------------------------------------------|
| Pendiente    | Pedido registrado, aún no procesado            |
| En Proceso   | Se está preparando el despacho                 |
| En Tránsito  | El envío ya salió hacia el destino             |
| Entregado    | El cliente recibió el pedido                   |
| Cancelado    | El pedido fue cancelado                        |

1. Haz clic en ✏️ del pedido.
2. Cambia el campo Estado.
3. Guarda los cambios.

### Eliminar un pedido
1. Haz clic en 🗑️ del pedido.
2. Confirma la eliminación.

---

## MÓDULO 4 — SMART PREDICTION EXPORT 🤖

Este es el módulo inteligente del sistema. Analiza automáticamente el historial de movimientos de cada producto y genera predicciones.

### ¿Qué muestra?

**Tarjetas de resumen:**
- 🔴 Productos Críticos: se agotarán en 7 días o menos
- 🟡 En Precaución: se agotarán en 8–15 días
- 🔥 Alta Rotación: más de 15 unidades/día de salida
- 📉 Baja Rotación: menos de 5 unidades/día

**Tabla de análisis por producto:**

| Columna           | Descripción                                             |
|-------------------|---------------------------------------------------------|
| Producto          | Nombre y código                                         |
| Stock Actual      | Unidades disponibles hoy                                |
| Promedio/Día      | Unidades que salen en promedio cada día                 |
| Días Restantes    | Días estimados hasta que se agote                       |
| Fecha Agotamiento | Fecha estimada de agotamiento                           |
| Predicción        | Mensaje de alerta con emoji indicador                   |
| Recomendación     | Acción sugerida para reponer el producto                |
| Alerta            | Badge de color: 🔴 Crítico / 🟡 Precaución / 🟢 Normal |

### Cómo interpretar los resultados

**Ejemplo de lectura:**
```
Producto:          Banano Premium (BAN-001)
Stock actual:      250 cajas
Promedio/día:      20 u/día
Días restantes:    12
Fecha agotamiento: 27/01/2024
Predicción:        🟡 El inventario se agotará en aproximadamente 12 días
Recomendación:     Solicitar 600 unidades de Banano Premium en los próximos 5 días
Alerta:            🟡 Precaución
```

> Para obtener predicciones precisas, asegúrate de registrar las salidas regularmente usando el botón 📤 en el módulo Inventario.

---

## MÓDULO 5 — REPORTES

### Descargar reporte PDF
1. Haz clic en **📄 Reportes**.
2. Haz clic en **Descargar PDF**.
3. Se descarga automáticamente un archivo llamado `Inventario_Frunacol_AAAAMMDD.pdf`.
4. El PDF contiene la tabla completa del inventario lista para imprimir.

### Descargar reporte Excel
1. Haz clic en **Descargar Excel**.
2. Se descarga automáticamente un archivo `.xlsx`.
3. Ábrelo en Microsoft Excel, Google Sheets o LibreOffice Calc.
4. El archivo tiene formato profesional con encabezados y colores.

---

## SOLUCIÓN DE PROBLEMAS FRECUENTES

| Problema                              | Solución                                                      |
|---------------------------------------|---------------------------------------------------------------|
| La página no carga                    | Verifica que el servidor Flask esté ejecutándose              |
| Los datos no se guardan               | Revisa la conexión a Firebase o que estás en modo demo        |
| El reporte PDF no se descarga         | Permite las descargas en tu navegador para este sitio         |
| Las predicciones muestran "Sin datos" | Registra salidas de stock usando el botón 📤 en Inventario    |
| El menú no aparece en móvil           | Toca el ícono ☰ en la esquina superior izquierda              |
| Los números aparecen como "--"        | Espera 2–3 segundos mientras carga la información del servidor|

---

## GLOSARIO

| Término           | Definición                                                      |
|-------------------|-----------------------------------------------------------------|
| Stock             | Cantidad de unidades disponibles en inventario                  |
| Alta rotación     | Producto que sale del almacén frecuentemente (>15 u/día)        |
| Baja rotación     | Producto con poca demanda (<5 u/día)                            |
| Promedio diario   | Unidades promedio que salen del inventario por día              |
| Salida            | Registro de unidades que se retiran del inventario              |
| Pedido activo     | Pedido en estado Pendiente, En Proceso o En Tránsito            |
| Modo Demo         | Sistema funcionando con datos de ejemplo sin Firebase real      |
| Firebase Firestore| Base de datos en la nube de Google utilizada por el sistema     |
