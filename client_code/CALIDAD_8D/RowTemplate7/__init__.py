from ._anvil_designer import RowTemplate7Template
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

class RowTemplate7(RowTemplate7Template):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

    # Any code you write here will run before the form opens.
  
  def link_eliminar_renglon_click(self, **event_args):
    self.levantar_evento_en_padre("eliminar_renglon")
  
  def link_editar_renglon_click(self, **event_args):
    self.levantar_evento_en_padre("editar_renglon")

  def levantar_evento_en_padre(self, accion, **event_args):
    componentes = self.get_components()
    if accion == "eliminar_renglon":
      evento = 'x-eliminar_validacion_eficacia_click'
      #self.parent.parent.parent.parent.parent.parent.parent.raise_event(evento, referencias=[componentes[3].text, componentes[2].checked])
    elif accion == "editar_renglon":
      evento = 'x-editar_validacion_eficacia_click'
      #self.parent.parent.parent.parent.parent.parent.parent.raise_event(evento, referencia=componentes[3].text)
    self.parent.parent.parent.parent.parent.parent.parent.raise_event(evento, referencia=componentes[3].text)