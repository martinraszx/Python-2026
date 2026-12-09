import os
from datetime import datetime

from kivy.app import App
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import (
    BooleanProperty,
    ListProperty,
    NumericProperty,
    StringProperty,
)
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView

Window.size = (1060, 780)
Window.clearcolor = (0.94, 0.96, 0.98, 1)

# Ruta del logo (busca 'logo.png' en la misma carpeta que este archivo .py)
CARPETA_ACTUAL = os.path.dirname(os.path.abspath(__file__))
RUTA_LOGO = os.path.join(CARPETA_ACTUAL, "logo.png")

# Ancho en píxeles bajo el cual la app cambia a modo teléfono (menú de 3 barritas)
ANCHO_MODO_TELEFONO = 680

# Integrantes fijos e inmodificables
EQUIPO_FIJO = (
    ("Martín Aguirre", "Primer año"),
    ("Diego De La Barra", "Segundo año"),
    ("Dayana Levicoy", "Segundo año"),
    ("Angel Punoñanco", "Primer año"),
)

TITULOS_PANTALLAS = {
    "paciente": "Paciente",
    "medico": "Médico",
    "atencion": "Atención",
    "diagnostico": "Diagnóstico",
    "institucion": "Institución",
}


# =========================================================
# MODELO DE DOMINIO (Encapsulado, separado de la vista)
# =========================================================
class MedicamentoPrescrito:
    def __init__(self, farmaco: str, dosis: str, frecuencia: str, duracion: str):
        self.__farmaco = farmaco
        self.__dosis = dosis
        self.__frecuencia = frecuencia
        self.__duracion = duracion

    def obtener_detalle(self) -> str:
        return (
            f"- {self.__farmaco} | Dosis: {self.__dosis} | "
            f"Frecuencia: {self.__frecuencia} | Duración: {self.__duracion}"
        )


class IntegranteEquipo:
    def __init__(self, nombre: str, anio_cursa: str):
        self.__nombre = nombre
        self.__anio_cursa = anio_cursa

    def obtener_detalle(self) -> str:
        return f"- {self.__nombre} — {self.__anio_cursa}"


class Diagnostico:
    def __init__(
        self,
        rut_medico: str,
        nombre_medico: str,
        rut_paciente: str,
        nombre_paciente: str,
        fecha_actual: str,
        box_atencion: str,
        diagnostico_principal: str,
        codigo_cie10: str,
        triaje: str,
        reposo_dias: int,
        sintomas: str,
        observaciones: str,
        indicaciones: str,
    ):
        self.__rut_medico = rut_medico
        self.__nombre_medico = nombre_medico
        self.__rut_paciente = rut_paciente
        self.__nombre_paciente = nombre_paciente
        self.__fecha_actual = fecha_actual
        self.__box_atencion = box_atencion
        self.__diagnostico_principal = diagnostico_principal
        self.__codigo_cie10 = codigo_cie10
        self.__triaje = triaje
        self.__reposo_dias = reposo_dias
        self.__sintomas = sintomas
        self.__observaciones = observaciones
        self.__indicaciones = indicaciones
        self.__medicamentos: list[MedicamentoPrescrito] = []
        self.__integrantes_equipo: list[IntegranteEquipo] = [
            IntegranteEquipo(nombre, anio) for nombre, anio in EQUIPO_FIJO
        ]

    def prescribir_medicamento(self, medicamento: MedicamentoPrescrito) -> None:
        self.__medicamentos.append(medicamento)

    def generar_documento(self) -> str:
        if self.__medicamentos:
            texto_meds = "\n".join(m.obtener_detalle() for m in self.__medicamentos)
        else:
            texto_meds = "- Sin fármacos prescritos"

        texto_equipo = "\n".join(
            i.obtener_detalle() for i in self.__integrantes_equipo
        )

        return (
            f"Médico: {self.__nombre_medico or 'No especificado'} (RUT: {self.__rut_medico or 'No especificado'})\n"
            f"Paciente: {self.__nombre_paciente or 'No especificado'} (RUT: {self.__rut_paciente or 'No especificado'})\n"
            f"Fecha: {self.__fecha_actual}   |   Box: {self.__box_atencion or 'No especificado'}\n"
            f"{'-' * 52}\n"
            f"Diagnóstico Principal: {self.__diagnostico_principal}\n"
            f"Código CIE-10: {self.__codigo_cie10 or 'No especificado'}\n"
            f"Triaje: {self.__triaje}\n"
            f"Reposo indicado: {self.__reposo_dias} día(s)\n\n"
            f"Síntomas:\n{self.__sintomas or 'Ninguno registrado'}\n\n"
            f"Observaciones:\n{self.__observaciones or 'Sin observaciones'}\n\n"
            f"Indicaciones:\n{self.__indicaciones or 'Sin indicaciones adicionales'}\n\n"
            f"Fármacos Prescritos:\n{texto_meds}\n\n"
            f"Integrantes del Equipo:\n{texto_equipo}"
        )


