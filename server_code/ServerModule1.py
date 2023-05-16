import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
import json
import requests

@anvil.server.callable
def enviar_notificacion_8d(datos):
  try:
    if datos['tipo'] == "Aprobación":
      asunto = f"Reporte 8D {datos['folio']}: Aprobación de {datos['etapa']}"
      mensaje = f"La <b>{datos['etapa']} del reporte 8D {datos['folio']} ha sido APROBADA</b> por el(la) jefe de calidad."
    elif datos['tipo'] == "Rechazo":
      asunto = f"Reporte 8D {datos['folio']}: Rechazo de {datos['etapa']}"
      mensaje = f"La <b>{datos['etapa']} del reporte 8D {datos['folio']} ha sido RECHAZADA</b> por el(la) jefe de calidad. <p><b>Motivo del rechazo:</b> <p>{datos['detalles']}"
    elif datos['tipo'] == "Validación":
      asunto = f"Solicitud de validación: Reporte 8D {datos['folio']} {datos['etapa']}"
      mensaje = f"La <b> {datos['etapa']} de reporte 8D</b> correspondiente a la alerta de calidad con folio <b>{datos['folio']}</b> ha sido enviada a validación. <p>Ingresa al portal de Ensel para hacer la revisión correspondiente."
    anvil.google.mail.send(
      to = datos['destinatarios'],
      cc = datos['cc'],
      subject = asunto,
      html = mensaje + "<p><p><b>Sistema ERP Ensel Technologies.</b>"
    )
  except Exception as ex:
    return [False, str(type(ex)), str(ex)]
  else:
    return [True]

@anvil.server.callable
def generacion_reporte_8D(diccionario):
  try:
    #respuesta = json.loads(requests.post("https://script.google.com/macros/s/AKfycbzdKSB25oeM9lXF_h6byV4I7ESSUyfPerx3E8Py28OIEYPV-_sTUEYwpEmNaOGoKVaY-A/exec", data=diccionario).text)
    #https://script.google.com/macros/s/AKfycbzy1DgQwV8LkMA3dBziuZvYOg16oOq6JXimffqUJ0PaGpC_bvIr1cB_74TStNslnKlUxQ/exec
    respuesta = json.loads(requests.post("https://script.google.com/macros/s/AKfycbxUJ2Tu8vEBrbo-sgmqIwF2kZdxJE-VkwvMGwA_9hah5wEzOM0T6-QAxa_4jqdCxvWaiA/exec", data=diccionario).text)
    
    if str(respuesta['status']).upper() == "OK":
      return [True, respuesta['id_pdf']]
  except Exception as ex:
    return [False, str(type(ex)), str(ex)]