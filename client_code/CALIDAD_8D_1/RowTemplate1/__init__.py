from ._anvil_designer import RowTemplate1Template
from anvil import *

class RowTemplate1(RowTemplate1Template):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

  def link_eliminar_renglon_click(self, **event_args):
    componentes = self.get_components()
    #aquí hacer un raise_event