from ._anvil_designer import RowTemplate2Template
from anvil import *

class RowTemplate2(RowTemplate2Template):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

  def link_eliminar_renglon_click(self, **event_args):
    componentes = self.get_components()
    self.parent.parent.parent.parent.parent.parent.raise_event('x-eliminar_actividad_click', referencia=componentes[1].text)
