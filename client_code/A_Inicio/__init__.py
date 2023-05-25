from ._anvil_designer import A_InicioTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from ..CALIDAD_8D_1 import CALIDAD_8D_1

class A_Inicio(A_InicioTemplate):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

    # Any code you write here will run before the form opens.

  def form_show(self, **event_args):
    #open_form('CALIDAD_8D', "CLAUDIA EDITH SANCHEZ GALVAN", None) #el segundo parámetro corresponde al id_alerta
    #open_form('CALIDAD_8D', "ADAYELY BELLO SUASTEGUI", None) #el segundo parámetro corresponde al id_alerta
    open_form('CALIDAD_8D', "FERNANDO DANIEL CORTES MENA", None) #el segundo parámetro corresponde al id_alerta

