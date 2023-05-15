from ._anvil_designer import RowTemplate5Template
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

class RowTemplate5(RowTemplate5Template):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

    # Any code you write here will run before the form opens.

  def button_aniadir_click(self, **event_args):
    datos_registro = {
      "sintoma": self.text_area_sintoma.text,
      "porque_1": self.text_area_porque_1.text,
      "porque_2": self.text_area_porque_2.text,
      "porque_3": self.text_area_porque_3.text,
      "porque_4": self.text_area_porque_4.text,
      "porque_5": self.text_area_porque_5.text,
      "actividades": self.text_area_actividades.text,
      "resultado": self.text_area_resultado.text
    }
    self.parent.parent.parent.parent.parent.parent.parent.parent.raise_event('x-aniadir_causa_raiz_click', datos=datos_registro)
    self.text_area_sintoma.text = ""
    self.text_area_porque_1.text = ""
    self.text_area_porque_2.text = ""
    self.text_area_porque_3.text = ""
    self.text_area_porque_4.text = ""
    self.text_area_porque_5.text = ""
    self.text_area_actividades.text = ""
    self.text_area_resultado.text = ""
    self.validar_button_aniadir()

  def validar_button_aniadir(self):
    if len(self.text_area_sintoma.text) > 0 and len(self.text_area_porque_1.text) > 0 and len(self.text_area_actividades.text) > 0 and len(self.text_area_resultado.text) > 0:
      self.button_aniadir.enabled = True
    else:
      self.button_aniadir.enabled = False

  def text_area_sintoma_change(self, **event_args):
    self.validar_button_aniadir()

  def text_area_porque_1_change(self, **event_args):
    self.validar_button_aniadir()

  def text_area_actividades_change(self, **event_args):
    self.validar_button_aniadir()

  def text_area_resultado_change(self, **event_args):
    self.validar_button_aniadir()






