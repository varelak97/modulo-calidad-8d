from ._anvil_designer import RowTemplate2Template
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

class RowTemplate2(RowTemplate2Template):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

  def link_eliminar_renglon_click(self, **event_args):
    self.levantar_evento_en_padre("eliminar_renglon")
  
  def link_editar_renglon_click(self, **event_args):
    self.levantar_evento_en_padre("editar_renglon")

  def levantar_evento_en_padre(self, accion, **event_args):
    #self.parent.parent.parent.parent.parent.parent.parent.parent.raise_event("x-partidas", clave = "contencion")
    componentes = self.get_components()
    if accion == "eliminar_renglon":
      evento = 'x-eliminar_actividad_click'
    elif accion == "editar_renglon":
      evento = 'x-editar_actividad_click'
    self.parent.parent.parent.parent.parent.parent.parent.parent.raise_event(evento, referencia=componentes[2].text)
    
