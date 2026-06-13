# =============================================================================
# SmartExport Inventory - Frunacol Exportaciones S.A.
# Archivo: app.py  |  Backend principal Flask
# Descripción: Microservicio web para gestión de inventario y pedidos
# Tecnologías: Python + Flask + Firebase Firestore
# =============================================================================

# -----------------------------------------------------------------------
# IMPORTACIÓN DE LIBRERÍAS (Requisito académico: Librerías Python)
# -----------------------------------------------------------------------
import os                          # Manejo del sistema de archivos
import json                        # Serialización/deserialización de datos
import uuid                        # Generación de IDs únicos
from datetime import datetime, timedelta  # Manejo de fechas
from flask import (                # Framework web
    Flask, render_template, request,
    jsonify, send_file
)
from dotenv import load_dotenv     # Variables de entorno
import firebase_admin              # SDK de Firebase
from firebase_admin import credentials, firestore  # Firestore DB
from io import BytesIO             # Buffers en memoria para archivos
import openpyxl                    # Generación de Excel
from openpyxl.styles import Font, PatternFill, Alignment  # Estilos Excel
from reportlab.lib.pagesizes import A4, landscape  # PDF
from reportlab.lib import colors   # Colores PDF
from reportlab.platypus import (   # Componentes PDF
    SimpleDocTemplate, Table, TableStyle,
    Paragraph, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet  # Estilos PDF

# -----------------------------------------------------------------------
# CONFIGURACIÓN INICIAL
# -----------------------------------------------------------------------
load_dotenv()  # Carga variables de entorno desde .env

# -----------------------------------------------------------------------
# RUTAS ABSOLUTAS — resuelve el problema de rutas relativas en Windows
# -----------------------------------------------------------------------
BASE_DIR         = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES_FOLDER = os.path.join(BASE_DIR, "frontend", "templates")
STATIC_FOLDER    = os.path.join(BASE_DIR, "frontend", "static")

# Inicialización de la aplicación Flask
app = Flask(__name__,
            template_folder=TEMPLATES_FOLDER,
            static_folder=STATIC_FOLDER)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'smartexport-frunacol-2024')


# =============================================================================
# CLASE: FirebaseManager  (Requisito académico: POO)
# Patrón Singleton para conexión a Firebase
# =============================================================================
class FirebaseManager:
    """
    Gestor de conexión a Firebase Firestore.
    Implementa el patrón Singleton para garantizar una única instancia.
    
    Atributos:
        _instance: Instancia única de la clase (Singleton)
        db: Referencia a la base de datos Firestore
        initialized: Bandera de inicialización
    """
    _instance = None      # Variable de clase: instancia única (Singleton)
    db = None             # Variable de clase: referencia a Firestore
    initialized = False   # Variable de clase: estado de inicialización

    @classmethod
    def get_instance(cls):
        """Retorna la instancia única de FirebaseManager (Singleton)."""
        if cls._instance is None:          # Condicional: si no existe instancia
            cls._instance = cls()          # Se crea la instancia
        return cls._instance

    def initialize(self, cred_path: str = None):
        """Inicializa Firebase desde variables de entorno separadas o archivo JSON."""
        if self.initialized:
            return
        try:
            # Intenta leer credenciales desde variables de entorno separadas
            private_key = os.getenv('FIREBASE_PRIVATE_KEY', '')
            project_id  = os.getenv('FIREBASE_PROJECT_ID', '')
            client_email = os.getenv('FIREBASE_CLIENT_EMAIL', '')

            if project_id and client_email and private_key:
                # Reconstruye el diccionario de credenciales
                private_key = private_key.replace("\\n", "\n")
                cred_dict = {
                    "type": "service_account",
                    "project_id": project_id,
                    "private_key_id": os.getenv("FIREBASE_PRIVATE_KEY_ID", ""),
                    "private_key": private_key,
                    "client_email": client_email,
                    "client_id": os.getenv("FIREBASE_CLIENT_ID", ""),
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                    "client_x509_cert_url": f"https://www.googleapis.com/robot/v1/metadata/x509/{client_email}"
                }
                cred = credentials.Certificate(cred_dict)
                firebase_admin.initialize_app(cred)
            elif cred_path and os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
                firebase_admin.initialize_app(cred)
            else:
                firebase_admin.initialize_app()
            self.db = firestore.client()
            self.initialized = True
            print("✅ Firebase conectado correctamente")
        except Exception as e:
            print(f"⚠️  Firebase no disponible: {e}")
            print("🔄 Iniciando en MODO DEMO con datos de ejemplo")
            self.db = None
            self.initialized = True


