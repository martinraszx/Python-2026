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
from kivy.uix.modalview import ModalView

# Configuración inicial de ventana antes de cargar las pantallas
Window.size = (1060, 780)
Window.minimum_width = 340
Window.minimum_height = 500
Window.clearcolor = (0.94, 0.96, 0.98, 1)

# Importación de módulos independientes (deben estar en la misma carpeta)
from diagnostico import DiagnosticoScreen  # noqa: E402, F401
from institucion import InstitucionScreen  # noqa: E402, F401
from medico import MedicoScreen  # noqa: E402, F401

CARPETA_ACTUAL = os.path.dirname(os.path.abspath(__file__))
RUTA_LOGO = os.path.join(CARPETA_ACTUAL, "logo.png")
ANCHO_MODO_TELEFONO = 680

TITULOS_PANTALLAS = {
    "paciente": "Paciente",
    "medico": "Médico",
    "atencion": "Atención",
    "diagnostico": "Diagnóstico",
    "institucion": "Institución",
}

KV_MAIN = """
#:import NoTransition kivy.uix.screenmanager.NoTransition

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
        Ellipse:
            pos: (self.center_x - 7.5, self.center_y - 7.5)
            size: (15, 15)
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
                text: "Acceso directo listo para conectar su propio archivo .py."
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

BoxLayout:
    orientation: 'vertical'

    # BARRA SUPERIOR: LOGO IZQUIERDA + ZONA CENTRAL RESPONSIVE + TUERCA DERECHA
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

        LogoWidget:

        # ZONA CENTRAL: alterna entre menú escritorio y barra móvil sin dejar espacios fantasma
        FloatLayout:
            size_hint_x: 1

            # MENÚ HORIZONTAL (Solo escritorio)
            BoxLayout:
                orientation: 'horizontal'
                spacing: 10
                size_hint: (None, None) if app.es_movil else (1, 1)
                size: (0, 0) if app.es_movil else (1, 1)
                pos_hint: {'x': 0, 'y': 0}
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

            # TÍTULO + BOTÓN DE 3 BARRITAS (Solo modo teléfono)
            BoxLayout:
                orientation: 'horizontal'
                spacing: 10
                size_hint: (1, 1) if app.es_movil else (None, None)
                size: (1, 1) if app.es_movil else (0, 0)
                pos_hint: {'x': 0, 'y': 0}
                opacity: 1 if app.es_movil else 0
                disabled: not app.es_movil

                Label:
                    text: app.titulo_pantalla_actual
                    font_size: '16sp'
                    bold: True
                    color: app.color_texto
                    halign: 'left'
                    valign: 'middle'
                    text_size: self.size
                    shorten: True
                    shorten_from: 'right'

                BotonHamburguesa:
                    size_hint: None, None
                    size: (42, 42) if app.es_movil else (0, 0)
                    pos_hint: {'center_y': 0.5}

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
        InstitucionScreen:
            name: "institucion"
        MedicoScreen:
            name: "medico"
        PantallaSeccion:
            name: "paciente"
            titulo_seccion: "Paciente"
        PantallaSeccion:
            name: "atencion"
            titulo_seccion: "Atención"
"""


class MenuConfiguracion(ModalView):
    """Menú emergente para cambiar tema (claro/oscuro) y tamaño de letra."""


class ClinicaApp(App):
    pantalla_actual = StringProperty("diagnostico")
    titulo_pantalla_actual = StringProperty("Diagnóstico")
    fecha_hoy = StringProperty(datetime.now().strftime("%d/%m/%Y"))
    es_movil = BooleanProperty(False)
    menu_abierto = BooleanProperty(False)
    ruta_logo = StringProperty(RUTA_LOGO)
    tiene_logo = BooleanProperty(os.path.exists(RUTA_LOGO))

    modo_oscuro = BooleanProperty(False)
    tamano_letra = NumericProperty(14)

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
        self.title = "Sistema Clínico - Red Hospitalaria"
        self.aplicar_paleta()
        return Builder.load_string(KV_MAIN)

    def on_start(self):
        pantalla_diag = self.root.ids.sm.get_screen("diagnostico")
        pantalla_diag.inicializar()

        pantalla_inst = self.root.ids.sm.get_screen("institucion")
        pantalla_inst.inicializar()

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