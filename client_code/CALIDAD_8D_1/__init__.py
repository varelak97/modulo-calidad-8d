from ._anvil_designer import CALIDAD_8D_1Template
from anvil import *
import string

class CALIDAD_8D_1(CALIDAD_8D_1Template):
  abecedario = string.ascii_letters + 'ñÑ '
  ban_mal_integrante = False
  
  def __init__(self, numero_empleado, operacion, **properties):
    self.init_components(**properties)
    self.set_event_handler('x-eliminar_integrante_click', self.eliminar_integrante_click)
    
    areas = [area.strip().upper() for area in str(self.label_ref_areas.text).split(',')]
    self.drop_down_departamento.items = areas

    
    #La siguiente línea es de prueba:
    operacion = "Generación 8D"

    if operacion == "Generación 8D":
      #Aquí va la consulta y asignacion de la info base cuando se genera:
      #registro_existente = app_tables.alertas_calidad.get(folio=un_folio, registro_principal=True)
      #self.label_ref_folio.text = registro_existente['folio']
      #self.label_ref_lote.text = registro_existente['lote']
      #self.label_ref_numero_de_parte.text = registro_existente['numero_de_parte']
      #...y así con los demás campos.

      #La siguiente línea debe ser eliminada una vez terminada las pruebas:
      items = [
        {"nombre_integrante":"FERNANDO DANIEL CORTÉS MENA", "departamento":self.drop_down_departamento.items[0]},
        {"nombre_integrante":"ALFREDO VARELA CELESTINO", "departamento":self.drop_down_departamento.items[1]},
        {"nombre_integrante":"CARLOS OSVALDO GARCIA ARCHUNDIA", "departamento":self.drop_down_departamento.items[2]}
      ]
    
    self.actualizar_repeating_panel(self.repeating_panel_equipo_de_trabajo, items, self.label_cantidad_integrantes)
    #La siguiente línea debe descomentarse una vez terminadas las pruebas:
    #self.actualizar_repeating_panel(self.repeating_panel_equipo_de_trabajo, [], self.label_cantidad_integrantes)
    #APLICAR LA LÍNEA ANTERIOR PERO PARA LOS OTROS REPEATING PANELS. HAY QUE AGREGAR LABEL QUE INDICA LA CANTIDAD DE RENGLONES
    self.actualizar_lista_responsables()

  def depurar_entrada_de_texto(self, componente):
    while "  " in componente.text:
      componente.text = str(componente.text).replace('  ',' ')
    componente.text = str(componente.text).strip().upper()

  def actualizar_repeating_panel(self, repeating_panel, items, label):
    for i in range(len(items)):
      items[i]["partida"] = i + 1 
    repeating_panel.items = items
    label.text = f"INTEGRANTES REGISTRADOS: {len(items)}"

  def evaluar_boton_aniadir_integrante(self):
    if len(self.text_box_integrante.text) > 0 and not self.ban_mal_integrante and self.drop_down_departamento.selected_value != None:
      self.button_agregar_integrante_equipo_de_trabajo.enabled = True
    else:
      self.button_agregar_integrante_equipo_de_trabajo.enabled = False

  def actualizar_lista_responsables(self): 
    if self.repeating_panel_equipo_de_trabajo.items == None or len(self.repeating_panel_equipo_de_trabajo.items) == 0:
      self.drop_down_responsable.placeholder = "-- SIN INTEGRANTES --"
      self.drop_down_responsable.items = []
    else: 
      self.drop_down_responsable.placeholder = "-- ELEGIR RESPONSABLE --"
      self.drop_down_responsable.items = sorted([item['nombre_integrante'] for item in list(self.repeating_panel_equipo_de_trabajo.items)])
   
  
  def text_box_integrante_change(self, **event_args):
    self.ban_mal_integrante = False
    self.label_nombre_invalido.visible = False
    self.text_box_integrante.background = None
    if len(self.text_box_integrante.text) > 0:
      for caracter in self.text_box_integrante.text:
        if caracter not in self.abecedario:
          self.label_nombre_invalido.visible = True
          self.ban_mal_integrante = True
          self.text_box_integrante.background = 'theme:Red'     
    self.evaluar_boton_aniadir_integrante()

  def text_box_integrante_lost_focus(self, **event_args):
    self.depurar_entrada_de_texto(self.text_box_integrante)

  def drop_down_departamento_change(self, **event_args):
    self.evaluar_boton_aniadir_integrante()
  
  def button_agregar_integrante_equipo_de_trabajo_click(self, **event_args):
    items = list(self.repeating_panel_equipo_de_trabajo.items)
    items.append(
      {
        "nombre_integrante":self.text_box_integrante.text,
        "departamento":self.drop_down_departamento.selected_value
      }
    )
    self.actualizar_repeating_panel(self.repeating_panel_equipo_de_trabajo, items, self.label_cantidad_integrantes)
    self.drop_down_departamento.selected_value = None
    self.text_box_integrante.text = ""
    self.text_box_integrante_change()
    self.actualizar_lista_responsables()
    self.text_box_integrante.focus()
       
      
  def eliminar_integrante_click(self, referencia, **event_args):
    if self.repeating_panel_acciones_de_contencion.items == None or len(self.repeating_panel_acciones_de_contencion.items) == 0:
      responsables_acciones_de_contencion = []
    else:
      responsables_acciones_de_contencion = [item['responsable'] for item in list(self.repeating_panel_acciones_de_contencion.items)]
    #alert(responsables_acciones_de_contencion)
    if referencia in responsables_acciones_de_contencion:
      alert("El integrante de equipo que deseas eliminar ya tiene asignada actividad(es) de contención (ver sección \"PASO 3\").\n\nPara poder eliminar este integrante asigna su(s) actividad(es) a otro integrante o elimínala(s).",title="ACCIÓN DENEGADA")
    else:
      items_iniciales = list(self.repeating_panel_equipo_de_trabajo.items)
      items = list(filter(lambda d:d['partida'] != referencia, items_iniciales)) #¿Validar por puro nombre o también por depto?
      self.actualizar_repeating_panel(self.repeating_panel_equipo_de_trabajo, items, self.label_cantidad_integrantes)
      self.actualizar_lista_responsables()

          