# =============================================================================
# CLASE: ProductoInventario  (Requisito académico: POO, Strings, Variables)
# Modelo de datos para productos del inventario
# =============================================================================
class ProductoInventario:
    """
    Modelo que representa un producto en el inventario de Frunacol.
    
    Atributos:
        codigo (str): Código único del producto
        nombre (str): Nombre del producto
        categoria (str): Categoría del producto
        cantidad (int): Stock disponible
        ubicacion (str): Ubicación en bodega
        fecha_ingreso (str): Fecha de ingreso al inventario
        estado (str): Estado del producto (Activo/Inactivo/Crítico)
        salidas_historial (list): Lista de salidas registradas
    """

    # Lista de categorías válidas (Requisito académico: Listas)
    CATEGORIAS_VALIDAS = [
        "Frutas Tropicales",
        "Frutas Cítricas",
        "Productos Procesados",
        "Frutas Deshidratadas",
        "Pulpas y Concentrados"
    ]

    # Lista de estados válidos (Requisito académico: Listas)
    ESTADOS_VALIDOS = ["Activo", "Inactivo", "Crítico", "Agotado"]

    def __init__(self, codigo: str, nombre: str, categoria: str,
                 cantidad: int, ubicacion: str, fecha_ingreso: str = None,
                 estado: str = "Activo", salidas_historial: list = None):
        """Constructor: inicializa los atributos del producto."""
        # Asignación de variables de instancia
        self.codigo = str(codigo).upper().strip()   # String: código en mayúsculas
        self.nombre = str(nombre).strip()            # String: nombre limpio
        self.categoria = str(categoria).strip()      # String: categoría
        self.cantidad = int(cantidad)                # Entero: stock actual
        self.ubicacion = str(ubicacion).strip()      # String: ubicación
        # Fecha de ingreso: si no se provee, usa la fecha actual
        self.fecha_ingreso = fecha_ingreso or datetime.now().strftime("%Y-%m-%d")
        self.estado = estado                         # String: estado actual
        # Lista de salidas históricas (Requisito académico: Listas)
        self.salidas_historial = salidas_historial or []

    def calcular_promedio_salida_diaria(self) -> float:
        """
        Calcula el promedio diario de salidas del producto.
        Utiliza el historial de los últimos 30 días.
        
        Retorna:
            float: Promedio de unidades salientes por día
        """
        # Condicional: si no hay historial, retorna 0
        if not self.salidas_historial:
            return 0.0

        total_salidas = 0    # Variable: acumulador de salidas
        dias_activo = 30     # Variable: ventana de tiempo en días

        # Ciclo: recorre el historial de salidas (Requisito académico: Ciclos)
        for salida in self.salidas_historial:
            total_salidas += int(salida.get('cantidad', 0))

        # Calcula el promedio dividiendo total entre días
        promedio = total_salidas / dias_activo
        return round(promedio, 2)   # Retorna redondeado a 2 decimales

    def calcular_dias_agotamiento(self) -> int:
        """
        Predice en cuántos días se agotará el stock.
        
        Retorna:
            int: Días estimados hasta agotamiento (-1 si no hay salidas)
        """
        promedio = self.calcular_promedio_salida_diaria()

        # Condicional: si el promedio es 0, no hay predicción posible
        if promedio == 0:
            return -1   # -1 indica "sin predicción"

        # Fórmula: días = stock_actual / promedio_diario
        dias = self.cantidad / promedio
        return int(dias)

    def determinar_estado_critico(self) -> str:
        """
        Determina el estado del producto según el stock disponible.
        
        Retorna:
            str: Estado actualizado del producto
        """
        dias_agotamiento = self.calcular_dias_agotamiento()

        # Condicionales encadenados para determinar el estado
        if self.cantidad == 0:
            return "Agotado"
        elif self.cantidad <= 50:          # Stock muy bajo
            return "Crítico"
        elif dias_agotamiento != -1 and dias_agotamiento <= 7:  # Se agota en 7 días
            return "Crítico"
        elif dias_agotamiento != -1 and dias_agotamiento <= 15: # Se agota en 15 días
            return "Precaución"
        else:
            return "Activo"

    def to_dict(self) -> dict:
        """
        Serializa el objeto a diccionario para guardar en Firestore.
        
        Retorna:
            dict: Representación del producto como diccionario
        """
        return {
            "codigo": self.codigo,
            "nombre": self.nombre,
            "categoria": self.categoria,
            "cantidad": self.cantidad,
            "ubicacion": self.ubicacion,
            "fecha_ingreso": self.fecha_ingreso,
            "estado": self.estado,
            "salidas_historial": self.salidas_historial
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'ProductoInventario':
        """
        Crea una instancia de ProductoInventario desde un diccionario.
        
        Parámetros:
            data (dict): Diccionario con los datos del producto
            
        Retorna:
            ProductoInventario: Nueva instancia creada
        """
        return cls(
            codigo=data.get('codigo', ''),
            nombre=data.get('nombre', ''),
            categoria=data.get('categoria', ''),
            cantidad=data.get('cantidad', 0),
            ubicacion=data.get('ubicacion', ''),
            fecha_ingreso=data.get('fecha_ingreso', ''),
            estado=data.get('estado', 'Activo'),
            salidas_historial=data.get('salidas_historial', [])
        )


# =============================================================================
# CLASE: PedidoExportacion  (Requisito académico: POO)
# Modelo de datos para pedidos de exportación
# =============================================================================
class PedidoExportacion:
    """
    Modelo que representa un pedido de exportación de Frunacol.
    
    Atributos:
        id_pedido (str): Identificador único del pedido
        cliente (str): Nombre del cliente
        pais_destino (str): País de destino de la exportación
        fecha_pedido (str): Fecha en que se registró el pedido
        productos (list): Lista de productos y cantidades
        estado (str): Estado actual del pedido
        observaciones (str): Notas adicionales
    """

    # Lista de estados válidos para pedidos (Requisito académico: Listas)
    ESTADOS_PEDIDO = [
        "Pendiente",
        "En Proceso",
        "En Tránsito",
        "Entregado",
        "Cancelado"
    ]

    # Lista de países destino frecuentes (Requisito académico: Listas)
    PAISES_DESTINO = [
        "Alemania", "España", "Francia", "Italia", "Países Bajos",
        "Reino Unido", "Estados Unidos", "Canadá", "Japón",
        "China", "Corea del Sur", "Emiratos Árabes"
    ]

    def __init__(self, id_pedido: str = None, cliente: str = "",
                 pais_destino: str = "", fecha_pedido: str = None,
                 productos: list = None, estado: str = "Pendiente",
                 observaciones: str = ""):
        """Constructor: inicializa los atributos del pedido."""
        # Genera ID único si no se provee
        self.id_pedido = id_pedido or f"PED-{str(uuid.uuid4())[:8].upper()}"
        self.cliente = str(cliente).strip()
        self.pais_destino = str(pais_destino).strip()
        self.fecha_pedido = fecha_pedido or datetime.now().strftime("%Y-%m-%d")
        self.productos = productos or []    # Lista de productos (Listas)
        self.estado = estado
        self.observaciones = str(observaciones).strip()

    def calcular_total_unidades(self) -> int:
        """
        Calcula el total de unidades en el pedido.
        
        Retorna:
            int: Suma de todas las cantidades
        """
        total = 0   # Variable acumulador

        # Ciclo: recorre la lista de productos (Requisito académico: Ciclos)
        for producto in self.productos:
            total += int(producto.get('cantidad', 0))

        return total

    def to_dict(self) -> dict:
        """Serializa el pedido a diccionario."""
        return {
            "id_pedido": self.id_pedido,
            "cliente": self.cliente,
            "pais_destino": self.pais_destino,
            "fecha_pedido": self.fecha_pedido,
            "productos": self.productos,
            "estado": self.estado,
            "observaciones": self.observaciones
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'PedidoExportacion':
        """Crea un PedidoExportacion desde un diccionario."""
        return cls(
            id_pedido=data.get('id_pedido', ''),
            cliente=data.get('cliente', ''),
            pais_destino=data.get('pais_destino', ''),
            fecha_pedido=data.get('fecha_pedido', ''),
            productos=data.get('productos', []),
            estado=data.get('estado', 'Pendiente'),
            observaciones=data.get('observaciones', '')
        )


# =============================================================================
# CLASE: SmartPredictionEngine  (Diferenciador innovador)
# Motor de predicciones y análisis de inventario
# =============================================================================
class SmartPredictionEngine:
    """
    Motor de predicción inteligente para el inventario de Frunacol.
    Analiza historial, detecta tendencias y genera alertas automáticas.
    
    Atributos:
        umbral_critico (int): Stock mínimo antes de alerta crítica
        umbral_precaucion (int): Stock mínimo antes de alerta de precaución
        dias_prediccion (int): Ventana de días para predicción
    """

    def __init__(self):
        """Constructor: configura los umbrales del motor de predicción."""
        self.umbral_critico = 50       # Variable: umbral para estado crítico
        self.umbral_precaucion = 150   # Variable: umbral para precaución
        self.dias_prediccion = 30      # Variable: días de ventana de análisis

    def analizar_producto(self, producto: ProductoInventario) -> dict:
        """
        Analiza un producto y genera predicciones completas.
        
        Parámetros:
            producto (ProductoInventario): Producto a analizar
            
        Retorna:
            dict: Análisis completo con predicciones y recomendaciones
        """
        promedio_diario = producto.calcular_promedio_salida_diaria()
        dias_agotamiento = producto.calcular_dias_agotamiento()
        estado_critico = producto.determinar_estado_critico()

        # Construye el mensaje de predicción (Requisito académico: Strings)
        if dias_agotamiento == -1:
            mensaje_prediccion = "Sin movimiento registrado — sin predicción disponible"
        elif dias_agotamiento <= 0:
            mensaje_prediccion = "⛔ AGOTADO — Reposición urgente requerida"
        elif dias_agotamiento <= 7:
            # String con f-string (Requisito académico: Strings)
            mensaje_prediccion = f"🔴 El inventario se agotará en aproximadamente {dias_agotamiento} días"
        elif dias_agotamiento <= 15:
            mensaje_prediccion = f"🟡 El inventario se agotará en aproximadamente {dias_agotamiento} días"
        else:
            mensaje_prediccion = f"🟢 Stock disponible por aproximadamente {dias_agotamiento} días"

        # Genera recomendación de reposición
        recomendacion = self._generar_recomendacion(
            producto, dias_agotamiento, promedio_diario
        )

        # Calcula fecha estimada de agotamiento
        if dias_agotamiento > 0:
            fecha_agotamiento = (
                datetime.now() + timedelta(days=dias_agotamiento)
            ).strftime("%d/%m/%Y")
        else:
            fecha_agotamiento = "Inmediata"

        # Retorna el análisis completo como diccionario
        return {
            "codigo": producto.codigo,
            "nombre": producto.nombre,
            "stock_actual": producto.cantidad,
            "promedio_diario": promedio_diario,
            "dias_agotamiento": dias_agotamiento,
            "fecha_agotamiento": fecha_agotamiento,
            "estado": estado_critico,
            "prediccion": mensaje_prediccion,
            "recomendacion": recomendacion,
            "nivel_alerta": self._calcular_nivel_alerta(dias_agotamiento)
        }

    def _generar_recomendacion(self, producto: ProductoInventario,
                                dias: int, promedio: float) -> str:
        """
        Genera recomendación de reposición para un producto.
        
        Parámetros:
            producto: Producto analizado
            dias: Días hasta agotamiento
            promedio: Promedio diario de salidas
            
        Retorna:
            str: Recomendación textual de reposición
        """
        # Condicionales para generar recomendación apropiada
        if promedio == 0:
            return "Revisar si el producto tiene demanda activa"

        # Calcula cantidad sugerida para 30 días adicionales
        cantidad_sugerida = int(promedio * 30)
        nombre = producto.nombre   # String: nombre del producto

        if dias == -1 or dias > 30:
            return f"Stock suficiente. Considerar reposición de {cantidad_sugerida} unidades en 20 días"
        elif dias <= 3:
            return f"⚠️ URGENTE: Solicitar mínimo {cantidad_sugerida * 2} unidades de {nombre} de inmediato"
        elif dias <= 7:
            return f"Solicitar {cantidad_sugerida} unidades de {nombre} esta semana"
        elif dias <= 15:
            return f"Programar reposición de {cantidad_sugerida} unidades de {nombre} en los próximos 5 días"
        else:
            return f"Monitorear — planificar reposición de {cantidad_sugerida} unidades"

    def _calcular_nivel_alerta(self, dias: int) -> str:
        """
        Determina el nivel de alerta según días disponibles.
        
        Parámetros:
            dias: Días hasta agotamiento
            
        Retorna:
            str: Nivel de alerta ('critical', 'warning', 'ok', 'unknown')
        """
        # Condicionales para determinar nivel (Requisito académico: Condicionales)
        if dias == -1:
            return "unknown"
        elif dias <= 7:
            return "critical"
        elif dias <= 15:
            return "warning"
        else:
            return "ok"

    def generar_reporte_predicciones(self, productos: list) -> dict:
        """
        Genera el reporte completo de predicciones para todos los productos.
        
        Parámetros:
            productos (list): Lista de ProductoInventario a analizar
            
        Retorna:
            dict: Reporte con predicciones, alertas y resumen ejecutivo
        """
        predicciones = []       # Lista: predicciones individuales
        criticos = []           # Lista: productos críticos
        precaucion = []         # Lista: productos en precaución
        alta_rotacion = []      # Lista: productos con alta rotación
        baja_rotacion = []      # Lista: productos con baja rotación

        # Ciclo: analiza cada producto (Requisito académico: Ciclos)
        for producto in productos:
            analisis = self.analizar_producto(producto)
            predicciones.append(analisis)    # Agrega a la lista

            # Clasifica por nivel de alerta
            if analisis['nivel_alerta'] == 'critical':
                criticos.append(analisis)
            elif analisis['nivel_alerta'] == 'warning':
                precaucion.append(analisis)

            # Clasifica por rotación
            promedio = analisis['promedio_diario']
            if promedio >= 15:              # Alta rotación: 15+ unidades/día
                alta_rotacion.append(analisis)
            elif promedio > 0 and promedio < 5:  # Baja rotación: <5 unidades/día
                baja_rotacion.append(analisis)

        # Retorna el reporte completo
        return {
            "predicciones": predicciones,
            "criticos": criticos,
            "precaucion": precaucion,
            "alta_rotacion": alta_rotacion,
            "baja_rotacion": baja_rotacion,
            "total_analizado": len(predicciones),
            "total_criticos": len(criticos),
            "total_precaucion": len(precaucion),
            "generado_en": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }


# =============================================================================
# CLASE: InventarioService  (Requisito académico: POO, Arquitectura Microservicios)
# Servicio de lógica de negocio para inventario
# =============================================================================
class InventarioService:
    """
    Servicio que gestiona la lógica de negocio del inventario.
    Actúa como intermediario entre las rutas Flask y Firebase.
    """

    def __init__(self, firebase_manager: FirebaseManager):
        """
        Constructor: recibe el gestor de Firebase por inyección de dependencias.
        
        Parámetros:
            firebase_manager: Instancia del gestor de Firebase
        """
        self.firebase = firebase_manager
        self.coleccion = "inventario"         # String: nombre de colección Firestore
        self.predictor = SmartPredictionEngine()  # Motor de predicciones
        # Datos demo en memoria cuando Firebase no está disponible
        self._demo_data = self._cargar_datos_demo()

    def _cargar_datos_demo(self) -> list:
        """Carga datos de ejemplo para el modo demo."""
        # Lista de productos demo (Requisito académico: Listas)
        productos_demo = [
            {
                "codigo": "BAN-001", "nombre": "Banano Premium",
                "categoria": "Frutas Tropicales", "cantidad": 250,
                "ubicacion": "Bodega A - Estante 1", "fecha_ingreso": "2024-01-10",
                "estado": "Activo",
                "salidas_historial": [
                    {"fecha": "2024-01-15", "cantidad": 20},
                    {"fecha": "2024-01-16", "cantidad": 18},
                    {"fecha": "2024-01-17", "cantidad": 22},
                    {"fecha": "2024-01-18", "cantidad": 19},
                    {"fecha": "2024-01-19", "cantidad": 21},
                ]
            },
            {
                "codigo": "MAN-002", "nombre": "Mango Tommy",
                "categoria": "Frutas Tropicales", "cantidad": 80,
                "ubicacion": "Bodega A - Estante 2", "fecha_ingreso": "2024-01-12",
                "estado": "Precaución",
                "salidas_historial": [
                    {"fecha": "2024-01-15", "cantidad": 10},
                    {"fecha": "2024-01-16", "cantidad": 12},
                    {"fecha": "2024-01-17", "cantidad": 8},
                ]
            },
            {
                "codigo": "PIT-003", "nombre": "Pitahaya Amarilla",
                "categoria": "Frutas Tropicales", "cantidad": 35,
                "ubicacion": "Cámara Fría - CF1", "fecha_ingreso": "2024-01-14",
                "estado": "Crítico",
                "salidas_historial": [
                    {"fecha": "2024-01-15", "cantidad": 5},
                    {"fecha": "2024-01-16", "cantidad": 7},
                    {"fecha": "2024-01-17", "cantidad": 6},
                ]
            },
            {
                "codigo": "UCH-004", "nombre": "Uchuva Exportación",
                "categoria": "Frutas Cítricas", "cantidad": 420,
                "ubicacion": "Bodega B - Estante 1", "fecha_ingreso": "2024-01-08",
                "estado": "Activo",
                "salidas_historial": [
                    {"fecha": "2024-01-15", "cantidad": 30},
                    {"fecha": "2024-01-16", "cantidad": 28},
                    {"fecha": "2024-01-17", "cantidad": 32},
                ]
            },
            {
                "codigo": "GUA-005", "nombre": "Guanábana Premium",
                "categoria": "Frutas Tropicales", "cantidad": 15,
                "ubicacion": "Cámara Fría - CF2", "fecha_ingreso": "2024-01-16",
                "estado": "Crítico",
                "salidas_historial": [
                    {"fecha": "2024-01-17", "cantidad": 4},
                    {"fecha": "2024-01-18", "cantidad": 3},
                ]
            },
            {
                "codigo": "MAR-006", "nombre": "Maracuyá Concentrado",
                "categoria": "Pulpas y Concentrados", "cantidad": 180,
                "ubicacion": "Bodega C - Refrigerado", "fecha_ingreso": "2024-01-05",
                "estado": "Activo",
                "salidas_historial": [
                    {"fecha": "2024-01-10", "cantidad": 15},
                    {"fecha": "2024-01-12", "cantidad": 18},
                    {"fecha": "2024-01-14", "cantidad": 16},
                ]
            }
        ]
        return productos_demo

    def obtener_todos(self) -> list:
        """
        Obtiene todos los productos del inventario.
        
        Retorna:
            list: Lista de diccionarios con productos
        """
        # Condicional: Firebase disponible o modo demo
        if self.firebase.db:
            try:
                docs = self.firebase.db.collection(self.coleccion).stream()
                productos = []   # Lista vacía para acumular resultados
                # Ciclo: recorre los documentos de Firestore
                for doc in docs:
                    data = doc.to_dict()
                    data['id'] = doc.id    # Agrega ID del documento
                    productos.append(data)
                return productos
            except Exception as e:
                print(f"Error obteniendo inventario: {e}")
                return self._demo_data
        else:
            return self._demo_data   # Retorna datos demo si no hay Firebase

    def crear(self, datos: dict) -> dict:
        """
        Crea un nuevo producto en el inventario.
        
        Parámetros:
            datos (dict): Datos del producto a crear
            
        Retorna:
            dict: Resultado de la operación
        """
        # Crea instancia del modelo para validación
        producto = ProductoInventario(
            codigo=datos.get('codigo', ''),
            nombre=datos.get('nombre', ''),
            categoria=datos.get('categoria', ''),
            cantidad=datos.get('cantidad', 0),
            ubicacion=datos.get('ubicacion', ''),
            fecha_ingreso=datos.get('fecha_ingreso', ''),
            estado=datos.get('estado', 'Activo')
        )

        # Condicional: valida que los campos requeridos no estén vacíos
        if not producto.codigo or not producto.nombre:
            return {"success": False, "message": "Código y nombre son requeridos"}

        producto_dict = producto.to_dict()

        if self.firebase.db:
            try:
                # Guarda en Firestore usando el código como ID
                self.firebase.db.collection(self.coleccion).document(
                    producto.codigo
                ).set(producto_dict)
                return {"success": True, "message": f"Producto {producto.codigo} creado", "id": producto.codigo}
            except Exception as e:
                return {"success": False, "message": str(e)}
        else:
            # Modo demo: agrega a la lista en memoria
            self._demo_data.append(producto_dict)
            return {"success": True, "message": f"Producto {producto.codigo} creado (modo demo)", "id": producto.codigo}

    def actualizar(self, codigo: str, datos: dict) -> dict:
        """
        Actualiza un producto existente.
        
        Parámetros:
            codigo (str): Código del producto a actualizar
            datos (dict): Datos actualizados
            
        Retorna:
            dict: Resultado de la operación
        """
        if self.firebase.db:
            try:
                self.firebase.db.collection(self.coleccion).document(codigo).update(datos)
                return {"success": True, "message": f"Producto {codigo} actualizado"}
            except Exception as e:
                return {"success": False, "message": str(e)}
        else:
            # Ciclo: busca el producto en la lista demo
            for i, prod in enumerate(self._demo_data):
                if prod['codigo'] == codigo:     # Condicional: encontró el producto
                    self._demo_data[i].update(datos)
                    return {"success": True, "message": f"Producto {codigo} actualizado (modo demo)"}
            return {"success": False, "message": "Producto no encontrado"}

    def eliminar(self, codigo: str) -> dict:
        """
        Elimina un producto del inventario.
        
        Parámetros:
            codigo (str): Código del producto a eliminar
            
        Retorna:
            dict: Resultado de la operación
        """
        if self.firebase.db:
            try:
                self.firebase.db.collection(self.coleccion).document(codigo).delete()
                return {"success": True, "message": f"Producto {codigo} eliminado"}
            except Exception as e:
                return {"success": False, "message": str(e)}
        else:
            # Ciclo: filtra la lista excluyendo el producto eliminado
            self._demo_data = [p for p in self._demo_data if p['codigo'] != codigo]
            return {"success": True, "message": f"Producto {codigo} eliminado (modo demo)"}

    def registrar_salida(self, codigo: str, cantidad: int) -> dict:
        """
        Registra una salida de producto y actualiza el historial para predicciones.
        
        Parámetros:
            codigo (str): Código del producto
            cantidad (int): Unidades que salen
            
        Retorna:
            dict: Resultado de la operación
        """
        fecha_hoy = datetime.now().strftime("%Y-%m-%d")   # String: fecha actual
        # Diccionario con la salida a registrar
        nueva_salida = {"fecha": fecha_hoy, "cantidad": cantidad}

        if self.firebase.db:
            try:
                doc_ref = self.firebase.db.collection(self.coleccion).document(codigo)
                doc = doc_ref.get()
                if doc.exists:
                    data = doc.to_dict()
                    historial = data.get('salidas_historial', [])
                    historial.append(nueva_salida)
                    nueva_cantidad = max(0, data.get('cantidad', 0) - cantidad)
                    doc_ref.update({
                        'cantidad': nueva_cantidad,
                        'salidas_historial': historial
                    })
                    return {"success": True, "message": "Salida registrada"}
            except Exception as e:
                return {"success": False, "message": str(e)}
        else:
            for prod in self._demo_data:
                if prod['codigo'] == codigo:
                    prod['salidas_historial'].append(nueva_salida)
                    prod['cantidad'] = max(0, prod['cantidad'] - cantidad)
                    return {"success": True, "message": "Salida registrada (modo demo)"}
        return {"success": False, "message": "Producto no encontrado"}


# =============================================================================
# CLASE: PedidosService  (Requisito académico: POO)
# Servicio de gestión de pedidos de exportación
# =============================================================================
class PedidosService:
    """
    Servicio que gestiona la lógica de negocio de pedidos de exportación.
    """

    def __init__(self, firebase_manager: FirebaseManager):
        """Constructor: recibe el gestor de Firebase."""
        self.firebase = firebase_manager
        self.coleccion = "pedidos"          # String: nombre de colección
        self._demo_pedidos = self._cargar_pedidos_demo()

    def _cargar_pedidos_demo(self) -> list:
        """Carga pedidos de ejemplo para modo demo."""
        return [
            {
                "id_pedido": "PED-A1B2C3D4",
                "cliente": "FreshFruits GmbH",
                "pais_destino": "Alemania",
                "fecha_pedido": "2024-01-15",
                "productos": [
                    {"codigo": "BAN-001", "nombre": "Banano Premium", "cantidad": 500},
                    {"codigo": "UCH-004", "nombre": "Uchuva Exportación", "cantidad": 200}
                ],
                "estado": "En Tránsito",
                "observaciones": "Entrega urgente antes del 25/01"
            },
            {
                "id_pedido": "PED-E5F6G7H8",
                "cliente": "Tropical Import Co.",
                "pais_destino": "Estados Unidos",
                "fecha_pedido": "2024-01-16",
                "productos": [
                    {"codigo": "PIT-003", "nombre": "Pitahaya Amarilla", "cantidad": 100},
                    {"codigo": "GUA-005", "nombre": "Guanábana Premium", "cantidad": 50}
                ],
                "estado": "Pendiente",
                "observaciones": ""
            },
            {
                "id_pedido": "PED-I9J0K1L2",
                "cliente": "Exotique SARL",
                "pais_destino": "Francia",
                "fecha_pedido": "2024-01-17",
                "productos": [
                    {"codigo": "MAN-002", "nombre": "Mango Tommy", "cantidad": 300},
                    {"codigo": "MAR-006", "nombre": "Maracuyá Concentrado", "cantidad": 120}
                ],
                "estado": "En Proceso",
                "observaciones": "Certificado fitosanitario pendiente"
            }
        ]

    def obtener_todos(self) -> list:
        """Obtiene todos los pedidos."""
        if self.firebase.db:
            try:
                docs = self.firebase.db.collection(self.coleccion).stream()
                pedidos = []
                for doc in docs:
                    data = doc.to_dict()
                    data['id'] = doc.id
                    pedidos.append(data)
                return pedidos
            except Exception as e:
                print(f"Error obteniendo pedidos: {e}")
                return self._demo_pedidos
        else:
            return self._demo_pedidos

    def crear(self, datos: dict) -> dict:
        """Crea un nuevo pedido de exportación."""
        pedido = PedidoExportacion(
            cliente=datos.get('cliente', ''),
            pais_destino=datos.get('pais_destino', ''),
            fecha_pedido=datos.get('fecha_pedido', ''),
            productos=datos.get('productos', []),
            estado=datos.get('estado', 'Pendiente'),
            observaciones=datos.get('observaciones', '')
        )

        if not pedido.cliente or not pedido.pais_destino:
            return {"success": False, "message": "Cliente y país destino son requeridos"}

        pedido_dict = pedido.to_dict()

        if self.firebase.db:
            try:
                self.firebase.db.collection(self.coleccion).document(
                    pedido.id_pedido
                ).set(pedido_dict)
                return {"success": True, "message": "Pedido creado", "id": pedido.id_pedido}
            except Exception as e:
                return {"success": False, "message": str(e)}
        else:
            self._demo_pedidos.append(pedido_dict)
            return {"success": True, "message": "Pedido creado (modo demo)", "id": pedido.id_pedido}

    def actualizar(self, id_pedido: str, datos: dict) -> dict:
        """Actualiza un pedido existente."""
        if self.firebase.db:
            try:
                self.firebase.db.collection(self.coleccion).document(id_pedido).update(datos)
                return {"success": True, "message": "Pedido actualizado"}
            except Exception as e:
                return {"success": False, "message": str(e)}
        else:
            for i, ped in enumerate(self._demo_pedidos):
                if ped['id_pedido'] == id_pedido:
                    self._demo_pedidos[i].update(datos)
                    return {"success": True, "message": "Pedido actualizado (modo demo)"}
            return {"success": False, "message": "Pedido no encontrado"}

    def eliminar(self, id_pedido: str) -> dict:
        """Elimina un pedido."""
        if self.firebase.db:
            try:
                self.firebase.db.collection(self.coleccion).document(id_pedido).delete()
                return {"success": True, "message": "Pedido eliminado"}
            except Exception as e:
                return {"success": False, "message": str(e)}
        else:
            self._demo_pedidos = [p for p in self._demo_pedidos if p['id_pedido'] != id_pedido]
            return {"success": True, "message": "Pedido eliminado (modo demo)"}


# =============================================================================
# CLASE: ReporteService  (Requisito académico: POO, Librerías Python)
# Servicio de generación de reportes PDF y Excel
# =============================================================================
class ReporteService:
    """
    Servicio para generar reportes en formatos PDF y Excel.
    Utiliza reportlab y openpyxl como librerías externas.
    """

    def __init__(self):
        """Constructor: configura estilos de reportes."""
        self.empresa = "Frunacol Exportaciones S.A."   # String: nombre empresa
        self.styles = getSampleStyleSheet()              # Estilos PDF

    def generar_pdf_inventario(self, productos: list) -> BytesIO:
        """
        Genera reporte PDF del inventario.
        
        Parámetros:
            productos (list): Lista de productos del inventario
            
        Retorna:
            BytesIO: Buffer con el PDF generado
        """
        buffer = BytesIO()   # Buffer en memoria para el PDF
        doc = SimpleDocTemplate(buffer, pagesize=landscape(A4))
        elements = []        # Lista: elementos del documento PDF

        # Título del reporte (Requisito académico: Strings)
        titulo_texto = f"Reporte de Inventario — {self.empresa}"
        titulo = Paragraph(
            f"<b>{titulo_texto}</b>",
            self.styles['Title']
        )
        elements.append(titulo)

        fecha_reporte = Paragraph(
            f"Generado el: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
            self.styles['Normal']
        )
        elements.append(fecha_reporte)
        elements.append(Spacer(1, 20))

        # Encabezados de la tabla (Lista de strings)
        encabezados = [
            "Código", "Producto", "Categoría",
            "Cantidad", "Ubicación", "Fecha Ingreso", "Estado"
        ]

        # Lista para las filas de la tabla
        data_tabla = [encabezados]

        # Ciclo: recorre los productos para construir la tabla
        for prod in productos:
            fila = [
                str(prod.get('codigo', '')),
                str(prod.get('nombre', '')),
                str(prod.get('categoria', '')),
                str(prod.get('cantidad', '')),
                str(prod.get('ubicacion', '')),
                str(prod.get('fecha_ingreso', '')),
                str(prod.get('estado', ''))
            ]
            data_tabla.append(fila)   # Agrega fila a la lista

        # Crea la tabla con estilos
        tabla = Table(data_tabla)
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5276')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#eaf4fb')]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (3, 0), (3, -1), 'CENTER'),
        ]))

        elements.append(tabla)
        doc.build(elements)   # Construye el PDF

        buffer.seek(0)        # Regresa al inicio del buffer
        return buffer

    def generar_excel_inventario(self, productos: list) -> BytesIO:
        """
        Genera reporte Excel del inventario.
        
        Parámetros:
            productos (list): Lista de productos
            
        Retorna:
            BytesIO: Buffer con el Excel generado
        """
        buffer = BytesIO()
        wb = openpyxl.Workbook()         # Crea libro de trabajo
        ws = wb.active                   # Hoja activa
        ws.title = "Inventario Frunacol" # String: nombre de la hoja

        # Estilos para el encabezado
        header_font = Font(bold=True, color="FFFFFF", size=11)
        header_fill = PatternFill(start_color="1A5276", end_color="1A5276", fill_type="solid")
        header_align = Alignment(horizontal="center", vertical="center")

        # Lista de encabezados de columnas
        headers = [
            "Código", "Producto", "Categoría",
            "Cantidad", "Ubicación", "Fecha Ingreso", "Estado"
        ]

        # Ciclo: escribe los encabezados (Requisito académico: Ciclos)
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_align

        # Colores alternados para filas
        color_par = PatternFill(start_color="EAF4FB", end_color="EAF4FB", fill_type="solid")

        # Ciclo: escribe los datos de cada producto
        for row_num, prod in enumerate(productos, 2):
            fila_data = [
                prod.get('codigo', ''),
                prod.get('nombre', ''),
                prod.get('categoria', ''),
                prod.get('cantidad', 0),
                prod.get('ubicacion', ''),
                prod.get('fecha_ingreso', ''),
                prod.get('estado', '')
            ]
            for col_num, valor in enumerate(fila_data, 1):
                cell = ws.cell(row=row_num, column=col_num, value=valor)
                if row_num % 2 == 0:    # Condicional: alterna colores de fila
                    cell.fill = color_par

        # Ajusta el ancho de las columnas automáticamente
        for col in ws.columns:
            max_length = 0
            col_letter = col[0].column_letter
            for cell in col:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            ws.column_dimensions[col_letter].width = min(max_length + 4, 40)

        wb.save(buffer)
        buffer.seek(0)
        return buffer


