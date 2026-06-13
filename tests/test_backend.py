# =============================================================================
# SmartExport Inventory — tests/test_backend.py
# Casos de prueba unitarios para validar la lógica de negocio
# =============================================================================

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

# Importamos las clases a probar
from app import (
    ProductoInventario,
    PedidoExportacion,
    SmartPredictionEngine,
    ReporteService
)

# =============================================================================
# CASOS DE PRUEBA: ProductoInventario
# =============================================================================

def test_producto_creacion_basica():
    """CP-001: Verifica que un producto se crea con los datos correctos."""
    prod = ProductoInventario(
        codigo="BAN-001",
        nombre="Banano Premium",
        categoria="Frutas Tropicales",
        cantidad=250,
        ubicacion="Bodega A"
    )
    assert prod.codigo == "BAN-001"
    assert prod.nombre == "Banano Premium"
    assert prod.cantidad == 250
    print("✅ CP-001: Creación básica de producto — PASÓ")


def test_producto_codigo_mayusculas():
    """CP-002: Verifica que el código se convierte automáticamente a mayúsculas."""
    prod = ProductoInventario(
        codigo="ban-001", nombre="Banano", categoria="Frutas Tropicales",
        cantidad=100, ubicacion="Bodega A"
    )
    assert prod.codigo == "BAN-001", f"Esperado BAN-001, obtuvo {prod.codigo}"
    print("✅ CP-002: Código convertido a mayúsculas — PASÓ")


def test_producto_promedio_sin_historial():
    """CP-003: Producto sin historial retorna promedio 0."""
    prod = ProductoInventario(
        codigo="TEST-001", nombre="Producto Test", categoria="Frutas Tropicales",
        cantidad=100, ubicacion="Bodega A"
    )
    promedio = prod.calcular_promedio_salida_diaria()
    assert promedio == 0.0
    print("✅ CP-003: Promedio sin historial = 0 — PASÓ")


def test_producto_promedio_con_historial():
    """CP-004: Producto con historial calcula promedio correctamente."""
    prod = ProductoInventario(
        codigo="BAN-001", nombre="Banano Premium", categoria="Frutas Tropicales",
        cantidad=250, ubicacion="Bodega A",
        salidas_historial=[
            {"fecha": "2024-01-15", "cantidad": 20},
            {"fecha": "2024-01-16", "cantidad": 20},
            {"fecha": "2024-01-17", "cantidad": 20},
        ]
    )
    promedio = prod.calcular_promedio_salida_diaria()
    # 60 salidas / 30 días = 2.0
    assert promedio == 2.0, f"Esperado 2.0, obtuvo {promedio}"
    print("✅ CP-004: Cálculo de promedio con historial — PASÓ")


def test_producto_dias_agotamiento():
    """CP-005: Calcula correctamente los días hasta agotamiento."""
    prod = ProductoInventario(
        codigo="BAN-001", nombre="Banano Premium", categoria="Frutas Tropicales",
        cantidad=60, ubicacion="Bodega A",
        salidas_historial=[
            {"fecha": "2024-01-15", "cantidad": 60},  # 60/30 = 2/día => 60/2 = 30 días
        ]
    )
    dias = prod.calcular_dias_agotamiento()
    assert dias == 30, f"Esperado 30 días, obtuvo {dias}"
    print("✅ CP-005: Cálculo de días hasta agotamiento — PASÓ")


def test_producto_estado_critico_bajo_stock():
    """CP-006: Producto con menos de 50 unidades debe ser Crítico."""
    prod = ProductoInventario(
        codigo="GUA-005", nombre="Guanábana", categoria="Frutas Tropicales",
        cantidad=30, ubicacion="Cámara Fría"
    )
    estado = prod.determinar_estado_critico()
    assert estado == "Crítico", f"Esperado Crítico, obtuvo {estado}"
    print("✅ CP-006: Estado crítico por bajo stock — PASÓ")


def test_producto_estado_agotado():
    """CP-007: Producto con 0 unidades debe ser Agotado."""
    prod = ProductoInventario(
        codigo="AGO-001", nombre="Producto Agotado", categoria="Frutas Tropicales",
        cantidad=0, ubicacion="Bodega A"
    )
    estado = prod.determinar_estado_critico()
    assert estado == "Agotado", f"Esperado Agotado, obtuvo {estado}"
    print("✅ CP-007: Estado agotado — PASÓ")


