import tkinter as tk
from tkinter import font as tkfont
import re
import keyword
import time

'''
─────────────────────────────────────────────────────────────────────────────
CHATBOT VALIDADOR DE EXPRESIONES REGULARES
@author: Edwin Barragán Barrios
fecha: 23/04/2026
─────────────────────────────────────────────────────────────────────────────
PRIORIDAD DE VALIDACIÓN (de más estricta a más general):
1. Correo electrónico   (tiene '@', único discriminador)
2. CURP                 (18 chars, estructura muy rígida)
3. Fecha de nacimiento  (tiene separadores de fecha)
4. Número de teléfono   (10 dígitos + prefijos)
5. Placa de automóvil   (3-7 chars alfanuméricos específicos)
6. Dirección            (texto + número obligatorio)
7. Nombre de persona    (solo letras y espacios, SIN dígitos)
8. Identificador Python (letras/guion bajo/dígitos, sin mayúsculas fijas)
'''

PATRONES = {

    # ── 1. Correo electrónico ─────────────────────────────────────────────
    # Sin cambios. El '@' lo hace único; no hay conflicto posible.
    "Correo electrónico": re.compile(
        r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
    ),

    # ── 2. CURP (México) ─────────────────────────────────────────────────
    "CURP (México)": re.compile(
        r"^(?=.{18}$)"                          # lookahead: exactamente 18 chars
        r"[A-Z]{4}"                             # 4 letras iniciales
        r"\d{6}"                                # 6 dígitos (fecha AAMMDD)
        r"[HM]"                                 # sexo
        r"(?:AS|BC|BS|CC|CL|CM|CS|CH|DF|DG"
        r"|GT|GR|HG|JC|MC|MN|MS|NT|NL|OC"
        r"|PL|QT|QR|SP|SL|SR|TC|TS|TL|VZ|YN|ZS|NE)"    # estado
        r"[B-DF-HJ-NP-TV-Z]{3}"                        # 3 consonantes internas
        r"[0-9A-Z]"                                    # homoclave 1
        r"\d$",                                        # dígito verificador
        re.IGNORECASE
    ),

    # ── 3. Fecha de nacimiento ───────────────────────────────────────────
    "Fecha de nacimiento": re.compile(
        r"^(?:"
        # Formato DD sep MM sep AAAA  (sep = - / .)
        r"(?:0?[1-9]|[12]\d|3[01])([-/.])(?:0?[1-9]|1[0-2])\1(?:19|20)\d{2}"
        r"|"
        # Formato AAAA sep MM sep DD  (sep = - / .)
        r"(?:19|20)\d{2}([-/.])(?:0?[1-9]|1[0-2])\2(?:0?[1-9]|[12]\d|3[01])"
        r")$"
    ),

    # ── 4. Número de teléfono (MX) ───────────────────────────────────────
    "Número de teléfono (MX)": re.compile(
        r"^(?:\+52|0052)?[\s\-]?"               # prefijo internacional opcional
        r"(?:1[\s\-]?)?"                        # dígito '1' de celular opcional
        r"\(?\d{2,3}\)?[\s\-]?"                 # lada 2-3 dígitos
        r"\d{3,4}[\s\-]?"                       # bloque central
        r"\d{4}$"                               # últimos 4 dígitos
    ),

    # ── 5. Placa de automóvil (MX) ───────────────────────────────────────
    "Placa de automóvil (MX)": re.compile(
        r"^(?!.{18,})"                          # no CURP (18+ chars)
        r"(?:"
        r"[A-Z]{3}-?\d{3,4}"                   # ABC-123 / ABC-1234 (MAYÚSCULAS)
        r"|"
        r"[A-Z]{3}\d{3}[A-Z]"                  # AC123D (MAYÚSCULAS)
        r")$"
        # SIN re.IGNORECASE: las placas son siempre en mayúsculas
    ),

    # ── 6. Dirección ────────────────────────────────────────────────────
    "Dirección": re.compile(
        r"^(?=.*\d)"                            # DEBE contener al menos un dígito
        r"[A-Za-záéíóúÁÉÍÓÚüÜñÑ\s\.]+\s+"
        r"(?:No\.?|#|Núm\.?)?\s*\d+[A-Za-z]?"
        r"(?:\s*(?:Int\.?|Interior|Depto\.?|Departamento|Apt\.?|Apartamento)?\s*\d+[A-Za-z]?)?"
        r"(?:\s*,\s*[A-Za-záéíóúÁÉÍÓÚüÜñÑ\s]+)?$",
        re.IGNORECASE
    ),

    # ── 7. Nombre de persona ─────────────────────────────────────────────
    "Nombre de persona": re.compile(
        r"^(?!.*\d)"                            # NO debe contener dígitos
        r"[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+"
        r"(?:\s+(?:de|del|la|las|los|y)\s+)?"
        r"(?:\s+[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+){1,4}$"
    ),

    # ── 8. Identificador Python ──────────────────────────────────────────
    "Identificador Python": re.compile(
        r"^(?!.{18}$)"                          # no longitud de CURP
        r"(?![A-Z]{4}\d{6})"                    # no inicio de CURP
        r"[a-zA-Z_][a-zA-Z0-9_]*$"
    ),
}