# =============================================================================
# INICIALIZACIÓN DE SERVICIOS
# =============================================================================
firebase_mgr = FirebaseManager.get_instance()
FIREBASE_CRED = os.path.join(BASE_DIR, os.getenv('FIREBASE_CREDENTIALS', 'firebase-credentials.json'))
firebase_mgr.initialize(FIREBASE_CRED)

inventario_svc = InventarioService(firebase_mgr)
pedidos_svc = PedidosService(firebase_mgr)
reporte_svc = ReporteService()
predictor = SmartPredictionEngine()


# =============================================================================
# RUTAS FLASK — FRONTEND (Requisito académico: Manejo de formularios)
# =============================================================================

@app.route('/')
def index():
    """Ruta principal: redirige al dashboard."""
    return render_template('index.html')


@app.route('/dashboard')
def dashboard():
    """Ruta del dashboard principal."""
    return render_template('index.html', seccion='dashboard')


# =============================================================================
# API REST — INVENTARIO  (Arquitectura Microservicios)
# =============================================================================

@app.route('/api/inventario', methods=['GET'])
def api_obtener_inventario():
    """Endpoint GET: obtiene todos los productos del inventario."""
    productos = inventario_svc.obtener_todos()
    return jsonify({"success": True, "data": productos, "total": len(productos)})


