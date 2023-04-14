from ._anvil_designer import CALIDAD_8D_1Template
from anvil import *
import string


class CALIDAD_8D_1(CALIDAD_8D_1Template):
  abecedario = string.ascii_letters + 'ñÑ '
  ban_mal_integrante = False #¿REVISAR SI ESTO SÍ SE USA?...
  color_resaltado = "theme:Yellow"
  
  def __init__(self, numero_empleado, operacion, **properties):
    self.init_components(**properties)
    self.set_event_handler('x-eliminar_integrante_click', self.eliminar_integrante_click)
    self.set_event_handler('x-editar_integrante_click', self.editar_integrante_click)
    self.set_event_handler('x-eliminar_actividad_click', self.eliminar_actividad_click)
    self.set_event_handler('x-editar_actividad_click', self.editar_actividad_click)
    self.set_event_handler('x-eliminar_inventario_click', self.eliminar_inventario_click)
    #self.set_event_handler('x-editar_inventario_click', self.editar_inventario_click)
    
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
      items_equipo_de_trabajo = [
        {"nombre_integrante":"FERNANDO DANIEL CORTES MENA", "departamento":self.drop_down_departamento.items[0]},
        {"nombre_integrante":"ALFREDO VARELA CELESTINO", "departamento":self.drop_down_departamento.items[1]},
        {"nombre_integrante":"CARLOS OSVALDO GARCIA ARCHUNDIA", "departamento":self.drop_down_departamento.items[2]}
      ]

      items_acciones_de_contencion = [
        {"actividad": "Actividad de prueba ABC", "responsable": items_equipo_de_trabajo[0]["nombre_integrante"], "fecha_planeada": '2023-04-15', "fecha_alcanzada": "Pendiente"},
        {"actividad": "Actividad de prueba 123", "responsable": items_equipo_de_trabajo[1]["nombre_integrante"], "fecha_planeada": '2023-04-16', "fecha_alcanzada": "Pendiente"},
        {"actividad": "Actividad de prueba !$%", "responsable": items_equipo_de_trabajo[2]["nombre_integrante"], "fecha_planeada": '2023-04-17', "fecha_alcanzada": "Pendiente"},
        {"actividad": "Actividad de prueba XYZ", "responsable": items_equipo_de_trabajo[2]["nombre_integrante"], "fecha_planeada": '2023-04-18', "fecha_alcanzada": "Pendiente"},
        {"actividad": "Actividad de prueba 890", "responsable": items_equipo_de_trabajo[1]["nombre_integrante"], "fecha_planeada": '2023-04-19', "fecha_alcanzada": "Pendiente"},
        {"actividad": "Actividad de prueba =?¡", "responsable": items_equipo_de_trabajo[0]["nombre_integrante"], "fecha_planeada": '2023-04-20', "fecha_alcanzada": "Pendiente"}
      ]

      items_inventarios = []
    self.actualizar_repeating_panel(self.repeating_panel_equipo_de_trabajo, items_equipo_de_trabajo, self.label_cantidad_integrantes)
    self.actualizar_repeating_panel(self.repeating_panel_acciones_de_contencion, items_acciones_de_contencion, self.label_cantidad_actividades)
    self.actualizar_repeating_panel(self.repeating_panel_inventarios, items_inventarios, self.label_cantidad_inventarios)
    
    #La siguiente línea debe descomentarse una vez terminadas las pruebas:
    #self.actualizar_repeating_panel(self.repeating_panel_equipo_de_trabajo, [], self.label_cantidad_integrantes)
    #self.actualizar_repeating_panel(self.repeating_panel_acciones_de_contencion, [], self.label_cantidad_actividades)
    #APLICAR LA LÍNEA ANTERIOR PERO PARA LOS OTROS REPEATING PANELS. HAY QUE AGREGAR LABEL QUE INDICA LA CANTIDAD DE RENGLONES
    self.actualizar_lista_responsables()


  #----------FUNCIONES USADAS POR DIFERENTES SECCIONES DEL CÓDIGO-----------
  #-------------------------** INICIO **------------------------------------
  def actualizar_lista_responsables(self): 
    if self.repeating_panel_equipo_de_trabajo.items == None or len(self.repeating_panel_equipo_de_trabajo.items) == 0:
      self.drop_down_responsable.placeholder = "-- SIN INTEGRANTES --"
      self.drop_down_responsable.items = []
    else: 
      self.drop_down_responsable.placeholder = "-- ELEGIR RESPONSABLE --"
      self.drop_down_responsable.items = sorted([item['nombre_integrante'] for item in list(self.repeating_panel_equipo_de_trabajo.items)])

  
  def depurar_entrada_de_texto(self, componente, ban_mayusculas):
    while "  " in componente.text:
      componente.text = str(componente.text).replace('  ',' ')
    componente.text = str(componente.text).strip()
    if ban_mayusculas:
      componente.text = str(componente.text).upper()

  def eliminar_renglon_repeating_panel(self, mensaje_confirmacion, repeating_panel, partida, label_cantidad_registros):
    confirmacion = self.solicitar_confirmacion(mensaje_confirmacion)
    if confirmacion:
      items_iniciales = list(repeating_panel.items)
      items = list(filter(lambda d:d['partida'] != partida, items_iniciales)) #¿Validar por puro nombre o también por depto?
      self.actualizar_repeating_panel(repeating_panel, items, label_cantidad_registros)

  def solicitar_confirmacion(self, mensaje):
    respuesta = confirm(
      content = mensaje,
      title = "CONFIRMACIÓN REQUERIDA",
      buttons = [
        ("SÍ",True),
        ("NO", False)
      ] 
    )
    return respuesta
  
  def actualizar_repeating_panel(self, repeating_panel, items, label):
    for i in range(len(items)):
      items[i]["partida"] = i + 1 
    repeating_panel.items = items
    label.text = len(items)

  def editar_renglon_repeating_panel(self, repeating_panel, partida, card_formulario, label_encabezado_formulario, componentes_formulario, button_agregar, column_panel_guardar_cambios):
    indice_renglon_de_interes = partida - 1
    self.pintar_renglon_en_repeating_panel(repeating_panel, indice_renglon_de_interes, True, card_formulario, label_encabezado_formulario)
    item = repeating_panel.items[indice_renglon_de_interes]
    for i in range(len(componentes_formulario)):
      if type(componentes_formulario[i]) in (TextBox, TextArea):
        componentes_formulario[i][0].text = componentes_formulario[i][1]
      elif type(componentes_formulario[i]) is DropDown:
        componentes_formulario[i][0].selected_value = componentes_formulario[i][1]
      elif type(componentes_formulario[i]) is DatePicker:
        componentes_formulario[i][0].date = componentes_formulario[i][1]
    button_agregar.visible = False
    column_panel_guardar_cambios.visible = True
  
  def pintar_renglon_en_repeating_panel(self, repeating_panel, renglon_de_interes, bandera_pintar, card_entrada, label_encabezado):
    renglones = repeating_panel.get_components()
    for renglon in renglones:
      componentes = renglon.get_components()
      componentes[0].visible = not bandera_pintar
      componentes[1].visible = not bandera_pintar
      renglon.background = None

    if bandera_pintar:
      renglones[renglon_de_interes].background = self.color_resaltado
      card_entrada.background = self.color_resaltado
      palabra_anterior = 'AÑADIR'
      palabra_nueva = 'MODIFICAR'
    else:
      card_entrada.background = None
      palabra_anterior = 'MODIFICAR'
      palabra_nueva = 'AÑADIR'
    label_encabezado.text = str(label_encabezado.text).replace(palabra_anterior, palabra_nueva)
      
  def guardar_modificacion_en_repeating_panel(self, repeating_panel, dicc_datos_nuevos):
    renglon_de_interes = None
    renglones = repeating_panel.get_components()
    for renglon in renglones:
      if renglon.background == self.color_resaltado:
        renglon_de_interes = renglon
        break
    i = renglon_de_interes.get_components()[2].text #[0] = link_eliminar; [1] = link_editar; [2] = "label"_primer_columna
    items = repeating_panel.items
    dicc_datos_viejos = items[i - 1].copy()
    for llave in dicc_datos_nuevos.keys():
      items[i - 1][llave] = dicc_datos_nuevos[llave]
    repeating_panel.items = items
    return dicc_datos_viejos

  def cancelar_modificacion_en_repeating_panel(self, repeating_panel, card_formulario, label_encabezado_formulario, componentes_del_formulario, button_agregar, column_panel_guardar_cambios):
    self.pintar_renglon_en_repeating_panel(repeating_panel, None, False, card_formulario, label_encabezado_formulario)
    column_panel_guardar_cambios.visible = False
    for componente in componentes_del_formulario:
      if type(componente) in (TextBox, TextArea):
        try:
          componente.text = "" #Por si es tipo text
        except:
          componente.text = None #Por si es tipo number
      elif type(componente) is DropDown:
        componente.selected_value = None
      elif type(componente) is DatePicker:
        componente.date = None
    button_agregar.visible = True
    
    
  #--------FUNCIONES CORRESPONDIENTES A OBJETOS GRÁFICOS DEL PASO 1---------
  #-------------------------** INICIO **------------------------------------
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
    self.depurar_entrada_de_texto(self.text_box_integrante, True)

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
       
  def eliminar_integrante_click(self, referencias, **event_args):
    if self.repeating_panel_acciones_de_contencion.items == None or len(self.repeating_panel_acciones_de_contencion.items) == 0:
      responsables_acciones_de_contencion = []
    else:
      responsables_acciones_de_contencion = [item['responsable'] for item in list(self.repeating_panel_acciones_de_contencion.items)]
    if referencias[1] in responsables_acciones_de_contencion:
      alert(
        content=f"El integrante {referencias[1]} ya tiene actividad(es) asignada(s) en la sección del \"PASO 3\".\nPara poder eliminar este integrante, primero asigna su(s) actividad(es) a alguien más.",
        title="ACCIÓN DENEGADA",
        large=True
      )
    else:
      self.eliminar_renglon_repeating_panel(
        mensaje_confirmacion = f"¿Confirmas que deseas eliminar a {referencias[1]} de la lista de integrantes?",
        repeating_panel = self.repeating_panel_equipo_de_trabajo,
        partida = referencias[0],
        label_cantidad_registros = self.label_cantidad_integrantes
      )
      """
      confirmacion = self.solicitar_confirmacion(f"¿Confirmas que deseas eliminar a {referencias[1]} de la lista de integrantes?")
      if confirmacion:
        items_iniciales = list(self.repeating_panel_equipo_de_trabajo.items)
        items = list(filter(lambda d:d['partida'] != referencias[0], items_iniciales)) #¿Validar por puro nombre o también por depto?
        self.actualizar_repeating_panel(self.repeating_panel_equipo_de_trabajo, items, self.label_cantidad_integrantes)
      """  
      self.actualizar_lista_responsables()

  def editar_integrante_click(self, referencias, **event_args):
    confirmacion = True
    integrante_es_responsable = self.evaluar_integrante_como_responsable_de_accion_de_contencion(referencias[1])
    if integrante_es_responsable:
      """
      confirmacion = confirm(
        content = f"El integrante {referencias[1]} ya tiene actividad(es) asignada(s) en la sección del \"PASO 3\". Cualquier modificación que sufra el nombre del integrante se verá reflejada en dicha sección.\n\n¿Confirmas que deseas continuar con la edición de datos?",
        title = "CONFIRMACIÓN REQUERIDA",
        buttons = [
          ("SÍ", True),
          ("NO", False)
        ],
        large = True
      )
      """
      confirmacion = self.solicitar_confirmacion(f"El integrante {referencias[1]} ya tiene actividad(es) asignada(s) en la sección del \"PASO 3\". Cualquier modificación que sufra el nombre del integrante se verá reflejada en dicha sección.\n\n¿Confirmas que deseas continuar con la edición de datos?")
    if confirmacion:
      """
      self.pintar_renglon_en_repeating_panel(self.repeating_panel_equipo_de_trabajo,referencias[0] - 1, True, self.card_aniadir_integrante, self.label_encabezado_formulario_integrante)
      item = self.repeating_panel_equipo_de_trabajo.items[referencias[0] - 1]
      self.text_box_integrante.text = item['nombre_integrante']
      self.drop_down_departamento.selected_value = item['departamento']
      self.button_agregar_integrante_equipo_de_trabajo.visible = False
      self.column_panel_guardar_cambios_integrante.visible = True
      """
      self.editar_renglon_repeating_panel(
        repeating_panel = self.repeating_panel_equipo_de_trabajo,
        partida = referencias[0],
        card_formulario = self.card_aniadir_integrante,
        label_encabezado_formulario = self.label_encabezado_formulario_integrante,
        componentes_formulario = [
          [self.text_box_integrante, "nombre_integrante"],
          [self.drop_down_departamento, "departamento"]
        ],
        button_agregar = self.button_agregar_integrante_equipo_de_trabajo,
        column_panel_guardar_cambios = self.column_panel_guardar_cambios_integrante
      )
      
    self.evaluar_boton_aniadir_integrante()

  def button_guardar_cambios_integrante_click(self, **event_args):
    dict_datos_nuevos = {
      "nombre_integrante": self.text_box_integrante.text,
      "departamento": self.drop_down_departamento.selected_value
    }
    dict_datos_anteriores = self.guardar_modificacion_en_repeating_panel(self.repeating_panel_equipo_de_trabajo, dict_datos_nuevos)
    items = list(self.repeating_panel_acciones_de_contencion.items)
    for item in items:
      if item['responsable'] == dict_datos_anteriores['nombre_integrante']:
        item['responsable'] = self.text_box_integrante.text
    self.actualizar_lista_responsables()
    self.repeating_panel_acciones_de_contencion.items = items
    self.button_cancelar_cambios_integrante_click()
  
  def button_cancelar_cambios_integrante_click(self, **event_args):
    self.cancelar_modificacion_en_repeating_panel(
      self.repeating_panel_equipo_de_trabajo,
      self.card_aniadir_integrante,
      self.label_encabezado_formulario_integrante,
      [
        self.text_box_integrante,
        self.drop_down_departamento
      ],
      self.button_guardar_cambios_integrante,
      self.column_panel_guardar_cambios_integrante
    )
    self.evaluar_boton_aniadir_integrante()

  #----------FUNCIONES LLAMADAS DE DIFERENTES PARTES DEL PASO 1 ------------
  #-------------------------** INICIO **------------------------------------
  def evaluar_boton_aniadir_integrante(self):
    if len(self.text_box_integrante.text) > 0 and not self.ban_mal_integrante and self.drop_down_departamento.selected_value != None:
      self.button_agregar_integrante_equipo_de_trabajo.enabled = True
    else:
      self.button_agregar_integrante_equipo_de_trabajo.enabled = False
    self.button_guardar_cambios_integrante.enabled = self.button_agregar_integrante_equipo_de_trabajo.enabled
    
  def evaluar_integrante_como_responsable_de_accion_de_contencion(self, integrante):
    lista_integrantes_con_actividades_asignadas = [item['responsable'] for item in list(self.repeating_panel_acciones_de_contencion.items)]
    return True if integrante in lista_integrantes_con_actividades_asignadas else False
      

  #--------FUNCIONES CORRESPONDIENTES A OBJETOS GRÁFICOS DEL PASO 3A -------
  #-------------------------** INICIO **------------------------------------
  def text_area_actividad_lost_focus(self, **event_args):
    self.depurar_entrada_de_texto(self.text_area_actividad, False)

  def text_area_actividad_change(self, **event_args):
    self.evaluar_boton_aniadir_actividad()

  def drop_down_responsable_change(self, **event_args):
    self.evaluar_boton_aniadir_actividad()

  def date_picker_fecha_planeada_change(self, **event_args):
    self.evaluar_boton_aniadir_actividad()

  def button_agregar_accion_de_contencion_click(self, **event_args):
    items = list(self.repeating_panel_acciones_de_contencion.items)
    items.append(
      {
        "actividad": self.text_area_actividad.text,
        "responsable": self.drop_down_responsable.selected_value,
        "fecha_planeada": f"{self.date_picker_fecha_planeada.date}",
        "fecha_alcanzada": f"{self.date_picker_fecha_alcanzada.date}" if self.date_picker_fecha_alcanzada.date != None else "Pendiente"
      }
    )
    self.actualizar_repeating_panel(self.repeating_panel_acciones_de_contencion, items, self.label_cantidad_actividades)
    self.text_area_actividad.text = ""
    self.drop_down_responsable.selected_value = None
    self.date_picker_fecha_planeada.date = None
    self.date_picker_fecha_alcanzada.date = None
    self.evaluar_boton_aniadir_actividad()
    self.text_area_actividad.focus()

  def eliminar_actividad_click(self, referencia, **event_args):
    """
    confirmacion = self.solicitar_confirmacion(f"¿Confirmas que deseas eliminar la actividad {referencia} de la lista de acciones de contención?")
    if confirmacion:
      items_iniciales = list(self.repeating_panel_acciones_de_contencion.items)
      items = list(filter(lambda d:d['partida'] != referencia, items_iniciales)) #¿Validar por puro nombre o también por depto?
      self.actualizar_repeating_panel(self.repeating_panel_acciones_de_contencion, items, self.label_cantidad_actividades)
    """
    self.eliminar_renglon_repeating_panel(
        mensaje_confirmacion = f"¿Confirmas que deseas eliminar la actividad {referencia} de la lista de acciones de contención?",
        repeating_panel = self.repeating_panel_acciones_de_contencion,
        partida = referencia,
        label_cantidad_registros = self.label_cantidad_actividades
      )
  
  def editar_actividad_click(self, referencia, **event_args):
    """
    items = list(self.repeating_panel_acciones_de_contencion.items)
    text_area_temporal = TextArea(text = items[referencia - 1]['actividad'],auto_expand=True, spacing_above='none')
    drop_down_temporal = DropDown(align='center',spacing_above='none')
    drop_down_temporal.placeholder = self.drop_down_responsable.placeholder
    drop_down_temporal.items = self.drop_down_responsable.items
    drop_down_temporal.selected_value = items[referencia - 1]['responsable']
    date_picker_1_temporal = DatePicker(date=items[referencia - 1]['fecha_planeada'], format='%d-%m-%Y', align='center', spacing_above='none')
    date_picker_2_temporal = DatePicker(format='%d-%m-%Y', align='center', spacing_above='none', placeholder="(Opcional)")
    date_picker_2_temporal.date = items[referencia - 1]['fecha_alcanzada'] if items[referencia - 1]['fecha_alcanzada'] != 'Pendiente' else ''
    column_panel_temporal = ColumnPanel(width=260)
    column_panel_temporal.add_component(Label(text=self.label_actividad.text, bold=True, align="center", spacing_below='none'))
    column_panel_temporal.add_component(text_area_temporal)
    column_panel_temporal.add_component(Spacer(height=10))
    column_panel_temporal.add_component(Label(text=self.label_responsable.text, bold=True, align="center", spacing_below='none'))
    column_panel_temporal.add_component(drop_down_temporal)
    column_panel_temporal.add_component(Spacer(height=10))
    column_panel_temporal.add_component(Label(text=self.label_fecha_planeada.text, bold=True, align="center", spacing_below='none'))
    column_panel_temporal.add_component(date_picker_1_temporal)
    column_panel_temporal.add_component(Spacer(height=10))
    column_panel_temporal.add_component(Label(text=self.label_fecha_alcanzada.text, bold=True, align="center", spacing_below='none'))
    column_panel_temporal.add_component(date_picker_2_temporal)
    respuesta = alert(
      content = column_panel_temporal,
      title = "ACTUALIZAR DATOS",
      buttons = [
        ("GUARDAR", True),
        ("CANCELAR", False)
      ],
      dismissible = False
      #large = True
    )
    if respuesta:
      while "  " in text_area_temporal.text:
        text_area_temporal.text = str(text_area_temporal.text).replace('  ',' ')
      items[referencia - 1]["actividad"] = str(text_area_temporal.text).strip()
      items[referencia - 1]["responsable"] = drop_down_temporal.selected_value
      items[referencia - 1]["fecha_planeada"] = f"{date_picker_1_temporal.date}"
      items[referencia - 1]["fecha_alcanzada"] = "Pendiente" if date_picker_2_temporal.date in ('',None) else f"{date_picker_2_temporal.date}" 
      self.actualizar_repeating_panel(self.repeating_panel_acciones_de_contencion, items, self.label_cantidad_actividades)
    """
    pass
   
  #----------FUNCIONES LLAMADAS DE DIFERENTES PARTES DEL PASO 3A ------------
  #-------------------------** INICIO **------------------------------------
  def evaluar_boton_aniadir_actividad(self):
    if len(self.text_area_actividad.text) > 0 and self.drop_down_responsable.selected_value != None and self.date_picker_fecha_planeada.date != None:
      self.button_agregar_accion_de_contencion.enabled = True
    else:
      self.button_agregar_accion_de_contencion.enabled = False


  #--------FUNCIONES CORRESPONDIENTES A OBJETOS GRÁFICOS DEL PASO 3A -------
  #-------------------------** INICIO **------------------------------------
  def text_box_inventario_lost_focus(self, **event_args):
    self.depurar_entrada_de_texto(self.text_box_inventario, False)
  
  def text_box_inventario_change(self, **event_args):
    self.evaluar_boton_aniadir_inventario()

  def text_box_inventario_cantidad_lost_focus(self, **event_args):
    if self.text_box_inventario_cantidad.text != None:
      self.text_box_inventario_cantidad.text = int(self.text_box_inventario_cantidad.text)
      if self.text_box_inventario_cantidad.text == 0:
        self.text_box_inventario_cantidad.text = None
    self.evaluar_boton_aniadir_inventario()

  def text_box_inventario_cantidad_change(self, **event_args):
    self.evaluar_boton_aniadir_inventario()

  def text_area_accion_lost_focus(self, **event_args):
    self.depurar_entrada_de_texto(self.text_area_accion, False)

  def text_area_accion_change(self, **event_args):
    self.evaluar_boton_aniadir_inventario()

  def text_box_inventario_disposicion_lost_focus(self, **event_args):
    self.depurar_entrada_de_texto(self.text_box_inventario_disposicion, False)

  def text_box_inventario_disposicion_change(self, **event_args):
    self.evaluar_boton_aniadir_inventario()

  def button_agregar_inventario_click(self, **event_args):
    items = list(self.repeating_panel_inventarios.items)
    items.append(
      {
        "inventario": self.text_box_inventario.text,
        "cantidad": self.text_box_inventario_cantidad.text,
        "accion": self.text_area_accion.text,
        "disposicion": self.text_box_inventario_disposicion.text
      }
    )
    self.actualizar_repeating_panel(self.repeating_panel_inventarios, items, self.label_cantidad_inventarios)
    for componente in [self.text_box_inventario, self.text_box_inventario_cantidad, self.text_area_accion, self.text_box_inventario_disposicion]:
      componente.text = ""
    self.evaluar_boton_aniadir_inventario()
    self.text_box_inventario.focus()

  def eliminar_inventario_click(self, referencia, **event_args):
    """
    confirmacion = self.solicitar_confirmacion(f"¿Confirmas que deseas eliminar la actividad {referencia} de la lista de acciones de contención?")
    if confirmacion:
      items_iniciales = list(self.repeating_panel_acciones_de_contencion.items)
      items = list(filter(lambda d:d['partida'] != referencia, items_iniciales)) #¿Validar por puro nombre o también por depto?
      self.actualizar_repeating_panel(self.repeating_panel_acciones_de_contencion, items, self.label_cantidad_actividades)
    """
    self.eliminar_renglon_repeating_panel(
        mensaje_confirmacion = f"¿Confirmas que deseas eliminar el registro {referencia} de la lista de inventarios?",
        repeating_panel = self.repeating_panel_inventarios,
        partida = referencia,
        label_cantidad_registros = self.label_cantidad_inventarios
      )

  #----------FUNCIONES LLAMADAS DE DIFERENTES PARTES DEL PASO 3B ------------
  #-------------------------** INICIO **------------------------------------
  def evaluar_boton_aniadir_inventario(self):
    if len(self.text_box_inventario.text) > 0 and self.text_box_inventario_cantidad.text != None and len(self.text_area_accion.text) > 0 and len(self.text_box_inventario_disposicion.text) > 0:
      self.button_agregar_inventario.enabled = True
    else:
      self.button_agregar_inventario.enabled = False

  


  


  