# Formatos de ayuda para el chatbot
FORMATOS = {
    "Correo electrónico":      "ejemplo@dominio.com",
    "Placa de automóvil (MX)": "ABC-123  /  ABC-1234  /  AB123C",
    "Número de teléfono (MX)": "55 1234 5678  /  +52 55 1234 5678",
    "Dirección":               "Calle Reforma No. 100, Colonia Centro",
    "Nombre de persona":       "Juan Carlos García López",
    "Fecha de nacimiento":     "DD/MM/AAAA  o  AAAA-MM-DD",
    "CURP (México)":           "GOML900101HDFMRR01",
    "Identificador Python":    "mi_variable  /  _privado  /  var123",
}

# ══════════════════════════════════════════════════════════════════════════════
#  LÓGICA DE VALIDACIÓN
# ══════════════════════════════════════════════════════════════════════════════

# Orden de prioridad explícito (evita ambigüedades entre patrones)
ORDEN_VALIDACION = [
    "Correo electrónico",
    "CURP (México)",
    "Fecha de nacimiento",
    "Número de teléfono (MX)",
    "Placa de automóvil (MX)",
    "Dirección",
    "Nombre de persona",
    "Identificador Python",
]

def identificar_cadena(cadena: str) -> list:
    """
    Devuelve la lista de tipos que coinciden, respetando el orden de
    prioridad. Una vez que un patrón de alta prioridad coincide, los
    patrones de menor prioridad que son 'subconjunto' no se añaden
    (gracias a las correcciones en los propios patrones).
    """
    cadena_limpia = cadena.strip()
    coincidencias = []

    for tipo in ORDEN_VALIDACION:
        patron = PATRONES[tipo]
        if patron.fullmatch(cadena_limpia):
            if tipo == "Identificador Python":
                if keyword.iskeyword(cadena_limpia):
                    continue
            coincidencias.append(tipo)

    return coincidencias

# ══════════════════════════════════════════════════════════════════════════════
#  FLUJO DEL CHATBOT
# ══════════════════════════════════════════════════════════════════════════════

PASOS = [
    {
        "pregunta": (
            "¡Hola! Soy tu validador de expresiones regulares 🤖\n"
            "Voy a pedirte distintos datos para verificar si tienen el formato correcto.\n\n"
            "Empecemos con algo sencillo.\n"
            "¿Cuál es tu nombre completo? (Ej: Juan Carlos García López)"
        ),
        "tipo_esperado": "Nombre de persona",
        "etiqueta": "Nombre",
    },
    {
        "pregunta": "Perfecto, {valor_anterior} 😊\n\nAhora dime tu correo electrónico:",
        "tipo_esperado": "Correo electrónico",
        "etiqueta": "Correo",
    },
    {
        "pregunta": "Muy bien. ¿Cuál es tu número de teléfono (MX)?\n(Ej: 55 1234 5678  o  +52 55 1234 5678)",
        "tipo_esperado": "Número de teléfono (MX)",
        "etiqueta": "Teléfono",
    },
    {
        "pregunta": "Genial. Ahora ingresa tu fecha de nacimiento:\n(Formatos: DD/MM/AAAA  o  AAAA-MM-DD)",
        "tipo_esperado": "Fecha de nacimiento",
        "etiqueta": "Fecha de nacimiento",
    },
    {
        "pregunta": "¿Cuál es tu CURP?\n(18 caracteres, Ej: GOML900101HDFMRR01)",
        "tipo_esperado": "CURP (México)",
        "etiqueta": "CURP",
    },
    {
        "pregunta": "¿Cuál es tu dirección?\n(Ej: Calle Reforma No. 100, Colonia Centro)",
        "tipo_esperado": "Dirección",
        "etiqueta": "Dirección",
    },
    {
        "pregunta": "¿La placa de tu automóvil? (Si no tienes, escribe N/A o una de prueba)\n(Ej: ABC-123  /  AB123C  /  XYZ-1234)",
        "tipo_esperado": "Placa de automóvil (MX)",
        "etiqueta": "Placa",
        "opcional": True,
    },
    {
        "pregunta": "¡Último dato! Escribe un identificador válido de Python:\n(Ej: mi_variable  /  _privado  /  contador1)",
        "tipo_esperado": "Identificador Python",
        "etiqueta": "Identificador Python",
    },
]