@app.route('/api/inventario', methods=['POST'])
def api_crear_producto():
    """Endpoint POST: crea un nuevo producto."""
    datos = request.get_json()   # Manejo de formularios JSON
    if not datos:
        return jsonify({"success": False, "message": "No se recibieron datos"}), 400
    resultado = inventario_svc.crear(datos)
    status = 201 if resultado['success'] else 400
    return jsonify(resultado), status


@app.route('/api/inventario/<codigo>', methods=['PUT'])
def api_actualizar_producto(codigo):
    """Endpoint PUT: actualiza un producto existente."""
    datos = request.get_json()
    if not datos:
        return jsonify({"success": False, "message": "No se recibieron datos"}), 400
    resultado = inventario_svc.actualizar(codigo, datos)
    return jsonify(resultado)


@app.route('/api/inventario/<codigo>', methods=['DELETE'])
def api_eliminar_producto(codigo):
    """Endpoint DELETE: elimina un producto."""
    resultado = inventario_svc.eliminar(codigo)
    return jsonify(resultado)


@app.route('/api/inventario/<codigo>/salida', methods=['POST'])
def api_registrar_salida(codigo):
    """Endpoint POST: registra una salida de producto."""
    datos = request.get_json()
    cantidad = int(datos.get('cantidad', 0))
    if cantidad <= 0:
        return jsonify({"success": False, "message": "Cantidad debe ser mayor a 0"}), 400
    resultado = inventario_svc.registrar_salida(codigo, cantidad)
    return jsonify(resultado)


