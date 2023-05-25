from ._anvil_designer import VisorEvidenciasTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from anvil.js.window import jQuery
from anvil.js import get_dom_node
import anvil.media

class VisorEvidencias(VisorEvidenciasTemplate):
  def __init__(self, evidencia, extension, **properties):
    self.init_components(**properties)
    with Notification("Por favor, espera un momento...",title="CARGANDO"):
      if extension == "pdf":
        url = evidencia.get_url(False)
        iframe = jQuery("<object width='100%' height='800px'>").attr("data",f"{url}")
        iframe.appendTo(get_dom_node(self.column_panel_evidencia_pdf))
        self.label_evidencia.text = evidencia.name
        self.column_panel_evidencia_foto.visible = False
        self.column_panel_evidencia_pdf.visible = True
        self.column_panel_evidencia_video.visible = False  
      elif extension in ["mp4","mpeg","mov","wmv","avi"]:
        test = anvil.media.TempUrl(evidencia, download = True)
        todo = jQuery(f"<video  width='620' height='440' controls> <source src='{test.url}' type='video/mp4'> Your browser does not support the video tag.</video>")
        source_tag = jQuery("<source type='video/mp4'>").attr("src",f"{test.url}")
        iframe = jQuery("<iframe width='100%' height='500px'></iframe>")
        todo.appendTo(get_dom_node(self.column_panel_evidencia_video))
        self.column_panel_evidencia_foto.visible = False
        self.column_panel_evidencia_pdf.visible = False
        self.column_panel_evidencia_video.visible = True
      else:
        self.image_evidencia.source = evidencia
        self.column_panel_evidencia_foto.visible = True
        self.column_panel_evidencia_pdf.visible = False
        self.column_panel_evidencia_video.visible = False
