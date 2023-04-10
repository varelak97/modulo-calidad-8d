from ._anvil_designer import RowTemplate1Template
from anvil import *

class RowTemplate1(RowTemplate1Template):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)
    #AQUÍ HAY QUE INICIALIZAR EL DROP DOWN DE LOS DEPARTAMENTOS

    # Any code you write here will run before the form opens.

  def text_box_integrante_change(self, **event_args):
    #¿Aquí hay que validar los signos especiales?
    pass

  def text_box_integrante_lost_focus(self, **event_args):
    while "  " in self.text_box_integrante.text:
      self.text_box_integrante.text = str(self.text_box_integrante.text).replace('  ',' ')
    self.text_box_integrante.text = str(self.text_box_integrante.text).strip()