# =============================================================================
# API REST — PEDIDOS
# =============================================================================

@app.route('/api/pedidos', methods=['GET'])
def api_obtener_pedidos():
    """Endpoint GET: obtiene todos los pedidos."""
    pedidos = pedidos_svc.obtener_todos()
    return jsonify({"success": True, "data": pedidos, "total": len(pedidos)})


@app.route('/api/pedidos', methods=['POST'])
def api_crear_pedido():
    """Endpoint POST: crea un nuevo pedido."""
    datos = request.get_json()
    if not datos:
        return jsonify({"success": False, "message": "No se recibieron datos"}), 400
    resultado = pedidos_svc.crear(datos)
    status = 201 if resultado['success'] else 400
    return jsonify(resultado), status


@app.route('/api/pedidos/<id_pedido>', methods=['PUT'])
def api_actualizar_pedido(id_pedido):
    """Endpoint PUT: actualiza un pedido."""
    datos = request.get_json()
    resultado = pedidos_svc.actualizar(id_pedido, datos)
    return jsonify(resultado)


@app.route('/api/pedidos/<id_pedido>', methods=['DELETE'])
def api_eliminar_pedido(id_pedido):
    """Endpoint DELETE: elimina un pedido."""
    resultado = pedidos_svc.eliminar(id_pedido)
    return jsonify(resultado)


