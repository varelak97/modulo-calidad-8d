from ._anvil_designer import RowTemplate4Template
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

class RowTemplate4(RowTemplate4Template):
  elementos_primer_renglon = None
  
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)
    self.elementos_primer_renglon = [
      self.label_partida,
      self.label_sintoma,
      self.label_porque_1,
      self.label_porque_2,
      self.label_porque_3,
      self.label_porque_4,
      self.label_porque_5,
      self.label_actividades,
      self.label_resultado,
      self.flow_panel_editar_eliminar
    ]
  
  def depurar_text_area(self, text_area):
    while "  " in text_area.text:
      text_area.text = str(text_area.text).replace("  "," ")
    text_area.text = str(text_area.text).strip()
  
  def link_editar_registro_click(self, **event_args):
    for componente in self.elementos_primer_renglon:
      componente.visible = False
    self.data_row_panel_campos_editables.visible = True

  def link_eliminar_registro_click(self, **event_args):
    self.parent.parent.parent.parent.parent.parent.parent.raise_event(
      'x-eliminar_causa_raiz_click',
      partida_a_eliminar=self.label_partida.text
    )

  def link_guardar_click(self, **event_args):
    self.parent.parent.parent.parent.parent.parent.parent.raise_event(
      "x-editar_causa_raiz_click",
      datos_actualizados = {
        "partida": self.label_partida.text,
        "sintoma": self.text_area_sintoma.text,
        "porque_1": self.text_area_porque_1.text,
        "porque_2": self.text_area_porque_2.text,
        "porque_3": self.text_area_porque_3.text,
        "porque_4": self.text_area_porque_4.text,
        "porque_5": self.text_area_porque_5.text,
        "actividades": self.text_area_actividades.text,
        "resultado": self.text_area_resultado.text
      }
    )
    self.data_row_panel_campos_editables.visible = False
    for componente in self.elementos_primer_renglon:
      componente.visible = True

  def text_area_sintoma_lost_focus(self, **event_args):
    self.depurar_text_area(self.text_area_sintoma)

  def text_area_porque_1_lost_focus(self, **event_args):
    self.depurar_text_area(self.text_area_porque_1)

  def text_area_porque_2_lost_focus(self, **event_args):
    self.depurar_text_area(self.text_area_porque_2)

  def text_area_porque_3_lost_focus(self, **event_args):
    self.depurar_text_area(self.text_area_porque_3)

  def text_area_porque_4_lost_focus(self, **event_args):
    self.depurar_text_area(self.text_area_porque_4)

  def text_area_porque_5_lost_focus(self, **event_args):
    self.depurar_text_area(self.text_area_porque_5)

  def text_area_actividades_lost_focus(self, **event_args):
    self.depurar_text_area(self.text_area_activideades)

  def text_area_resultado_lost_focus(self, **event_args):
    self.depurar_text_area(self.text_area_resultado)











