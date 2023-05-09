from ._anvil_designer import RowTemplate10Template
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

class RowTemplate10(RowTemplate10Template):
  def __init__(self, **properties):
    self.init_components(**properties)

  def link_folio_click(self, **event_args):
    self.parent.parent.parent.parent.parent.raise_event('x-folio_nuevo_reporte_click', folio = self.link_folio.text)