# =============================================================================
# API REST — SMART PREDICTION
# =============================================================================

@app.route('/api/predicciones', methods=['GET'])
def api_predicciones():
    """
    Endpoint GET: genera predicciones inteligentes de inventario.
    Retorna análisis de todos los productos con alertas y recomendaciones.
    """
    productos_raw = inventario_svc.obtener_todos()
    # Lista de objetos ProductoInventario (Requisito académico: Listas)
    productos = []
    for prod_data in productos_raw:                   # Ciclo de conversión
        prod = ProductoInventario.from_dict(prod_data)
        productos.append(prod)

    reporte = predictor.generar_reporte_predicciones(productos)
    return jsonify({"success": True, "data": reporte})


# =============================================================================
# API REST — DASHBOARD
# =============================================================================

@app.route('/api/dashboard', methods=['GET'])
def api_dashboard():
    """
    Endpoint GET: datos consolidados para el dashboard.
    Calcula métricas generales del sistema.
    """
    productos = inventario_svc.obtener_todos()
    pedidos = pedidos_svc.obtener_todos()

    total_stock = 0       # Variable acumulador
    total_criticos = 0    # Variable acumulador
    alertas = []          # Lista de alertas

    # Ciclo: calcula métricas del inventario
    for prod in productos:
        total_stock += int(prod.get('cantidad', 0))
        estado = prod.get('estado', '')
        if estado in ['Crítico', 'Agotado']:    # Condicional: cuenta críticos
            total_criticos += 1
            # String de alerta con f-string
            alertas.append(f"⚠️ {prod['nombre']}: Stock {estado.lower()} ({prod['cantidad']} unidades)")

    # Cuenta pedidos activos
    pedidos_activos = len([
        p for p in pedidos
        if p.get('estado', '') not in ['Entregado', 'Cancelado']
    ])

    return jsonify({
        "success": True,
        "data": {
            "total_productos": len(productos),
            "total_stock": total_stock,
            "pedidos_activos": pedidos_activos,
            "total_pedidos": len(pedidos),
            "productos_criticos": total_criticos,
            "alertas": alertas[:5],     # Máximo 5 alertas en dashboard
            "total_alertas": len(alertas)
        }
    })


