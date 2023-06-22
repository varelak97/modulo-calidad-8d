from ._anvil_designer import CALIDAD_8DTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import string
from datetime import datetime,date
import anvil.media
import json

from ..VisorPDF import VisorPDF
from .VisorEvidencias import VisorEvidencias


class CALIDAD_8D(CALIDAD_8DTemplate):
  usuario_erp = None
  abecedario = string.ascii_letters + 'ñÑ '
  ban_mal_integrante = False
  color_resaltado = "theme:Yellow"
  files_evidencias = []
  ultimo_registro_8d = None
  registro_8d_etapa01 = None
  #validador = "ADAYELY BELLO SUASTEGUI"
  #email_validador = 'f.cortes@ensel.org'  #Este valor debe ser None terminando etapa de pruebas.
  
  validadores = None
  lista_email_validadores = None

  creadores = None
  lista_email_creadores = None
  
  componentes_deshabilitables_etapa_1 = None
  componentes_deshabilitables_etapa_2 = None
  componentes_deshabilitables_etapa_3 = None
  componentes_deshabilitables_evidencias = None

  def __init__(self, empleado, id_alerta, **properties):
    self.init_components(**properties)
    self.usuario_erp = empleado

    self.validadores = [r['validador'] for r in app_tables.calidad_8d_validadores.search()]
    self.lista_email_validadores = [app_tables.rh_empleados.get(nombre_completo=item, registro_principal=True)['email_laboral'] for item in self.validadores]
    self.creadores = [r['creador'] for r in app_tables.calidad_8d_creadores.search()]
    self.lista_email_creadores = [app_tables.rh_empleados.get(nombre_completo=item, registro_principal=True)['email_laboral'] for item in self.creadores]
    
  

    
    self.set_event_handler('x-folio_nuevo_reporte_click', self.folio_nuevo_reporte_click)
    self.set_event_handler('x-folio_reporte_existente_click', self.folio_reporte_existente_click)
    
    self.set_event_handler('x-eliminar_integrante_click', self.eliminar_integrante_click)
    self.set_event_handler('x-editar_integrante_click', self.editar_integrante_click)
    self.set_event_handler('x-eliminar_actividad_click', self.eliminar_actividad_click)
    self.set_event_handler('x-editar_actividad_click', self.editar_actividad_click)
    self.set_event_handler('x-eliminar_inventario_click', self.eliminar_inventario_click)
    self.set_event_handler('x-editar_inventario_click', self.editar_inventario_click)
    self.set_event_handler('x-aniadir_causa_raiz_click', self.aniadir_causa_raiz_click)
    self.set_event_handler('x-eliminar_causa_raiz_click', self.eliminar_causa_raiz_click)
    self.set_event_handler('x-editar_causa_raiz_click', self.editar_causa_raiz_click)
    self.set_event_handler('x-eliminar_accion_correctiva_click', self.eliminar_accion_correctiva_click)
    self.set_event_handler('x-editar_accion_correctiva_click', self.editar_accion_correctiva_click)
    self.set_event_handler('x-eliminar_validacion_eficacia_click', self.eliminar_eficacia_acciones_click)
    self.set_event_handler('x-editar_validacion_eficacia_click', self.editar_eficacia_acciones_click)
    self.set_event_handler('x-eliminar_prevencion_recurrencia_click', self.eliminar_prevencion_recurrencia_click)
    self.set_event_handler('x-editar_prevencion_recurrencia_click', self.editar_prevencion_recurrencia_click)
    self.set_event_handler('x-click_en_evidencia', self.click_en_evidencia)
    self.set_event_handler('x-eliminar_evidencia', self.eliminar_evidencia)
    
    self.column_panel_nuevo_reporte.visible = False
    self.column_panel_consulta_reportes.visible = False
    self.column_panel_formulario_8d.visible = False
    self.button_etapa_1.visible = False
    self.column_panel_formulario_8d_1.visible = False
    self.button_etapa_2.visible = False
    self.column_panel_formulario_8d_2.visible = False
    self.button_etapa_3.visible = False
    self.column_panel_formulario_8d_3.visible = False
    self.column_panel_historial.visible = False
    
    
    self.componentes_deshabilitables_etapa_1 = [
      self.text_box_integrante,
      self.drop_down_departamento,
      self.repeating_panel_equipo_de_trabajo,
      self.text_area_actividad,
      self.drop_down_responsable,
      self.date_picker_fecha_planeada,
      self.date_picker_fecha_alcanzada,
      self.repeating_panel_acciones_de_contencion,
      self.text_box_inventario,
      self.text_box_inventario_cantidad,
      self.text_area_accion,
      self.text_box_inventario_disposicion,
      self.repeating_panel_inventarios
    ]

    self.componentes_deshabilitables_etapa_2 = [
      self.repeating_panel_causa_raiz,
      self.text_area_causa_raiz,
      self.text_area_accion_correctiva,
      self.drop_down_responsable_accion_correctiva,
      self.date_picker_fecha_planeada_accion_correctiva,
      self.date_picker_fecha_alcanzada_accion_correctiva,
      self.repeating_panel_acciones_correctivas
    ]

    self.componentes_deshabilitables_etapa_3 = [
      self.text_area_eficacia_acciones,
      self.drop_down_responsable_eficacia_acciones,
      self.date_picker_fecha_planeada_eficacia_acciones,
      self.date_picker_fecha_alcanzada_eficacia_acciones,
      self.check_box_check,
      self.repeating_panel_eficacia_acciones,
      self.text_area_prevencion_recurrencia,
      self.drop_down_responsable_prevencion_recurrencia,
      self.date_picker_fecha_planeada_prevencion_recurrencia,
      self.date_picker_fecha_alcanzada_prevencion_recurrencia,
      self.repeating_panel_prevencion_recurrencia
    ]

    self.componentes_deshabilitables_evidencias = [
      self.file_loader_evidencias,
      self.repeating_panel_evidencias
    ]

    self.iniciar_formulario(id_alerta)

  
  def iniciar_formulario(self, id_alerta):
    if id_alerta == None:
      self.card_menu_principal.visible = True
    else:
      self.card_menu_principal.visible = False
      self.column_panel_formulario_8d.visible = True
      self.ultimo_registro_8d = app_tables.calidad_8d_base.get(id_alerta=id_alerta, registro_principal=True)
      #alert(f"self.ultimo_registro_8d = {self.ultimo_registro_8d}")
      if self.ultimo_registro_8d == None:
        #alert("ENTRÉ AL 'if self.ultimo_registro_8d == None'")
        id_reporte_8d = max(sorted([r['id_reporte_8d'] for r in list(app_tables.calidad_8d_base.search(registro_principal=True))], reverse=True)) + 1 if len(app_tables.calidad_8d_base.search()) != 0 else 1
        #alert(id_reporte_8d)
        #self.validador = app_tables.rh_empleados.get(puesto="JEFE DE CALIDAD", registro_principal=True)['nombre_completo']
        app_tables.calidad_8d_base.add_row(
          id_alerta = id_alerta,
          id_reporte_8d = id_reporte_8d,
          registro_principal = True,
          fecha_apertura = date.today(),
          etapa_y_status="Etapa 1: en progreso",
          cambios_realizados = "Generación de Reporte 8D.",
          creador = self.usuario_erp,
          #validador = self.validador,
          validador = "",
          usuario_que_registra = self.usuario_erp,
          marca_de_tiempo = datetime.now()
        )
        registro_alerta = app_tables.alertas_calidad_registros.get(id_registro_alerta=id_alerta, registro_principal=True)
        registro_alerta['status_form_8d'] = True
        folder_alerta = app_files.registros_alertas.get(str(registro_alerta['id_registro_alerta'])).get(registro_alerta['nombre_registro'])
        folder_alerta.create_folder("Reporte 8D")
        registro_8d_base = app_tables.calidad_8d_base.get(id_alerta = registro_alerta['id_registro_alerta'], registro_principal=True)
        self.validador = registro_8d_base['validador']
        #self.email_validador = app_tables.rh_empleados.get(nombre_completo=self.validador, registro_principal=True)['email_laboral']
        
        """
        #alert(nuevo_registro_alerta)
        #nuevo_registro_alerta['partida'] = max(sorted([r['partida'] for r in list(app_tables.alertas_calidad_registros.search(registro_principal=True))], key=lambda d:d['id_reporte_8d'], reverse=True)) + 1,
        nuevo_registro_alerta['cambios_realizados'] = "Generación de reporte 8D."
        nuevo_registro_alerta['fecha_hora_creacion'] = datetime.now()
        nuevo_registro_alerta['registro_principal'] = True
        nuevo_registro_alerta['usuario'] = self.usuario_erp
        nuevo_registro_alerta['status_form_8d'] = True
        #alert(nuevo_registro_alerta)
        app_tables.alertas_calidad_registros.add_row(**nuevo_registro_alerta)
        #alert("Sí pude registrar en alertas_calidad_registros.add_row()")
        registro_alerta.update(registro_principal=False)
        """
        app_tables.calidad_8d_registros.add_row(
          id_reporte_8d=id_reporte_8d,
          registro_principal=True,
          comentarios="Generación de 8D",
          equipo_de_trabajo=[],
          acciones_de_contencion=[],
          inventarios=[],
          analisis_5_porques=[],
          causa_raiz="",
          acciones_correctivas=[],
          validacion_eficacia=[],
          prevencion_recurrencia=[],
          evidencias=[],
          usuario_que_registra=self.usuario_erp,
          marca_de_tiempo=datetime.now()
        )
        self.ultimo_registro_8d = app_tables.calidad_8d_base.get(id_alerta=id_alerta, registro_principal=True)
        
      registro_alerta = app_tables.alertas_calidad_registros.get(id_registro_alerta=id_alerta, registro_principal=True)
      
      self.label_ref_lote.text = registro_alerta['lote'].strip()
      self.label_ref_folio.text = registro_alerta['folio'].strip()
      self.label_ref_numero_de_parte.text = registro_alerta['numero_de_parte'].strip()
      self.label_ref_cantidad.text = registro_alerta['cantidad']
      self.date_picker_fecha_apertura.date = self.ultimo_registro_8d['fecha_apertura']
      self.date_picker_fecha_cierre.date = self.ultimo_registro_8d['fecha_cierre']
      self.label_ref_descripcion_producto.text = registro_alerta['descripcion_producto'].strip()
      
      areas_involucradas = ""
      for area in registro_alerta['procesos_involucrados']:
        areas_involucradas += area +", "
      self.label_ref_areas.text = areas_involucradas[0:-2]
      #self.drop_down_departamento.items = sorted([area.strip() for area in self.label_ref_areas.text.split(',')])
      
      self.text_area_ref_defecto.text = registro_alerta['descripcion_problema'].strip()
      self.label_ref_tipo_reporte.text = registro_alerta['clasificacion_alerta'][5:]
      folder_alerta = app_files.registros_alertas.get(str(registro_alerta['id_registro_alerta'])).get(registro_alerta['nombre_registro'])
      self.image_evidencia_1.source = folder_alerta.get(registro_alerta['condicion_rechazada_1'])
      if registro_alerta['condicion_rechazada_2'] != None:
        self.image_evidencia_2.source = folder_alerta.get(registro_alerta['condicion_rechazada_2'])
      
      self.registro_8d_etapa01 = app_tables.calidad_8d_registros.get(id_reporte_8d=self.ultimo_registro_8d['id_reporte_8d'],registro_principal=True)
      
      items_equipo_de_trabajo = [] if self.registro_8d_etapa01['equipo_de_trabajo'] == None else self.registro_8d_etapa01['equipo_de_trabajo']
      items_acciones_de_contencion = [] if self.registro_8d_etapa01['acciones_de_contencion'] == None else self.registro_8d_etapa01['acciones_de_contencion']
      items_inventarios = [] if self.registro_8d_etapa01['inventarios'] == None else self.registro_8d_etapa01['inventarios']
      items_causa_raiz = [] if self.registro_8d_etapa01['analisis_5_porques'] == None else self.registro_8d_etapa01['analisis_5_porques']
      items_acciones_correctivas = [] if self.registro_8d_etapa01['acciones_correctivas'] == None else self.registro_8d_etapa01['acciones_correctivas']
      items_validacion_eficacia = [] if self.registro_8d_etapa01['validacion_eficacia'] == None else self.registro_8d_etapa01['validacion_eficacia']
      items_prevencion_recurrencia = [] if self.registro_8d_etapa01['prevencion_recurrencia'] == None else self.registro_8d_etapa01['prevencion_recurrencia']
      id_folder_evidencias = self.registro_8d_etapa01[str('id_folder_evidencias')]
      items_evidencias = [] if self.registro_8d_etapa01['evidencias'] == None else self.registro_8d_etapa01['evidencias']
      if len(items_evidencias) > 0:
        id_alerta = app_tables.calidad_8d_base.get(id_reporte_8d=self.registro_8d_etapa01['id_reporte_8d'], registro_principal=True)['id_alerta']
        nombre_alerta = app_tables.alertas_calidad_registros.get(id_registro_alerta=id_alerta, registro_principal=True)['nombre_registro'] #¿Seguro que así está bien hacer esta búsqueda?
        folder_id_alerta = app_files.registros_alertas.get(str(id_alerta))
        folder_registro_alerta = folder_id_alerta.get(nombre_alerta)
        folder_8D = folder_registro_alerta.get("Reporte 8D")
        folder_id_evidencia = folder_8D.get(str(id_folder_evidencias))
        files = [] if folder_id_evidencia == None else folder_id_evidencia.files
        self.files_evidencias = []
        for item in self.registro_8d_etapa01['evidencias']:
          for file in files:
            if file.name == item['evidencia']:
              self.files_evidencias.append(file)
              
      self.actualizar_repeating_panel(self.repeating_panel_equipo_de_trabajo, items_equipo_de_trabajo, self.label_cantidad_integrantes)
      self.actualizar_repeating_panel(self.repeating_panel_acciones_de_contencion, items_acciones_de_contencion, self.label_cantidad_actividades)
      self.actualizar_repeating_panel(self.repeating_panel_inventarios, items_inventarios, self.label_cantidad_inventarios)
      self.actualizar_repeating_panel(self.repeating_panel_causa_raiz, items_causa_raiz, self.label_cantidad_sintomas)
      self.text_area_causa_raiz.text = self.registro_8d_etapa01['causa_raiz'] if self.registro_8d_etapa01['causa_raiz'] not in ("",None) else ""
      self.actualizar_repeating_panel(self.repeating_panel_acciones_correctivas, items_acciones_correctivas, self.label_cantidad_acciones_correctivas)
      self.actualizar_repeating_panel(self.repeating_panel_eficacia_acciones, items_validacion_eficacia, self.label_cantidad_eficacia_acciones)
      self.actualizar_repeating_panel(self.repeating_panel_prevencion_recurrencia, items_prevencion_recurrencia, self.label_cantidad_prevencion_recurrencia)
      self.actualizar_repeating_panel(self.repeating_panel_evidencias, items_evidencias, self.label_cantidad_evidencias)
      self.actualizar_lista_responsables()
      self.repeating_panel_aniadir_causa_raiz.items = [None]

      self.flow_panel_botones_8D_creador.visible = False
      self.flow_panel_botones_8D_validador.visible = False
      
      if "Terminado" not in self.ultimo_registro_8d['etapa_y_status']:
        if "validación" in self.ultimo_registro_8d['etapa_y_status']:
          if self.usuario_erp in self.validadores:
            self.flow_panel_botones_8D_validador.visible = True
  
        if "validación" not in self.ultimo_registro_8d['etapa_y_status']:
          if self.usuario_erp not in self.validadores and self.usuario_erp in self.creadores:
            self.flow_panel_botones_8D_creador.visible = True
            self.habilitacion_de_componentes(self.componentes_deshabilitables_evidencias, True)

      if "rechazada" in self.ultimo_registro_8d['etapa_y_status'] and self.usuario_erp in self.creadores:
        nuevo_registro = dict(self.ultimo_registro_8d).copy()
        nuevo_registro['etapa_y_status'] = nuevo_registro['etapa_y_status'].replace("rechazada", "en progreso")
        nuevo_registro['usuario_que_registra'] = self.usuario_erp
        nuevo_registro['cambios_realizados'] = "Actualización de Status de Reporte 8D."
        nuevo_registro['marca_de_tiempo'] = datetime.now()
        nuevo_registro = app_tables.calidad_8d_base.add_row(**nuevo_registro)
        self.ultimo_registro_8d['registro_principal'] = False
        self.ultimo_registro_8d = app_tables.calidad_8d_base.get(id_alerta=self.ultimo_registro_8d['id_alerta'], registro_principal=True)
        
      if "Etapa 1" in self.ultimo_registro_8d['etapa_y_status']:
        if "validada" in self.ultimo_registro_8d['etapa_y_status'] and self.usuario_erp in self.creadores:
          nuevo_registro = dict(self.ultimo_registro_8d).copy()
          nuevo_registro['etapa_y_status'] = "Etapa 2: en progreso"
          nuevo_registro['usuario_que_registra'] = self.usuario_erp
          nuevo_registro['cambios_realizados'] = "Actualización de Status de Reporte 8D."
          nuevo_registro['marca_de_tiempo'] = datetime.now()
          nuevo_registro = app_tables.calidad_8d_base.add_row(**nuevo_registro)
          self.ultimo_registro_8d['registro_principal'] = False
          self.ultimo_registro_8d = app_tables.calidad_8d_base.get(id_alerta=self.ultimo_registro_8d['id_alerta'], registro_principal=True)  
        else:
          self.column_panel_formulario_8d_1.visible = True
          if self.usuario_erp in self.validadores:
            self.habilitacion_validador(self.repeating_panel_acciones_de_contencion)
          elif self.usuario_erp in self.creadores and "validación" not in self.ultimo_registro_8d['etapa_y_status']:
              self.habilitacion_de_componentes(self.componentes_deshabilitables_etapa_1, True)
            
      if "Etapa 2" in self.ultimo_registro_8d['etapa_y_status']:
        if "validada" in self.ultimo_registro_8d['etapa_y_status'] and self.usuario_erp in self.creadores:
          nuevo_registro = dict(self.ultimo_registro_8d).copy()
          nuevo_registro['etapa_y_status'] = "Etapa 3: en progreso"
          nuevo_registro['usuario_que_registra'] = self.usuario_erp
          nuevo_registro['cambios_realizados'] = "Actualización de Status de Reporte 8D."
          nuevo_registro['marca_de_tiempo'] = datetime.now()
          nuevo_registro = app_tables.calidad_8d_base.add_row(**nuevo_registro)
          self.ultimo_registro_8d['registro_principal'] = False
          self.ultimo_registro_8d = app_tables.calidad_8d_base.get(id_alerta=self.ultimo_registro_8d['id_alerta'], registro_principal=True)
        else:
          self.button_etapa_1.visible = True
          self.column_panel_formulario_8d_2.visible = True
          if self.usuario_erp in self.validadores and "en validación" in self.ultimo_registro_8d['etapa_y_status']:
            self.habilitacion_validador(self.repeating_panel_acciones_correctivas)
          elif self.usuario_erp in self.creadores and "validación" not in self.ultimo_registro_8d['etapa_y_status']:
            self.habilitacion_de_componentes(self.componentes_deshabilitables_etapa_2, True)
            self.repeating_panel_aniadir_causa_raiz.visible = True

      if "Etapa 3" in self.ultimo_registro_8d['etapa_y_status']:
        self.button_etapa_1.visible = True
        self.button_etapa_2.visible = True
        self.column_panel_formulario_8d_3.visible = True
        if self.usuario_erp in self.validadores and "en validación" in self.ultimo_registro_8d['etapa_y_status']:
          self.habilitacion_validador(self.repeating_panel_eficacia_acciones)
          self.habilitacion_validador(self.repeating_panel_prevencion_recurrencia)
        elif self.usuario_erp in self.creadores and "validación" not in self.ultimo_registro_8d['etapa_y_status']:
          self.habilitacion_de_componentes(self.componentes_deshabilitables_etapa_3, True)
      
      if "Terminado" in self.ultimo_registro_8d['etapa_y_status']:
        self.button_etapa_1.visible = True
        self.button_etapa_1_click()
        self.button_etapa_2.visible = True
        self.button_etapa_2_click()
        self.column_panel_formulario_8d_3.visible = True

  def habilitacion_validador(self, repeating_panel):
    rows = repeating_panel.get_components()
    for row in rows:
      row.get_components()[1].visible = True
  
  def habilitacion_de_componentes(self, lista_componentes, bandera):
    for item in lista_componentes:
      if type(item) is RepeatingPanel and len(item.items) > 0:
        if not bandera:
          item.items = []
        else:
          for row_panel in item.get_components():
            for componente in row_panel.get_components():
              if type(componente) is Link:
                componente.visible = bandera
              elif type(componente) is FlowPanel:
                for link in componente.get_components():
                  link.visible = bandera
      else:
        item.enabled = bandera
        if not bandera:
          if type(item) in (TextBox,TextArea,Label):
            item.text = ""
          elif type(item) is DatePicker:
            item.date = None
  
  def button_nuevo_reporte_click(self, **event_args):
    items = list(app_tables.alertas_calidad_registros.search(registro_principal=True, status_form_8d=q.any_of(None, False)))
    items.sort(key=lambda d:d['fecha_alerta'], reverse=True)
    self.repeating_panel_nuevo_reporte.items = items
    self.label_cantidad_nuevo_registro.text = f"ALERTAS DISPONIBLES PARA GENERACIÓN REPORTE 8D: {len(items)}"
    self.card_menu_principal.visible = False
    self.column_panel_nuevo_reporte.visible = True

  def button_volver_menu_principal_click(self, **event_args):
    self.column_panel_nuevo_reporte.visible = False
    self.repeating_panel_nuevo_reporte.items = []
    self.card_menu_principal.visible = True

  def button_actualizar_alertas_click(self, **event_args):
    self.button_nuevo_reporte_click()
  
  def folio_nuevo_reporte_click(self, folio, **event_args):
    self.button_volver_menu_principal_click()
    self.card_menu_principal.visible = False
    alerta_registrada = app_tables.alertas_calidad_registros.get(folio=folio, registro_principal=True)
    self.iniciar_formulario(alerta_registrada['id_registro_alerta'])
    self.column_panel_formulario_8d.visible = True

  def button_consultar_reportes_existentes_click(self, **event_args):
    alertas = list(app_tables.alertas_calidad_registros.search(registro_principal=True, status_form_8d=True))
    #alert(f"Alertas encontradas con 8D: {len(alertas)}")
    #for alerta in alertas:
    #  alert(alerta)
    if alertas != None:
      for i in range(len(alertas)):
        alertas[i] = dict(alertas[i])
        registro_8d_base = app_tables.calidad_8d_base.get(registro_principal=True,id_alerta=alertas[i]['id_registro_alerta'])
        alertas[i]['fecha_apertura'] = str(registro_8d_base['fecha_apertura'])
        alertas[i]['etapa_y_status'] = registro_8d_base['etapa_y_status']
      alertas.sort(key=lambda d:d['fecha_apertura'], reverse=True)
    else:
      alertas = []
    self.repeating_panel_reportes_existentes.items = alertas
    self.label_cantidad_reportes_existentes.text = f"REGISTROS DE REPORTES 8D EXISTENTES: {len(alertas)}"
    self.card_menu_principal.visible = False
    self.column_panel_consulta_reportes.visible = True

  def button_volver_menu_principal_2_click(self, **event_args):
    self.column_panel_consulta_reportes.visible = False
    self.repeating_panel_reportes_existentes.items = []
    self.card_menu_principal.visible = True

  def button_actualizar_reportes_8D_click(self, **event_args):
    self.button_consultar_reportes_existentes_click()
  
  def folio_reporte_existente_click(self, folio, **event_args): 
    registro_alerta = app_tables.alertas_calidad_registros.get(folio=folio, registro_principal=True)
    registro_8d_base = app_tables.calidad_8d_base.get(id_alerta=registro_alerta['id_registro_alerta'], registro_principal=True)
    registros_8d = app_tables.calidad_8d_registros.search(id_reporte_8d=app_tables.calidad_8d_base.get(id_alerta=registro_alerta['id_registro_alerta'], registro_principal=True)['id_reporte_8d'])
    botones_alert = [
        ("HISTORIAL DE CAMBIOS","historial"),
        ("ACCEDER AL REPORTE", "reporte")
      ]
    if registro_8d_base['id_pdf'] != None:
      botones_alert.append(("VER REPORTE PDF", "pdf"))
    respuesta = alert(
      content = "",
      title = "OPERACIÓN A REALIZAR",
      buttons = botones_alert
    )
    if respuesta == "historial":
      with Notification("Cargando registros...", title="ESPERA UN MOMENTO"):
        self.column_panel_consulta_reportes.visible = False
        self.button_ver_reporte.visible = False if registro_8d_base['id_pdf'] in ("",None) else True
        self.label_folio_historial.text = folio
        registro_alerta = app_tables.alertas_calidad_registros.get(folio=folio, registro_principal=True)
        registro_8d_base = app_tables.calidad_8d_base.get(id_alerta=registro_alerta['id_registro_alerta'], registro_principal=True)
        
        self.label_ref_lote_copy.text = registro_alerta['lote'].strip()
        self.label_ref_numero_de_parte_copy.text = registro_alerta['numero_de_parte'].strip()
        self.label_ref_cantidad_copy.text = registro_alerta['cantidad']
        self.date_picker_fecha_apertura_copy.date = registro_8d_base['fecha_apertura']
        self.date_picker_fecha_cierre_copy.date = registro_8d_base['fecha_cierre']
        self.label_ref_descripcion_producto_copy.text = registro_alerta['descripcion_producto'].strip()
        areas_involucradas = ""
        for area in registro_alerta['procesos_involucrados']:
          areas_involucradas += area +", "
        self.label_ref_areas_copy.text = areas_involucradas[0:-2]
        self.text_area_ref_defecto_copy.text = registro_alerta['descripcion_problema'].strip()
        self.label_ref_tipo_reporte_copy.text = registro_alerta['clasificacion_alerta'][5:]

        items = []
        for i in range(len(registros_8d)):
          dicc = {}
          #dicc['partida'] = i + 1
          #partida = i + 1
          integrantes = ""
          for item in registros_8d[i]['equipo_de_trabajo']:
            integrantes += f"{item['nombre_integrante']} ({item['departamento']})\n"
          integrantes = integrantes[0:-1]
          #alert(integrantes)
          dicc['integrantes'] = integrantes
          acciones_de_contencion = ""
          for item in registros_8d[i]['acciones_de_contencion']:
            acciones_de_contencion += f"Actividad: {item['actividad']}\nResponsable: {item['responsable']}\nFecha Planeada: {item['fecha_planeada']}\nFecha Alcanzada: {item['fecha_alcanzada']}\n\n"
          acciones_de_contencion = acciones_de_contencion[0:-2]
          #alert(integrantes + '\n\n' + acciones_de_contencion)
          dicc['acciones_de_contencion'] = acciones_de_contencion
          inventarios = ""
          for item in registros_8d[i]['inventarios']:
            inventarios += f"Inventario: {item['inventario']}\nCantidad: {item['cantidad']}\nAcción: {item['accion']}\nDisposición: {item['disposicion']}\n\n"
          inventarios = inventarios[0:-2]
          #alert(inventarios)
          dicc['inventarios'] = inventarios
          analisis_causa_raiz = ""
          for item in registros_8d[i]['analisis_5_porques']:
            analisis_causa_raiz += f"Síntoma: {item['sintoma']}\nPorque 1: {item['porque_1']}\nPorque 2: {item['porque_2']}\nPorque 3: {item['porque_3']}\nPorque 4: {item['porque_4']}\nPorque 5: {item['porque_5']}\nActividad(es): {item['actividades']}\nResultado: {item['resultado']}\n\n"
          analisis_causa_raiz = analisis_causa_raiz[0:-2]
          #alert(analisis_causa_raiz)
          dicc['analisis_causa_raiz'] = analisis_causa_raiz
          dicc['causa_raiz'] = registros_8d[i]['causa_raiz']
          acciones_correctivas = ""
          for item in registros_8d[i]['acciones_correctivas']:
            acciones_correctivas += f"Acción: {item['accion']}\nResponsable: {item['responsable']}\nFecha Planeada: {item['fecha_planeada']}\nFecha Alcanzada: {item['fecha_alcanzada']}\n\n"
          acciones_correctivas = acciones_correctivas[0:-2]
          #alert(acciones_correctivas)
          dicc['acciones_correctivas'] = acciones_correctivas
          validacion_eficacia = ""
          for item in registros_8d[i]['validacion_eficacia']:
            validacion_eficacia += f"Actividad: {item['actividad']}\nResponsable: {item['responsable']}\nFecha Planeada: {item['fecha_planeada']}\nFecha Alcanzada: {item['fecha_alcanzada']}\nCheck: {item['check']}\n\n"
          validacion_eficacia = validacion_eficacia[0:-2]
          #if len(validacion_eficacia) > 0: alert(validacion_eficacia)
          dicc['validacion_eficacia'] = validacion_eficacia
          prevencion_recurrencia = ""
          for item in registros_8d[i]['prevencion_recurrencia']:
            prevencion_recurrencia += f"Acción: {item['accion']}\nResponsable: {item['responsable']}\nFecha Planeada: {item['fecha_planeada']}\nFecha Alcanzada: {item['fecha_alcanzada']}\n\n"
          prevencion_recurrencia = prevencion_recurrencia[0:-2]
          #if len(prevencion_recurrencia) > 0: alert(prevencion_recurrencia)
          dicc['prevencion_recurrencia'] = prevencion_recurrencia
          evidencias = ""
          for item in registros_8d[i]['evidencias']:
            evidencias += f"{item['evidencia']}\n"
          evidencias = evidencias[0:-1]
          dicc['evidencias'] = evidencias
          #if len(evidencias) > 0: alert(evidencias)
          dicc['comentarios'] = registros_8d[i]['comentarios']
          dicc['cambios_realizados'] = registros_8d[i]['cambios_realizados']
          dicc['usuario_que_registra'] = registros_8d[i]['usuario_que_registra']
          dicc['marca_de_tiempo'] = f"{str(registros_8d[i]['marca_de_tiempo'])[0:19]}"
          items.append(dicc)
        items.sort(key=lambda d:d['marca_de_tiempo'], reverse=True)
        self.actualizar_repeating_panel(self.repeating_panel_historial, items, None)
        self.column_panel_historial.visible = True
        
    elif respuesta == "reporte":
      self.button_volver_menu_principal_2_click()
      self.iniciar_formulario(registro_alerta['id_registro_alerta'])
      self.column_panel_formulario_8d.visible = True

    elif respuesta == "pdf":
      alert(VisorPDF(registro_8d_base['id_pdf']), title = f"REPORTE 8D {folio}",large=True)

  def button_volver_menu_principal_3_click(self, **event_args):
    self.limpiar_historial(True)
  
  def limpiar_historial(self, bandera_recarga_consulta_historial, **event_args):
    self.column_panel_historial.visible = False
    self.label_folio_historial.text = ""
    self.label_ref_lote_copy.text = ""
    self.label_ref_numero_de_parte_copy.text = ""
    self.label_ref_cantidad_copy.text = ""
    self.date_picker_fecha_apertura_copy.date = None
    self.date_picker_fecha_cierre_copy.date = None
    self.label_ref_descripcion_producto_copy.text = ""
    self.label_ref_areas_copy.text = ""
    self.text_area_ref_defecto_copy.text = ""
    self.label_ref_tipo_reporte_copy.text = ""
    self.repeating_panel_historial.items = []
    if bandera_recarga_consulta_historial:
      self.button_consultar_reportes_existentes_click()

  def button_acceder_al_reporte_click(self, **event_args):
    self.column_panel_historial.visible = False
    self.iniciar_formulario(app_tables.alertas_calidad_registros.get(folio=self.label_folio_historial.text, registro_principal=True)['id_registro_alerta'])
    self.limpiar_historial(False)
    self.column_panel_formulario_8d.visible = True

  def button_ver_reporte_click(self, **event_args):
    registro_alerta = app_tables.alertas_calidad_registros.get(folio=self.label_folio_historial.text, registro_principal=True)
    registro_8d_base = app_tables.calidad_8d_base.get(id_alerta=registro_alerta['id_registro_alerta'], registro_principal=True)
    alert(VisorPDF(registro_8d_base['id_pdf']), title = f"REPORTE 8D {self.label_ref_folio.text}",large=True)
    
  #----------FUNCIONES USADAS POR DIFERENTES SECCIONES DEL CÓDIGO-----------
  #-------------------------** INICIO **------------------------------------ 
  def actualizar_lista_responsables(self):
    lista_drop_downs_responsables = [
      self.drop_down_responsable,
      self.drop_down_responsable_accion_correctiva,
      self.drop_down_responsable_eficacia_acciones,
      self.drop_down_responsable_prevencion_recurrencia
    ]

    if self.repeating_panel_equipo_de_trabajo.items == None or len(self.repeating_panel_equipo_de_trabajo.items) == 0:
      placeholder_drop_downs_responsables = "-- SIN INTEGRANTES --"
      items_drop_downs_responsables = []
    else:
      placeholder_drop_downs_responsables = "-- ELEGIR RESPONSABLE --"
      items_drop_downs_responsables = sorted([r['nombre_integrante'] for r in list(self.repeating_panel_equipo_de_trabajo.items)])
      
    for drop_down in lista_drop_downs_responsables:
      drop_down.placeholder = placeholder_drop_downs_responsables
      drop_down.items = items_drop_downs_responsables

  
  def depurar_entrada_de_texto(self, componente, ban_mayusculas):
    while "  " in componente.text:
      componente.text = str(componente.text).replace('  ',' ')
    componente.text = str(componente.text).strip()
    if ban_mayusculas:
      componente.text = str(componente.text).upper()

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
    row_panels = repeating_panel.get_components()
    for i in range(len(row_panels)):
      if i % 2 == 0:
        row_panels[i].background = 'theme:Gray 100'
    if label != None:
      label.text = len(items)

  def remover_llave_partida(self, items):
    if items != [] and items != None:
      for i in range(len(items)):
        if 'partida' in items[i].keys():
          del items[i]['partida']
    return items
    #else:
      #return []

  def eliminar_renglon_repeating_panel(self, mensaje_confirmacion, repeating_panel, partida, label_cantidad_registros):
    confirmacion = self.solicitar_confirmacion(mensaje_confirmacion)
    if confirmacion:
      items_iniciales = list(repeating_panel.items)
      items = list(filter(lambda d:d['partida'] != partida, items_iniciales)) #¿Validar por puro nombre o también por depto?
      self.actualizar_repeating_panel(repeating_panel, items, label_cantidad_registros)
    for row_panel in repeating_panel.get_components():
      for componente in row_panel.get_components():
        if type(componente) is Link:
          componente.visible = True
        elif type(componente) is FlowPanel:
          for link in componente.get_components():
            link.visible = True
              
  def editar_renglon_repeating_panel(self, repeating_panel, partida, card_formulario, label_encabezado_formulario, componentes_formulario, button_agregar, column_panel_guardar_cambios):
    indice_renglon_de_interes = partida - 1
    self.pintar_renglon_en_repeating_panel(repeating_panel, indice_renglon_de_interes, True, card_formulario, label_encabezado_formulario)
    item = repeating_panel.items[indice_renglon_de_interes]
    for i in range(len(componentes_formulario)):
      if type(componentes_formulario[i][0]) in (TextBox, TextArea):
        componentes_formulario[i][0].text = item[componentes_formulario[i][1]]
      elif type(componentes_formulario[i][0]) is DropDown:
        componentes_formulario[i][0].selected_value = item[componentes_formulario[i][1]]
      elif type(componentes_formulario[i][0]) is DatePicker:
        componentes_formulario[i][0].date = None if item[componentes_formulario[i][1]] == "Pendiente" else item[componentes_formulario[i][1]]
      elif type(componentes_formulario[i][0]) is CheckBox:
        componentes_formulario[i][0].checked = item[componentes_formulario[i][1]]
    button_agregar.visible = False
    column_panel_guardar_cambios.visible = True

  def pintar_renglon_en_repeating_panel(self, repeating_panel, renglon_de_interes, bandera_pintar, card_entrada, label_encabezado):
    renglones = repeating_panel.get_components()
    for renglon in renglones:
      componentes = renglon.get_components()
      if self.usuario_erp in self.creadores:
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

  def guardar_modificacion_en_repeating_panel(self, repeating_panel, dicc_datos_nuevos, label):
    renglon_de_interes = None
    renglones = repeating_panel.get_components()
    for renglon in renglones:
      if renglon.background == self.color_resaltado:
        renglon_de_interes = renglon
        break
    if repeating_panel is self.repeating_panel_eficacia_acciones:
      j = 3
    else:
      j = 2
    i = renglon_de_interes.get_components()[j].text #[0] = link_eliminar; [1] = link_editar; [2] = check_box si es que hay, de lo contrario "label"_primer_columna; en caso d que exista checkbox en [2], entonces existe [3] = "label"_primer_columna
    items = repeating_panel.items
    dicc_datos_viejos = items[i - 1].copy()
    for llave in dicc_datos_nuevos.keys():
      items[i - 1][llave] = dicc_datos_nuevos[llave]
    self.actualizar_repeating_panel(repeating_panel, items, label)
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
      elif type(componente) is CheckBox:
        componente.checked = False
    button_agregar.visible = True

  #---FUNCIONES CORRESPONDIENTES A OBJETOS GRÁFICOS DE LA INFO BASE---------
  #-------------------------** INICIO **------------------------------------
  def date_picker_fecha_cierre_change(self, **event_args):
    self.date_picker_fecha_cierre.date = self.date_picker_fecha_cierre.date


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
    for row_panel in self.repeating_panel_equipo_de_trabajo.get_components():
      for componente in row_panel.get_components():
        if type(componente) is Link:
          componente.visible = True
    self.text_box_integrante.focus()

  def eliminar_integrante_click(self, referencias, **event_args):
    if self.repeating_panel_acciones_de_contencion.items == None or len(self.repeating_panel_acciones_de_contencion.items) == 0:
      responsables_acciones_de_contencion = []
    else:
      responsables_acciones_de_contencion = [item['responsable'] for item in list(self.repeating_panel_acciones_de_contencion.items)]
    if referencias[1] in responsables_acciones_de_contencion:
      alert(
        content=f"El integrante {referencias[1]} ya tiene actividad(es) asignada(s) en otras secciones de este reporte.\nPara poder eliminar este integrante, primero asigna su(s) actividad(es) a alguien más.",
        title="ACCIÓN DENEGADA",
        large=True
      )
    else:
      self.actualizar_repeating_panel(self.repeating_panel_equipo_de_trabajo, self.repeating_panel_equipo_de_trabajo.items, self.label_cantidad_integrantes)
      self.eliminar_renglon_repeating_panel(
        mensaje_confirmacion = f"¿Confirmas que deseas eliminar a {referencias[1]} de la lista de integrantes?",
        repeating_panel = self.repeating_panel_equipo_de_trabajo,
        partida = referencias[0],
        label_cantidad_registros = self.label_cantidad_integrantes
      )
      self.actualizar_lista_responsables()

  def editar_integrante_click(self, referencias, **event_args):
    confirmacion = True
    integrante_es_responsable = self.evaluar_integrante_como_responsable(referencias[1])
    if integrante_es_responsable:
      confirmacion = self.solicitar_confirmacion(f"El integrante {referencias[1]} ya tiene actividad(es) asignada(s) en otras secciones de este reporte.\nCualquier modificación que sufra el nombre del integrante se verá reflejada en dicha sección.\n\n¿Confirmas que deseas continuar con la edición de datos?")
    if confirmacion:
      self.editar_renglon_repeating_panel(
        repeating_panel = self.repeating_panel_equipo_de_trabajo,
        partida = referencias[0],
        card_formulario = self.card_encabezado_formulario_integrante,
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
    dict_datos_anteriores = self.guardar_modificacion_en_repeating_panel(self.repeating_panel_equipo_de_trabajo, dict_datos_nuevos, self.label_cantidad_integrantes)
    
    self.actualizar_repeating_panel(self.repeating_panel_equipo_de_trabajo, self.repeating_panel_equipo_de_trabajo.items, self.label_cantidad_integrantes)
            
    self.actualizar_lista_responsables()
    lista_repeating_panels_responsables = [
      self.repeating_panel_acciones_de_contencion,
      self.repeating_panel_acciones_correctivas,
      self.repeating_panel_eficacia_acciones,
      self.repeating_panel_prevencion_recurrencia
    ]
            
    for repeating_panel in lista_repeating_panels_responsables:
      items = list(repeating_panel.items)
      for i in range(len(items)):
        if items[i]['responsable'] == dict_datos_anteriores['nombre_integrante']:
          items[i]['responsable'] = self.text_box_integrante.text
      self.actualizar_repeating_panel(repeating_panel,items,None)
      for row_panel in repeating_panel.get_components():
        for componente in row_panel.get_components():
          if type(componente) is Link:
            componente.visible = True
      
    self.button_cancelar_cambios_integrante_click()

  def button_cancelar_cambios_integrante_click(self, **event_args):
    self.cancelar_modificacion_en_repeating_panel(
      self.repeating_panel_equipo_de_trabajo,
      self.card_encabezado_formulario_integrante,
      self.label_encabezado_formulario_integrante,
      [
        self.text_box_integrante,
        self.drop_down_departamento
      ],
      self.button_agregar_integrante_equipo_de_trabajo,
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

  def evaluar_integrante_como_responsable(self, integrante):
    lista_integrantes_con_actividades_asignadas = [item['responsable'] for item in list(self.repeating_panel_acciones_de_contencion.items)]
    lista_integrantes_con_actividades_asignadas.append([item['responsable'] for item in list(self.repeating_panel_acciones_correctivas.items)])
    lista_integrantes_con_actividades_asignadas.append([item['responsable'] for item in list(self.repeating_panel_eficacia_acciones.items)])
    lista_integrantes_con_actividades_asignadas.append([item['responsable'] for item in list(self.repeating_panel_prevencion_recurrencia.items)])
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
    self.date_picker_fecha_planeada.date = self.date_picker_fecha_planeada.date
    self.evaluar_boton_aniadir_actividad()

  def date_picker_fecha_alcanzada_change(self, **event_args):
    self.date_picker_fecha_alcanzada.date = self.date_picker_fecha_alcanzada.date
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
    for row_panel in self.repeating_panel_acciones_de_contencion.get_components():
      for componente in row_panel.get_components():
        if type(componente) is Link:
          componente.visible = True
    self.text_area_actividad.text = ""
    self.drop_down_responsable.selected_value = None
    self.date_picker_fecha_planeada.date = None
    self.date_picker_fecha_alcanzada.date = None
    self.evaluar_boton_aniadir_actividad()
    self.text_area_actividad.focus()

  def eliminar_actividad_click(self, referencia, **event_args):
    self.actualizar_repeating_panel(self.repeating_panel_acciones_de_contencion, self.repeating_panel_acciones_de_contencion.items, self.label_cantidad_actividades)
    self.eliminar_renglon_repeating_panel(
        mensaje_confirmacion = f"¿Confirmas que deseas eliminar la actividad {referencia} de la lista de acciones de contención?",
        repeating_panel = self.repeating_panel_acciones_de_contencion,
        partida = referencia,
        label_cantidad_registros = self.label_cantidad_actividades
      )

  def editar_actividad_click(self, referencia, **event_args):
    self.editar_renglon_repeating_panel(
      repeating_panel = self.repeating_panel_acciones_de_contencion,
      partida = referencia,
      card_formulario = self.card_encabezado_formulario_actividad,
      label_encabezado_formulario = self.label_encabezado_formulario_actividad,
      componentes_formulario = [
        [self.text_area_actividad, "actividad"],
        [self.drop_down_responsable, "responsable"],
        [self.date_picker_fecha_planeada, "fecha_planeada"],
        [self.date_picker_fecha_alcanzada, "fecha_alcanzada"]
      ],
      button_agregar = self.button_agregar_accion_de_contencion,
      column_panel_guardar_cambios = self.column_panel_guardar_cambios_actividad
    )
    if self.usuario_erp in self.validadores:
      self.date_picker_fecha_alcanzada.enabled = True
    self.evaluar_boton_aniadir_actividad()

  def button_guardar_cambios_actividad_click(self, **event_args):
    dict_datos_nuevos = {
      "actividad": self.text_area_actividad.text,
      "responsable": self.drop_down_responsable.selected_value,
      "fecha_planeada": f"{self.date_picker_fecha_planeada.date}",
      "fecha_alcanzada": f"{self.date_picker_fecha_alcanzada.date}" if self.date_picker_fecha_alcanzada.date != None else "Pendiente"
    }
    dict_datos_anteriores = self.guardar_modificacion_en_repeating_panel(self.repeating_panel_acciones_de_contencion, dict_datos_nuevos, self.label_cantidad_actividades)
    self.actualizar_repeating_panel(self.repeating_panel_acciones_de_contencion, self.repeating_panel_acciones_de_contencion.items, self.label_cantidad_actividades)
    self.button_cancelar_cambios_actividad_click()

  def button_cancelar_cambios_actividad_click(self, **event_args):
    self.cancelar_modificacion_en_repeating_panel(
      self.repeating_panel_acciones_de_contencion,
      self.card_encabezado_formulario_actividad,
      self.label_encabezado_formulario_actividad,
      [
        self.text_area_actividad,
        self.drop_down_responsable,
        self.date_picker_fecha_planeada,
        self.date_picker_fecha_alcanzada
      ],
      self.button_agregar_accion_de_contencion,
      self.column_panel_guardar_cambios_actividad
    )
    self.evaluar_boton_aniadir_actividad()
    if self.usuario_erp in self.validadores:
      self.date_picker_fecha_alcanzada.enabled = False
    
    
  #----------FUNCIONES LLAMADAS DE DIFERENTES PARTES DEL PASO 3A ------------
  #-------------------------** INICIO **------------------------------------
  def evaluar_boton_aniadir_actividad(self):
    if len(self.text_area_actividad.text) > 0 and self.drop_down_responsable.selected_value != None and self.date_picker_fecha_planeada.date != None:
      self.button_agregar_accion_de_contencion.enabled = True
    else:
      self.button_agregar_accion_de_contencion.enabled = False
    self.button_guardar_cambios_actividad.enabled = self.button_agregar_accion_de_contencion.enabled
    

  #--------FUNCIONES CORRESPONDIENTES A OBJETOS GRÁFICOS DEL PASO 3B -------
  #-------------------------** INICIO **------------------------------------
  def text_box_inventario_lost_focus(self, **event_args):
    self.depurar_entrada_de_texto(self.text_box_inventario, False)

  def text_box_inventario_change(self, **event_args):
    self.evaluar_boton_aniadir_inventario()

  def text_box_inventario_cantidad_lost_focus(self, **event_args):
    if self.text_box_inventario_cantidad.text != None:
      self.text_box_inventario_cantidad.text = int(self.text_box_inventario_cantidad.text)
      if self.text_box_inventario_cantidad.text <= 0:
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
    for row_panel in self.repeating_panel_inventarios.get_components():
      for componente in row_panel.get_components():
        if type(componente) is Link:
          componente.visible = True
    self.evaluar_boton_aniadir_inventario()
    self.text_box_inventario.focus()

  def eliminar_inventario_click(self, referencia, **event_args):
    self.actualizar_repeating_panel(self.repeating_panel_inventarios, self.repeating_panel_inventarios.items, self.label_cantidad_inventarios)
    self.eliminar_renglon_repeating_panel(
        mensaje_confirmacion = f"¿Confirmas que deseas eliminar el registro {referencia} de la lista de inventarios?",
        repeating_panel = self.repeating_panel_inventarios,
        partida = referencia,
        label_cantidad_registros = self.label_cantidad_inventarios
      )

  def editar_inventario_click(self, referencia, **event_args):
    self.editar_renglon_repeating_panel(
      repeating_panel = self.repeating_panel_inventarios,
      partida = referencia,
      card_formulario = self.card_formulario_inventario,
      label_encabezado_formulario = self.label_encabezado_formulario_inventario,
      componentes_formulario = [
        [self.text_box_inventario, "inventario"],
        [self.text_box_inventario_cantidad, "cantidad"],
        [self.text_area_accion, "accion"],
        [self.text_box_inventario_disposicion, "disposicion"]
      ],
      button_agregar = self.button_agregar_inventario,
      column_panel_guardar_cambios = self.column_panel_guardar_cambios_inventario
    )
    self.evaluar_boton_aniadir_inventario()

  def button_guardar_cambios_inventario_click(self, **event_args):
    dict_datos_nuevos = {
      "inventario": self.text_box_inventario.text,
      "cantidad": self.text_box_inventario_cantidad.text,
      "accion": self.text_area_accion.text,
      "disposicion": self.text_box_inventario_disposicion.text
    }
    dict_datos_anteriores = self.guardar_modificacion_en_repeating_panel(self.repeating_panel_inventarios, dict_datos_nuevos, self.label_cantidad_inventarios)
    self.button_cancelar_cambios_inventario_click()

  def button_cancelar_cambios_inventario_click(self, **event_args):
    self.cancelar_modificacion_en_repeating_panel(
      self.repeating_panel_inventarios,
      self.card_formulario_inventario,
      self.label_encabezado_formulario_inventario,
      [
        self.text_box_inventario,
        self.text_box_inventario_cantidad,
        self.text_area_accion,
        self.text_box_inventario_disposicion
      ],
      self.button_agregar_inventario,
      self.column_panel_guardar_cambios_inventario
    )
    self.evaluar_boton_aniadir_inventario()

  #----------FUNCIONES LLAMADAS DE DIFERENTES PARTES DEL PASO 3B ------------
  #-------------------------** INICIO **------------------------------------
  def evaluar_boton_aniadir_inventario(self):
    if len(self.text_box_inventario.text) > 0 and self.text_box_inventario_cantidad.text != None and len(self.text_area_accion.text) > 0 and len(self.text_box_inventario_disposicion.text) > 0:
      self.button_agregar_inventario.enabled = True
    else:
      self.button_agregar_inventario.enabled = False
    self.button_guardar_cambios_inventario.enabled = self.button_agregar_inventario.enabled

  def depuracion_fechas_para_almacenamiento_en_datatables(self, lista):
    lista_aux = []
    for item in lista:
      for k,v in item.items():
        if isinstance(v,datetime) or isinstance(v,date):
          item[k] = f"{v}"
      lista_aux.append(item)
    return lista_aux

  #--------FUNCIONES CORRESPONDIENTES A OBJETOS GRÁFICOS DEL PASO 4 -------
  #-------------------------** INICIO **------------------------------------
  def aniadir_causa_raiz_click(self, datos, **event_args):
    items = list(self.repeating_panel_causa_raiz.items)
    items.append(datos)
    self.actualizar_repeating_panel(self.repeating_panel_causa_raiz, items, self.label_cantidad_sintomas)
    for row_panel in self.repeating_panel_causa_raiz.get_components():
      for componente in row_panel.get_components():
        if type(componente) is FlowPanel:
          for link in componente.get_components():
            link.visible = True
    
  
  def eliminar_causa_raiz_click(self, partida_a_eliminar, **event_args):
    items = list(self.repeating_panel_causa_raiz.items)
    del items[partida_a_eliminar - 1]
    self.actualizar_repeating_panel(self.repeating_panel_causa_raiz, items, self.label_cantidad_sintomas)
    for row_panel in self.repeating_panel_causa_raiz.get_components():
      for componente in row_panel.get_components():
        if type(componente) is Link:
          componente.visible = True
        elif type(componente) is FlowPanel:
          for link in componente.get_components():
            link.visible = True

  def editar_causa_raiz_click(self, datos_actualizados, **event_args):
    items = list(self.repeating_panel_causa_raiz.items)
    items[datos_actualizados['partida'] - 1] = datos_actualizados
    self.actualizar_repeating_panel(self.repeating_panel_causa_raiz, items, self.label_cantidad_sintomas)
    for row_panel in self.repeating_panel_causa_raiz.get_components():
      for componente in row_panel.get_components():
        if type(componente) is Link:
          componente.visible = True
        elif type(componente) is FlowPanel:
          for link in componente.get_components():
            link.visible = True

  #--------FUNCIONES CORRESPONDIENTES A OBJETOS GRÁFICOS DEL PASO 5 -------
  #-------------------------** INICIO **------------------------------------
  def text_area_accion_correctiva_lost_focus(self, **event_args):
    self.depurar_entrada_de_texto(self.text_area_actividad, False)

  def text_area_accion_correctiva_change(self, **event_args):
    self.evaluar_boton_aniadir_accion_correctiva()

  def drop_down_responsable_accion_correctiva_change(self, **event_args):
    self.evaluar_boton_aniadir_accion_correctiva()

  def date_picker_fecha_planeada_accion_correctiva_change(self, **event_args):
    self.date_picker_fecha_planeada_accion_correctiva.date = self.date_picker_fecha_planeada_accion_correctiva.date
    self.evaluar_boton_aniadir_accion_correctiva()

  def date_picker_fecha_alcanzada_accion_correctiva_change(self, **event_args):
    self.date_picker_fecha_alcanzada_accion_correctiva.date = self.date_picker_fecha_alcanzada_accion_correctiva.date
    self.evaluar_boton_aniadir_accion_correctiva()

  def button_agregar_accion_correctiva_click(self, **event_args):
    items = list(self.repeating_panel_acciones_correctivas.items)
    items.append(
      {
        "accion": self.text_area_accion_correctiva.text,
        "responsable": self.drop_down_responsable_accion_correctiva.selected_value,
        "fecha_planeada": f"{self.date_picker_fecha_planeada_accion_correctiva.date}",
        "fecha_alcanzada": f"{self.date_picker_fecha_alcanzada_accion_correctiva.date}" if self.date_picker_fecha_alcanzada_accion_correctiva.date != None else "Pendiente"
      }
    )
    self.actualizar_repeating_panel(self.repeating_panel_acciones_correctivas, items, self.label_cantidad_actividades)
    for row_panel in self.repeating_panel_acciones_correctivas.get_components():
      for componente in row_panel.get_components():
        if type(componente) is Link:
          componente.visible = True
    self.text_area_accion_correctiva.text = ""
    self.drop_down_responsable_accion_correctiva.selected_value = None
    self.date_picker_fecha_planeada_accion_correctiva.date = None
    self.date_picker_fecha_alcanzada_accion_correctiva.date = None
    self.evaluar_boton_aniadir_accion_correctiva()
    self.text_area_accion_correctiva.focus()

  def eliminar_accion_correctiva_click(self, referencia, **event_args):
    self.actualizar_repeating_panel(self.repeating_panel_acciones_correctivas, self.repeating_panel_acciones_correctivas.items, self.label_cantidad_acciones_correctivas)
    self.eliminar_renglon_repeating_panel(
        mensaje_confirmacion = f"¿Confirmas que deseas eliminar la entrada {referencia} de la lista de acciones correctivas?",
        repeating_panel = self.repeating_panel_acciones_correctivas,
        partida = referencia,
        label_cantidad_registros = self.label_cantidad_acciones_correctivas
      )

  def editar_accion_correctiva_click(self, referencia, **event_args):
    self.editar_renglon_repeating_panel(
      repeating_panel = self.repeating_panel_acciones_correctivas,
      partida = referencia,
      card_formulario = self.card_encabezado_formulario_acciones_correctivas,
      label_encabezado_formulario = self.label_encabezado_formulario_acciones_correctivas,
      componentes_formulario = [
        [self.text_area_accion_correctiva, "accion"],
        [self.drop_down_responsable_accion_correctiva, "responsable"],
        [self.date_picker_fecha_planeada_accion_correctiva, "fecha_planeada"],
        [self.date_picker_fecha_alcanzada_accion_correctiva, "fecha_alcanzada"],
        #[self.check_box_check, 'check']
      ],
      button_agregar = self.button_agregar_accion_correctiva,
      column_panel_guardar_cambios = self.column_panel_guardar_cambios_accion_correctiva
    )
    self.evaluar_boton_aniadir_accion_correctiva()
    if self.usuario_erp in self.validadores:
      self.date_picker_fecha_alcanzada_accion_correctiva.enabled = True

  def button_guardar_cambios_accion_correctiva_click(self, **event_args):
    dict_datos_nuevos = {
      "accion": self.text_area_accion_correctiva.text,
      "responsable": self.drop_down_responsable_accion_correctiva.selected_value,
      "fecha_planeada": f"{self.date_picker_fecha_planeada_accion_correctiva.date}",
      "fecha_alcanzada": f"{self.date_picker_fecha_alcanzada_accion_correctiva.date}" if self.date_picker_fecha_alcanzada_accion_correctiva.date != None else "Pendiente",
    }
    dict_datos_anteriores = self.guardar_modificacion_en_repeating_panel(self.repeating_panel_acciones_correctivas, dict_datos_nuevos,self.label_cantidad_acciones_correctivas)
    self.button_cancelar_cambios_accion_correctiva_click()
    
  def button_cancelar_cambios_accion_correctiva_click(self, **event_args):
    self.cancelar_modificacion_en_repeating_panel(
      self.repeating_panel_acciones_correctivas,
      self.card_encabezado_formulario_acciones_correctivas,
      self.label_encabezado_formulario_acciones_correctivas,
      [
        self.text_area_accion_correctiva,
        self.drop_down_responsable_accion_correctiva,
        self.date_picker_fecha_planeada_accion_correctiva,
        self.date_picker_fecha_alcanzada_accion_correctiva
      ],
      self.button_agregar_accion_correctiva,
      self.column_panel_guardar_cambios_accion_correctiva
    )
    self.evaluar_boton_aniadir_accion_correctiva()
    if self.usuario_erp in self.validadores:
      self.date_picker_fecha_alcanzada_accion_correctiva.enabled = False

  #----------FUNCIONES LLAMADAS DE DIFERENTES PARTES DEL PASO 5 ------------
  #-------------------------** INICIO **------------------------------------
  def evaluar_boton_aniadir_accion_correctiva(self):
    if len(self.text_area_accion_correctiva.text) > 0 and self.drop_down_responsable_accion_correctiva.selected_value != None and self.date_picker_fecha_planeada_accion_correctiva.date != None:
      self.button_agregar_accion_correctiva.enabled = True
    else:
      self.button_agregar_accion_correctiva.enabled = False
    self.button_guardar_cambios_accion_correctiva.enabled = self.button_agregar_accion_correctiva.enabled


  #--------FUNCIONES CORRESPONDIENTES A OBJETOS GRÁFICOS DEL PASO 6 -------
  #-------------------------** INICIO **------------------------------------
  def text_area_eficacia_acciones_lost_focus(self, **event_args):
    self.depurar_entrada_de_texto(self.text_area_eficacia_acciones, False)

  def text_area_eficacia_acciones_change(self, **event_args):
    self.evaluar_boton_aniadir_eficacia_acciones()

  def drop_down_responsable_eficacia_acciones_change(self, **event_args):
    self.evaluar_boton_aniadir_eficacia_acciones()

  def date_picker_fecha_planeada_eficacia_acciones_change(self, **event_args):
    self.date_picker_fecha_planeada_eficacia_acciones.date = self.date_picker_fecha_planeada_eficacia_acciones.date
    self.evaluar_boton_aniadir_eficacia_acciones()

  def date_picker_fecha_alcanzada_eficacia_acciones_change(self, **event_args):
    self.date_picker_fecha_alcanzada_eficacia_acciones.date = self.date_picker_fecha_alcanzada_eficacia_acciones.date
    self.evaluar_boton_aniadir_eficacia_acciones()

  def button_agregar_eficacia_acciones_click(self, **event_args):
    items = list(self.repeating_panel_eficacia_acciones.items)
    items.append(
      {
        "actividad": self.text_area_eficacia_acciones.text,
        "responsable": self.drop_down_responsable_eficacia_acciones.selected_value,
        "fecha_planeada": f"{self.date_picker_fecha_planeada_eficacia_acciones.date}",
        "fecha_alcanzada": f"{self.date_picker_fecha_alcanzada_eficacia_acciones.date}" if self.date_picker_fecha_alcanzada_eficacia_acciones.date != None else "Pendiente",
        "check": self.check_box_check.checked
      }
    )
    self.actualizar_repeating_panel(self.repeating_panel_eficacia_acciones, items, self.label_cantidad_eficacia_acciones)
    for row_panel in self.repeating_panel_eficacia_acciones.get_components():
      for componente in row_panel.get_components():
        if type(componente) is Link:
          componente.visible = True
    self.text_area_eficacia_acciones.text = ""
    self.drop_down_responsable_eficacia_acciones.selected_value = None
    self.date_picker_fecha_planeada_eficacia_acciones.date = None
    self.date_picker_fecha_alcanzada_eficacia_acciones.date = None
    self.check_box_check.checked = False
    self.evaluar_boton_aniadir_eficacia_acciones()
    self.text_area_eficacia_acciones.focus()

  def eliminar_eficacia_acciones_click(self, referencia, **event_args):
    self.actualizar_repeating_panel(self.repeating_panel_eficacia_acciones, self.repeating_panel_eficacia_acciones.items, self.label_cantidad_eficacia_acciones)
    self.eliminar_renglon_repeating_panel(
        mensaje_confirmacion = f"¿Confirmas que deseas eliminar la entrada {referencia} de la lista de actividades de validación de eficacia de acciones correctivas?",
        repeating_panel = self.repeating_panel_eficacia_acciones,
        partida = referencia,
        label_cantidad_registros = self.label_cantidad_eficacia_acciones
      )

  def editar_eficacia_acciones_click(self, referencia, **event_args):
    self.editar_renglon_repeating_panel(
      repeating_panel = self.repeating_panel_eficacia_acciones,
      partida = referencia,
      card_formulario = self.card_encabezado_formulario_eficacia_acciones,
      label_encabezado_formulario = self.label_encabezado_formulario_eficacia_acciones,
      componentes_formulario = [
        [self.text_area_eficacia_acciones, "actividad"],
        [self.drop_down_responsable_eficacia_acciones, "responsable"],
        [self.date_picker_fecha_planeada_eficacia_acciones, "fecha_planeada"],
        [self.date_picker_fecha_alcanzada_eficacia_acciones, "fecha_alcanzada"],
        [self.check_box_check, "check"]
      ],
      button_agregar = self.button_agregar_eficacia_acciones,
      column_panel_guardar_cambios = self.column_panel_guardar_cambios_eficacia_acciones
    )
    self.evaluar_boton_aniadir_eficacia_acciones()
    if self.usuario_erp in self.validadores:
      self.date_picker_fecha_alcanzada_eficacia_acciones.enabled = True
      self.check_box_check.enabled = True

  def button_guardar_cambios_eficacia_acciones_click(self, **event_args):
    dict_datos_nuevos = {
      "actividad": self.text_area_eficacia_acciones.text,
      "responsable": self.drop_down_responsable_eficacia_acciones.selected_value,
      "fecha_planeada": f"{self.date_picker_fecha_planeada_eficacia_acciones.date}",
      "fecha_alcanzada": f"{self.date_picker_fecha_alcanzada_eficacia_acciones.date}" if self.date_picker_fecha_alcanzada_eficacia_acciones.date != None else "Pendiente",
      'check': self.check_box_check.checked
    }
    dict_datos_anteriores = self.guardar_modificacion_en_repeating_panel(self.repeating_panel_eficacia_acciones, dict_datos_nuevos,self.label_cantidad_eficacia_acciones)
    self.button_cancelar_cambios_eficacia_acciones_click()
    
  def button_cancelar_cambios_eficacia_acciones_click(self, **event_args):
    self.cancelar_modificacion_en_repeating_panel(
      self.repeating_panel_eficacia_acciones,
      self.card_encabezado_formulario_eficacia_acciones,
      self.label_encabezado_formulario_eficacia_acciones,
      [
        self.text_area_eficacia_acciones,
        self.drop_down_responsable_eficacia_acciones,
        self.date_picker_fecha_planeada_eficacia_acciones,
        self.date_picker_fecha_alcanzada_eficacia_acciones,
        self.check_box_check
      ],
      self.button_agregar_eficacia_acciones,
      self.column_panel_guardar_cambios_eficacia_acciones
    )
    self.evaluar_boton_aniadir_eficacia_acciones()
    if self.usuario_erp in self.validadores:
      self.date_picker_fecha_alcanzada_eficacia_acciones.enabled = False
      self.check_box_check.enabled = False

  #----------FUNCIONES LLAMADAS DE DIFERENTES PARTES DEL PASO 6 ------------
  #-------------------------** INICIO **------------------------------------
  def evaluar_boton_aniadir_eficacia_acciones(self):
    if len(self.text_area_eficacia_acciones.text) > 0 and self.drop_down_responsable_eficacia_acciones.selected_value != None and self.date_picker_fecha_planeada_eficacia_acciones.date != None:
      self.button_agregar_eficacia_acciones.enabled = True
    else:
      self.button_agregar_eficacia_acciones.enabled = False
    self.button_guardar_cambios_eficacia_acciones.enabled = self.button_agregar_eficacia_acciones.enabled

  #--------FUNCIONES CORRESPONDIENTES A OBJETOS GRÁFICOS DEL PASO 7 -------
  #-------------------------** INICIO **------------------------------------
  def text_area_prevencion_recurrencia_lost_focus(self, **event_args):
    self.depurar_entrada_de_texto(self.text_area_prevencion_recurrencia, False)

  def text_area_prevencion_recurrencia_change(self, **event_args):
    self.evaluar_boton_aniadir_prevencion_recurrencia()

  def drop_down_responsable_prevencion_recurrencia_change(self, **event_args):
    self.evaluar_boton_aniadir_prevencion_recurrencia()

  def date_picker_fecha_planeada_prevencion_recurrencia_change(self, **event_args):
    self.date_picker_fecha_planeada_prevencion_recurrencia.date = self.date_picker_fecha_planeada_prevencion_recurrencia.date
    self.evaluar_boton_aniadir_prevencion_recurrencia()

  def date_picker_fecha_alcanzada_prevencion_recurrencia_change(self, **event_args):
    self.date_picker_fecha_alcanzada_prevencion_recurrencia.date = self.date_picker_fecha_alcanzada_prevencion_recurrencia.date
    self.evaluar_boton_aniadir_prevencion_recurrencia()

  def button_agregar_prevencion_recurrencia_click(self, **event_args):
    items = list(self.repeating_panel_prevencion_recurrencia.items)
    items.append(
      {
        "accion": self.text_area_prevencion_recurrencia.text,
        "responsable": self.drop_down_responsable_prevencion_recurrencia.selected_value,
        "fecha_planeada": f"{self.date_picker_fecha_planeada_prevencion_recurrencia.date}",
        "fecha_alcanzada": f"{self.date_picker_fecha_alcanzada_prevencion_recurrencia.date}" if self.date_picker_fecha_alcanzada_prevencion_recurrencia.date != None else "Pendiente"
      }
    )
    self.actualizar_repeating_panel(self.repeating_panel_prevencion_recurrencia, items, self.label_cantidad_prevencion_recurrencia)
    for row_panel in self.repeating_panel_prevencion_recurrencia.get_components():
      for componente in row_panel.get_components():
        if type(componente) is Link:
          componente.visible = True
    self.text_area_prevencion_recurrencia.text = ""
    self.drop_down_responsable_prevencion_recurrencia.selected_value = None
    self.date_picker_fecha_planeada_prevencion_recurrencia.date = None
    self.date_picker_fecha_alcanzada_prevencion_recurrencia.date = None
    self.evaluar_boton_aniadir_prevencion_recurrencia()
    self.text_area_prevencion_recurrencia.focus()

  def eliminar_prevencion_recurrencia_click(self, referencia, **event_args):
    self.actualizar_repeating_panel(self.repeating_panel_prevencion_recurrencia, self.repeating_panel_prevencion_recurrencia.items, self.label_cantidad_prevencion_recurrencia)
    self.eliminar_renglon_repeating_panel(
        mensaje_confirmacion = f"¿Confirmas que deseas eliminar la entrada {referencia} de la lista de acciones de prevención de recurrencias?",
        repeating_panel = self.repeating_panel_prevencion_recurrencia,
        partida = referencia,
        label_cantidad_registros = self.label_cantidad_prevencion_recurrencia
      )

  def editar_prevencion_recurrencia_click(self, referencia, **event_args):
    self.editar_renglon_repeating_panel(
      repeating_panel = self.repeating_panel_prevencion_recurrencia,
      partida = referencia,
      card_formulario = self.card_encabezado_formulario_prevencion_recurrencia,
      label_encabezado_formulario = self.label_encabezado_formulario_prevencion_recurrencia,
      componentes_formulario = [
        [self.text_area_prevencion_recurrencia, "accion"],
        [self.drop_down_responsable_prevencion_recurrencia, "responsable"],
        [self.date_picker_fecha_planeada_prevencion_recurrencia, "fecha_planeada"],
        [self.date_picker_fecha_alcanzada_prevencion_recurrencia, "fecha_alcanzada"]
      ],
      button_agregar = self.button_agregar_prevencion_recurrencia,
      column_panel_guardar_cambios = self.column_panel_guardar_cambios_prevencion_recurrencia
    )
    self.evaluar_boton_aniadir_prevencion_recurrencia()
    if self.usuario_erp in self.validadores:
      self.date_picker_fecha_alcanzada_prevencion_recurrencia.enabled = True

  def button_guardar_cambios_prevencion_recurrencia_click(self, **event_args):
    dict_datos_nuevos = {
      "accion": self.text_area_prevencion_recurrencia.text,
      "responsable": self.drop_down_responsable_prevencion_recurrencia.selected_value,
      "fecha_planeada": f"{self.date_picker_fecha_planeada_prevencion_recurrencia.date}",
      "fecha_alcanzada": f"{self.date_picker_fecha_alcanzada_prevencion_recurrencia.date}" if self.date_picker_fecha_alcanzada_prevencion_recurrencia.date != None else "Pendiente"
    }
    dict_datos_anteriores = self.guardar_modificacion_en_repeating_panel(self.repeating_panel_prevencion_recurrencia, dict_datos_nuevos,self.label_cantidad_prevencion_recurrencia)
    self.button_cancelar_cambios_prevencion_recurrencia_click()
    
  def button_cancelar_cambios_prevencion_recurrencia_click(self, **event_args):
    self.cancelar_modificacion_en_repeating_panel(
      self.repeating_panel_prevencion_recurrencia,
      self.card_encabezado_formulario_prevencion_recurrencia,
      self.label_encabezado_formulario_prevencion_recurrencia,
      [
        self.text_area_prevencion_recurrencia,
        self.drop_down_responsable_prevencion_recurrencia,
        self.date_picker_fecha_planeada_prevencion_recurrencia,
        self.date_picker_fecha_alcanzada_prevencion_recurrencia
      ],
      self.button_agregar_prevencion_recurrencia,
      self.column_panel_guardar_cambios_prevencion_recurrencia
    )
    self.evaluar_boton_aniadir_prevencion_recurrencia()
    if self.usuario_erp in self.validadores:
      self.date_picker_fecha_alcanzada_prevencion_recurrencia.enabled = False

  #----------FUNCIONES LLAMADAS DE DIFERENTES PARTES DEL PASO 7 ------------
  #-------------------------** INICIO **------------------------------------
  def evaluar_boton_aniadir_prevencion_recurrencia(self):
    if len(self.text_area_prevencion_recurrencia.text) > 0 and self.drop_down_responsable_prevencion_recurrencia.selected_value != None and self.date_picker_fecha_planeada_prevencion_recurrencia.date != None:
      self.button_agregar_prevencion_recurrencia.enabled = True
    else:
      self.button_agregar_prevencion_recurrencia.enabled = False
    self.button_guardar_cambios_prevencion_recurrencia.enabled = self.button_agregar_prevencion_recurrencia.enabled

  def file_loader_evidencias_change(self, file, **event_args):
    self.file_loader_evidencias.text = "Subir Archivo"
    if len(self.file_loader_evidencias.files) > 0:
      self.files_evidencias.append(self.file_loader_evidencias.file)
      """
      nombres_archivos = ""
      for i in range(len(self.files_evidencias)):
        nombres_archivos += "\n" + self.files_evidencias[i].name
      alert(nombres_archivos)
      """
      items = list(self.repeating_panel_evidencias.items)
      items.append(
        {
          #"partida":len(items) + 1,
          "evidencia":self.files_evidencias[-1].name,
          "fecha":str(datetime.now())[0:19]
        }
      )
      self.actualizar_repeating_panel(self.repeating_panel_evidencias, items, self.label_cantidad_evidencias)
      for row_panel in self.repeating_panel_evidencias.get_components():
        for componente in row_panel.get_components():
          if type(componente) is Link:
            componente.visible = True
      
  def click_en_evidencia(self, partida, **event_args):
    #with Notification("Por favor espera...", title="PREPARANDO DESCARGA"):
      #anvil.media.download(self.files_evidencias[partida - 1])
    extension = self.files_evidencias[partida - 1].name.split(".")[-1].lower()
    if extension in ("bmp","jpeg","jpg","png","tiff","svg","mp4","mpeg","mov","wmv","avi","pdf"):
      res = alert(
        content = VisorEvidencias(self.files_evidencias[partida - 1], extension),
        title = self.files_evidencias[partida - 1].name,
        buttons = [
          ("DESCARGAR",True),
          ("CERRAR", False)
        ],
        large=True
      )
      if res:
        anvil.media.download(self.files_evidencias[partida - 1])
    else:
      anvil.media.download(self.files_evidencias[partida - 1])
    
    
  def eliminar_evidencia(self, partida, **event_args):
    self.actualizar_repeating_panel(self.repeating_panel_evidencias, self.repeating_panel_evidencias.items, self.label_cantidad_evidencias)
    cantidad_inicial_items = int(self.label_cantidad_evidencias.text)
    self.eliminar_renglon_repeating_panel(
      mensaje_confirmacion = f"¿Confirmas que deseas eliminar el archivo {self.repeating_panel_evidencias.items[partida-1]['evidencia']} de la lista de evidencias?",
      repeating_panel = self.repeating_panel_evidencias,
      partida = partida,
      label_cantidad_registros = self.label_cantidad_evidencias
    )
    if len(self.repeating_panel_evidencias.items) < cantidad_inicial_items:
      del self.files_evidencias[partida - 1]


  def button_8D_1_guardar_progreso_click(self, **event_args):
    self.guardar_progreso(False)
    self.registro_8d_etapa01['comentarios'] = "Guardado sin envío a validación."
    self.button_8D_volver_click()

  def guardar_progreso(self, ban_validacion,**event_args):
    with Notification("Por favor espere...", title="PROCESANDO DATOS PARA ALMACENAMIENTO"):
      lista_actual_equipo_de_trabajo = self.remover_llave_partida(list(self.repeating_panel_equipo_de_trabajo.items))
      lista_actual_acciones_de_contencion = self.remover_llave_partida(list(self.repeating_panel_acciones_de_contencion.items))
      #lista_actual_acciones_de_contencion = self.depuracion_fechas_para_almacenamiento_en_datatables(lista_actual_acciones_de_contencion)
      #alert(lista_actual_acciones_de_contencion)
      lista_actual_inventarios = self.remover_llave_partida(list(self.repeating_panel_inventarios.items))
      lista_actual_5_porques = self.remover_llave_partida(list(self.repeating_panel_causa_raiz.items))
      lista_actual_acciones_correctivas = self.remover_llave_partida(list(self.repeating_panel_acciones_correctivas.items))
      lista_actual_validacion_eficacia = self.remover_llave_partida(list(self.repeating_panel_eficacia_acciones.items))
      lista_actual_prevencion_recurrencia = self.remover_llave_partida(list(self.repeating_panel_prevencion_recurrencia.items))
      lista_actual_evidencias = self.remover_llave_partida(list(self.repeating_panel_evidencias.items))
      cambios_realizados = ""
      if lista_actual_equipo_de_trabajo != self.registro_8d_etapa01['equipo_de_trabajo']:
        cambios_realizados += "•Equipo de trabajo.\n"
      if lista_actual_acciones_de_contencion != self.registro_8d_etapa01['acciones_de_contencion']:
        cambios_realizados += "•Acciones de contención.\n"
      if lista_actual_inventarios != self.registro_8d_etapa01['inventarios']:
        cambios_realizados += "•Inventarios.\n"
      if lista_actual_5_porques != self.registro_8d_etapa01['analisis_5_porques']:
        cambios_realizados += "•Análisis 5 Porqué.\n"
      if self.text_area_causa_raiz.text != self.registro_8d_etapa01['causa_raiz']:
        cambios_realizados += "•Causa Raíz.\n"
      if lista_actual_acciones_correctivas != self.registro_8d_etapa01['acciones_correctivas']:
        cambios_realizados += "•Acciones Correctivas.\n"
      if lista_actual_validacion_eficacia != self.registro_8d_etapa01['validacion_eficacia']:
        cambios_realizados += "•Validación de Eficacia en de las Acciones Correctivas.\n"
      ban_cambio_evidencias = False
      if self.registro_8d_etapa01['prevencion_recurrencia'] != None and self.registro_8d_etapa01['prevencion_recurrencia'] != lista_actual_prevencion_recurrencia:
        cambios_realizados += "•Acciones de Prevención de Recurrencias.\n"
      ban_cambio_evidencias = lista_actual_evidencias != self.registro_8d_etapa01['evidencias']
      id_folder_evidencias = self.registro_8d_etapa01['id_folder_evidencias']
    if ban_cambio_evidencias:
      with Notification("Por favor espere...",title="ACTUALIZANDO ARCHIVOS"):
        cambios_realizados += "•Evidencias cargadas.\n"
        id_alerta = app_tables.calidad_8d_base.get(id_reporte_8d=self.registro_8d_etapa01['id_reporte_8d'], registro_principal=True)['id_alerta']
        nombre_alerta = app_tables.alertas_calidad_registros.get(id_registro_alerta=id_alerta, registro_principal=True)['nombre_registro'] #¿Seguro que así está bien hacer esta búsqueda?
        folder_id_alerta = app_files.registros_alertas.get(id_alerta)
        folder_registro_alerta = folder_id_alerta.get(nombre_alerta)
        folder_8D = folder_registro_alerta.get("Reporte 8D")
        if folder_8D == None:
          folder_8D = folder_registro_alerta.create_folder("Reporte 8D")
        id_folder_evidencias = id_folder_evidencias + 1 if id_folder_evidencias != None else 1
        folder_evidencias = folder_8D.create_folder(str(id_folder_evidencias))
        for file in self.files_evidencias:
          bytes_media = file.get_bytes()
          blob_media = anvil.BlobMedia(content_type=file.content_type,content=bytes_media, name=file.name)
          folder_evidencias.create_file(file.name, blob_media)
    if len(cambios_realizados) > 0:
      cambios_realizados = "Actualización en:\n" + cambios_realizados[0:-2]
    else:
      cambios_realizados = "Sin cambios."
    nuevo_registro = app_tables.calidad_8d_registros.add_row(
      id_reporte_8d = self.registro_8d_etapa01['id_reporte_8d'],
      registro_principal = True,
      equipo_de_trabajo = lista_actual_equipo_de_trabajo,
      acciones_de_contencion = lista_actual_acciones_de_contencion,
      inventarios = lista_actual_inventarios,
      analisis_5_porques = lista_actual_5_porques,
      causa_raiz=self.text_area_causa_raiz.text,
      acciones_correctivas=lista_actual_acciones_correctivas,
      validacion_eficacia=lista_actual_validacion_eficacia,
      prevencion_recurrencia=lista_actual_prevencion_recurrencia,
      evidencias=lista_actual_evidencias,
      id_folder_evidencias=id_folder_evidencias,
      cambios_realizados = cambios_realizados,
      usuario_que_registra = str(self.usuario_erp),
      marca_de_tiempo = datetime.now()
    )
    self.registro_8d_etapa01['registro_principal'] = False
    self.registro_8d_etapa01 = app_tables.calidad_8d_registros.get(id_reporte_8d=self.registro_8d_etapa01['id_reporte_8d'], registro_principal=True)
    if cambios_realizados != "Sin cambios.":
      Notification("Se han guardado correctamente los cambios aplicados a este registro 8D.",title="ALMACENAMIENTO EXITOSO", style="success").show()
    """
    if ban_validacion:
      nuevo_registro_8d_base = dict(self.ultimo_registro_8d).copy()
      nuevo_registro_8d_base['etapa_y_status'] = "Etapa " + self.ultimo_registro_8d['etapa_y_status'][6] + ": en validación"
      nuevo_registro_8d_base['cambios_realizados'] = "Enviado a validación"
      nuevo_registro_8d_base['usuario_que_registra'] = self.usuario_erp
      nuevo_registro_8d_base['marca_de_tiempo'] = datetime.now()
      app_tables.calidad_8d_base.add_row(**nuevo_registro_8d_base)
      self.ultimo_registro_8d['registro_principal'] = False
      self.ultimo_registro_8d = app_tables.calidad_8d_base.get(id_alerta=self.ultimo_registro_8d['id_alerta'], registro_principal=True)
      nuevo_registro['comentarios'] = "Etapa " + self.ultimo_registro_8d['etapa_y_status'][6] + " enviada a validación."
      envio_email = anvil.server.call(
          'enviar_notificacion_8d',
          {
            'tipo':'Validación',
            'destinatarios': self.email_validador,
            'etapa': self.ultimo_registro_8d['etapa_y_status'][0:7],
            'folio': self.label_ref_folio.text
          }
        )
      if envio_email[0]:
        Notification("La Etapa " + self.ultimo_registro_8d['etapa_y_status'][6] + " del reporte 8D ha sido enviada a validación.",title="ENVÍO DE VALIDACIÓN EXITOSO").show()
      else:
        alert(f"El registro de aprobación se llevó a cabo satisfactoriamente, pero no fue posible enviar notificación por correo electrónico. Por favor notifica al creador del reporte que puede continuar con la siguiente etapa de la investigación.\n\nTipo de error: {envio_email[1]}\nMensaje de error: {envio_email[2]}", title="ERROR AL ENVIAR EMAIL DE NOTIFICACIÓN", large=True) 
    """
    
  def button_8D_1_validar_click(self, **event_args):
    self.guardar_progreso(True)
    with Notification("Preparando email de notificación. Espera un momento...",title="NOTIFICACIÓN A LOS VALIDADORES"):
      nuevo_registro_8d_base = dict(self.ultimo_registro_8d).copy()
      nuevo_registro_8d_base['etapa_y_status'] = "Etapa " + self.ultimo_registro_8d['etapa_y_status'][6] + ": en validación"
      nuevo_registro_8d_base['cambios_realizados'] = "Enviado a validación"
      nuevo_registro_8d_base['usuario_que_registra'] = self.usuario_erp
      nuevo_registro_8d_base['marca_de_tiempo'] = datetime.now()
      app_tables.calidad_8d_base.add_row(**nuevo_registro_8d_base)
      self.ultimo_registro_8d['registro_principal'] = False
      self.ultimo_registro_8d = app_tables.calidad_8d_base.get(id_alerta=self.ultimo_registro_8d['id_alerta'], registro_principal=True)
      self.registro_8d_etapa01['comentarios'] = "Etapa " + self.ultimo_registro_8d['etapa_y_status'][6] + " enviada a validación."
      envio_email = anvil.server.call(
          'enviar_notificacion_8d',
          {
            'tipo':'Validación',
            'destinatarios': self.lista_email_validadores,
            'cc': self.lista_email_creadores,
            'etapa': self.ultimo_registro_8d['etapa_y_status'][0:7],
            'folio': self.label_ref_folio.text
          }
        )
    if envio_email[0]:
      Notification("La Etapa " + self.ultimo_registro_8d['etapa_y_status'][6] + " del reporte 8D ha sido enviada a validación.",title="ENVÍO DE VALIDACIÓN EXITOSO").show()
    else:
      alert(f"El registro de aprobación se llevó a cabo satisfactoriamente, pero no fue posible enviar notificación por correo electrónico. Por favor notifica al creador del reporte que puede continuar con la siguiente etapa de la investigación.\n\nTipo de error: {envio_email[1]}\nMensaje de error: {envio_email[2]}", title="ERROR AL ENVIAR EMAIL DE NOTIFICACIÓN", large=True) 

    self.button_8D_volver_click()

  def validar_fechas_alcanzadas(self, items):
    fechas = [item['fecha_alcanzada'] for item in items]
    return False if "Pendiente" in fechas else True
    
  def button_8D_1_aprobar_reporte_click(self, **event_args):
    ban_continuar = None
    if "Etapa 1" in self.ultimo_registro_8d['etapa_y_status']:
      ban_continuar = self.validar_fechas_alcanzadas(self.repeating_panel_acciones_de_contencion.items)
    elif "Etapa 2" in self.ultimo_registro_8d['etapa_y_status']:
      ban_continuar = self.validar_fechas_alcanzadas(self.repeating_panel_acciones_correctivas.items)
    elif "Etapa 3" in self.ultimo_registro_8d['etapa_y_status']:
      ban_aux_1 = self.validar_fechas_alcanzadas(self.repeating_panel_eficacia_acciones.items)
      ban_aux_2 = self.validar_fechas_alcanzadas(self.repeating_panel_prevencion_recurrencia.items)
      ban_continuar = ban_aux_1 and ban_aux_2

    if not ban_continuar:
      alert("Antes de proceder con la aprobación, actualiza las fechas alcanzadas.",title="FECHAS ALCANZADAS PENDIENTES POR ACTUALIZAR")
    else:
      respuesta = confirm(
        content = "¿Confirmas que deseas proceder con la aprobación de esta etapa del reporte 8D?",
        title = "CONFIRMACIÓN DE APROBACIÓN",
        buttons= [
          ("CONTINUAR", True),
          ("CANCELAR",False)
        ]
      )
      if respuesta:
        self.guardar_progreso(True)
        nuevo_registro_8d_base = dict(self.ultimo_registro_8d).copy()
        nuevo_registro_8d_base['etapa_y_status'] = "Etapa " + self.ultimo_registro_8d['etapa_y_status'][6] + ": validada"
        nuevo_registro_8d_base['cambios_realizados'] = "Solicitud de validación aprobatoria"
        nuevo_registro_8d_base['usuario_que_registra'] = self.usuario_erp
        nuevo_registro_8d_base['marca_de_tiempo'] = datetime.now()
        self.ultimo_registro_8d['registro_principal'] = False
        self.ultimo_registro_8d = app_tables.calidad_8d_base.add_row(**nuevo_registro_8d_base)
        self.registro_8d_etapa01['comentarios'] = nuevo_registro_8d_base['etapa_y_status']
        
        if "Etapa 3" in self.ultimo_registro_8d['etapa_y_status']:
          self.ultimo_registro_8d['fecha_cierre'] = date.today()
          self.date_picker_fecha_cierre.date = self.ultimo_registro_8d['fecha_cierre']
          self.ultimo_registro_8d['etapa_y_status'] = "Reporte 8D Terminado"
          #creador = app_tables.calidad_8d_base.search(id_alerta=self.ultimo_registro_8d['id_alerta'])[0]['usuario_que_registra']
          registro_alerta = app_tables.alertas_calidad_registros.get(id_registro_alerta=nuevo_registro_8d_base['id_alerta'], registro_principal=True)
          imagenes_evidencia = ""
          if len(self.repeating_panel_evidencias.items) > 0:
            archivos = [item['evidencia'] for item in self.repeating_panel_evidencias.items]
            for archivo in archivos:
              nombre_partido = archivo.split('.')
              if nombre_partido[-1] in ('bmp','gif','tiff','jpg','jpeg','png'):
                imagenes_evidencia += archivo +'|'
            imagenes_evidencia = imagenes_evidencia[0:-1]
          lista_destinatarios = self.lista_email_validadores
          lista_destinatarios.extend(self.lista_email_creadores)
          destinatarios = ""
          for email in lista_destinatarios:
            destinatarios += email + ','
          datos = {
            'folio': self.label_ref_folio.text,
            'numero_de_parte': self.label_ref_numero_de_parte.text,
            'descripcion_producto': self.label_ref_descripcion_producto.text,
            'lote': self.label_ref_lote.text,
            'cantidad':self.label_ref_cantidad.text,
            'procesos_involucrados': self.label_ref_areas.text,
            'fecha_apertura': f"{self.date_picker_fecha_apertura.date}",
            'fecha_cierre': f"{self.date_picker_fecha_cierre.date}",
            'equipo_de_trabajo': json.dumps(self.registro_8d_etapa01['equipo_de_trabajo']),
            'descripcion_del_problema': self.text_area_ref_defecto.text,
            'tipo_alerta': self.label_ref_tipo_reporte.text,
            'tipo_alerta_otro': '',
            'id_alerta': str(self.ultimo_registro_8d['id_alerta']),
            'nombre_alerta': registro_alerta['nombre_registro'],
            'condicion_rechazada_1': registro_alerta['condicion_rechazada_1'],
            'condicion_rechazada_2': registro_alerta['condicion_rechazada_2'],
            'id_folder_evidencias': json.dumps(self.registro_8d_etapa01['id_folder_evidencias']),
            'evidencias': imagenes_evidencia,
            'acciones_de_contencion': json.dumps(self.registro_8d_etapa01['acciones_de_contencion']),
            'inventarios': json.dumps(self.registro_8d_etapa01['inventarios']),
            'analisis_5_porques': json.dumps(self.registro_8d_etapa01['analisis_5_porques']),
            'causa_raiz': self.registro_8d_etapa01['causa_raiz'],
            'acciones_correctivas': json.dumps(self.registro_8d_etapa01['acciones_correctivas']),
            'validacion_eficacia': json.dumps(self.registro_8d_etapa01['validacion_eficacia']),
            'prevencion_recurrencia': json.dumps(self.registro_8d_etapa01['prevencion_recurrencia']),
            'creador': app_tables.calidad_8d_base.search(id_alerta=self.ultimo_registro_8d['id_alerta'])[0]['usuario_que_registra'],
            'validador': self.usuario_erp,
            'email_validador': destinatarios[0:-1]
          }
          #alert(datos)
          #alert(f"Se procede a enviar datos al Script de Google:\n\n{datos}")
          #alert("Aquí debe correr el script para generar pdf y envío por correo")
          #correr script para generar pdf y envío por correo:
          with Notification("Este proceso tomará algo de tiempo. Por favor espera...", title = "GENERANDO REPORTE PDF"):
            contador_intentos = 0
            generacion_reporte = [None]
            while contador_intentos <= 3 and generacion_reporte[0] != True:
              contador_intentos += 1
              try:
                generacion_reporte = anvil.server.call('generacion_reporte_8D', datos)
                #alert(generacion_reporte)
              except Exception as Ex:
                alert(Ex)
                id_alerta = app_tables.calidad_8d_base.get(id_reporte_8d=self.registro_8d_etapa01['id_reporte_8d'], registro_principal=True)['id_alerta']
                nombre_alerta = app_tables.alertas_calidad_registros.get(id_registro_alerta=id_alerta, registro_principal=True)['nombre_registro'] #¿Seguro que así está bien hacer esta búsqueda?
                folder_id_alerta = app_files.registros_alertas.get(id_alerta)
                folder_registro_alerta = folder_id_alerta.get(nombre_alerta)
                folder_8D = folder_registro_alerta.get("Reporte 8D")
                reporte_8d_pdf = folder_8D.get(nombre_alerta + ".pdf")
                if reporte_8d_pdf != None:
                  generacion_reporte[0] = True
                  url_reporte = str(reporte_8d_pdf.url)
                  aux_str_1 = url_reporte.split("google-delegated.")
                  aux_str_2 = aux_str_1[1].split("/")
                  id_pdf = aux_str_2[0]
                  self.ultimo_registro_8d['id_pdf'] = id_pdf
                  break
              else:
                self.ultimo_registro_8d['id_pdf'] = generacion_reporte[1]
                break
            #alert(generacion_reporte)
            if generacion_reporte[0]:
              alert(VisorPDF(self.ultimo_registro_8d['id_pdf']), title = f"REPORTE 8D {self.label_ref_folio.text}",large=True)
              Notification("El reporte 8D ha sido concluido.",title="REPORTE 8D TERMINADO").show()
            else:
              self.ultimo_registro_8d['etapa_y_status'] = "Etapa 3: en validación"
              self.ultimo_registro_8d['id_pdf'] = None
              alert("Un error inesperado ha sucedido al intentar generar el reporte 8D en formato PDF. Por favor notifique al equipo de sistemas.")
        else:
          envio_email = anvil.server.call(
            'enviar_notificacion_8d',
            datos = {
              'tipo':'Aprobación',
              'destinatarios': self.lista_email_creadores,
              'cc': self.lista_email_validadores,
              'etapa': self.ultimo_registro_8d['etapa_y_status'][0:7],
              'folio': self.label_ref_folio.text,
            }
          )
          if envio_email[0]:
            Notification("La Etapa " + self.ultimo_registro_8d['etapa_y_status'][6] + " del reporte 8D ha sido aprobada.",title="REGISTRO DE APROBACIÓN").show()
          else:
            alert(f"El registro de aprobación se llevó a cabo satisfactoriamente, pero no fue posible enviar notificación por correo electrónico. Por favor notifica al creador del reporte que puede continuar con la siguiente etapa de la investigación.\n\nTipo de error: {envio_email[1]}\nMensaje de error: {envio_email[2]}", title="ERROR AL ENVIAR EMAIL DE NOTIFICACIÓN", large=True) 
        self.button_8D_volver_click()

  def button_8D_1_rechazar_reporte_click(self, **event_args):
    text_area_rechazo = TextArea(auto_expand=True)
    confirmacion = confirm(
      content = text_area_rechazo,
      title = "MOTIVO DEL RECHAZO",
      buttons = [
        ("ENVIAR RECHAZO", True),
        ("CANCELAR", False)
      ]
    )
    if confirmacion:
      nuevo_registro_8d_base = dict(self.ultimo_registro_8d).copy()
      nuevo_registro_8d_base['etapa_y_status'] = "Etapa " + self.ultimo_registro_8d['etapa_y_status'][6] + ": rechazada"
      nuevo_registro_8d_base['cambios_realizados'] = f"Solicitud de validación rechazada. Motivo: {text_area_rechazo.text}"
      nuevo_registro_8d_base['usuario_que_registra'] = self.usuario_erp
      nuevo_registro_8d_base['marca_de_tiempo'] = datetime.now()
      app_tables.calidad_8d_base.add_row(**nuevo_registro_8d_base)
      self.ultimo_registro_8d['registro_principal'] = False
      self.ultimo_registro_8d = app_tables.calidad_8d_base.get(id_alerta=self.ultimo_registro_8d['id_alerta'], registro_principal=True)
      envio_email = anvil.server.call(
        'enviar_notificacion_8d',
        datos = {
          'tipo':'Rechazo',
          'destinatarios': self.lista_email_creadores,
          'cc': self.lista_email_validadores,
          'etapa': self.ultimo_registro_8d['etapa_y_status'][0:7],
          'folio': self.label_ref_folio.text,
          'detalles': str(text_area_rechazo.text).replace("\n", "<p>").strip()
          }
      )
      if envio_email[0]:
        Notification("La Etapa " + self.ultimo_registro_8d['etapa_y_status'][6] + " del reporte 8D ha sido rechazada.",title="REGISTRO DE RECHAZO").show()
      else:
        alert("El registro de rechazo se llevó a cabo satisfactoriamente, pero no fue posible enviar notificación por correo electrónico. Por favor notifica al creador del reporte que tiene un reporte 8D rechazado a retrabajar.", title="ERROR AL ENVIAR EMAIL DE NOTIFICACIÓN", large=True) 
      registro_8d = app_tables.calidad_8d_registros.get(id_reporte_8d=nuevo_registro_8d_base['id_reporte_8d'], registro_principal=True)
      nuevo_registro_8d = dict(registro_8d).copy()
      nuevo_registro_8d['comentarios'] = nuevo_registro_8d_base['etapa_y_status'] + "\nMotivo del Rechazo:\n" + text_area_rechazo.text
      nuevo_registro_8d['cambios_realizados'] = "Sin cambios."#nuevo_registro_8d_base['cambios_realizados']
      nuevo_registro_8d['usuario_que_registra'] = self.usuario_erp
      nuevo_registro_8d['marca_de_tiempo'] = datetime.now()
      nuevo_registro_8d = app_tables.calidad_8d_registros.add_row(**nuevo_registro_8d)
      registro_8d['registro_principal'] = False
      self.button_8D_volver_click()

  def button_8D_volver_click(self, **event_args):
    self.label_ref_lote.text = ""
    self.label_ref_folio.text = ""
    self.label_ref_numero_de_parte.text = ""
    self.label_ref_cantidad.text = None
    self.date_picker_fecha_apertura.date = None
    self.date_picker_fecha_cierre.date = None
    self.label_ref_descripcion_producto.text = ""
    self.label_ref_areas.text = ""
    todos_los_componentes_deshabilitables = []
    todos_los_componentes_deshabilitables.extend(self.componentes_deshabilitables_etapa_1)
    todos_los_componentes_deshabilitables.extend(self.componentes_deshabilitables_etapa_2)
    todos_los_componentes_deshabilitables.extend(self.componentes_deshabilitables_etapa_3)
    todos_los_componentes_deshabilitables.extend(self.componentes_deshabilitables_evidencias)
    self.habilitacion_de_componentes(todos_los_componentes_deshabilitables, False)
    self.label_cantidad_acciones_correctivas.text = "0"
    self.label_cantidad_actividades.text = "0"
    self.label_cantidad_eficacia_acciones.text = "0"
    self.label_cantidad_evidencias.text = "0"
    self.label_cantidad_integrantes.text = "0"
    self.label_cantidad_inventarios.text = "0"
    self.label_cantidad_sintomas.text = "0"
    self.label_cantidad_prevencion_recurrencia.text = "0"
    
    self.repeating_panel_aniadir_causa_raiz.visible = False
    self.column_panel_nuevo_reporte.visible = False
    self.column_panel_consulta_reportes.visible = False
    self.column_panel_formulario_8d.visible = False
    self.button_etapa_1.visible = False
    self.column_panel_formulario_8d_1.visible = False
    self.button_etapa_2.visible = False
    self.column_panel_formulario_8d_2.visible = False
    self.button_etapa_3.visible = False
    self.column_panel_formulario_8d_3.visible = False
    if "Ocultar" in self.button_etapa_1.text:
      self.button_etapa_1.text = str(self.button_etapa_1.text).replace("Ocultar", "Mostrar")
    if "Ocultar" in self.button_etapa_2.text:
      self.button_etapa_2.text = str(self.button_etapa_2.text).replace("Ocultar", "Mostrar")
    self.flow_panel_botones_8D_creador.visible = False
    self.flow_panel_botones_8D_validador.visible = False
    self.button_consultar_reportes_existentes_click()

  def button_etapa_1_click(self, **event_args):
    if "Mostrar" in self.button_etapa_1.text:
      self.button_etapa_1.text = str(self.button_etapa_1.text).replace("Mostrar", "Ocultar")
      self.column_panel_formulario_8d_1.visible = True
    else:
      self.button_etapa_1.text = str(self.button_etapa_1.text).replace("Ocultar", "Mostrar")
      self.column_panel_formulario_8d_1.visible = False

  def button_etapa_2_click(self, **event_args):
    if "Mostrar" in self.button_etapa_2.text:
      self.button_etapa_2.text = str(self.button_etapa_2.text).replace("Mostrar", "Ocultar")
      self.column_panel_formulario_8d_2.visible = True
    else:
      self.button_etapa_2.text = str(self.button_etapa_2.text).replace("Ocultar", "Mostrar")
      self.column_panel_formulario_8d_2.visible = False