# Manual Técnico — SmartExport Inventory
## Frunacol Exportaciones S.A. | Universidad ECCI

---

## 1. INFORMACIÓN GENERAL

| Campo            | Detalle                                      |
|------------------|----------------------------------------------|
| Nombre del sistema | SmartExport Inventory                      |
| Versión          | 1.0.0                                        |
| Empresa          | Frunacol Exportaciones S.A.                  |
| Universidad      | Universidad ECCI                             |
| Asignatura       | Desarrollo de Software / Ingeniería Web      |
| Año              | 2025–2026                                    |

### Equipo de desarrollo
- Johan Santiago Cubides Castillo
- Juan David Davila Vargas
- Cesar David Camacho Molina
- Juan David Monroy Perez
- Nicol Dayana Siabato Salinas

---

## 2. ARQUITECTURA DEL SISTEMA

### 2.1 Diagrama de Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                    CLIENTE (Navegador Web)                   │
│         HTML5 + CSS3 + JavaScript (Fetch API)               │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/REST (JSON)
                         ▼
┌─────────────────────────────────────────────────────────────┐
│               MICROSERVICIO FLASK (Python)                   │
│                                                             │
│  ┌─────────────┐  ┌──────────────┐  ┌───────────────────┐  │
│  │ Rutas REST  │  │  Servicios   │  │ SmartPrediction   │  │
│  │ /api/       │─▶│  Inventario  │  │    Engine         │  │
│  │ inventario  │  │  Pedidos     │  │ (Motor IA local)  │  │
│  │ pedidos     │  │  Reportes    │  └───────────────────┘  │
│  │ predicciones│  └──────┬───────┘                         │
│  └─────────────┘         │                                  │
└─────────────────────────┼───────────────────────────────────┘
                          │ Firebase Admin SDK
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              FIREBASE FIRESTORE (Base de datos)              │
│                                                             │
│   Colección: inventario   │   Colección: pedidos           │
│   ┌─────────────────┐     │   ┌─────────────────┐          │
│   │ {codigo, nombre,│     │   │ {id_pedido,      │          │
│   │  categoria,     │     │   │  cliente,        │          │
│   │  cantidad, ...} │     │   │  pais_destino,   │          │
│   └─────────────────┘     │   │  productos, ...} │          │
│                           │   └─────────────────┘          │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                  MÓDULO DE REPORTES                          │
│       ReportLab (PDF)  │  OpenPyXL (Excel .xlsx)            │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 Diagrama de Clases UML