# ══════════════════════════════════════════════════════════════════════════════
#  INTERFAZ GRÁFICA – CHATBOT
# ══════════════════════════════════════════════════════════════════════════════

BG_DARK    = "#0f0f17"
BG_PANEL   = "#16161f"
BOT_BUBBLE = "#1e2a3a"
USR_BUBBLE = "#1a3a2a"
BOT_BORDER = "#2d5a8e"
USR_BORDER = "#2d7a4e"
TEXT_MAIN  = "#e8eaf0"
TEXT_DIM   = "#7a8099"
ACCENT     = "#4fc3f7"
SUCCESS    = "#69f0ae"
ERROR      = "#ff6b6b"
WARNING    = "#ffd54f"
INPUT_BG   = "#1a1a26"
INPUT_FG   = "#e8eaf0"
SCROLLBAR  = "#2a2a3e"

class ChatbotValidador:
    def __init__(self, root):
        self.root = root
        self.root.title("ChatBot · Validador de Expresiones Regulares")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(True, True)
        self.root.minsize(520, 600)

        # Estado
        self.paso_actual = 0
        self.datos_recopilados = {}
        self.esperando_reintento = False
        self.ultimo_nombre = ""

        self._build_ui()
        self.root.after(400, self._bienvenida)

    # ── Construcción de la UI ────────────────────────────────────────────
    def _build_ui(self):
        # Header
        hdr = tk.Frame(self.root, bg="#0d1b2a", pady=10)
        hdr.pack(fill="x")
        tk.Label(
            hdr, text="🤖  ChatBot Validador de Regex",
            font=("Consolas", 13, "bold"), fg=ACCENT, bg="#0d1b2a"
        ).pack()
        tk.Label(
            hdr, text="Validación de datos en tiempo real con expresiones regulares",
            font=("Consolas", 8), fg=TEXT_DIM, bg="#0d1b2a"
        ).pack()

        # Área de chat
        chat_frame = tk.Frame(self.root, bg=BG_DARK)
        chat_frame.pack(fill="both", expand=True, padx=12, pady=(10, 0))

        self.canvas = tk.Canvas(chat_frame, bg=BG_DARK, highlightthickness=0)
        scrollbar = tk.Scrollbar(chat_frame, orient="vertical",
                                  command=self.canvas.yview,
                                  bg=SCROLLBAR, troughcolor=BG_PANEL)
        self.scrollable_frame = tk.Frame(self.canvas, bg=BG_DARK)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.scrollable_frame, anchor="nw"
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.bind("<Configure>", self._on_canvas_resize)

        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        # Bind scroll con rueda del ratón
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # Panel de entrada
        input_frame = tk.Frame(self.root, bg=BG_PANEL, pady=10, padx=12)
        input_frame.pack(fill="x", side="bottom")

        self.entry = tk.Entry(
            input_frame,
            font=("Consolas", 11),
            bg=INPUT_BG, fg=INPUT_FG,
            insertbackground=ACCENT,
            relief="flat", bd=0,
        )
        self.entry.pack(side="left", fill="x", expand=True,
                         ipady=8, padx=(0, 8))
        self.entry.bind("<Return>", lambda e: self._enviar())
        self.entry.configure(state="disabled")

        # Decoración borde entry
        entry_border = tk.Frame(input_frame, bg=BOT_BORDER, height=2)
        entry_border.pack(fill="x", side="bottom")

        self.btn_send = tk.Button(
            input_frame, text="Enviar ➤",
            font=("Consolas", 10, "bold"),
            bg=ACCENT, fg=BG_DARK,
            activebackground="#81d4fa", activeforeground=BG_DARK,
            relief="flat", cursor="hand2", padx=12, pady=6,
            command=self._enviar,
            state="disabled"
        )
        self.btn_send.pack(side="right")

        # Indicador de estado
        self.lbl_estado = tk.Label(
            self.root, text="",
            font=("Consolas", 8), fg=TEXT_DIM, bg=BG_DARK
        )
        self.lbl_estado.pack(pady=(2, 4))

    def _on_canvas_resize(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ── Mensajes ────────────────────────────────────────────────────────
    def _agregar_burbuja(self, texto, quien="bot", tipo="normal"):
        """Agrega una burbuja de chat al área de mensajes."""
        outer = tk.Frame(self.scrollable_frame, bg=BG_DARK, pady=4)
        outer.pack(fill="x", padx=8)

        if quien == "bot":
            align = "w"
            bubble_bg = BOT_BUBBLE
            border_color = BOT_BORDER
            avatar = "🤖"
            fg = TEXT_MAIN
            if tipo == "success":
                border_color = SUCCESS
                fg = SUCCESS
            elif tipo == "error":
                border_color = ERROR
                fg = ERROR
            elif tipo == "warning":
                border_color = WARNING
                fg = WARNING
        else:
            align = "e"
            bubble_bg = USR_BUBBLE
            border_color = USR_BORDER
            avatar = "👤"
            fg = TEXT_MAIN

        row_frame = tk.Frame(outer, bg=BG_DARK)
        row_frame.pack(anchor=align)

        if quien == "bot":
            tk.Label(row_frame, text=avatar, font=("Segoe UI Emoji", 14),
                     bg=BG_DARK, fg=TEXT_MAIN).pack(side="left", padx=(0, 6), anchor="n")

        bubble = tk.Frame(row_frame, bg=border_color, padx=1, pady=1)
        bubble.pack(side="left" if quien == "bot" else "right")

        inner = tk.Frame(bubble, bg=bubble_bg, padx=12, pady=8)
        inner.pack()

        lbl = tk.Label(
            inner, text=texto,
            font=("Consolas", 10),
            fg=fg, bg=bubble_bg,
            wraplength=360, justify="left",
            anchor="w"
        )
        lbl.pack(anchor="w")

        if quien == "user":
            tk.Label(row_frame, text=avatar, font=("Segoe UI Emoji", 14),
                     bg=BG_DARK, fg=TEXT_MAIN).pack(side="right", padx=(6, 0), anchor="n")

        self.root.after(50, self._scroll_bottom)

    def _scroll_bottom(self):
        self.canvas.update_idletasks()
        self.canvas.yview_moveto(1.0)

    def _escribiendo(self, callback, delay=800):
        """Simula que el bot está escribiendo antes de mostrar mensaje."""
        self.lbl_estado.config(text="🤖 escribiendo...", fg=TEXT_DIM)
        self.root.after(delay, lambda: [
            self.lbl_estado.config(text=""),
            callback()
        ])

    # ── Flujo del chatbot ────────────────────────────────────────────────
    def _bienvenida(self):
        self._habilitar_entrada(False)
        self._escribiendo(self._mostrar_pregunta_actual, delay=600)

    def _mostrar_pregunta_actual(self, reintento=False):
        if self.paso_actual >= len(PASOS):
            self._mostrar_resumen()
            return

        paso = PASOS[self.paso_actual]
        pregunta = paso["pregunta"]

        # Reemplazar placeholder con nombre si está disponible
        if "{valor_anterior}" in pregunta and self.ultimo_nombre:
            pregunta = pregunta.replace("{valor_anterior}", self.ultimo_nombre)

        if reintento:
            tipo = paso["tipo_esperado"]
            fmt = FORMATOS.get(tipo, "")
            msg = (
                f"❌ Ese dato no tiene el formato correcto.\n\n"
                f"El formato esperado para «{tipo}» es:\n"
                f"  {fmt}\n\n"
                f"Por favor, inténtalo de nuevo:"
            )
            self._agregar_burbuja(msg, quien="bot", tipo="error")
        else:
            self._agregar_burbuja(pregunta, quien="bot")

        self._habilitar_entrada(True)

    def _enviar(self):
        texto = self.entry.get().strip()
        if not texto:
            return

        self.entry.delete(0, tk.END)
        self._agregar_burbuja(texto, quien="user")
        self._habilitar_entrada(False)

        self._escribiendo(lambda: self._procesar_respuesta(texto), delay=600)

    def _procesar_respuesta(self, texto):
        if self.paso_actual >= len(PASOS):
            return

        paso = PASOS[self.paso_actual]
        tipo_esperado = paso["tipo_esperado"]
        es_opcional = paso.get("opcional", False)

        # Caso especial: el usuario escribió N/A en campo opcional
        if es_opcional and texto.upper() in ("N/A", "NA", "NO", "NINGUNA", "NINGUNO"):
            self.datos_recopilados[paso["etiqueta"]] = "N/A (omitido)"
            self._agregar_burbuja(
                "✅ Campo omitido. ¡Sin problema!",
                quien="bot", tipo="success"
            )
            self.paso_actual += 1
            self.root.after(700, self._mostrar_pregunta_actual)
            return

        # Validación con expresiones regulares
        coincidencias = identificar_cadena(texto)

        # Verificar palabra reservada Python
        if (tipo_esperado == "Identificador Python"
                and PATRONES["Identificador Python"].fullmatch(texto.strip())
                and keyword.iskeyword(texto.strip())):
            self._agregar_burbuja(
                f"⚠️ «{texto}» es una PALABRA RESERVADA de Python.\n"
                f"No puede usarse como identificador.\n\nIntenta con otro nombre:",
                quien="bot", tipo="warning"
            )
            self._habilitar_entrada(True)
            return

        if tipo_esperado in coincidencias:
            # ✅ CORRECTO
            self.datos_recopilados[paso["etiqueta"]] = texto

            # Guardar nombre para personalizar mensajes
            if paso["etiqueta"] == "Nombre":
                partes = texto.strip().split()
                self.ultimo_nombre = partes[0] if partes else texto

            # Mensaje de confirmación con el tipo detectado
            otros = [c for c in coincidencias if c != tipo_esperado]
            msg = f"✅ ¡Correcto! Detectado como: «{tipo_esperado}»"
            if otros:
                msg += f"\n   (también válido como: {', '.join(otros)})"

            self._agregar_burbuja(msg, quien="bot", tipo="success")
            self.paso_actual += 1
            self.root.after(800, self._mostrar_pregunta_actual)

        else:
            # ❌ INCORRECTO
            self._mostrar_pregunta_actual(reintento=True)

    def _mostrar_resumen(self):
        """Muestra el resumen final de todos los datos validados."""
        resumen = "🎉 ¡Todos los datos han sido validados correctamente!\n\n"
        resumen += "📋 Resumen de tu información:\n"
        resumen += "─" * 38 + "\n"
        for etiqueta, valor in self.datos_recopilados.items():
            resumen += f"  {etiqueta:<22} {valor}\n"
        resumen += "─" * 38 + "\n"
        resumen += "\n✅ Todas las expresiones regulares\n   fueron procesadas con éxito."

        self._agregar_burbuja(resumen, quien="bot", tipo="success")

        # Botón para reiniciar
        btn_frame = tk.Frame(self.scrollable_frame, bg=BG_DARK, pady=10)
        btn_frame.pack()
        tk.Button(
            btn_frame, text="🔄  Reiniciar conversación",
            font=("Consolas", 10, "bold"),
            bg=ACCENT, fg=BG_DARK,
            activebackground="#81d4fa",
            relief="flat", cursor="hand2",
            padx=16, pady=8,
            command=self._reiniciar
        ).pack()
        self._scroll_bottom()

    def _reiniciar(self):
        """Reinicia el chatbot desde el principio."""
        # Limpiar widgets del chat
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        # Resetear estado
        self.paso_actual = 0
        self.datos_recopilados = {}
        self.ultimo_nombre = ""
        self.entry.delete(0, tk.END)
        self._habilitar_entrada(False)

        self.root.after(300, self._bienvenida)

    def _habilitar_entrada(self, estado: bool):
        s = "normal" if estado else "disabled"
        self.entry.configure(state=s)
        self.btn_send.configure(state=s)
        if estado:
            self.entry.focus()


# ══════════════════════════════════════════════════════════════════════════════
#  PUNTO DE ENTRADA
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatbotValidador(root)
    root.mainloop()
