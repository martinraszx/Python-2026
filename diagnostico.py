import os
from datetime import datetime

from kivy.app import App
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import BooleanProperty, ListProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView

Window.size = (1020, 760)
Window.minimum_width = 340
Window.minimum_height = 500
Window.clearcolor = (0.94, 0.96, 0.98, 1)

RUTA_LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.png")
EQUIPO_FIJO = (
    ("Martín Aguirre", "Primer año"),
    ("Diego De La Barra", "Segundo año"),
    ("Dayana Levicoy", "Segundo año"),
    ("Angel Punoñanco", "Primer año"),
)

# Validadores
es_rut_valido = (
    lambda r: bool(r)
    and all(c.isdigit() or c in ".-" for c in r)
    and 7 <= sum(c.isdigit() for c in r) <= 9
)
palabras = lambda t: len(t.split())
letras = lambda t: sum(c.isalpha() for c in t)
tiene_num = lambda t: any(c.isdigit() for c in t)


class Diagnostico:
    def __init__(self, datos: dict[str, str], medicamentos: list[dict[str, str]]):
        self.__datos = datos
        self.__medicamentos = medicamentos

    def generar_documento(self) -> str:
        d = self.__datos
        meds = "\n".join(
            f"- {m['farmaco']} | Dosis: {m['dosis']} | Frecuencia: {m['frecuencia']} | Duración: {m['duracion']}"
            for m in self.__medicamentos
        ) or "- Sin fármacos prescritos"
        equipo = "\n".join(f"- {n} — {a}" for n, a in EQUIPO_FIJO)
        return (
            f"Médico: {d['nombre_medico']} (RUT: {d['rut_medico']})\n"
            f"Paciente: {d['nombre_paciente']} (RUT: {d['rut_paciente']})\n"
            f"Fecha: {d['fecha']}   |   Box: {d['box']}\n{'-' * 52}\n"
            f"Diagnóstico Principal: {d['diagnostico']}\n"
            f"Código CIE-10: {d['cie10'] or 'No especificado'}\n"
            f"Triaje: {d['triaje']}\nReposo indicado: {d['reposo']}\n\n"
            f"Síntomas:\n{d['sintomas']}\n\nObservaciones:\n{d['observaciones']}\n\n"
            f"Indicaciones:\n{d['indicaciones']}\n\n"
            f"Fármacos Prescritos:\n{meds}\n\nIntegrantes del Equipo:\n{equipo}"
        )


class CampoValidado(BoxLayout):
    etiqueta = StringProperty("")
    hint = StringProperty("")
    texto_inicial = StringProperty("")
    error = StringProperty("")
    multilinea = BooleanProperty(False)
    solo_lectura = BooleanProperty(False)

    @property
    def valor(self) -> str:
        return self.ids.inp.text.strip()

    @valor.setter
    def valor(self, texto: str) -> None:
        self.ids.inp.text = texto


class FilaFarmaco(BoxLayout):
    CAMPOS = ("farmaco", "dosis", "frecuencia", "duracion")

    def __init__(self, on_delete=None, **kwargs):
        super().__init__(**kwargs)
        self._on_delete = on_delete

    def eliminar_esta_fila(self) -> None:
        if self._on_delete:
            self._on_delete(self)

    def limpiar(self) -> None:
        for k in self.CAMPOS:
            self.ids[k].valor = ""
            self.ids[k].error = ""

    def obtener_datos(self) -> dict[str, str]:
        return {k: self.ids[k].valor for k in self.CAMPOS}


class FilaIntegranteFija(BoxLayout):
    nombre = StringProperty("")
    anio_cursa = StringProperty("")