# =========================================================
# INTERFAZ DECLARATIVA EN LENGUAJE KV
# =========================================================
KV_SISTEMA_DIAGNOSTICO = """
#:import NoTransition kivy.uix.screenmanager.NoTransition

<EtiquetaCampo@Label>:
    size_hint_y: None
    height: max(22, int(app.tamano_letra * 1.5))
    font_size: f'{max(11, int(app.tamano_letra) - 1)}sp'
    bold: True
    color: app.color_texto
    halign: 'left'
    valign: 'middle'
    text_size: self.size

<CampoTexto@TextInput>:
    multiline: False
    size_hint_y: None
    height: max(38, int(app.tamano_letra * 2.55))
    padding: [10, 8, 10, 8]
    font_size: f'{int(app.tamano_letra)}sp'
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

<CampoMultilinea@TextInput>:
    multiline: True
    size_hint_y: None
    height: max(76, int(app.tamano_letra * 5.2))
    padding: [10, 8, 10, 8]
    font_size: f'{int(app.tamano_letra)}sp'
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

<NavButton@Button>:
    pantalla: ""
    font_size: '14sp'
    bold: app.pantalla_actual == self.pantalla
    background_normal: ''
    background_color: 0, 0, 0, 0
    color: (1, 1, 1, 1) if app.pantalla_actual == self.pantalla else app.color_texto
    on_release: app.cambiar_pantalla(self.pantalla)
    canvas.before:
        Color:
            rgba: (0.10, 0.46, 0.82, 1) if app.pantalla_actual == self.pantalla else app.color_boton_inactivo
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [8]
        Color:
            rgba: (0.10, 0.46, 0.82, 1) if app.pantalla_actual == self.pantalla else app.color_borde
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 8)
            width: 1.1

<BotonHamburguesa@Button>:
    background_normal: ''
    background_color: 0, 0, 0, 0
    on_release: app.alternar_menu_movil()
    canvas.before:
        Color:
            rgba: ((0.18, 0.34, 0.52, 1) if app.modo_oscuro else (0.86, 0.93, 1.0, 1)) if (app.es_movil and app.menu_abierto) else (app.color_boton_inactivo if app.es_movil else (0, 0, 0, 0))
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [8]
        Color:
            rgba: ((0.20, 0.60, 0.96, 1) if app.menu_abierto else app.color_borde) if app.es_movil else (0, 0, 0, 0)
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 8)
            width: 1.2
    canvas.after:
        Color:
            rgba: ((0.35, 0.72, 1, 1) if app.modo_oscuro else (0.10, 0.46, 0.82, 1)) if app.es_movil else (0, 0, 0, 0)
        RoundedRectangle:
            pos: (self.x + 11, self.center_y + 7)
            size: (max(0, self.width - 22), 3 if app.es_movil else 0)
            radius: [1.5]
        RoundedRectangle:
            pos: (self.x + 11, self.center_y - 1.5)
            size: (max(0, self.width - 22), 3 if app.es_movil else 0)
            radius: [1.5]
        RoundedRectangle:
            pos: (self.x + 11, self.center_y - 10)
            size: (max(0, self.width - 22), 3 if app.es_movil else 0)
            radius: [1.5]

<BotonTuerca@Button>:
    size_hint: None, None
    size: (42, 42)
    pos_hint: {'center_y': 0.5}
    background_normal: ''
    background_color: 0, 0, 0, 0
    on_release: app.abrir_menu_configuracion()
    canvas.before:
        Color:
            rgba: app.color_boton_inactivo
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [8]
        Color:
            rgba: app.color_borde
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 8)
            width: 1.1
    canvas.after:
        # 8 dientes de la tuerca (4 líneas cruzadas)
        Color:
            rgba: (0.42, 0.76, 1, 1) if app.modo_oscuro else (0.14, 0.44, 0.76, 1)
        Line:
            points: [self.center_x - 10.5, self.center_y, self.center_x + 10.5, self.center_y]
            width: 2.4
            cap: 'square'
        Line:
            points: [self.center_x, self.center_y - 10.5, self.center_x, self.center_y + 10.5]
            width: 2.4
            cap: 'square'
        Line:
            points: [self.center_x - 7.4, self.center_y - 7.4, self.center_x + 7.4, self.center_y + 7.4]
            width: 2.4
            cap: 'square'
        Line:
            points: [self.center_x - 7.4, self.center_y + 7.4, self.center_x + 7.4, self.center_y - 7.4]
            width: 2.4
            cap: 'square'
        # Cuerpo circular de la tuerca
        Ellipse:
            pos: (self.center_x - 7.5, self.center_y - 7.5)
            size: (15, 15)
        # Orificio central
        Color:
            rgba: app.color_boton_inactivo
        Ellipse:
            pos: (self.center_x - 3.6, self.center_y - 3.6)
            size: (7.2, 7.2)

<MenuConfiguracion>:
    size_hint: (0.92 if app.es_movil else None, None)
    width: 390 if not app.es_movil else self.width
    height: 360
    auto_dismiss: True
    background: ''
    background_color: 0, 0, 0, 0.45

    BoxLayout:
        orientation: 'vertical'
        padding: 20
        spacing: 14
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

        # Título del menú
        BoxLayout:
            orientation: 'horizontal'
            size_hint_y: None
            height: 34

            Label:
                text: "Configuración"
                font_size: '18sp'
                bold: True
                color: app.color_texto
                halign: 'left'
                valign: 'middle'
                text_size: self.size

            Button:
                text: "X"
                size_hint: None, None
                size: (32, 32)
                bold: True
                font_size: '13sp'
                background_normal: ''
                background_color: app.color_boton_inactivo
                color: app.color_texto
                on_release: root.dismiss()

        # Bloque 1: Modo Claro / Oscuro
        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: 76
            spacing: 8

            Label:
                text: "Apariencia"
                size_hint_y: None
                height: 22
                font_size: '14sp'
                bold: True
                color: app.color_texto
                halign: 'left'
                valign: 'middle'
                text_size: self.size

            BoxLayout:
                orientation: 'horizontal'
                size_hint_y: None
                height: 42
                spacing: 10

                Button:
                    text: "Modo Claro"
                    bold: not app.modo_oscuro
                    font_size: '14sp'
                    background_normal: ''
                    background_color: (0.10, 0.46, 0.82, 1) if not app.modo_oscuro else app.color_boton_inactivo
                    color: (1, 1, 1, 1) if not app.modo_oscuro else app.color_texto
                    on_release: app.establecer_modo_oscuro(False)

                Button:
                    text: "Modo Oscuro"
                    bold: app.modo_oscuro
                    font_size: '14sp'
                    background_normal: ''
                    background_color: (0.10, 0.46, 0.82, 1) if app.modo_oscuro else app.color_boton_inactivo
                    color: (1, 1, 1, 1) if app.modo_oscuro else app.color_texto
                    on_release: app.establecer_modo_oscuro(True)

        # Bloque 2: Tamaño de letra del diagnóstico
        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: 136
            spacing: 8

            BoxLayout:
                orientation: 'horizontal'
                size_hint_y: None
                height: 24

                Label:
                    text: "Tamaño de letra del diagnóstico"
                    font_size: '14sp'
                    bold: True
                    color: app.color_texto
                    halign: 'left'
                    valign: 'middle'
                    text_size: self.size

                Label:
                    text: f"{int(app.tamano_letra)} pt"
                    size_hint_x: None
                    width: 55
                    font_size: '14sp'
                    bold: True
                    color: 0.20, 0.60, 0.96, 1
                    halign: 'right'
                    valign: 'middle'
                    text_size: self.size

            # Botones rápidos
            BoxLayout:
                orientation: 'horizontal'
                size_hint_y: None
                height: 36
                spacing: 8

                Button:
                    text: "Pequeña"
                    font_size: '12sp'
                    bold: int(app.tamano_letra) == 12
                    background_normal: ''
                    background_color: (0.10, 0.46, 0.82, 1) if int(app.tamano_letra) == 12 else app.color_boton_inactivo
                    color: (1, 1, 1, 1) if int(app.tamano_letra) == 12 else app.color_texto
                    on_release: app.establecer_tamano_letra(12)

                Button:
                    text: "Normal"
                    font_size: '12sp'
                    bold: int(app.tamano_letra) == 14
                    background_normal: ''
                    background_color: (0.10, 0.46, 0.82, 1) if int(app.tamano_letra) == 14 else app.color_boton_inactivo
                    color: (1, 1, 1, 1) if int(app.tamano_letra) == 14 else app.color_texto
                    on_release: app.establecer_tamano_letra(14)

                Button:
                    text: "Grande"
                    font_size: '12sp'
                    bold: int(app.tamano_letra) == 17
                    background_normal: ''
                    background_color: (0.10, 0.46, 0.82, 1) if int(app.tamano_letra) == 17 else app.color_boton_inactivo
                    color: (1, 1, 1, 1) if int(app.tamano_letra) == 17 else app.color_texto
                    on_release: app.establecer_tamano_letra(17)

                Button:
                    text: "Extra"
                    font_size: '12sp'
                    bold: int(app.tamano_letra) == 20
                    background_normal: ''
                    background_color: (0.10, 0.46, 0.82, 1) if int(app.tamano_letra) == 20 else app.color_boton_inactivo
                    color: (1, 1, 1, 1) if int(app.tamano_letra) == 20 else app.color_texto
                    on_release: app.establecer_tamano_letra(20)

            # Control deslizante fino
            Slider:
                min: 11
                max: 22
                step: 1
                value: app.tamano_letra
                size_hint_y: None
                height: 30
                on_value: app.establecer_tamano_letra(self.value)

            Label:
                text: "Ejemplo de texto en el diagnóstico"
                font_size: f"{int(app.tamano_letra)}sp"
                color: app.color_texto_suave
                size_hint_y: None
                height: 28
                halign: 'center'
                valign: 'middle'
                text_size: self.size

        Button:
            text: "Listo"
            size_hint_y: None
            height: 42
            bold: True
            font_size: '14sp'
            background_normal: ''
            background_color: 0.10, 0.46, 0.82, 1
            color: 1, 1, 1, 1
            on_release: root.dismiss()

<LogoWidget@FloatLayout>:
    size_hint: None, None
    size: (42, 42)
    pos_hint: {'center_y': 0.5}
    canvas.before:
        Color:
            rgba: (1, 1, 1, 1) if app.tiene_logo else (0.10, 0.46, 0.82, 1)
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [8]
        Color:
            rgba: 0.10, 0.46, 0.82, 1
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 8)
            width: 1.1

    Image:
        source: app.ruta_logo if app.tiene_logo else ""
        fit_mode: 'contain'
        size_hint: (0.86, 0.86)
        pos_hint: {'center_x': 0.5, 'center_y': 0.5}
        opacity: 1 if app.tiene_logo else 0

    Label:
        text: "LOGO"
        font_size: '10sp'
        bold: True
        color: 1, 1, 1, 1
        size_hint: (1, 1)
        pos_hint: {'center_x': 0.5, 'center_y': 0.5}
        opacity: 0 if app.tiene_logo else 1

<FilaFarmaco>:
    orientation: 'vertical' if app.es_movil else 'horizontal'
    size_hint_y: None
    height: self.minimum_height if app.es_movil else max(76, int(app.tamano_letra * 4.5) + 18)
    padding: [10, 8]
    spacing: 10
    canvas.before:
        Color:
            rgba: app.color_tarjeta_alt
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [8]
        Color:
            rgba: app.color_borde
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 8)
            width: 1.0

    BoxLayout:
        orientation: 'vertical'
        size_hint_y: None
        height: self.minimum_height
        spacing: 2
        EtiquetaCampo:
            text: "Fármaco"
        CampoTexto:
            id: txt_farmaco
            hint_text: "Ej. Paracetamol 500mg"

    BoxLayout:
        orientation: 'vertical'
        size_hint_y: None
        height: self.minimum_height
        spacing: 2
        EtiquetaCampo:
            text: "Dosis"
        CampoTexto:
            id: txt_dosis
            hint_text: "Ej. 1 comprimido"

    BoxLayout:
        orientation: 'vertical'
        size_hint_y: None
        height: self.minimum_height
        spacing: 2
        EtiquetaCampo:
            text: "Frecuencia"
        CampoTexto:
            id: txt_frecuencia
            hint_text: "Ej. Cada 8 horas"

    BoxLayout:
        orientation: 'vertical'
        size_hint_y: None
        height: self.minimum_height
        spacing: 2
        EtiquetaCampo:
            text: "Duración"
        CampoTexto:
            id: txt_duracion
            hint_text: "Ej. 5 días"

    BoxLayout:
        orientation: 'vertical'
        size_hint_x: 1 if app.es_movil else None
        width: 40
        size_hint_y: None
        height: self.minimum_height
        spacing: 2
        Label:
            size_hint_y: None
            height: 0 if app.es_movil else max(22, int(app.tamano_letra * 1.5))
        Button:
            text: "Eliminar fármaco" if app.es_movil else "X"
            bold: True
            font_size: '13sp'
            size_hint_y: None
            height: max(38, int(app.tamano_letra * 2.55))
            background_normal: ''
            background_color: 0.86, 0.26, 0.28, 1
            color: 1, 1, 1, 1
            on_release: root.eliminar_esta_fila()

<FilaIntegranteFija>:
    orientation: 'horizontal'
    size_hint_y: None
    height: max(42, int(app.tamano_letra * 2.6))
    padding: [12, 6]
    spacing: 10
    canvas.before:
        Color:
            rgba: app.color_tarjeta_alt
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [8]
        Color:
            rgba: app.color_borde
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 8)
            width: 1.0

    Label:
        text: root.nombre
        font_size: f'{max(12, int(app.tamano_letra) - 1)}sp' if app.es_movil else f'{int(app.tamano_letra)}sp'
        bold: True
        color: app.color_texto
        halign: 'left'
        valign: 'middle'
        text_size: self.size

    Label:
        text: root.anio_cursa
        size_hint_x: None
        width: 118 if app.es_movil else 150
        font_size: '12sp' if app.es_movil else '13sp'
        bold: True
        color: app.color_badge_texto
        halign: 'center'
        valign: 'middle'
        text_size: self.size
        canvas.before:
            Color:
                rgba: app.color_badge_fondo
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [6]

<PantallaSeccion@Screen>:
    titulo_seccion: ""
    BoxLayout:
        orientation: 'vertical'
        padding: 18 if app.es_movil else 32
        spacing: 16
        BoxLayout:
            orientation: 'vertical'
            padding: 20 if app.es_movil else 28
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
                    width: 1.1
            Label:
                text: f"Pestaña: {root.titulo_seccion}"
                font_size: '20sp'
                bold: True
                color: app.color_texto
                size_hint_y: None
                height: 40
            Label:
                text: "Acceso directo listo para integrar la lógica de esta sección."
                font_size: '14sp'
                color: app.color_texto_suave
                halign: 'center'
                text_size: self.size
            Button:
                text: "Volver a Diagnóstico"
                size_hint: None, None
                size: 200, 42
                pos_hint: {'center_x': 0.5}
                bold: True
                background_normal: ''
                background_color: 0.10, 0.46, 0.82, 1
                color: 1, 1, 1, 1
                on_release: app.cambiar_pantalla('diagnostico')

<DiagnosticoScreen>:
    ScrollView:
        do_scroll_x: False
        bar_width: 9
        scroll_type: ['bars', 'content']

        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: self.minimum_height
            padding: [12, 12, 12, 20] if app.es_movil else [20, 14, 20, 24]
            spacing: 14

            # =====================================================
            # CABECERA: RUT + NOMBRE (MÉDICO/PACIENTE) + FECHA/BOX
            # =====================================================
            BoxLayout:
                orientation: 'vertical'
                size_hint_y: None
                height: self.minimum_height
                padding: 14 if app.es_movil else 18
                spacing: 12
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

                # Fila 1: RUT Médico | Nombre Médico | Fecha Actual
                BoxLayout:
                    orientation: 'vertical' if app.es_movil else 'horizontal'
                    size_hint_y: None
                    height: self.minimum_height if app.es_movil else max(63, int(app.tamano_letra * 4.3))
                    spacing: 10 if app.es_movil else 14

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.85
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 3
                        EtiquetaCampo:
                            text: "RUT del Médico *"
                        CampoTexto:
                            id: txt_rut_medico
                            hint_text: "Ej. 15.234.567-8"

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 1.45
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 3
                        EtiquetaCampo:
                            text: "Nombre del Médico *"
                        CampoTexto:
                            id: txt_nombre_medico
                            hint_text: "Ej. Dr. Juan Pérez"

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.75
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 3
                        EtiquetaCampo:
                            text: "Fecha Actual"
                        CampoTexto:
                            id: txt_fecha
                            text: app.fecha_hoy
                            readonly: True
                            background_color: app.color_tarjeta_alt

                # Fila 2: RUT Paciente | Nombre Paciente | Box de Atención
                BoxLayout:
                    orientation: 'vertical' if app.es_movil else 'horizontal'
                    size_hint_y: None
                    height: self.minimum_height if app.es_movil else max(63, int(app.tamano_letra * 4.3))
                    spacing: 10 if app.es_movil else 14

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.85
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 3
                        EtiquetaCampo:
                            text: "RUT del Paciente *"
                        CampoTexto:
                            id: txt_rut_paciente
                            hint_text: "Ej. 19.876.543-2"

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 1.45
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 3
                        EtiquetaCampo:
                            text: "Nombre del Paciente *"
                        CampoTexto:
                            id: txt_nombre_paciente
                            hint_text: "Ej. María González"

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.75
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 3
                        EtiquetaCampo:
                            text: "Box de Atención"
                        CampoTexto:
                            id: txt_box
                            hint_text: "Ej. Box 4"

            # =====================================================
            # CUERPO DEL FORMULARIO DE DIAGNÓSTICO
            # =====================================================
            BoxLayout:
                orientation: 'vertical'
                size_hint_y: None
                height: self.minimum_height
                padding: 14 if app.es_movil else 20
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

                # FILA 1: Diagnóstico Principal | Código CIE-10
                BoxLayout:
                    orientation: 'vertical' if app.es_movil else 'horizontal'
                    size_hint_y: None
                    height: self.minimum_height if app.es_movil else max(64, int(app.tamano_letra * 4.4))
                    spacing: 12 if app.es_movil else 18

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 4
                        EtiquetaCampo:
                            text: "Diagnóstico Principal *"
                        CampoTexto:
                            id: txt_diagnostico
                            hint_text: "Ej. Infección respiratoria aguda"

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.65
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 4
                        EtiquetaCampo:
                            text: "Código CIE-10"
                        CampoTexto:
                            id: txt_cie10
                            hint_text: "Ej. J06.9"

                # FILA 2: Triaje | Reposo Días
                BoxLayout:
                    orientation: 'vertical' if app.es_movil else 'horizontal'
                    size_hint_y: None
                    height: self.minimum_height if app.es_movil else max(64, int(app.tamano_letra * 4.4))
                    spacing: 12 if app.es_movil else 18

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 4
                        EtiquetaCampo:
                            text: "Triaje"
                        Spinner:
                            id: spn_triaje
                            text: "Nivel 3 - Urgencia"
                            values:
                                [
                                "Nivel 1 - Resucitación",
                                "Nivel 2 - Emergencia",
                                "Nivel 3 - Urgencia",
                                "Nivel 4 - Menos Urgente",
                                "Nivel 5 - No Urgente",
                                ]
                            size_hint_y: None
                            height: max(38, int(app.tamano_letra * 2.55))
                            font_size: f'{int(app.tamano_letra)}sp'
                            background_normal: ''
                            background_color: app.color_input
                            color: app.color_texto
                            canvas.after:
                                Color:
                                    rgba: app.color_borde
                                Line:
                                    rectangle: (self.x, self.y, self.width, self.height)
                                    width: 1.0

                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_x: 1 if app.es_movil else 0.65
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 4
                        EtiquetaCampo:
                            text: "Reposo (Días)"
                        CampoTexto:
                            id: txt_reposo
                            text: "0"
                            input_filter: 'int'
                            hint_text: "Cantidad de días"

                # FILA 3: Síntomas
                BoxLayout:
                    orientation: 'vertical'
                    size_hint_y: None
                    height: self.minimum_height
                    spacing: 4
                    EtiquetaCampo:
                        text: "Síntomas"
                    CampoMultilinea:
                        id: txt_sintomas
                        hint_text: "Describe los síntomas presentados por el paciente..."

                # FILA 4: Observaciones
                BoxLayout:
                    orientation: 'vertical'
                    size_hint_y: None
                    height: self.minimum_height
                    spacing: 4
                    EtiquetaCampo:
                        text: "Observaciones"
                    CampoMultilinea:
                        id: txt_observaciones
                        hint_text: "Notas clínicas adicionales, antecedentes o hallazgos..."

                # FILA 5: Indicaciones
                BoxLayout:
                    orientation: 'vertical'
                    size_hint_y: None
                    height: self.minimum_height
                    spacing: 4
                    EtiquetaCampo:
                        text: "Indicaciones"
                    CampoMultilinea:
                        id: txt_indicaciones
                        hint_text: "Cuidados generales, dieta, señales de alarma..."

                # SECCIÓN DINÁMICA DE FÁRMACOS
                BoxLayout:
                    orientation: 'vertical'
                    size_hint_y: None
                    height: self.minimum_height
                    padding: [0, 8, 0, 0]
                    spacing: 10

                    BoxLayout:
                        orientation: 'vertical' if app.es_movil else 'horizontal'
                        size_hint_y: None
                        height: self.minimum_height if app.es_movil else 38
                        spacing: 8

                        Label:
                            text: "Prescripción de Fármacos"
                            size_hint_y: None
                            height: 30 if app.es_movil else 38
                            font_size: f'{int(app.tamano_letra) + 1}sp'
                            bold: True
                            color: app.color_texto
                            halign: 'left'
                            valign: 'middle'
                            text_size: self.size

                        BoxLayout:
                            orientation: 'horizontal'
                            size_hint_x: 1 if app.es_movil else None
                            width: 305
                            size_hint_y: None
                            height: 38
                            spacing: 10

                            Button:
                                text: "+ Añadir fármaco"
                                bold: True
                                font_size: '13sp'
                                background_normal: ''
                                background_color: 0.12, 0.62, 0.42, 1
                                color: 1, 1, 1, 1
                                on_release: root.agregar_farmaco()

                            Button:
                                text: "- Borrar último"
                                bold: True
                                font_size: '13sp'
                                background_normal: ''
                                background_color: 0.84, 0.28, 0.30, 1
                                color: 1, 1, 1, 1
                                on_release: root.borrar_ultimo_farmaco()

                    BoxLayout:
                        id: contenedor_farmacos
                        orientation: 'vertical'
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: 10

                # BARRA DE ACCIONES Y ESTADO
                BoxLayout:
                    orientation: 'vertical' if app.es_movil else 'horizontal'
                    size_hint_y: None
                    height: self.minimum_height if app.es_movil else 44
                    spacing: 10
                    padding: [0, 10, 0, 0]

                    Label:
                        text: root.mensaje_estado
                        color: root.color_estado
                        size_hint_y: None
                        height: 26 if (app.es_movil and root.mensaje_estado) else (0 if app.es_movil else 44)
                        font_size: '13sp'
                        bold: True
                        halign: 'left'
                        valign: 'middle'
                        text_size: self.size

                    BoxLayout:
                        orientation: 'horizontal'
                        size_hint_x: 1 if app.es_movil else None
                        width: 312
                        size_hint_y: None
                        height: 44
                        spacing: 12

                        Button:
                            text: "Limpiar"
                            size_hint_x: 0.4 if app.es_movil else None
                            width: 115
                            bold: True
                            background_normal: ''
                            background_color: 0.45, 0.52, 0.60, 1
                            color: 1, 1, 1, 1
                            on_release: root.limpiar_formulario()

                        Button:
                            text: "Guardar Diagnóstico"
                            size_hint_x: 0.6 if app.es_movil else None
                            width: 185
                            bold: True
                            background_normal: ''
                            background_color: 0.10, 0.46, 0.82, 1
                            color: 1, 1, 1, 1
                            on_release: root.guardar_diagnostico()

            # =====================================================
            # APARTADO PERMANENTE (SOLO LECTURA): INTEGRANTES
            # =====================================================
            BoxLayout:
                orientation: 'vertical'
                size_hint_y: None
                height: self.minimum_height
                padding: 14 if app.es_movil else 18
                spacing: 8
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
                    text: "Integrantes del Equipo"
                    size_hint_y: None
                    height: 28
                    font_size: f'{int(app.tamano_letra) + 1}sp'
                    bold: True
                    color: app.color_texto
                    halign: 'left'
                    valign: 'middle'
                    text_size: self.size

                BoxLayout:
                    id: contenedor_integrantes_fijos
                    orientation: 'vertical'
                    size_hint_y: None
                    height: self.minimum_height
                    spacing: 6

# =========================================================
# ESTRUCTURA RAÍZ: LOGO IZQUIERDA + MENÚ + TUERCA DERECHA
# =========================================================
BoxLayout:
    orientation: 'vertical'

    # BARRA SUPERIOR
    BoxLayout:
        orientation: 'horizontal'
        size_hint_y: None
        height: 62
        padding: [12, 10]
        spacing: 10
        canvas.before:
            Color:
                rgba: app.color_tarjeta
            Rectangle:
                pos: self.pos
                size: self.size
            Color:
                rgba: app.color_borde
            Line:
                points: [self.x, self.y, self.right, self.y]
                width: 1.2

        # LOGO PERMANENTE ARRIBA A LA IZQUIERDA
        LogoWidget:

        # MENÚ HORIZONTAL (Solo visible en escritorio)
        BoxLayout:
            orientation: 'horizontal'
            spacing: 10
            size_hint_x: None if app.es_movil else 1
            width: 0
            opacity: 0 if app.es_movil else 1
            disabled: app.es_movil

            NavButton:
                text: "Paciente"
                pantalla: "paciente"
            NavButton:
                text: "Médico"
                pantalla: "medico"
            NavButton:
                text: "Atención"
                pantalla: "atencion"
            NavButton:
                text: "Diagnóstico"
                pantalla: "diagnostico"
            NavButton:
                text: "Institución"
                pantalla: "institucion"

        # TÍTULO ACTUAL (Solo visible en modo teléfono)
        Label:
            text: app.titulo_pantalla_actual
            font_size: '16sp'
            bold: True
            color: app.color_texto
            halign: 'left'
            valign: 'middle'
            text_size: self.size
            size_hint_x: 1 if app.es_movil else None
            width: 0
            opacity: 1 if app.es_movil else 0

        # BOTÓN DE 3 BARRITAS (Solo visible en modo teléfono)
        BotonHamburguesa:
            size_hint: None, None
            size: (42, 42) if app.es_movil else (0, 0)
            pos_hint: {'center_y': 0.5}
            opacity: 1 if app.es_movil else 0
            disabled: not app.es_movil

        # TUERCA DE CONFIGURACIÓN SIEMPRE ARRIBA A LA DERECHA TOTAL
        BotonTuerca:

    # MENÚ DESPLEGABLE EN MODO TELÉFONO
    BoxLayout:
        orientation: 'vertical'
        size_hint_y: None
        height: self.minimum_height if (app.es_movil and app.menu_abierto) else 0
        padding: [14, 10] if (app.es_movil and app.menu_abierto) else [0, 0]
        spacing: 8 if (app.es_movil and app.menu_abierto) else 0
        opacity: 1 if (app.es_movil and app.menu_abierto) else 0
        disabled: not (app.es_movil and app.menu_abierto)
        canvas.before:
            Color:
                rgba: app.color_tarjeta_alt
            Rectangle:
                pos: self.pos
                size: self.size
            Color:
                rgba: app.color_borde if (app.es_movil and app.menu_abierto) else (0, 0, 0, 0)
            Line:
                points: [self.x, self.y, self.right, self.y]
                width: 1.2

        NavButton:
            text: "Paciente"
            pantalla: "paciente"
            size_hint_y: None
            height: 42 if (app.es_movil and app.menu_abierto) else 0
        NavButton:
            text: "Médico"
            pantalla: "medico"
            size_hint_y: None
            height: 42 if (app.es_movil and app.menu_abierto) else 0
        NavButton:
            text: "Atención"
            pantalla: "atencion"
            size_hint_y: None
            height: 42 if (app.es_movil and app.menu_abierto) else 0
        NavButton:
            text: "Diagnóstico"
            pantalla: "diagnostico"
            size_hint_y: None
            height: 42 if (app.es_movil and app.menu_abierto) else 0
        NavButton:
            text: "Institución"
            pantalla: "institucion"
            size_hint_y: None
            height: 42 if (app.es_movil and app.menu_abierto) else 0

    ScreenManager:
        id: sm
        transition: NoTransition()

        DiagnosticoScreen:
            name: "diagnostico"
        PantallaSeccion:
            name: "paciente"
            titulo_seccion: "Paciente"
        PantallaSeccion:
            name: "medico"
            titulo_seccion: "Médico"
        PantallaSeccion:
            name: "atencion"
            titulo_seccion: "Atención"
        PantallaSeccion:
            name: "institucion"
            titulo_seccion: "Institución"
"""


