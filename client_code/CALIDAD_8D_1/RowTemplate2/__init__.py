from ._anvil_designer import RowTemplate2Template
from anvil import *

class RowTemplate2(RowTemplate2Template):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

  def link_eliminar_renglon_click(self, **event_args):
    self.levantar_evento_en_padre("eliminar_renglon")
  
  def link_editar_renglon_click(self, **event_args):
    self.levantar_evento_en_padre("editar_renglon")

  def levantar_evento_en_padre(self, accion, **event_args):
    componentes = self.get_components()
    if accion == "eliminar_renglon":
      self.parent.parent.parent.parent.parent.parent.raise_event('x-eliminar_actividad_click', referencia=[componentes[2].text,componentes[3].text])
    elif accion == "editar_renglon":
      self.parent.parent.parent.parent.parent.parent.raise_event('x-editar_actividad_click', referencia=componentes[2].text)
    
