from ._anvil_designer import CALIDAD_8D_1Template
from anvil import *

class CALIDAD_8D_1(CALIDAD_8D_1Template):
  def __init__(self, numero_empleado, operacion, **properties):
    self.init_components(**properties)
    #areas = [area.strip() for area in str(self.label_ref_areas.text).split(',')]
    #alert(areas)
    #La siguiente línea es de prueba:
    operacion = "Generación 8D"

    if operacion == "Generación 8D":
      #Aquí va la consulta y asignacion de la info base cuando se genera:
      #registro_existente = app_tables.alertas_calidad.get(folio=un_folio, registro_principal=True)
      #self.label_ref_folio.text = registro_existente['folio']
      #self.label_ref_lote.text = registro_existente['lote']
      #self.label_ref_numero_de_parte.text = registro_existente['numero_de_parte']
      #...y así con los demás campos.
      self.repeating_panel_equipo_de_trabajo.items = []
      areas = [area.strip().upper() for area in str(self.label_ref_areas.text).split(',')]
      self.drop_down_departamento.items = areas
      

  def button_agregar_integrante_equipo_de_trabajo_click(self, **event_args):
    items = list(self.repeating_panel_equipo_de_trabajo.items)
    items.append(
      {
        "nombre_integrante":self.text_box_integrante.text,
        "departamento":self.drop_down_departamento.selected_value
      }
    )
    self.repeating_panel_equipo_de_trabajo.items = items