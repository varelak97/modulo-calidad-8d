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
      asunto = f"Aprobación de {datos['etapa']}"
      mensaje = "<b>APROBADA</b>"
    elif datos['tipo'] == "Rechazo":
      asunto = f"Rechazo de {datos['etapa']}"
      mensaje = f"<b>RECHAZADA</b>. <p><b>Motivo del rechazo:</b> <p>{datos['detalles']}"
    elif datos['tipo'] == "Validación":
      asunto = f"Envío a validación de {datos['etapa']}"
      mensaje = "<b>ENVIADA A VALIDACIÓN</b>"
    anvil.google.mail.send(
      to = datos['destinatarios'],
      cc = datos['cc'],
      subject = f"Reporte 8D {datos['folio']}: " + asunto + ".",
      html = f"La <b>{datos['etapa']}</b> del <b>reporte 8D</b> con folio <b>{datos['folio']}</b> ha sido " + mensaje + ".<p><p><b>SISTEMA ERP | ENSEL TECHNOLOGIES.</b>"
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