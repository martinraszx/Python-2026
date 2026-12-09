import re

from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.properties import ListProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen

LISTA_ESPECIALIDADES = [
    "Medicina General",
    "Cardiología",
    "Pediatría",
    "Traumatología",
    "Neurología",
    "Dermatología",
    "Psiquiatría",
    "Oftalmología",
    "Otorrinolaringología",
    "Ginecología y Obstetricia",
    "Urología",
    "Cirugía General",
    "Endocrinología",
    "Gastroenterología",
    "Nefrología",
    "Oncología",
    "Reumatología",
    "Geriatría",
    "Infectología",
    "Medicina Intensiva",
    "Anestesiología",
]

LISTA_TURNOS = [
    "Mañana (08:00 - 14:00)",
    "Tarde (14:00 - 20:00)",
    "Noche (20:00 - 08:00)",
    "24 Horas",
]

LISTA_DEPARTAMENTOS = [
    "Urgencias",
    "Consulta Externa",
    "Unidad de Paciente Crítico",
    "Pabellón Quirúrgico",
    "Laboratorio",
]


def mostrar_mensaje_popup(titulo: str, mensaje: str, es_error: bool = False) -> None:
    app = App.get_running_app()
    contenido = BoxLayout(orientation="vertical", padding=16, spacing=14)

    lbl = Label(
        text=mensaje,
        font_size="14sp",
        halign="center",
        valign="middle",
        color=(1, 0.78, 0.78, 1) if es_error else (0.95, 0.97, 1, 1),
    )
    lbl.bind(size=lambda inst, val: setattr(inst, "text_size", (val[0], None)))
    contenido.add_widget(lbl)

    btn_ok = Button(
        text="Aceptar",
        size_hint_y=None,
        height=40,
        bold=True,
        background_normal="",
        background_color=(0.82, 0.24, 0.26, 1) if es_error else (0.10, 0.46, 0.82, 1),
        color=(1, 1, 1, 1),
    )
    contenido.add_widget(btn_ok)

    popup = Popup(
        title=titulo,
        content=contenido,
        size_hint=(0.88 if app.es_movil else None, None),
        width=420 if not app.es_movil else 320,
        height=210,
    )
    btn_ok.bind(on_release=popup.dismiss)
    popup.open()


