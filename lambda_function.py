import json
import boto3
from botocore.exceptions import ClientError
import os
from datetime import datetime

# Cliente de AWS SES para envío de emails
ses_client = boto3.client('ses', region_name=os.environ.get('AWS_REGION', 'us-east-1'))

def lambda_handler(event, context):
    """
    Función Lambda que procesa datos de temperatura y envía alertas por email.
    
    Parámetros esperados en event:
    - nombre_usuario: str (ejemplo: "Marcos")
    - alarma_activada: str (ejemplo: "si" o "no")
    - id_central: str (ejemplo: "AA001")
    - id_transmisor: str (ejemplo: "AA0011")
    - email: str (dirección de correo electrónico)
    - temp_set: float (temperatura seteada en grados Celsius)
    - temp_actual: float (temperatura actual en grados Celsius)
    """
    
    try:
        # Parsear el body si viene como string JSON
        if isinstance(event.get('body'), str):
            body = json.loads(event['body'])
        else:
            body = event
        
        # Extraer y validar parámetros
        nombre_usuario = body.get('nombre_usuario')
        alarma_activada = body.get('alarma_activada', '').lower()
        id_central = body.get('id_central')
        id_transmisor = body.get('id_transmisor')
        email = body.get('email')
        temp_set = body.get('temp_set')
        temp_actual = body.get('temp_actual')
        
        # Validar que todos los parámetros requeridos estén presentes
        if not all([nombre_usuario, alarma_activada, id_central, id_transmisor, email, 
                    temp_set is not None, temp_actual is not None]):
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'error': 'Faltan parámetros requeridos',
                    'parametros_requeridos': [
                        'nombre_usuario', 'alarma_activada', 'id_central', 
                        'id_transmisor', 'email', 'temp_set', 'temp_actual'
                    ]
                })
            }
        
        # Convertir temperaturas a float
        try:
            temp_set = float(temp_set)
            temp_actual = float(temp_actual)
        except ValueError:
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'error': 'Los valores de temperatura deben ser numéricos'
                })
            }
        
        # Verificar si la alarma está activada
        if alarma_activada not in ['si', 'sí', 'yes', 's', 'y']:
            return {
                'statusCode': 200,
                'body': json.dumps({
                    'mensaje': 'Alarma no activada. No se envió notificación.',
                    'datos_recibidos': {
                        'nombre_usuario': nombre_usuario,
                        'id_central': id_central,
                        'id_transmisor': id_transmisor,
                        'temp_set': temp_set,
                        'temp_actual': temp_actual
                    }
                })
            }
        
        # Verificar si se alcanzó la temperatura seteada
        if temp_actual >= temp_set:
            # Enviar email de alerta
            resultado_email = enviar_email_alerta(
                email=email,
                nombre_usuario=nombre_usuario,
                id_central=id_central,
                id_transmisor=id_transmisor,
                temp_set=temp_set,
                temp_actual=temp_actual
            )
            
            if resultado_email['success']:
                return {
                    'statusCode': 200,
                    'body': json.dumps({
                        'mensaje': 'Alerta de temperatura enviada exitosamente',
                        'email_enviado_a': email,
                        'datos': {
                            'nombre_usuario': nombre_usuario,
                            'id_central': id_central,
                            'id_transmisor': id_transmisor,
                            'temp_set': temp_set,
                            'temp_actual': temp_actual,
                            'message_id': resultado_email.get('message_id')
                        }
                    })
                }
            else:
                return {
                    'statusCode': 500,
                    'body': json.dumps({
                        'error': 'Error al enviar el email',
                        'detalle': resultado_email.get('error')
                    })
                }
        else:
            return {
                'statusCode': 200,
                'body': json.dumps({
                    'mensaje': 'Temperatura aún no alcanza el valor seteado',
                    'datos': {
                        'nombre_usuario': nombre_usuario,
                        'id_central': id_central,
                        'id_transmisor': id_transmisor,
                        'temp_set': temp_set,
                        'temp_actual': temp_actual,
                        'diferencia': temp_set - temp_actual
                    }
                })
            }
    
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': 'Error interno del servidor',
                'detalle': str(e)
            })
        }