# =========================================================
# CONTROLADORES DE WIDGETS Y PANTALLAS
# =========================================================
class MenuConfiguracion(ModalView):
    """Menú emergente para cambiar tema (claro/oscuro) y tamaño de letra."""


class FilaFarmaco(BoxLayout):
    """Fila reutilizable: Fármaco | Dosis | Frecuencia | Duración."""

    def __init__(self, on_delete_callback=None, **kwargs):
        super().__init__(**kwargs)
        self._on_delete_callback = on_delete_callback

    def eliminar_esta_fila(self) -> None:
        if self._on_delete_callback:
            self._on_delete_callback(self)

    def limpiar(self) -> None:
        self.ids.txt_farmaco.text = ""
        self.ids.txt_dosis.text = ""
        self.ids.txt_frecuencia.text = ""
        self.ids.txt_duracion.text = ""

    def obtener_datos(self) -> dict[str, str]:
        return {
            "farmaco": self.ids.txt_farmaco.text.strip(),
            "dosis": self.ids.txt_dosis.text.strip(),
            "frecuencia": self.ids.txt_frecuencia.text.strip(),
            "duracion": self.ids.txt_duracion.text.strip(),
        }


class FilaIntegranteFija(BoxLayout):
    """Fila permanente de solo lectura para mostrar nombre y año que cursa."""

    nombre = StringProperty("")
    anio_cursa = StringProperty("")


