from ._anvil_designer import RowTemplate11Template
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

class RowTemplate11(RowTemplate11Template):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

    # Any code you write here will run before the form opens.

  def link_folio_click(self, **event_args):
    self.parent.parent.parent.parent.parent.raise_event('x-folio_reporte_existente_click', folio = self.link_folio.text)