KV_MEDICO = """
<EtiquetaMedico@Label>:
    size_hint_y: None
    height: 22
    font_size: '13sp'
    bold: True
    color: app.color_texto
    halign: 'left'
    valign: 'middle'
    text_size: self.size

<CampoTextoMedico@TextInput>:
    multiline: False
    size_hint_y: None
    height: 38
    padding: [10, 9, 10, 9]
    font_size: '14sp'
    background_normal: ''
    background_active: ''
    background_color: app.color_input
    foreground_color: app.color_texto
    hint_text_color: app.color_texto_suave
    cursor_color: 0.16, 0.56, 0.94, 1
    canvas.after:
        Color:
            rgba: (0.16, 0.56, 0.94, 1) if self.focus else app.color_borde
        Line:
            rectangle: (self.x, self.y, self.width, self.height)
            width: 1.3 if self.focus else 1.0

<SpinnerMedico@Spinner>:
    size_hint_y: None
    height: 38
    font_size: '14sp'
    background_normal: ''
    background_color: app.color_input
    color: app.color_texto
    canvas.after:
        Color:
            rgba: app.color_borde
        Line:
            rectangle: (self.x, self.y, self.width, self.height)
            width: 1.0

<CampoComboMedico>:
    orientation: 'horizontal'
    size_hint_y: None
    height: 38
    spacing: 6

    CampoTextoMedico:
        id: txt_valor
        hint_text: root.hint_text

    Spinner:
        id: spn_lista
        text: "v"
        values: root.opciones
        size_hint_x: None
        width: 38
        size_hint_y: None
        height: 38
        bold: True
        font_size: '13sp'
        background_normal: ''
        background_color: app.color_boton_inactivo
        color: app.color_texto
        on_text: root.seleccionar_opcion(self.text)
        canvas.after:
            Color:
                rgba: app.color_borde
            Line:
                rectangle: (self.x, self.y, self.width, self.height)
                width: 1.0

<DialogoCrearPaciente>:
    size_hint: (0.94 if app.es_movil else None, None)
    width: 470 if not app.es_movil else self.width
    height: 500
    auto_dismiss: True
    background: ''
    background_color: 0, 0, 0, 0.45

    BoxLayout:
        orientation: 'vertical'
        padding: 20
        spacing: 12
        canvas.before:
            Color:
                rgba: app.color_tarjeta
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [14]
            Color:
                rgba: app.color_borde
            Line:
                rounded_rectangle: (self.x, self.y, self.width, self.height, 14)
                width: 1.3

        BoxLayout:
            orientation: 'horizontal'
            size_hint_y: None
            height: 32

            Label:
                text: "Registrar Nuevo Paciente"
                font_size: '17sp'
                bold: True
                color: app.color_texto
                halign: 'left'
                valign: 'middle'
                text_size: self.size

            Button:
                text: "X"
                size_hint: None, None
                size: (30, 30)
                bold: True
                background_normal: ''
                background_color: app.color_boton_inactivo
                color: app.color_texto
                on_release: root.dismiss()

        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: 62
            spacing: 2
            EtiquetaMedico:
                text: "Nombre Paciente *"
            CampoTextoMedico:
                id: txt_nombre_p
                hint_text: "Ej. Ana Torres"

        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: 62
            spacing: 2
            EtiquetaMedico:
                text: "RUT Paciente *"
            CampoTextoMedico:
                id: txt_rut_p
                hint_text: "Ej. 19.876.543-2"

        BoxLayout:
            orientation: 'horizontal'
            size_hint_y: None
            height: 62
            spacing: 10

            BoxLayout:
                orientation: 'vertical'
                size_hint_x: 0.4
                spacing: 2
                EtiquetaMedico:
                    text: "Edad"
                CampoTextoMedico:
                    id: txt_edad_p
                    input_filter: 'int'
                    hint_text: "Ej. 35"

            BoxLayout:
                orientation: 'vertical'
                size_hint_x: 0.6
                spacing: 2
                EtiquetaMedico:
                    text: "Prioridad Inicial"
                SpinnerMedico:
                    id: spn_prioridad_p
                    text: "Rutina"
                    values: ["Rutina", "Prioritario", "Urgencia"]

        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: 100
            spacing: 2
            EtiquetaMedico:
                text: "Motivo de Consulta"
            TextInput:
                id: txt_motivo_p
                multiline: True
                size_hint_y: None
                height: 74
                padding: [10, 8, 10, 8]
                font_size: '14sp'
                background_normal: ''
                background_active: ''
                background_color: app.color_input
                foreground_color: app.color_texto
                hint_text: "Describe el motivo de consulta..."
                hint_text_color: app.color_texto_suave
                cursor_color: 0.16, 0.56, 0.94, 1
                canvas.after:
                    Color:
                        rgba: (0.16, 0.56, 0.94, 1) if self.focus else app.color_borde
                    Line:
                        rectangle: (self.x, self.y, self.width, self.height)
                        width: 1.3 if self.focus else 1.0

        BoxLayout:
            orientation: 'horizontal'
            size_hint_y: None
            height: 42
            spacing: 10
            padding: [0, 6, 0, 0]

            Button:
                text: "Cancelar"
                bold: True
                background_normal: ''
                background_color: 0.45, 0.52, 0.60, 1
                color: 1, 1, 1, 1
                on_release: root.dismiss()

            Button:
                text: "Guardar Paciente"
                bold: True
                background_normal: ''
                background_color: 0.10, 0.46, 0.82, 1
                color: 1, 1, 1, 1
                on_release: root.guardar_paciente()

<MedicoScreen>:
    ScrollView:
        do_scroll_x: False
        bar_width: 9
        scroll_type: ['bars', 'content']

        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: self.minimum_height
            padding: [12, 12, 12, 24] if app.es_movil else [20, 16, 20, 28]
            spacing: 14

            # TARJETA PRINCIPAL DE REGISTRO DEL MÉDICO
            BoxLayout:
                orientation: 'vertical'
                size_hint_y: None
                height: self.minimum_height
                padding: 16 if app.es_movil else 22
                spacing: 14
                canvas.before:
                    Color:
                        rgba: app.color_tarjeta
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [12]
                    Color:
                        rgba: app.color_borde
                    Line:
                        rounded_rectangle: (self.x, self.y, self.width, self.height, 12)
                        width: 1.2

                Label:
                    text: "Registro del Médico"
                    size_hint_y: None
                    height: 32
                    font_size: '20sp'
                    bold: True
                    color: (0.55, 0.80, 1, 1) if app.modo_oscuro else (0.08, 0.28, 0.56, 1)
                    halign: 'left'
                    valign: 'middle'
                    text_size: self.size

                # Fila 1: Nombre Completo | RUT
                BoxLayout:
                    orientation: 'vertical' if app.es_movil else 'horizontal'
                    size_hint_y: None
                    height: self.minimum_height if app.es_movil else 64
                    spacing: 12 if app.es_movil else 16

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 1.4
                        size_hint_y: None
                        height: 64
                        spacing: 4
                        EtiquetaMedico:
                            text: "Nombre Completo *"
                        CampoTextoMedico:
                            id: txt_nombre
                            hint_text: "Solo letras y espacios"

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.9
                        size_hint_y: None
                        height: 64
                        spacing: 4
                        EtiquetaMedico:
                            text: "RUT *"
                        CampoTextoMedico:
                            id: txt_rut
                            hint_text: "Ej. 15.234.567-8"
                            on_text: root.on_formatear_rut(self, self.text)

                # Fila 2: Edad | Género | Correo Electrónico
                BoxLayout:
                    orientation: 'vertical' if app.es_movil else 'horizontal'
                    size_hint_y: None
                    height: self.minimum_height if app.es_movil else 64
                    spacing: 12 if app.es_movil else 16

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.55
                        size_hint_y: None
                        height: 64
                        spacing: 4
                        EtiquetaMedico:
                            text: "Edad *"
                        CampoTextoMedico:
                            id: txt_edad
                            input_filter: 'int'
                            hint_text: "Mín. 18"

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.75
                        size_hint_y: None
                        height: 64
                        spacing: 4
                        EtiquetaMedico:
                            text: "Género"
                        SpinnerMedico:
                            id: spn_genero
                            text: "Masculino"
                            values: ["Masculino", "Femenino"]

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 1.3
                        size_hint_y: None
                        height: 64
                        spacing: 4
                        EtiquetaMedico:
                            text: "Correo Electrónico"
                        CampoTextoMedico:
                            id: txt_correo
                            hint_text: "Ej. medico@hospital.cl"

                # Fila 3: Especialidad | Sub Especialidad
                BoxLayout:
                    orientation: 'vertical' if app.es_movil else 'horizontal'
                    size_hint_y: None
                    height: self.minimum_height if app.es_movil else 64
                    spacing: 12 if app.es_movil else 16

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_y: None
                        height: 64
                        spacing: 4
                        EtiquetaMedico:
                            text: "Especialidad"
                        CampoComboMedico:
                            id: combo_especialidad
                            hint_text: "Escribe o elige especialidad"
                            opciones: root.opciones_especialidad

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_y: None
                        height: 64
                        spacing: 4
                        EtiquetaMedico:
                            text: "Sub Especialidad"
                        CampoTextoMedico:
                            id: txt_sub_especialidad
                            hint_text: "Opcional"

                # Fila 4: Hora Turno | Tipo Contrato | Disponibilidad
                BoxLayout:
                    orientation: 'vertical' if app.es_movil else 'horizontal'
                    size_hint_y: None
                    height: self.minimum_height if app.es_movil else 64
                    spacing: 12 if app.es_movil else 16

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 1.2
                        size_hint_y: None
                        height: 64
                        spacing: 4
                        EtiquetaMedico:
                            text: "Hora Turno"
                        CampoComboMedico:
                            id: combo_turno
                            hint_text: "Selecciona o escribe turno"
                            opciones: root.opciones_turno

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.85
                        size_hint_y: None
                        height: 64
                        spacing: 4
                        EtiquetaMedico:
                            text: "Tipo Contrato"
                        SpinnerMedico:
                            id: spn_contrato
                            text: "Planta"
                            values: ["Planta", "Contrata", "Honorarios", "Residente"]

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 1.05
                        size_hint_y: None
                        height: 64
                        spacing: 4
                        EtiquetaMedico:
                            text: "Disponibilidad"
                        SpinnerMedico:
                            id: spn_disponibilidad
                            text: "Disponible"
                            values:
                                [
                                "Disponible",
                                "En Turno",
                                "Vacaciones",
                                "Licencia Médica",
                                "Modificar Disponibilidad",
                                ]

                # Fila 5: Departamento de Servicio | Gestionar Paciente
                BoxLayout:
                    orientation: 'vertical' if app.es_movil else 'horizontal'
                    size_hint_y: None
                    height: self.minimum_height if app.es_movil else 64
                    spacing: 12 if app.es_movil else 16

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_y: None
                        height: 64
                        spacing: 4
                        EtiquetaMedico:
                            text: "Departamento de Servicio"
                        CampoComboMedico:
                            id: combo_depto
                            hint_text: "Selecciona o escribe depto."
                            opciones: root.opciones_depto

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_y: None
                        height: 64
                        spacing: 4
                        EtiquetaMedico:
                            text: "Gestionar Paciente"
                        SpinnerMedico:
                            id: spn_gestionar_paciente
                            text: "Atendido - Sin cambio de prioridad"
                            values:
                                [
                                "Atendido - Sin cambio de prioridad",
                                "Atendido - Prioridad cambiada",
                                "No Atendido - En espera",
                                "No Atendido - Derivado",
                                ]

                # Fila 6: Crear Paciente (botón interactivo)
                BoxLayout:
                    orientation: 'vertical'
                    size_hint_y: None
                    height: 68
                    spacing: 4
                    padding: [0, 4, 0, 0]
                    EtiquetaMedico:
                        text: "Crear Paciente"
                    Button:
                        text: "Abrir Formulario de Paciente"
                        size_hint_y: None
                        height: 40
                        bold: True
                        font_size: '14sp'
                        background_normal: ''
                        background_color: 0.12, 0.62, 0.42, 1
                        color: 1, 1, 1, 1
                        on_release: root.abrir_crear_paciente()

                # Botones finales: Limpiar / Guardar
                BoxLayout:
                    orientation: 'horizontal'
                    size_hint_y: None
                    height: 46
                    spacing: 12
                    padding: [0, 8, 0, 0]

                    Button:
                        text: "Limpiar Campos"
                        bold: True
                        font_size: '14sp'
                        background_normal: ''
                        background_color: 0.45, 0.52, 0.60, 1
                        color: 1, 1, 1, 1
                        on_release: root.limpiar_campos()

                    Button:
                        text: "Guardar Registro"
                        bold: True
                        font_size: '14sp'
                        background_normal: ''
                        background_color: 0.10, 0.46, 0.82, 1
                        color: 1, 1, 1, 1
                        on_release: root.guardar_registro()
"""