def test_producto_to_dict():
    """CP-008: El método to_dict retorna un diccionario con todos los campos."""
    prod = ProductoInventario(
        codigo="UCH-004", nombre="Uchuva", categoria="Frutas Cítricas",
        cantidad=420, ubicacion="Bodega B"
    )
    d = prod.to_dict()
    campos_requeridos = ['codigo', 'nombre', 'categoria', 'cantidad', 'ubicacion', 'estado']
    for campo in campos_requeridos:
        assert campo in d, f"Campo '{campo}' no encontrado en to_dict()"
    print("✅ CP-008: to_dict contiene todos los campos — PASÓ")


def test_producto_from_dict():
    """CP-009: El método from_dict crea correctamente desde un diccionario."""
    data = {
        "codigo": "PIT-003", "nombre": "Pitahaya", "categoria": "Frutas Tropicales",
        "cantidad": 100, "ubicacion": "Cámara Fría", "estado": "Activo",
        "fecha_ingreso": "2024-01-01", "salidas_historial": []
    }
    prod = ProductoInventario.from_dict(data)
    assert prod.codigo == "PIT-003"
    assert prod.cantidad == 100
    print("✅ CP-009: from_dict crea producto correctamente — PASÓ")


# =============================================================================
# CASOS DE PRUEBA: PedidoExportacion
# =============================================================================

def test_pedido_id_auto_generado():
    """CP-010: El ID del pedido se genera automáticamente si no se provee."""
    pedido = PedidoExportacion(cliente="Cliente Test", pais_destino="Alemania")
    assert pedido.id_pedido.startswith("PED-")
    print("✅ CP-010: ID de pedido auto-generado — PASÓ")


def test_pedido_total_unidades():
    """CP-011: Calcula correctamente el total de unidades de un pedido."""
    pedido = PedidoExportacion(
        cliente="FreshFruits GmbH",
        pais_destino="Alemania",
        productos=[
            {"codigo": "BAN-001", "nombre": "Banano", "cantidad": 500},
            {"codigo": "UCH-004", "nombre": "Uchuva", "cantidad": 200}
        ]
    )
    total = pedido.calcular_total_unidades()
    assert total == 700, f"Esperado 700, obtuvo {total}"
    print("✅ CP-011: Total de unidades en pedido — PASÓ")


def test_pedido_estado_default():
    """CP-012: El estado por defecto de un pedido es 'Pendiente'."""
    pedido = PedidoExportacion(cliente="Test", pais_destino="Francia")
    assert pedido.estado == "Pendiente"
    print("✅ CP-012: Estado por defecto del pedido — PASÓ")


# =============================================================================
# CASOS DE PRUEBA: SmartPredictionEngine
# =============================================================================

def test_prediccion_nivel_alerta_critico():
    """CP-013: Producto con 5 días o menos debe tener nivel 'critical'."""
    engine = SmartPredictionEngine()
    nivel = engine._calcular_nivel_alerta(5)
    assert nivel == "critical", f"Esperado critical, obtuvo {nivel}"
    print("✅ CP-013: Nivel de alerta crítico para 5 días — PASÓ")


def test_prediccion_nivel_alerta_warning():
    """CP-014: Producto con 10 días debe tener nivel 'warning'."""
    engine = SmartPredictionEngine()
    nivel = engine._calcular_nivel_alerta(10)
    assert nivel == "warning", f"Esperado warning, obtuvo {nivel}"
    print("✅ CP-014: Nivel de alerta warning para 10 días — PASÓ")


def test_prediccion_nivel_alerta_ok():
    """CP-015: Producto con 30 días debe tener nivel 'ok'."""
    engine = SmartPredictionEngine()
    nivel = engine._calcular_nivel_alerta(30)
    assert nivel == "ok", f"Esperado ok, obtuvo {nivel}"
    print("✅ CP-015: Nivel de alerta ok para 30 días — PASÓ")


def test_prediccion_nivel_alerta_unknown():
    """CP-016: Sin historial (-1) el nivel es 'unknown'."""
    engine = SmartPredictionEngine()
    nivel = engine._calcular_nivel_alerta(-1)
    assert nivel == "unknown"
    print("✅ CP-016: Nivel unknown sin historial — PASÓ")