class DiagnosticoScreen(Screen):
    mensaje_estado = StringProperty("")
    color_estado = ListProperty([0.12, 0.55, 0.32, 1])

    def cargar_integrantes_fijos(self) -> None:
        contenedor = self.ids.contenedor_integrantes_fijos
        contenedor.clear_widgets()
        for nombre, anio in EQUIPO_FIJO:
            contenedor.add_widget(FilaIntegranteFija(nombre=nombre, anio_cursa=anio))

    def agregar_farmaco(self) -> None:
        fila = FilaFarmaco(on_delete_callback=self.eliminar_farmaco)
        self.ids.contenedor_farmacos.add_widget(fila)
        total = len(self.ids.contenedor_farmacos.children)
        self.mostrar_estado(f"Fármacos en formulario: {total}", error=False)

    def eliminar_farmaco(self, fila: FilaFarmaco) -> None:
        contenedor = self.ids.contenedor_farmacos
        if len(contenedor.children) > 1:
            contenedor.remove_widget(fila)
            self.mostrar_estado("Fila de fármaco eliminada.", error=False)
        else:
            fila.limpiar()
            self.mostrar_estado("Se limpió la única fila de fármaco.", error=False)

    def borrar_ultimo_farmaco(self) -> None:
        contenedor = self.ids.contenedor_farmacos
        if len(contenedor.children) > 1:
            contenedor.remove_widget(contenedor.children[0])
            self.mostrar_estado("Último fármaco eliminado.", error=False)
        elif len(contenedor.children) == 1:
            contenedor.children[0].limpiar()
            self.mostrar_estado("Se limpió la única fila de fármaco.", error=False)

    def mostrar_estado(self, texto: str, error: bool = False) -> None:
        self.mensaje_estado = texto
        self.color_estado = [0.92, 0.30, 0.32, 1] if error else [0.16, 0.68, 0.42, 1]

    def limpiar_formulario(self) -> None:
        self.ids.txt_rut_medico.text = ""
        self.ids.txt_nombre_medico.text = ""
        self.ids.txt_rut_paciente.text = ""
        self.ids.txt_nombre_paciente.text = ""
        self.ids.txt_fecha.text = datetime.now().strftime("%d/%m/%Y")
        self.ids.txt_box.text = ""
        self.ids.txt_diagnostico.text = ""
        self.ids.txt_cie10.text = ""
        self.ids.spn_triaje.text = "Nivel 3 - Urgencia"
        self.ids.txt_reposo.text = "0"
        self.ids.txt_sintomas.text = ""
        self.ids.txt_observaciones.text = ""
        self.ids.txt_indicaciones.text = ""

        self.ids.contenedor_farmacos.clear_widgets()
        self.agregar_farmaco()
        self.mostrar_estado("Formulario reiniciado.", error=False)

    def guardar_diagnostico(self) -> None:
        rut_medico = self.ids.txt_rut_medico.text.strip()
        nombre_medico = self.ids.txt_nombre_medico.text.strip()
        rut_paciente = self.ids.txt_rut_paciente.text.strip()
        nombre_paciente = self.ids.txt_nombre_paciente.text.strip()
        diagnostico_principal = self.ids.txt_diagnostico.text.strip()

        if not rut_medico:
            self.mostrar_estado("Error: ingresa el RUT del Médico.", error=True)
            return
        if not nombre_medico:
            self.mostrar_estado("Error: ingresa el Nombre del Médico.", error=True)
            return
        if not rut_paciente:
            self.mostrar_estado("Error: ingresa el RUT del Paciente.", error=True)
            return
        if not nombre_paciente:
            self.mostrar_estado("Error: ingresa el Nombre del Paciente.", error=True)
            return
        if not diagnostico_principal:
            self.mostrar_estado("Error: ingresa el Diagnóstico Principal.", error=True)
            return

        texto_reposo = self.ids.txt_reposo.text.strip()
        reposo_dias = int(texto_reposo) if texto_reposo.isdigit() else 0

        registro = Diagnostico(
            rut_medico=rut_medico,
            nombre_medico=nombre_medico,
            rut_paciente=rut_paciente,
            nombre_paciente=nombre_paciente,
            fecha_actual=self.ids.txt_fecha.text.strip(),
            box_atencion=self.ids.txt_box.text.strip(),
            diagnostico_principal=diagnostico_principal,
            codigo_cie10=self.ids.txt_cie10.text.strip(),
            triaje=self.ids.spn_triaje.text,
            reposo_dias=reposo_dias,
            sintomas=self.ids.txt_sintomas.text.strip(),
            observaciones=self.ids.txt_observaciones.text.strip(),
            indicaciones=self.ids.txt_indicaciones.text.strip(),
        )

        for idx, fila in enumerate(
            reversed(self.ids.contenedor_farmacos.children), start=1
        ):
            datos = fila.obtener_datos()
            if any(datos.values()):
                if not datos["farmaco"]:
                    self.mostrar_estado(
                        f"Error: falta el nombre del fármaco en la fila #{idx}.",
                        error=True,
                    )
                    return
                registro.prescribir_medicamento(
                    MedicamentoPrescrito(
                        farmaco=datos["farmaco"],
                        dosis=datos["dosis"] or "Según indicación",
                        frecuencia=datos["frecuencia"] or "Según indicación",
                        duracion=datos["duracion"] or "Según indicación",
                    )
                )

        self.mostrar_estado("Diagnóstico registrado correctamente.", error=False)
        self.mostrar_resumen_popup(registro.generar_documento())

    def mostrar_resumen_popup(self, documento: str) -> None:
        app = App.get_running_app()
        contenido = BoxLayout(orientation="vertical", padding=16, spacing=12)
        scroll = ScrollView(do_scroll_x=False)
        lbl_doc = Label(
            text=documento,
            font_size=f"{int(app.tamano_letra)}sp",
            size_hint_y=None,
            halign="left",
            valign="top",
            color=(0.95, 0.97, 1, 1),
        )
        lbl_doc.bind(
            width=lambda inst, val: setattr(inst, "text_size", (val, None)),
            texture_size=lambda inst, val: setattr(inst, "height", val[1] + 12),
        )
        scroll.add_widget(lbl_doc)
        contenido.add_widget(scroll)

        btn_cerrar = Button(
            text="Cerrar",
            size_hint_y=None,
            height=42,
            bold=True,
            background_normal="",
            background_color=(0.10, 0.46, 0.82, 1),
        )
        contenido.add_widget(btn_cerrar)

        popup = Popup(
            title="Ficha de Diagnóstico Generada",
            content=contenido,
            size_hint=(0.90 if app.es_movil else 0.70, 0.78),
        )
        btn_cerrar.bind(on_release=popup.dismiss)
        popup.open()