Builder.load_string(KV_MEDICO)


class CampoComboMedico(BoxLayout):
    """Campo editable con lista desplegable (equivalente a wx.ComboBox)."""

    hint_text = StringProperty("")
    opciones = ListProperty([])

    @property
    def texto(self) -> str:
        return self.ids.txt_valor.text.strip()

    @texto.setter
    def texto(self, valor: str) -> None:
        self.ids.txt_valor.text = valor

    def seleccionar_opcion(self, valor: str) -> None:
        if valor != "v":
            self.ids.txt_valor.text = valor
            self.ids.spn_lista.text = "v"


class DialogoCrearPaciente(ModalView):
    """Ventana modal para registrar un nuevo paciente."""

    def guardar_paciente(self) -> None:
        nombre = self.ids.txt_nombre_p.text.strip()
        rut = self.ids.txt_rut_p.text.strip()
        if not nombre or not rut:
            mostrar_mensaje_popup(
                "Advertencia",
                "Debe completar al menos el Nombre y el RUT del paciente.",
                es_error=True,
            )
            return
        self.dismiss()
        mostrar_mensaje_popup(
            "Éxito",
            f"Paciente {nombre} registrado correctamente.",
            es_error=False,
        )


class MedicoScreen(Screen):
    opciones_especialidad = ListProperty(LISTA_ESPECIALIDADES)
    opciones_turno = ListProperty(LISTA_TURNOS)
    opciones_depto = ListProperty(LISTA_DEPARTAMENTOS)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._formateando_rut = False

    def abrir_crear_paciente(self) -> None:
        DialogoCrearPaciente().open()

    def on_formatear_rut(self, txt_ctrl, val: str) -> None:
        if self._formateando_rut:
            return

        cuerpo_limpio = "".join(c for c in val if c.isalnum()).upper()
        if not cuerpo_limpio:
            return

        if len(cuerpo_limpio) > 1:
            cuerpo = cuerpo_limpio[:-1]
            dv = cuerpo_limpio[-1]
        else:
            cuerpo = cuerpo_limpio
            dv = ""

        cuerpo_fmt = ""
        while len(cuerpo) > 3:
            cuerpo_fmt = "." + cuerpo[-3:] + cuerpo_fmt
            cuerpo = cuerpo[:-3]
        cuerpo_fmt = cuerpo + cuerpo_fmt

        rut_formateado = f"{cuerpo_fmt}-{dv}" if dv else cuerpo_fmt

        if txt_ctrl.text != rut_formateado:
            self._formateando_rut = True
            txt_ctrl.text = rut_formateado
            Clock.schedule_once(
                lambda _dt: setattr(txt_ctrl, "cursor", (len(rut_formateado), 0)), 0
            )
            self._formateando_rut = False

    @staticmethod
    def validar_rut_chileno(rut_str: str) -> bool:
        patron = r"^\d{1,2}\.\d{3}\.\d{3}-[0-9kK]$"
        if not re.match(patron, rut_str):
            return False

        rut_limpio = rut_str.replace(".", "").upper()
        cuerpo, dv = rut_limpio.split("-")

        suma = 0
        multiplo = 2
        for r in reversed(cuerpo):
            suma += int(r) * multiplo
            multiplo += 1
            if multiplo == 8:
                multiplo = 2

        esperado = 11 - (suma % 11)
        if esperado == 11:
            dv_esperado = "0"
        elif esperado == 10:
            dv_esperado = "K"
        else:
            dv_esperado = str(esperado)

        return dv == dv_esperado

    def guardar_registro(self) -> None:
        nombre = self.ids.txt_nombre.text.strip()
        rut = self.ids.txt_rut.text.strip()
        edad_str = self.ids.txt_edad.text.strip()

        if not nombre or not all(c.isalpha() or c.isspace() for c in nombre):
            mostrar_mensaje_popup(
                "Error de Validación",
                "El nombre completo debe contener únicamente letras y espacios válidos.",
                es_error=True,
            )
            return

        if not self.validar_rut_chileno(rut):
            mostrar_mensaje_popup(
                "Error de Validación",
                "El RUT ingresado no es válido o está incompleto (Formato requerido: XX.XXX.XXX-X).",
                es_error=True,
            )
            return

        try:
            edad = int(edad_str)
            if edad < 18:
                mostrar_mensaje_popup(
                    "Error de Validación",
                    "La edad del médico debe ser de al menos 18 años.",
                    es_error=True,
                )
                return
        except ValueError:
            mostrar_mensaje_popup(
                "Error de Validación",
                "Por favor, ingrese un número entero válido para la edad.",
                es_error=True,
            )
            return

        mostrar_mensaje_popup(
            "Éxito",
            f"Registro del médico {nombre} (RUT: {rut}) guardado exitosamente.",
            es_error=False,
        )

    def limpiar_campos(self) -> None:
        self.ids.txt_nombre.text = ""
        self.ids.txt_rut.text = ""
        self.ids.txt_edad.text = ""
        self.ids.spn_genero.text = "Masculino"
        self.ids.combo_especialidad.texto = ""
        self.ids.txt_sub_especialidad.text = ""
        self.ids.combo_turno.texto = ""
        self.ids.spn_contrato.text = "Planta"
        self.ids.spn_disponibilidad.text = "Disponible"
        self.ids.txt_correo.text = ""
        self.ids.combo_depto.texto = ""
        self.ids.spn_gestionar_paciente.text = "Atendido - Sin cambio de prioridad"