```
┌─────────────────────────────────────────────────┐
│               FirebaseManager                   │
│─────────────────────────────────────────────────│
│ - _instance: FirebaseManager                    │
│ - db: firestore.Client                          │
│ - initialized: bool                             │
│─────────────────────────────────────────────────│
│ + get_instance(): FirebaseManager               │
│ + initialize(cred_path: str): void              │
└────────────────────┬────────────────────────────┘
                     │ usa
         ┌───────────┴───────────┐
         ▼                       ▼
┌─────────────────────┐  ┌─────────────────────┐
│  InventarioService  │  │   PedidosService     │
│─────────────────────│  │─────────────────────│
│ - firebase          │  │ - firebase           │
│ - coleccion: str    │  │ - coleccion: str     │
│ - predictor         │  │ - _demo_pedidos: list│
│ - _demo_data: list  │  │─────────────────────│
│─────────────────────│  │ + obtener_todos()    │
│ + obtener_todos()   │  │ + crear(datos)       │
│ + crear(datos)      │  │ + actualizar(id,d)   │
│ + actualizar(c,d)   │  │ + eliminar(id)       │
│ + eliminar(codigo)  │  └─────────────────────┘
│ + registrar_salida()│
└──────────┬──────────┘
           │ crea / usa
           ▼
┌─────────────────────────────────────────────────┐
│             ProductoInventario                  │
│─────────────────────────────────────────────────│
│ + codigo: str                                   │
│ + nombre: str                                   │
│ + categoria: str                                │
│ + cantidad: int                                 │
│ + ubicacion: str                                │
│ + fecha_ingreso: str                            │
│ + estado: str                                   │
│ + salidas_historial: list                       │
│ + CATEGORIAS_VALIDAS: list (clase)              │
│ + ESTADOS_VALIDOS: list (clase)                 │
│─────────────────────────────────────────────────│
│ + calcular_promedio_salida_diaria(): float      │
│ + calcular_dias_agotamiento(): int              │
│ + determinar_estado_critico(): str              │
│ + to_dict(): dict                               │
│ + from_dict(data): ProductoInventario           │
└──────────┬──────────────────────────────────────┘
           │ analiza
           ▼
┌─────────────────────────────────────────────────┐
│           SmartPredictionEngine                 │
│─────────────────────────────────────────────────│
│ + umbral_critico: int = 50                      │
│ + umbral_precaucion: int = 150                  │
│ + dias_prediccion: int = 30                     │
│─────────────────────────────────────────────────│
│ + analizar_producto(p): dict                    │
│ + generar_reporte_predicciones(lst): dict       │
│ - _generar_recomendacion(p,d,pr): str           │
│ - _calcular_nivel_alerta(dias): str             │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│             PedidoExportacion                   │
│─────────────────────────────────────────────────│
│ + id_pedido: str                                │
│ + cliente: str                                  │
│ + pais_destino: str                             │
│ + fecha_pedido: str                             │
│ + productos: list                               │
│ + estado: str                                   │
│ + observaciones: str                            │
│ + ESTADOS_PEDIDO: list (clase)                  │
│ + PAISES_DESTINO: list (clase)                  │
│─────────────────────────────────────────────────│
│ + calcular_total_unidades(): int                │
│ + to_dict(): dict                               │
│ + from_dict(data): PedidoExportacion            │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│               ReporteService                    │
│─────────────────────────────────────────────────│
│ + empresa: str                                  │
│ + styles: StyleSheet                            │
│─────────────────────────────────────────────────│
│ + generar_pdf_inventario(productos): BytesIO    │
│ + generar_excel_inventario(productos): BytesIO  │
└─────────────────────────────────────────────────┘
```

### 2.3 Diagrama de Flujo — Operación CRUD Inventario

```
        ┌─────────────────┐
        │  Usuario abre   │
        │   Inventario    │
        └────────┬────────┘
                 │
                 ▼
        ┌─────────────────┐        ┌───────────────────┐
        │  GET /api/      │───────▶│  Firebase/Demo     │
        │  inventario     │◀───────│  retorna lista     │
        └────────┬────────┘        └───────────────────┘
                 │
                 ▼
        ┌─────────────────┐
        │ Renderiza tabla │
        │  de productos   │
        └────────┬────────┘
                 │
        ┌────────┴────────────────────────┐
        │                                  │
        ▼                                  ▼
┌──────────────┐                  ┌──────────────────┐
│ Clic NUEVO   │                  │ Clic EDITAR/      │
│  PRODUCTO    │                  │ ELIMINAR/SALIDA   │
└──────┬───────┘                  └────────┬─────────┘
       │                                   │
       ▼                                   ▼
┌──────────────┐                  ┌──────────────────┐
│ Abre Modal   │                  │  ¿Qué acción?    │
│  Formulario  │                  └────────┬─────────┘
└──────┬───────┘                           │
       │                         ┌─────────┼──────────┐
       ▼                         ▼         ▼          ▼
┌──────────────┐           ┌─────────┐ ┌──────┐ ┌────────┐
│ Completa     │           │ Editar  │ │Elim. │ │Salida  │
│ campos form  │           │Precarga │ │Conf. │ │Cantidad│
└──────┬───────┘           │ modal  │ │      │ │        │
       │                   └────┬────┘ └──┬───┘ └───┬────┘
       ▼                        │         │         │
┌──────────────┐                ▼         ▼         ▼
│ ¿Datos OK?   │          ┌─────────┐ ┌──────┐ ┌────────┐
└──────┬───────┘          │  PUT    │ │DELETE│ │  POST  │
   SI  │  NO              │/api/inv │ │/api/ │ │.../sal.│
       │   └──────────────│/{codigo}│ │inv/{}│ │        │
       ▼                  └────┬────┘ └──┬───┘ └───┬────┘
┌──────────────┐               │         │         │
│POST /api/inv │               └─────────┴─────────┘
└──────┬───────┘                         │
       │                                 ▼
       └────────────────────────▶ Recarga tabla +
                                  Toast notificación
```

