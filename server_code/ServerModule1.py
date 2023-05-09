import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
import anvil.google.mail

@anvil.server.callable
def enviar_notificacion_8d(datos):
  if datos['tipo'] == "Aprobación":
    mensaje = f"La {datos['etapa']} ha sido aprobada por el(la) jefe de calidad."
  elif datos['tipo'] == "Rechazo":
    mensaje = f"La {datos['etapa']} ha sido rechazada por el(la) jefe de calidad. <p><b>Motivo del rechazo:</b> <p>{datos}"
    
  anvil.google.mail.send(to = "sarah@example.com",
                       subject = "Hello",
                       text = "Hi, Sarah!")