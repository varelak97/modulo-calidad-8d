from ._anvil_designer import RowTemplate1Template
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

class RowTemplate1(RowTemplate1Template):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)
  
  def link_eliminar_renglon_click(self, **event_args):
    self.levantar_evento_en_padre("eliminar_renglon")
  
  def link_editar_renglon_click(self, **event_args):
    self.levantar_evento_en_padre("editar_renglon")

  def levantar_evento_en_padre(self, accion, **event_args):
    #self.parent.parent.parent.parent.parent.parent.parent.parent.parent.raise_event("x-partidas", clave = "integrantes")
    componentes = self.get_components()
    if accion == "eliminar_renglon":
      evento = 'x-eliminar_integrante_click'
    elif accion == "editar_renglon":
      evento = 'x-editar_integrante_click'
    self.parent.parent.parent.parent.parent.parent.parent.parent.parent.raise_event(evento, referencias=[componentes[2].text, componentes[3].text])