---

## 3. ESTRUCTURA DE CARPETAS

```
smartexport/
│
├── backend/
│   └── app.py                  ← Servidor Flask + Servicios + API REST
│
├── frontend/
│   ├── templates/
│   │   └── index.html          ← SPA: Dashboard, Inventario, Pedidos, Predicciones
│   └── static/
│       ├── css/
│       │   └── main.css        ← Diseño SaaS, modo oscuro/claro, responsive
│       └── js/
│           └── main.js         ← Lógica frontend, consumo API, UI dinámica
│
├── docs/
│   ├── MANUAL_TECNICO.md       ← Este documento
│   ├── MANUAL_USUARIO.md       ← Guía para el usuario final
│   └── CONFIGURACION_FIREBASE.md
│
├── tests/
│   └── test_backend.py         ← 18 casos de prueba unitarios
│
├── requirements.txt            ← Dependencias Python
├── install.py                  ← Script de instalación automática
├── .env                        ← Variables de entorno (no subir a Git)
└── firebase-credentials.json   ← Credenciales Firebase (no subir a Git)
```

---

## 4. REQUISITOS DEL SISTEMA

### Software requerido
| Componente     | Versión mínima | Notas                        |
|----------------|----------------|------------------------------|
| Python         | 3.8+           | Recomendado: 3.11            |
| pip            | 21+            | Gestor de paquetes Python    |
| Navegador web  | Moderno        | Chrome, Firefox, Edge, Safari|
| Cuenta Firebase| —              | Solo para modo producción     |

### Dependencias Python (requirements.txt)
| Librería        | Versión  | Uso                          |
|-----------------|----------|------------------------------|
| flask           | 3.0.3    | Framework web                |
| firebase-admin  | 6.5.0    | SDK Firebase                 |
| python-dotenv   | 1.0.1    | Variables de entorno         |
| reportlab       | 4.2.2    | Generación de PDF            |
| openpyxl        | 3.1.5    | Generación de Excel          |
| Werkzeug        | 3.0.3    | Utilidades WSGI              |
| gunicorn        | 22.0.0   | Servidor producción          |

---

## 5. INSTALACIÓN Y EJECUCIÓN

### Paso 1 — Clonar / descomprimir el proyecto
```bash
# Si tienes el ZIP del proyecto:
unzip SmartExport_Inventory.zip
cd smartexport/
```

### Paso 2 — Crear entorno virtual (recomendado)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### Paso 3 — Instalar dependencias
```bash
# Opción A: Instalador automático
python install.py

# Opción B: Manual
pip install -r requirements.txt
```

### Paso 4 — Configurar Firebase (opcional — modo demo no requiere esto)
```bash
# Edita firebase-credentials.json con tus credenciales reales
# Ver docs/CONFIGURACION_FIREBASE.md para instrucciones detalladas
```

### Paso 5 — Ejecutar el servidor
```bash
# Desde la carpeta smartexport/
python backend/app.py
```

### Paso 6 — Abrir en el navegador
```
http://localhost:5000
```

---

## 6. ENDPOINTS DE LA API REST

### Inventario
| Método | Endpoint                          | Descripción               |
|--------|-----------------------------------|---------------------------|
| GET    | /api/inventario                   | Lista todos los productos |
| POST   | /api/inventario                   | Crea un nuevo producto    |
| PUT    | /api/inventario/{codigo}          | Actualiza un producto     |
| DELETE | /api/inventario/{codigo}          | Elimina un producto       |
| POST   | /api/inventario/{codigo}/salida   | Registra salida de stock  |

