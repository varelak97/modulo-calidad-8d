from ._anvil_designer import VisorPDFTemplate
from anvil import *
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from anvil.js.window import jQuery
from anvil.js import get_dom_node

class VisorPDF(VisorPDFTemplate):
  def __init__(self, id, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)
    with Notification("Por favor, espera un momento...",title="CARGANDO"):
      iframe = jQuery("<iframe width='100%' height='1000px'>").attr("src",f"https://drive.google.com/file/d/{id}/preview")
      #iframe = jQuery("<iframe width='100%' height='800px'>").attr("src",f"https://drive.google.com/uc?id={id}&embedded=true")
      iframe.appendTo(get_dom_node(self.column_panel_visor_pdf))
