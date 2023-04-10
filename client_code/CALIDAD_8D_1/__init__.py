from ._anvil_designer import CALIDAD_8D_1Template
from anvil import *

class CALIDAD_8D_1(CALIDAD_8D_1Template):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

    # Any code you write here will run before the form opens.
