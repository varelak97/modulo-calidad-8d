from ._anvil_designer import RowTemplate9Template
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

class RowTemplate9(RowTemplate9Template):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

  def link_evidencia_click(self, **event_args):
    self.parent.parent.parent.parent.parent.parent.parent.parent.raise_event('x-click_en_evidencia', partida = self.label_partida.text)

  def link_eliminar_renglon_click(self, **event_args):
    self.parent.parent.parent.parent.parent.parent.parent.parent.raise_event('x-eliminar_evidencia', partida = self.label_partida.text)