class DiagnosticoView(BoxLayout):
    mensaje_estado = StringProperty("")
    color_estado = ListProperty([0.16, 0.68, 0.42, 1])

    CAMPOS_TEXTO = (
        "rut_medico", "nombre_medico", "rut_paciente", "nombre_paciente",
        "box", "diagnostico", "cie10", "reposo",
        "sintomas", "observaciones", "indicaciones",
    )

    def inicializar(self) -> None:
        if not self.ids.contenedor_farmacos.children:
            self.agregar_farmaco()
        cont = self.ids.contenedor_integrantes_fijos
        cont.clear_widgets()
        for nombre, anio in EQUIPO_FIJO:
            cont.add_widget(FilaIntegranteFija(nombre=nombre, anio_cursa=anio))
        self.mensaje_estado = ""

    def agregar_farmaco(self) -> None:
        self.ids.contenedor_farmacos.add_widget(
            FilaFarmaco(on_delete=self.eliminar_farmaco)
        )
        self.mostrar_estado(
            f"Fármacos en formulario: {len(self.ids.contenedor_farmacos.children)}"
        )

    def eliminar_farmaco(self, fila: FilaFarmaco) -> None:
        cont = self.ids.contenedor_farmacos
        if len(cont.children) > 1:
            cont.remove_widget(fila)
            self.mostrar_estado("Fila de fármaco eliminada.")
        else:
            fila.limpiar()
            self.mostrar_estado("Se limpió la única fila de fármaco.")

    def borrar_ultimo_farmaco(self) -> None:
        if self.ids.contenedor_farmacos.children:
            self.eliminar_farmaco(self.ids.contenedor_farmacos.children[0])

    def mostrar_estado(self, texto: str, error: bool = False) -> None:
        self.mensaje_estado = texto
        self.color_estado = [0.92, 0.30, 0.32, 1] if error else [0.16, 0.68, 0.42, 1]

    def limpiar_formulario(self) -> None:
        for campo in self.CAMPOS_TEXTO:
            self.ids[campo].valor = ""
            self.ids[campo].error = ""
        self.ids.fecha.valor = datetime.now().strftime("%d/%m/%Y")
        self.ids.triaje.text = "Nivel 3 - Urgencia"
        self.ids.contenedor_farmacos.clear_widgets()
        self.agregar_farmaco()
        self.mostrar_estado("Formulario reiniciado.")

    def guardar_diagnostico(self) -> None:
        reglas = (
            ("rut_medico", es_rut_valido, "RUT inválido: sin letras y entre 7 y 9 dígitos."),
            ("rut_paciente", es_rut_valido, "RUT inválido: sin letras y entre 7 y 9 dígitos."),
            ("nombre_medico", lambda v: len(v) > 3, "Debe tener más de 3 caracteres."),
            ("nombre_paciente", lambda v: len(v) > 3, "Debe tener más de 3 caracteres."),
            ("box", lambda v: v.isdigit(), "Solo se permiten números."),
            ("diagnostico", bool, "Campo obligatorio."),
            ("reposo", lambda v: letras(v) >= 3 and tiene_num(v), "Mínimo 3 letras e incluir números."),
            ("sintomas", lambda v: palabras(v) > 4, "Debe tener más de 4 palabras."),
            ("observaciones", lambda v: palabras(v) > 4, "Debe tener más de 4 palabras."),
            ("indicaciones", lambda v: palabras(v) > 4, "Debe tener más de 4 palabras."),
        )

        hay_errores = False
        for campo, validar, msg in reglas:
            ok = validar(self.ids[campo].valor)
            self.ids[campo].error = "" if ok else msg
            hay_errores |= not ok

        meds: list[dict[str, str]] = []
        for fila in reversed(self.ids.contenedor_farmacos.children):
            datos = fila.obtener_datos()
            if not any(datos.values()):
                for k in datos:
                    fila.ids[k].error = ""
                continue

            fila_ok = palabras(datos["farmaco"]) > 3
            fila.ids.farmaco.error = "" if fila_ok else "Más de 3 palabras."
            for k in ("dosis", "frecuencia", "duracion"):
                ok = palabras(datos[k]) > 3 and tiene_num(datos[k])
                fila.ids[k].error = "" if ok else "Más de 3 palabras con números."
                fila_ok &= ok

            hay_errores |= not fila_ok
            if fila_ok:
                meds.append(datos)

        if hay_errores:
            self.mostrar_estado("Revisa los campos marcados en rojo.", error=True)
            return

        datos_doc = {k: self.ids[k].valor for k in (*self.CAMPOS_TEXTO, "fecha")}
        datos_doc["triaje"] = self.ids.triaje.text
        self.mostrar_estado("Diagnóstico registrado correctamente.")
        self.mostrar_resumen_popup(Diagnostico(datos_doc, meds).generar_documento())

    def mostrar_resumen_popup(self, documento: str) -> None:
        app = App.get_running_app()
        contenido = BoxLayout(orientation="vertical", padding=16, spacing=12)
        scroll = ScrollView(do_scroll_x=False)
        lbl = Label(
            text=documento,
            font_size="14sp",
            size_hint_y=None,
            halign="left",
            valign="top",
            color=(0.95, 0.97, 1, 1),
        )
        lbl.bind(
            width=lambda inst, val: setattr(inst, "text_size", (val, None)),
            texture_size=lambda inst, val: setattr(inst, "height", val[1] + 12),
        )
        scroll.add_widget(lbl)
        contenido.add_widget(scroll)

        btn = Button(
            text="Cerrar",
            size_hint_y=None,
            height=42,
            bold=True,
            background_normal="",
            background_color=(0.10, 0.46, 0.82, 1),
        )
        contenido.add_widget(btn)
        popup = Popup(
            title="Ficha de Diagnóstico Generada",
            content=contenido,
            size_hint=(0.90 if app.es_movil else 0.70, 0.78),
        )
        btn.bind(on_release=popup.dismiss)
        popup.open()