def enviar_email_alerta(email, nombre_usuario, id_central, id_transmisor, temp_set, temp_actual):
    """
    Envía un email de alerta usando AWS SES.
    
    Returns:
        dict: {'success': bool, 'message_id': str (opcional), 'error': str (opcional)}
    """
    
    # Email del remitente (debe estar verificado en AWS SES)
    sender_email = os.environ.get('SENDER_EMAIL', 'noreply@tudominio.com')
    
    # Asunto del email
    subject = f"⚠️ Alerta de Temperatura - {id_central}/{id_transmisor}"
    
    # Cuerpo del email en HTML
    html_body = f"""
    <html>
    <head>
        <style>
            body {{
                font-family: Arial, sans-serif;
                line-height: 1.6;
                color: #333;
            }}
            .container {{
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f9f9f9;
                border-radius: 10px;
            }}
            .header {{
                background-color: #ff6b6b;
                color: white;
                padding: 20px;
                border-radius: 10px 10px 0 0;
                text-align: center;
            }}
            .content {{
                background-color: white;
                padding: 20px;
                border-radius: 0 0 10px 10px;
            }}
            .info-row {{
                padding: 10px;
                border-bottom: 1px solid #eee;
            }}
            .label {{
                font-weight: bold;
                color: #555;
            }}
            .value {{
                color: #333;
            }}
            .temperature {{
                font-size: 24px;
                font-weight: bold;
                color: #ff6b6b;
                text-align: center;
                padding: 20px;
                background-color: #fff5f5;
                border-radius: 5px;
                margin: 20px 0;
            }}
            .footer {{
                text-align: center;
                color: #888;
                font-size: 12px;
                margin-top: 20px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>⚠️ Alerta de Temperatura</h1>
            </div>
            <div class="content">
                <p>Hola <strong>{nombre_usuario}</strong>,</p>
                <p>Se ha detectado que la temperatura actual ha alcanzado o superado el valor configurado.</p>
                
                <div class="temperature">
                    🌡️ Temperatura Actual: {temp_actual}°C
                </div>
                
                <div class="info-row">
                    <span class="label">Temperatura Seteada:</span>
                    <span class="value">{temp_set}°C</span>
                </div>
                <div class="info-row">
                    <span class="label">ID Central:</span>
                    <span class="value">{id_central}</span>
                </div>
                <div class="info-row">
                    <span class="label">ID Transmisor:</span>
                    <span class="value">{id_transmisor}</span>
                </div>
                <div class="info-row">
                    <span class="label">Fecha y Hora:</span>
                    <span class="value">{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</span>
                </div>
                
                <p style="margin-top: 20px;">Por favor, revisa el sistema y toma las acciones necesarias.</p>
            </div>
            <div class="footer">
                <p>Este es un mensaje automático del sistema de monitoreo de temperatura.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Cuerpo del email en texto plano (fallback)
    text_body = f"""
    ALERTA DE TEMPERATURA
    
    Hola {nombre_usuario},
    
    Se ha detectado que la temperatura actual ha alcanzado o superado el valor configurado.
    
    Temperatura Actual: {temp_actual}°C
    Temperatura Seteada: {temp_set}°C
    ID Central: {id_central}
    ID Transmisor: {id_transmisor}
    Fecha y Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
    
    Por favor, revisa el sistema y toma las acciones necesarias.
    
    ---
    Este es un mensaje automático del sistema de monitoreo de temperatura.
    """
    
    try:
        # Enviar email usando AWS SES
        response = ses_client.send_email(
            Source=sender_email,
            Destination={
                'ToAddresses': [email]
            },
            Message={
                'Subject': {
                    'Data': subject,
                    'Charset': 'UTF-8'
                },
                'Body': {
                    'Text': {
                        'Data': text_body,
                        'Charset': 'UTF-8'
                    },
                    'Html': {
                        'Data': html_body,
                        'Charset': 'UTF-8'
                    }
                }
            }
        )
        
        return {
            'success': True,
            'message_id': response['MessageId']
        }
    
    except ClientError as e:
        return {
            'success': False,
            'error': f"Error de AWS SES: {e.response['Error']['Message']}"
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }
