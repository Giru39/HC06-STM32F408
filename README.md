# Lambda de Alerta de Temperatura

Esta función Lambda de AWS procesa datos de temperatura y envía alertas por email cuando la temperatura actual alcanza o supera la temperatura configurada.

## 📋 Parámetros de Entrada

La función espera recibir los siguientes parámetros en el evento (event):

```json
{
  "nombre_usuario": "Marcos",
  "alarma_activada": "si",
  "id_central": "AA001",
  "id_transmisor": "AA0011",
  "email": "usuario@ejemplo.com",
  "temp_set": 25.0,
  "temp_actual": 27.5
}
```

### Descripción de Parámetros

- **nombre_usuario** (string): Nombre del usuario que recibirá la alerta
- **alarma_activada** (string): "si" o "no" para activar/desactivar las alertas
- **id_central** (string): Identificador de la central (ej: "AA001")
- **id_transmisor** (string): Identificador del transmisor (ej: "AA0011")
- **email** (string): Dirección de correo electrónico para recibir alertas
- **temp_set** (float): Temperatura seteada en grados Celsius
- **temp_actual** (float): Temperatura actual en grados Celsius

## 🔧 Configuración en AWS

### 1. Variables de Entorno

Configura las siguientes variables de entorno en tu función Lambda:

- **SENDER_EMAIL**: Email verificado en AWS SES que enviará las notificaciones (ej: `noreply@tudominio.com`)
- **AWS_REGION**: Región de AWS donde está configurado SES (ej: `us-east-1`)

### 2. Permisos IAM

La función Lambda necesita los siguientes permisos en su rol de ejecución:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ses:SendEmail",
        "ses:SendRawEmail"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "arn:aws:logs:*:*:*"
    }
  ]
}
```

### 3. Configuración de AWS SES

1. **Verificar el email del remitente:**
   - Ve a la consola de AWS SES
   - En "Verified identities", verifica el email que usarás como remitente
   - Si estás en el sandbox de SES, también debes verificar los emails de destino

2. **Salir del Sandbox (Producción):**
   - Para enviar emails a cualquier dirección, solicita salir del sandbox de SES
   - Ve a "Account dashboard" > "Request production access"

### 4. Configuración de la Lambda

- **Runtime**: Python 3.9 o superior
- **Handler**: `lambda_function.lambda_handler`
- **Timeout**: 30 segundos (recomendado)
- **Memory**: 128 MB (suficiente para esta función)

## 📦 Despliegue

### Opción 1: Despliegue Manual

1. Crea un archivo ZIP con el código:
```bash
zip lambda_function.zip lambda_function.py
```

2. Sube el ZIP a tu función Lambda en la consola de AWS

### Opción 2: Con Dependencias

Si necesitas incluir dependencias adicionales:

```bash
pip install -r requirements.txt -t .
zip -r lambda_function.zip .
```

### Opción 3: AWS CLI

```bash
aws lambda create-function \
  --function-name temperatura-alerta \
  --runtime python3.9 \
  --role arn:aws:iam::TU_CUENTA:role/lambda-ses-role \
  --handler lambda_function.lambda_handler \
  --zip-file fileb://lambda_function.zip \
  --environment Variables="{SENDER_EMAIL=noreply@tudominio.com,AWS_REGION=us-east-1}"
```

## 🧪 Pruebas

### Evento de Prueba 1: Alerta Activada (Temperatura Alcanzada)

```json
{
  "nombre_usuario": "Marcos",
  "alarma_activada": "si",
  "id_central": "AA001",
  "id_transmisor": "AA0011",
  "email": "marcos@ejemplo.com",
  "temp_set": 25.0,
  "temp_actual": 27.5
}
```

**Resultado esperado**: Email enviado con alerta de temperatura

### Evento de Prueba 2: Temperatura No Alcanzada

```json
{
  "nombre_usuario": "Marcos",
  "alarma_activada": "si",
  "id_central": "AA001",
  "id_transmisor": "AA0011",
  "email": "marcos@ejemplo.com",
  "temp_set": 30.0,
  "temp_actual": 25.0
}
```

**Resultado esperado**: No se envía email, temperatura aún no alcanza el valor seteado

### Evento de Prueba 3: Alarma Desactivada

```json
{
  "nombre_usuario": "Marcos",
  "alarma_activada": "no",
  "id_central": "AA001",
  "id_transmisor": "AA0011",
  "email": "marcos@ejemplo.com",
  "temp_set": 25.0,
  "temp_actual": 27.5
}
```

**Resultado esperado**: No se envía email, alarma desactivada

## 📊 Respuestas de la API

### Éxito (200)

```json
{
  "mensaje": "Alerta de temperatura enviada exitosamente",
  "email_enviado_a": "marcos@ejemplo.com",
  "datos": {
    "nombre_usuario": "Marcos",
    "id_central": "AA001",
    "id_transmisor": "AA0011",
    "temp_set": 25.0,
    "temp_actual": 27.5,
    "message_id": "0100018c..."
  }
}
```

### Error de Validación (400)

```json
{
  "error": "Faltan parámetros requeridos",
  "parametros_requeridos": [
    "nombre_usuario",
    "alarma_activada",
    "id_central",
    "id_transmisor",
    "email",
    "temp_set",
    "temp_actual"
  ]
}
```

### Error del Servidor (500)

```json
{
  "error": "Error al enviar el email",
  "detalle": "Email address is not verified..."
}
```

## 🔗 Integración con API Gateway

Si deseas exponer esta Lambda a través de HTTP:

1. Crea un API Gateway REST o HTTP API
2. Crea un recurso y método POST
3. Integra con tu función Lambda
4. El body de la petición debe contener los parámetros en formato JSON

Ejemplo de petición con curl:

```bash
curl -X POST https://tu-api.execute-api.us-east-1.amazonaws.com/prod/temperatura \
  -H "Content-Type: application/json" \
  -d '{
    "nombre_usuario": "Marcos",
    "alarma_activada": "si",
    "id_central": "AA001",
    "id_transmisor": "AA0011",
    "email": "marcos@ejemplo.com",
    "temp_set": 25.0,
    "temp_actual": 27.5
  }'
```

## 📧 Formato del Email

El email enviado incluye:

- **Asunto**: ⚠️ Alerta de Temperatura - {id_central}/{id_transmisor}
- **Formato HTML**: Email con diseño profesional y responsive
- **Formato Texto**: Versión en texto plano como fallback
- **Información incluida**:
  - Temperatura actual (destacada)
  - Temperatura seteada
  - ID Central e ID Transmisor
  - Fecha y hora de la alerta
  - Mensaje personalizado con el nombre del usuario

## 🔍 Monitoreo y Logs

Los logs de la función se almacenan en CloudWatch Logs. Puedes monitorear:

- Invocaciones exitosas
- Errores de validación
- Errores al enviar emails
- Detalles de cada ejecución

## 🛠️ Solución de Problemas

### Email no se envía

1. Verifica que el email del remitente esté verificado en SES
2. Si estás en sandbox, verifica también el email de destino
3. Revisa los permisos IAM del rol de Lambda
4. Consulta los logs en CloudWatch para ver el error específico

### Error de permisos

Asegúrate de que el rol de ejecución de Lambda tenga los permisos de SES necesarios

### Timeout

Si la función expira, aumenta el timeout en la configuración de Lambda

## 📝 Notas Adicionales

- La función compara si `temp_actual >= temp_set` para enviar la alerta
- Solo se envían emails si `alarma_activada` es "si", "sí", "yes", "s" o "y"
- Los valores de temperatura se convierten automáticamente a float
- El email incluye formato HTML responsive para mejor visualización en dispositivos móviles

## 🔐 Seguridad

- Nunca expongas credenciales en el código
- Usa variables de entorno para configuración sensible
- Implementa rate limiting si expones la función vía API Gateway
- Considera usar AWS Secrets Manager para credenciales adicionales
- Valida y sanitiza todos los inputs para prevenir inyecciones

## 📄 Licencia

Este código es de ejemplo y puede ser modificado según tus necesidades.
