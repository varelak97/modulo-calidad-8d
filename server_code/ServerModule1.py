import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
import anvil.google.mail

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
      asunto = f"Solicitud de validación Reporte 8D: {datos['folio']}"
      mensaje = f"El <b>reporte 8D</b> correspondiente a la alerta de calidad con folio <b>{datos['folio']}</b> ha sido enviada a validación. <p>Ingresa al portal de Ensel para aprobarla o rechazarla."
    anvil.google.mail.send(
      to = datos['destinatarios'],
      subject = asunto,
      html = mensaje + "<p><p><b>Sistema ERP Ensel Technologies.</b>"
    )
  except Exception as ex:
    return [False, str(type(ex)), str(ex)]
  else:
    return [True]