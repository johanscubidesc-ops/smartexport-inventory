# 🌿 SmartExport Inventory
### Sistema de Gestión de Inventario y Pedidos de Exportación
**Frunacol Exportaciones S.A. | Universidad ECCI | 2025–2026**

---

## Descripción

SmartExport Inventory es un microservicio web desarrollado en Python + Flask + Firebase Firestore que permite a Frunacol Exportaciones S.A. gestionar de forma centralizada sus productos de exportación y pedidos hacia mercados internacionales. Incluye el módulo innovador **Smart Prediction Export** que predice fechas de agotamiento y genera recomendaciones automáticas de reposición.

---

## Tecnologías

| Capa       | Tecnología              |
|------------|-------------------------|
| Frontend   | HTML5, CSS3, JavaScript |
| Backend    | Python 3.8+, Flask 3.0  |
| Base datos | Firebase Firestore      |
| Reportes   | ReportLab (PDF), OpenPyXL (Excel) |

---

## Instalación rápida

```bash
# 1. Instalar dependencias
python install.py

# 2. (Opcional) Configurar Firebase
# Copia firebase-credentials.json a la raíz del proyecto
# Ver docs/CONFIGURACION_FIREBASE.md

# 3. Ejecutar
python backend/app.py

# 4. Abrir en el navegador
# http://localhost:5000
```

---

## Módulos del sistema

| Módulo                | Funcionalidad                                      |
|-----------------------|----------------------------------------------------|
| Dashboard             | Métricas generales, alertas, últimos pedidos       |
| Inventario            | CRUD completo de productos                         |
| Pedidos               | CRUD completo de pedidos de exportación            |
| Smart Prediction      | Predicciones de agotamiento y recomendaciones IA   |
| Reportes              | Exportación PDF y Excel                            |

---

## Equipo de desarrollo

- Johan Santiago Cubides Castillo
- Juan David Davila Vargas
- Cesar David Camacho Molina
- Juan David Monroy Perez
- Nicol Dayana Siabato Salinas

---

## Documentación completa

| Documento                            | Descripción                        |
|--------------------------------------|------------------------------------|
| docs/MANUAL_TECNICO.md               | Arquitectura, clases, API, diagramas|
| docs/MANUAL_USUARIO.md               | Guía de uso para el usuario final  |
| docs/CONFIGURACION_FIREBASE.md       | Pasos para conectar Firebase       |
| tests/test_backend.py                | 18 casos de prueba unitarios       |