KV = """
#:set C_CARD (1, 1, 1, 1)
#:set C_ALT (0.96, 0.98, 1, 1)
#:set C_BORDER (0.78, 0.84, 0.91, 1)
#:set C_TXT (0.14, 0.20, 0.28, 1)
#:set C_MUTED (0.50, 0.56, 0.64, 1)
#:set C_BLUE (0.10, 0.46, 0.82, 1)
#:set C_RED (0.86, 0.26, 0.28, 1)

<Tarjeta@BoxLayout>:
    orientation: 'vertical'
    size_hint_y: None
    height: self.minimum_height
    padding: 14 if app.es_movil else 18
    spacing: 12
    canvas.before:
        Color:
            rgba: C_CARD
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [12]
        Color:
            rgba: C_BORDER
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 12)
            width: 1.2

<FilaCampos@BoxLayout>:
    orientation: 'vertical' if app.es_movil else 'horizontal'
    size_hint_y: None
    height: self.minimum_height
    spacing: 10 if app.es_movil else 14

<LogoWidget@FloatLayout>:
    size_hint: None, None
    size: (42, 42)
    pos_hint: {'center_y': 0.5}
    canvas.before:
        Color:
            rgba: C_CARD if app.tiene_logo else C_BLUE
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [8]
        Color:
            rgba: C_BLUE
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
        pos_hint: {'center_x': 0.5, 'center_y': 0.5}
        opacity: 0 if app.tiene_logo else 1

<CampoValidado>:
    orientation: 'vertical'
    size_hint_y: None
    height: self.minimum_height
    pos_hint: {'top': 1}
    spacing: 3
    Label:
        text: root.etiqueta
        size_hint_y: None
        height: 20
        font_size: '13sp'
        bold: True
        color: C_TXT
        halign: 'left'
        valign: 'middle'
        text_size: self.size
    TextInput:
        id: inp
        text: root.texto_inicial
        multiline: root.multilinea
        readonly: root.solo_lectura
        hint_text: root.hint
        size_hint_y: None
        height: 76 if root.multilinea else 38
        padding: [10, 8]
        font_size: '14sp'
        background_normal: ''
        background_active: ''
        background_color: C_ALT if root.solo_lectura else C_CARD
        foreground_color: C_TXT
        hint_text_color: C_MUTED
        cursor_color: 0.16, 0.56, 0.94, 1
        on_text: root.error = ""
        canvas.after:
            Color:
                rgba: C_RED if root.error else ((0.16, 0.56, 0.94, 1) if self.focus else C_BORDER)
            Line:
                rectangle: (self.x, self.y, self.width, self.height)
                width: 1.4 if (self.focus or root.error) else 1.0
    Label:
        text: root.error
        size_hint_y: None
        height: (self.texture_size[1] + 2) if root.error else 0
        opacity: 1 if root.error else 0
        font_size: '11sp'
        color: C_RED
        halign: 'left'
        valign: 'top'
        text_size: (self.width, None)

<FilaFarmaco>:
    orientation: 'vertical' if app.es_movil else 'horizontal'
    size_hint_y: None
    height: self.minimum_height
    padding: [10, 8]
    spacing: 10
    canvas.before:
        Color:
            rgba: C_ALT
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [8]
        Color:
            rgba: C_BORDER
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 8)
            width: 1.0
    CampoValidado:
        id: farmaco
        etiqueta: "Fármaco"
        hint: "Ej. Paracetamol comprimidos 500 mg"
    CampoValidado:
        id: dosis
        etiqueta: "Dosis"
        hint: "Ej. Tomar 1 comprimido oral"
    CampoValidado:
        id: frecuencia
        etiqueta: "Frecuencia"
        hint: "Ej. Cada 8 horas exactas"
    CampoValidado:
        id: duracion
        etiqueta: "Duración"
        hint: "Ej. Durante 5 días seguidos"
    BoxLayout:
        orientation: 'vertical'
        size_hint: (1 if app.es_movil else None, None)
        width: 40
        height: self.minimum_height
        pos_hint: {'top': 1}
        spacing: 3
        Label:
            size_hint_y: None
            height: 0 if app.es_movil else 20
        Button:
            text: "Eliminar fármaco" if app.es_movil else "X"
            bold: True
            font_size: '13sp'
            size_hint_y: None
            height: 38
            background_normal: ''
            background_color: C_RED
            color: 1, 1, 1, 1
            on_release: root.eliminar_esta_fila()

<FilaIntegranteFija>:
    orientation: 'horizontal'
    size_hint_y: None
    height: 40
    padding: [12, 6]
    spacing: 10
    canvas.before:
        Color:
            rgba: C_ALT
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [8]
        Color:
            rgba: C_BORDER
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 8)
            width: 1.0
    Label:
        text: root.nombre
        font_size: '13sp' if app.es_movil else '14sp'
        bold: True
        color: C_TXT
        halign: 'left'
        valign: 'middle'
        text_size: self.size
    Label:
        text: root.anio_cursa
        size_hint_x: None
        width: 118 if app.es_movil else 150
        font_size: '12sp' if app.es_movil else '13sp'
        bold: True
        color: 0.10, 0.42, 0.74, 1
        halign: 'center'
        valign: 'middle'
        text_size: self.size
        canvas.before:
            Color:
                rgba: 0.86, 0.92, 0.99, 1
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [6]

<DiagnosticoView>:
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
            Tarjeta:
                FilaCampos:
                    CampoValidado:
                        id: rut_medico
                        size_hint_x: 1 if app.es_movil else 0.85
                        etiqueta: "RUT del Médico *"
                        hint: "Ej. 15.234.567-8"
                    CampoValidado:
                        id: nombre_medico
                        size_hint_x: 1 if app.es_movil else 1.45
                        etiqueta: "Nombre del Médico *"
                        hint: "Ej. Dr. Juan Pérez"
                    CampoValidado:
                        id: fecha
                        size_hint_x: 1 if app.es_movil else 0.75
                        etiqueta: "Fecha Actual"
                        texto_inicial: app.fecha_hoy
                        solo_lectura: True
                FilaCampos:
                    CampoValidado:
                        id: rut_paciente
                        size_hint_x: 1 if app.es_movil else 0.85
                        etiqueta: "RUT del Paciente *"
                        hint: "Ej. 19.876.543-2"
                    CampoValidado:
                        id: nombre_paciente
                        size_hint_x: 1 if app.es_movil else 1.45
                        etiqueta: "Nombre del Paciente *"
                        hint: "Ej. María González"
                    CampoValidado:
                        id: box
                        size_hint_x: 1 if app.es_movil else 0.75
                        etiqueta: "Box de Atención"
                        hint: "Ej. 4"
            Tarjeta:
                FilaCampos:
                    CampoValidado:
                        id: diagnostico
                        etiqueta: "Diagnóstico Principal *"
                        hint: "Ej. Infección respiratoria aguda"
                    CampoValidado:
                        id: cie10
                        size_hint_x: 1 if app.es_movil else 0.65
                        etiqueta: "Código CIE-10"
                        hint: "Ej. J06.9"
                FilaCampos:
                    BoxLayout:
                        orientation: 'vertical'
                        size_hint_y: None
                        height: self.minimum_height
                        pos_hint: {'top': 1}
                        spacing: 3
                        Label:
                            text: "Triaje"
                            size_hint_y: None
                            height: 20
                            font_size: '13sp'
                            bold: True
                            color: C_TXT
                            halign: 'left'
                            valign: 'middle'
                            text_size: self.size
                        Spinner:
                            id: triaje
                            text: "Nivel 3 - Urgencia"
                            values: ["Nivel 1 - Resucitación", "Nivel 2 - Emergencia", "Nivel 3 - Urgencia", "Nivel 4 - Menos Urgente", "Nivel 5 - No Urgente"]
                            size_hint_y: None
                            height: 38
                            font_size: '14sp'
                            background_normal: ''
                            background_color: C_CARD
                            color: C_TXT
                            canvas.after:
                                Color:
                                    rgba: C_BORDER
                                Line:
                                    rectangle: (self.x, self.y, self.width, self.height)
                                    width: 1.0
                    CampoValidado:
                        id: reposo
                        size_hint_x: 1 if app.es_movil else 0.65
                        etiqueta: "Reposo"
                        hint: "Ej. 5 días"
                CampoValidado:
                    id: sintomas
                    etiqueta: "Síntomas"
                    hint: "Describe los síntomas presentados por el paciente..."
                    multilinea: True
                CampoValidado:
                    id: observaciones
                    etiqueta: "Observaciones"
                    hint: "Notas clínicas adicionales, antecedentes o hallazgos..."
                    multilinea: True
                CampoValidado:
                    id: indicaciones
                    etiqueta: "Indicaciones"
                    hint: "Cuidados generales, dieta, señales de alarma..."
                    multilinea: True
                FilaCampos:
                    Label:
                        text: "Prescripción de Fármacos"
                        size_hint_y: None
                        height: 30 if app.es_movil else 38
                        font_size: '15sp'
                        bold: True
                        color: C_TXT
                        halign: 'left'
                        valign: 'middle'
                        text_size: self.size
                    BoxLayout:
                        size_hint: (1 if app.es_movil else None, None)
                        width: 305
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
                            background_color: C_RED
                            color: 1, 1, 1, 1
                            on_release: root.borrar_ultimo_farmaco()
                BoxLayout:
                    id: contenedor_farmacos
                    orientation: 'vertical'
                    size_hint_y: None
                    height: self.minimum_height
                    spacing: 10
                FilaCampos:
                    Label:
                        text: root.mensaje_estado
                        color: root.color_estado
                        size_hint_y: None
                        height: 28 if (app.es_movil and root.mensaje_estado) else (0 if app.es_movil else 44)
                        font_size: '13sp'
                        bold: True
                        halign: 'left'
                        valign: 'middle'
                        text_size: self.size
                    BoxLayout:
                        size_hint: (1 if app.es_movil else None, None)
                        width: 312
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
                            background_color: C_BLUE
                            color: 1, 1, 1, 1
                            on_release: root.guardar_diagnostico()
            Tarjeta:
                Label:
                    text: "Integrantes del Equipo"
                    size_hint_y: None
                    height: 28
                    font_size: '15sp'
                    bold: True
                    color: C_TXT
                    halign: 'left'
                    valign: 'middle'
                    text_size: self.size
                BoxLayout:
                    id: contenedor_integrantes_fijos
                    orientation: 'vertical'
                    size_hint_y: None
                    height: self.minimum_height
                    spacing: 6

BoxLayout:
    orientation: 'vertical'
    BoxLayout:
        size_hint_y: None
        height: 62
        padding: [14, 10]
        spacing: 12
        canvas.before:
            Color:
                rgba: C_CARD
            Rectangle:
                pos: self.pos
                size: self.size
            Color:
                rgba: C_BORDER
            Line:
                points: [self.x, self.y, self.right, self.y]
                width: 1.2
        LogoWidget:
        Label:
            text: "Diagnóstico Clínico"
            font_size: '18sp'
            bold: True
            color: C_TXT
            halign: 'left'
            valign: 'middle'
            text_size: self.size
    DiagnosticoView:
        id: vista_diagnostico
"""


class DiagnosticoApp(App):
    fecha_hoy = StringProperty(datetime.now().strftime("%d/%m/%Y"))
    es_movil = BooleanProperty(False)
    ruta_logo = StringProperty(RUTA_LOGO)
    tiene_logo = BooleanProperty(os.path.exists(RUTA_LOGO))

    def build(self):
        self.title = "Diagnóstico Clínico"
        return Builder.load_string(KV)

    def on_start(self):
        self.root.ids.vista_diagnostico.inicializar()
        Window.bind(width=self._actualizar_modo)
        self._actualizar_modo(Window, Window.width)

    def _actualizar_modo(self, _window, ancho: float) -> None:
        self.es_movil = ancho < 680


if __name__ == "__main__":
    DiagnosticoApp().run()