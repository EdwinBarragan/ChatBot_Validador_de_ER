# Chatbot Validador de Expresiones Regulares

Una aplicación de escritorio interactiva desarrollada en **Python** utilizando **Tkinter**. Este proyecto simula un flujo de conversación (Chatbot) que solicita, procesa y valida diversos datos de uso cotidiano en tiempo real mediante el uso estratégico de **Expresiones Regulares (Regex)**.

La interfaz cuenta con un diseño estilizado en *Dark Mode* y lógica optimizada para evitar conflictos de ambigüedad entre patrones de texto.

---

## Características Clave

* **Interfaz Gráfica Fluida (GUI):** Experiencia de usuario estilo chat con burbujas de conversación diferenciadas para el bot y el usuario, animaciones de estado ("escribiendo...") y auto-scroll automático.
* **Validación por Prioridades:** Sistema jerárquico que evalúa las entradas desde el patrón más estricto hasta el más general para mitigar falsos positivos.
* **Filtrado Semántico Adicional:** Integración con la librería nativa `keyword` de Python para rechazar palabras reservadas (ej. `if`, `while`, `import`) cuando se evalúan identificadores.
* **Manejo de Respuestas Opcionales:** Capacidad de omitir campos no obligatorios mediante comandos comunes (`N/A`, `no`).

---

## Jerarquía y Reglas de Validación

Para resolver la superposición de coincidencia de cadenas, el núcleo de la aplicación procesa las expresiones en un orden de prioridad estricto:

| Prioridad | Tipo de Dato | Criterio de Discriminación / Validación |
| :---: | --- | --- |
| **1** | **Correo electrónico** | Validación estándar; discriminado unívocamente por el carácter `@`. |
| **2** | **CURP (México)** | Estructura rígida de 18 caracteres. Incluye validación de consonantes, fechas y códigos de estado de la República Mexicana. |
| **3** | **Fecha de nacimiento** | Soporta formatos cruzados `DD/MM/AAAA` y `AAAA-MM-DD` usando separadores homólogos (`-`, `/`, `.`). |
| **4** | **Número de teléfono (MX)** | Admite prefijos internacionales (`+52`, `0052`), ladas de 2 o 3 dígitos y agrupaciones con guiones o espacios. |
| **5** | **Placa de automóvil (MX)** | Filtra formatos específicos (3 letras y 3-4 dígitos). Restringe mayúsculas e ignora cadenas de longitud CURP. |
| **6** | **Dirección** | Texto alfanumérico que obliga contractualmente la inclusión de al menos un dígito para el número domiciliario. |
| **7** | **Nombre de persona** | Formato de nombres propios con mayúsculas iniciales. Excluye estrictamente cualquier dígito numérico. |
| **8** | **Identificador Python** | Validación de nomenclatura de variables estándar (`[a-zA-Z_][a-zA-Z0-9_]*`) excluyendo palabras clave del lenguaje. |

---

## Tecnologías Utilizadas

* **Python 3.x**
* **Tkinter:** Construcción de la interfaz gráfica de usuario.
* **Re (Regular Expressions):** Motor nativa para el parseo y validación de texto.
* **Keyword:** Diccionario de control de sintaxis de Python.

---

## Instalación y Uso

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/TU_USUARIO/chatbot-regex-validador.git](https://github.com/TU_USUARIO/chatbot-regex-validador.git)
   cd chatbot-regex-validador