def test_prediccion_analisis_producto_completo():
    """CP-017: El análisis completo retorna todos los campos esperados."""
    engine = SmartPredictionEngine()
    prod = ProductoInventario(
        codigo="BAN-001", nombre="Banano Premium", categoria="Frutas Tropicales",
        cantidad=250, ubicacion="Bodega A",
        salidas_historial=[
            {"fecha": "2024-01-15", "cantidad": 20},
            {"fecha": "2024-01-16", "cantidad": 20},
            {"fecha": "2024-01-17", "cantidad": 20},
        ]
    )
    analisis = engine.analizar_producto(prod)
    campos = ['codigo', 'nombre', 'stock_actual', 'promedio_diario',
              'dias_agotamiento', 'fecha_agotamiento', 'prediccion',
              'recomendacion', 'nivel_alerta']
    for campo in campos:
        assert campo in analisis, f"Campo '{campo}' faltante en análisis"
    print("✅ CP-017: Análisis completo de producto — PASÓ")


def test_prediccion_reporte_multiple_productos():
    """CP-018: El reporte genera análisis para todos los productos de la lista."""
    engine = SmartPredictionEngine()
    productos = [
        ProductoInventario("P-001", "Producto 1", "Cat A", 100, "Bodega A"),
        ProductoInventario("P-002", "Producto 2", "Cat B", 50,  "Bodega B"),
        ProductoInventario("P-003", "Producto 3", "Cat A", 10,  "Bodega A"),
    ]
    reporte = engine.generar_reporte_predicciones(productos)
    assert reporte['total_analizado'] == 3
    assert len(reporte['predicciones']) == 3
    print("✅ CP-018: Reporte múltiples productos — PASÓ")


# =============================================================================
# EJECUTOR DE PRUEBAS
# =============================================================================
def ejecutar_todas_las_pruebas():
    """Ejecuta todos los casos de prueba y muestra el resumen."""
    print("""
╔══════════════════════════════════════════════════════════╗
║     SmartExport Inventory — Suite de Pruebas Unitarias  ║
╚══════════════════════════════════════════════════════════╝
    """)

    # Lista de todas las funciones de prueba (Requisito académico: Listas)
    pruebas = [
        test_producto_creacion_basica,
        test_producto_codigo_mayusculas,
        test_producto_promedio_sin_historial,
        test_producto_promedio_con_historial,
        test_producto_dias_agotamiento,
        test_producto_estado_critico_bajo_stock,
        test_producto_estado_agotado,
        test_producto_to_dict,
        test_producto_from_dict,
        test_pedido_id_auto_generado,
        test_pedido_total_unidades,
        test_pedido_estado_default,
        test_prediccion_nivel_alerta_critico,
        test_prediccion_nivel_alerta_warning,
        test_prediccion_nivel_alerta_ok,
        test_prediccion_nivel_alerta_unknown,
        test_prediccion_analisis_producto_completo,
        test_prediccion_reporte_multiple_productos,
    ]

    pasadas = 0    # Variable: contador de pruebas pasadas
    falladas = 0   # Variable: contador de pruebas falladas
    errores_lista = []  # Lista: errores encontrados

    # Ciclo: ejecuta cada prueba (Requisito académico: Ciclos)
    for prueba in pruebas:
        try:
            prueba()
            pasadas += 1
        except AssertionError as e:
            print(f"❌ {prueba.__name__}: FALLÓ — {e}")
            falladas += 1
            errores_lista.append(str(e))
        except Exception as e:
            print(f"💥 {prueba.__name__}: ERROR INESPERADO — {e}")
            falladas += 1

    # Resumen final
    total = pasadas + falladas
    print(f"""
╔══════════════════════════════════════════════════════════╗
║  RESUMEN: {pasadas}/{total} pruebas pasadas                              ║
║  ✅ Pasadas:  {pasadas}   ❌ Falladas: {falladas}                              ║
╚══════════════════════════════════════════════════════════╝
    """)

    # Condicional: si hay fallos, los muestra
    if falladas > 0:
        print("Errores encontrados:")
        for err in errores_lista:
            print(f"  → {err}")

    return falladas == 0   # Retorna True si todas pasaron


if __name__ == '__main__':
    exito = ejecutar_todas_las_pruebas()
    sys.exit(0 if exito else 1)