class ClinicaApp(App):
    pantalla_actual = StringProperty("diagnostico")
    titulo_pantalla_actual = StringProperty("Diagnóstico")
    fecha_hoy = StringProperty(datetime.now().strftime("%d/%m/%Y"))
    es_movil = BooleanProperty(False)
    menu_abierto = BooleanProperty(False)
    ruta_logo = StringProperty(RUTA_LOGO)
    tiene_logo = BooleanProperty(os.path.exists(RUTA_LOGO))

    # Configuración de tema y tamaño de letra
    modo_oscuro = BooleanProperty(False)
    tamano_letra = NumericProperty(14)

    # Paleta reactiva (inicia en modo claro)
    color_tarjeta = ListProperty([1, 1, 1, 1])
    color_tarjeta_alt = ListProperty([0.96, 0.98, 1.0, 1])
    color_input = ListProperty([1, 1, 1, 1])
    color_borde = ListProperty([0.78, 0.84, 0.91, 1])
    color_texto = ListProperty([0.14, 0.20, 0.28, 1])
    color_texto_suave = ListProperty([0.50, 0.56, 0.64, 1])
    color_boton_inactivo = ListProperty([0.94, 0.96, 0.99, 1])
    color_badge_fondo = ListProperty([0.86, 0.92, 0.99, 1])
    color_badge_texto = ListProperty([0.10, 0.42, 0.74, 1])

    def build(self):
        self.title = "Sistema Clínico - Diagnóstico"
        self.aplicar_paleta()
        return Builder.load_string(KV_SISTEMA_DIAGNOSTICO)

    def on_start(self):
        pantalla_diag = self.root.ids.sm.get_screen("diagnostico")
        pantalla_diag.agregar_farmaco()
        pantalla_diag.cargar_integrantes_fijos()
        pantalla_diag.mensaje_estado = ""

        Window.bind(width=self._actualizar_modo_pantalla)
        self._actualizar_modo_pantalla(Window, Window.width)

    def _actualizar_modo_pantalla(self, _window, ancho: float) -> None:
        modo_telefono = ancho < ANCHO_MODO_TELEFONO
        self.es_movil = modo_telefono
        if not modo_telefono:
            self.menu_abierto = False

    def alternar_menu_movil(self) -> None:
        self.menu_abierto = not self.menu_abierto

    def abrir_menu_configuracion(self) -> None:
        self.menu_abierto = False
        MenuConfiguracion().open()

    def establecer_modo_oscuro(self, activar: bool) -> None:
        self.modo_oscuro = activar
        self.aplicar_paleta()

    def establecer_tamano_letra(self, nuevo_tamano: float) -> None:
        self.tamano_letra = int(nuevo_tamano)

    def aplicar_paleta(self) -> None:
        if self.modo_oscuro:
            Window.clearcolor = (0.08, 0.10, 0.14, 1)
            self.color_tarjeta = [0.13, 0.16, 0.21, 1]
            self.color_tarjeta_alt = [0.17, 0.21, 0.27, 1]
            self.color_input = [0.10, 0.13, 0.18, 1]
            self.color_borde = [0.27, 0.33, 0.42, 1]
            self.color_texto = [0.92, 0.95, 0.99, 1]
            self.color_texto_suave = [0.62, 0.69, 0.78, 1]
            self.color_boton_inactivo = [0.18, 0.22, 0.29, 1]
            self.color_badge_fondo = [0.16, 0.28, 0.44, 1]
            self.color_badge_texto = [0.58, 0.82, 1.0, 1]
        else:
            Window.clearcolor = (0.94, 0.96, 0.98, 1)
            self.color_tarjeta = [1, 1, 1, 1]
            self.color_tarjeta_alt = [0.96, 0.98, 1.0, 1]
            self.color_input = [1, 1, 1, 1]
            self.color_borde = [0.78, 0.84, 0.91, 1]
            self.color_texto = [0.14, 0.20, 0.28, 1]
            self.color_texto_suave = [0.50, 0.56, 0.64, 1]
            self.color_boton_inactivo = [0.94, 0.96, 0.99, 1]
            self.color_badge_fondo = [0.86, 0.92, 0.99, 1]
            self.color_badge_texto = [0.10, 0.42, 0.74, 1]

    def cambiar_pantalla(self, nombre_pantalla: str) -> None:
        self.pantalla_actual = nombre_pantalla
        self.titulo_pantalla_actual = TITULOS_PANTALLAS.get(
            nombre_pantalla, nombre_pantalla.capitalize()
        )
        self.root.ids.sm.current = nombre_pantalla
        self.menu_abierto = False


if __name__ == "__main__":
    ClinicaApp().run()