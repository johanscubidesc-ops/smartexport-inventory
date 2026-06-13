# Configuración Firebase — SmartExport Inventory
## Frunacol Exportaciones S.A.

---

## PASO 1 — Crear proyecto en Firebase Console

1. Abre el navegador y ve a: https://console.firebase.google.com
2. Inicia sesión con una cuenta de Google.
3. Haz clic en **"Agregar proyecto"**.
4. Nombre del proyecto: `smartexport-frunacol`
5. Desactiva Google Analytics (no es necesario para este proyecto).
6. Haz clic en **"Crear proyecto"** y espera.

---

## PASO 2 — Activar Firestore

1. En el menú lateral izquierdo, haz clic en **"Firestore Database"**.
2. Haz clic en **"Crear base de datos"**.
3. Selecciona **"Comenzar en modo de prueba"** (válido 30 días para desarrollo).
4. Elige la ubicación: `us-central1` (o `southamerica-east1` para menor latencia desde Colombia).
5. Haz clic en **"Listo"**.

---

## PASO 3 — Obtener credenciales de servicio

1. En Firebase Console, haz clic en el ícono ⚙️ (engranaje) → **"Configuración del proyecto"**.
2. Ve a la pestaña **"Cuentas de servicio"**.
3. Haz clic en **"Generar nueva clave privada"**.
4. Confirma haciendo clic en **"Generar clave"**.
5. Se descarga un archivo `.json`. **Guárdalo en un lugar seguro.**
6. Copia ese archivo a la carpeta del proyecto con el nombre:
   ```
   smartexport/firebase-credentials.json
   ```

> ⚠️ IMPORTANTE: Nunca subas este archivo a GitHub ni lo compartas.
> Agrega `firebase-credentials.json` a tu `.gitignore`.

---

## PASO 4 — Configurar reglas de Firestore

1. En Firebase Console, ve a **Firestore Database → Reglas**.
2. Reemplaza las reglas existentes con:

```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // Permite lectura y escritura desde el servidor (admin SDK)
    // En producción, configurar autenticación
    match /{document=**} {
      allow read, write: if true;
    }
  }
}
```

3. Haz clic en **"Publicar"**.

---

## PASO 5 — Crear colecciones iniciales (opcional)

Puedes crear datos de prueba directamente desde la consola:

### Colección `inventario`
1. En Firestore, haz clic en **"+ Iniciar colección"**.
2. ID de colección: `inventario`
3. ID del documento: `BAN-001`
4. Agrega los campos:

| Campo            | Tipo   | Valor                  |
|------------------|--------|------------------------|
| codigo           | string | BAN-001                |
| nombre           | string | Banano Premium         |
| categoria        | string | Frutas Tropicales      |
| cantidad         | number | 250                    |
| ubicacion        | string | Bodega A - Estante 1   |
| fecha_ingreso    | string | 2024-01-10             |
| estado           | string | Activo                 |
| salidas_historial| array  | (vacío por ahora)      |

### Colección `pedidos`
1. Haz clic en **"+ Iniciar colección"**.
2. ID de colección: `pedidos`
3. Agrega un documento de prueba con ID: `PED-TEST001`

---

## PASO 6 — Verificar la conexión

1. Con el archivo `firebase-credentials.json` en la carpeta del proyecto.
2. Ejecuta el servidor:
   ```bash
   python backend/app.py
   ```
3. Si la conexión fue exitosa, verás en la consola:
   ```
   ✅ Firebase conectado correctamente
   ```
4. Si hay error, verás:
   ```
   ⚠️  Firebase no disponible: [mensaje de error]
   🔄 Iniciando en MODO DEMO con datos de ejemplo
   ```

---

## MODO DEMO (sin Firebase)

El sistema funciona completamente sin Firebase en modo demo:
- Los datos se almacenan en memoria RAM del servidor.
- Los datos se pierden al reiniciar el servidor.
- Incluye 6 productos y 3 pedidos de ejemplo precargados.
- Ideal para demostraciones académicas y pruebas.

Para activar el modo demo, simplemente ejecuta el servidor sin configurar Firebase.

---

## Estructura del archivo firebase-credentials.json

```json
{
  "type": "service_account",
  "project_id": "smartexport-frunacol",
  "private_key_id": "abc123...",
  "private_key": "-----BEGIN RSA PRIVATE KEY-----\n...\n-----END RSA PRIVATE KEY-----\n",
  "client_email": "firebase-adminsdk-xxxxx@smartexport-frunacol.iam.gserviceaccount.com",
  "client_id": "123456789",
  "auth_uri": "https://accounts.google.com/o/oauth2/auth",
  "token_uri": "https://oauth2.googleapis.com/token",
  "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
  "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/..."
}
```

---

## Variables de entorno (.env)

```env
SECRET_KEY=smartexport-frunacol-2024-secretkey
FIREBASE_CREDENTIALS=firebase-credentials.json
FLASK_ENV=development
FLASK_DEBUG=True
```