### Pedidos
| Método | Endpoint                  | Descripción             |
|--------|---------------------------|-------------------------|
| GET    | /api/pedidos              | Lista todos los pedidos |
| POST   | /api/pedidos              | Crea un nuevo pedido    |
| PUT    | /api/pedidos/{id}         | Actualiza un pedido     |
| DELETE | /api/pedidos/{id}         | Elimina un pedido       |

### Smart Prediction
| Método | Endpoint              | Descripción                         |
|--------|-----------------------|-------------------------------------|
| GET    | /api/predicciones     | Análisis predictivo de inventario   |

### Dashboard
| Método | Endpoint          | Descripción                   |
|--------|-------------------|-------------------------------|
| GET    | /api/dashboard    | Métricas generales del sistema|

### Reportes
| Método | Endpoint                          | Descripción                |
|--------|-----------------------------------|----------------------------|
| GET    | /api/reportes/inventario/pdf      | Descarga reporte PDF       |
| GET    | /api/reportes/inventario/excel    | Descarga reporte Excel     |

---

## 7. REQUISITOS ACADÉMICOS IMPLEMENTADOS

| Requisito                        | Dónde se implementa                                          |
|----------------------------------|--------------------------------------------------------------|
| Variables                        | Todas las clases — atributos, acumuladores, estado           |
| Funciones                        | Todos los métodos de clases y funciones de rutas Flask       |
| Condicionales                    | determinar_estado_critico(), _calcular_nivel_alerta(), etc.  |
| Ciclos                           | calcular_promedio_salida_diaria(), renderizar tablas JS       |
| Listas                           | CATEGORIAS_VALIDAS, ESTADOS_VALIDOS, salidas_historial       |
| Strings                          | Mensajes, f-strings, códigos de productos                    |
| POO                              | 6 clases: ProductoInventario, PedidoExportacion, etc.        |
| Librerías Python                 | flask, firebase_admin, reportlab, openpyxl, dotenv           |
| Manejo de formularios            | Formularios modal HTML + request.get_json() en Flask         |
| Arquitectura de microservicios   | Separación en servicios independientes (Inventario, Pedidos) |

---

## 8. DESCRIPCIÓN DEL MÓDULO SMART PREDICTION

El módulo **SmartPredictionEngine** analiza el historial de salidas de cada producto y genera:

**Cálculo del promedio diario:**
```
promedio_diario = suma(salidas_historial) / 30 días
```

**Cálculo de días hasta agotamiento:**
```
dias_agotamiento = stock_actual / promedio_diario
```

**Clasificación por nivel de alerta:**
```
dias <= 7  → 🔴 CRÍTICO
dias <= 15 → 🟡 PRECAUCIÓN
dias > 15  → 🟢 NORMAL
sin datos  → ⚫ DESCONOCIDO
```

**Ejemplo real:**
```
Producto: Banano Premium
Stock actual: 250 cajas
Historial 30 días: 600 cajas salidas
Promedio diario: 600 / 30 = 20 cajas/día
Días restantes: 250 / 20 = 12 días
→ Predicción: "🔴 El inventario se agotará en aproximadamente 12 días"
→ Recomendación: "Solicitar 600 unidades de Banano Premium esta semana"
```

---

## 9. MODELO DE DATOS FIRESTORE

### Colección: `inventario`
```json
{
  "codigo": "BAN-001",
  "nombre": "Banano Premium",
  "categoria": "Frutas Tropicales",
  "cantidad": 250,
  "ubicacion": "Bodega A - Estante 1",
  "fecha_ingreso": "2024-01-10",
  "estado": "Activo",
  "salidas_historial": [
    { "fecha": "2024-01-15", "cantidad": 20 },
    { "fecha": "2024-01-16", "cantidad": 18 }
  ]
}
```

### Colección: `pedidos`
```json
{
  "id_pedido": "PED-A1B2C3D4",
  "cliente": "FreshFruits GmbH",
  "pais_destino": "Alemania",
  "fecha_pedido": "2024-01-15",
  "productos": [
    { "codigo": "BAN-001", "nombre": "Banano Premium", "cantidad": 500 }
  ],
  "estado": "En Tránsito",
  "observaciones": "Entrega urgente antes del 25/01"
}
```