# =============================================================================
# API REST — REPORTES
# =============================================================================

@app.route('/api/reportes/inventario/pdf', methods=['GET'])
def api_reporte_pdf():
    """Endpoint GET: descarga reporte PDF del inventario."""
    productos = inventario_svc.obtener_todos()
    buffer = reporte_svc.generar_pdf_inventario(productos)
    nombre_archivo = f"Inventario_Frunacol_{datetime.now().strftime('%Y%m%d')}.pdf"
    return send_file(
        buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=nombre_archivo
    )


@app.route('/api/reportes/inventario/excel', methods=['GET'])
def api_reporte_excel():
    """Endpoint GET: descarga reporte Excel del inventario."""
    productos = inventario_svc.obtener_todos()
    buffer = reporte_svc.generar_excel_inventario(productos)
    nombre_archivo = f"Inventario_Frunacol_{datetime.now().strftime('%Y%m%d')}.xlsx"
    return send_file(
        buffer,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=nombre_archivo
    )


# =============================================================================
# PUNTO DE ENTRADA
# =============================================================================
if __name__ == '__main__':
    # Ejecuta el servidor Flask en modo desarrollo
    app.run(
        debug=True,          # Modo debug: recarga automática y errores detallados
        host='0.0.0.0',      # Escucha en todas las interfaces de red
        port=5000            # Puerto 5000
    )
