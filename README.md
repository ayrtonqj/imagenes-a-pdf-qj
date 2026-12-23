# 🖼️ Conversor de Imágenes a PDF (v2.0 Desktop)

Una aplicación de escritorio moderna, rápida e intuitiva para convertir imágenes y archivos comprimidos (ZIP, RAR) en documentos PDF organizados. Desarrollada en Python con **CustomTkinter** y diseño nativo en Modo Oscuro.

Desarrollado por **Ayrton QJ** ([@ayrtonqj](https://github.com/ayrtonqj)).

---

## ✨ Características Principales (v2.0)

- ⚡ **Doble Modo de Acción**:
  - **🚀 Convertir Directo**: Generación inmediata del documento PDF sin pasar por la cola.
  - **➕ Añadir a la Cola**: Agrega tareas a la lista para procesamiento secuencial en lote.
- 📝 **Nombre de PDF Personalizado**: Campo de entrada editable para asignar cualquier nombre deseado al documento de salida.
- 📋 **Gestor de Cola de Tareas (Play / Pausa)**: Procesa múltiples conversiones en segundo plano de manera ordenada sin congelar la ventana del programa.
- 📂 **Escaneo Inteligente de Subcarpetas**:
  - **1 PDF por Subcarpeta**: Crea automáticamente un PDF independiente por cada subcarpeta (ideal para tomos, volúmenes o cómics).
  - **1 PDF Único Consolidado**: Combina todas las subcarpetas en un solo documento continuo.
- 💻 **Modo Línea de Comandos (CLI)**: Ejecuta conversiones automáticas desde consola o scripts sin abrir la interfaz gráfica:
  ```powershell
  python main.py --cli -i "C:\MisFotos" -o "Salida.pdf" -m fit_width
  ```
- 🎛️ **Modos de Tamaño Original (Español Amigable)**:
  - **Ajustar Ancho (100% Nativo)**: Mantiene píxeles HD y alinea el ancho a 600pt para lectura pareja.
  - **Máximo 1920px (Optimizado)**: Redimensiona imágenes 4K/6K a 1080p.
  - **Nativo Sin Ajuste**: Mantiene dimensiones crudas sin alteración.
- 🔄 **Orientación Nativa en Español**: Selección de orientación `Vertical` o `Horizontal`.
- 🛡️ **Protección y Mecanismo Anti-Sobrescritura**: Si ya existe un PDF con el mismo nombre, genera automáticamente `Nombre_1.pdf`, `Nombre_2.pdf`, etc., y detecta archivos rar/zip cifrados.
- 👁️ **Vista Previa Proporcional del PDF**: Visualiza en tiempo real el lienzo del PDF (A4, Carta, Oficio, Original) y su orientación.
- 📦 **Soporte para Archivos Comprimidos**: Descompresión y escaneo automático de archivos `.zip` y `.rar`.
- ⚙️ **Ajustes Persistentes**: Guarda tu configuración preferida en `⚙️ Ajustes` para recordarla en cada uso.

---

## 📸 Capturas de Pantalla

| Interfaz Principal (217 imágenes + Vista Previa) | Selección y Ordenamiento en Lote |
| :---: | :---: |
| ![Interfaz principal con 217 imágenes](img/screenshots/main_view_1.jpg) | ![Vista principal con imágenes y cola](img/screenshots/main_view_2.jpg) |

| Gestor de Cola de Conversión | Resultado Final (PDFs Generados) |
| :---: | :---: |
| ![Gestor de cola de conversión](img/screenshots/queue_view.png) | ![PDFs generados en Documentos](img/screenshots/output_pdfs.png) |

---

## 🛠️ Instalación y Configuración

### Requisitos Previos
- Python 3.8 o superior ([python.org](https://python.org))

### Pasos

1. **Clonar el Repositorio**
   ```bash
   git clone https://github.com/ayrtonqj/imagenes-a-pdf-qj.git
   cd imagenes-a-pdf-qj
   ```

2. **Crear y Activar un Entorno Virtual**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

3. **Instalar Dependencias**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Ejecutar la Aplicación GUI**
   ```powershell
   python main.py
   ```

---

## 💻 Uso de la Línea de Comandos (CLI)

La aplicación cuenta con una potente interfaz de consola para automatizar la conversión sin abrir la ventana GUI.

### Ejemplo de Uso Rápido
```powershell
# Conversión básica de una carpeta
python main.py -i "C:\MisFotos" -o "Resultado.pdf"

# Conversión con opciones avanzadas (Carta, Calidad 90%, Modo Original fit_width)
python main.py -i "C:\Comics\Vol1.zip" -o "Vol1.pdf" -s Original -m fit_width -q 90
```

> 📖 **Documentación Completa del CLI**: Consulta el archivo [CLI_DOCUMENTATION.md](CLI_DOCUMENTATION.md) para ver la guía detallada de todos los parámetros, opciones de escalado, ejemplos de scripts en PowerShell/CMD y códigos de salida.

---

## 📁 Estructura del Proyecto

```text
imagenes-a-pdf-qj/
├── main.py                  # Punto de entrada principal (Despachador GUI / CLI)
├── app.py                   # Coordinador de la interfaz gráfica principal (CustomTkinter)
├── cli.py                   # Módulo de la interfaz de línea de comandos (CLI)
├── config_app.py            # Metadatos globales (Versión 2.0.1, Autor, Repositorio)
├── file_handler.py          # Shim de compatibilidad raíz (re-exporta core.file_handler)
├── pdf_generator.py         # Shim de compatibilidad raíz (re-exporta core.pdf_generator)
├── preview.py               # Shim de compatibilidad raíz (re-exporta ui.preview_panel)
├── queue_manager.py         # Shim de compatibilidad raíz (re-exporta core.queue_manager)
├── core/                    # ⚙️ Capa de Lógica de Negocio y Servicios
│   ├── __init__.py          # Exportador del paquete Core
│   ├── file_handler.py      # Escaneo de carpetas, subcarpetas y extracción ZIP/RAR segura
│   ├── pdf_generator.py     # Motor de generación de PDF con mecanismo anti-colisión
│   ├── queue_manager.py     # Gestor de cola de tareas asíncronas en segundo plano
│   └── settings_manager.py  # Persistencia y gestión de ajustes del usuario
├── ui/                      # 🎨 Capa de Interfaz Gráfica (CustomTkinter)
│   ├── __init__.py          # Inicializador de paquete UI
│   ├── components/          # Componentes modulares visuales de la interfaz
│   │   ├── __init__.py      # Exportador de componentes UI
│   │   ├── controls_panel.py# Panel de opciones (Nombre PDF, Carpeta, Tamaño, Orientación, Calidad)
│   │   ├── header_bar.py    # Barra superior de navegación y pestañas (Conversor / Cola)
│   │   └── status_bar.py    # Barra de estado inferior (Limpiar, Añadir a Cola, Convertir Directo)
│   ├── dialogs.py           # Diálogos emergentes (⚙️ Ajustes, Acerca de, Subcarpetas)
│   ├── preview_panel.py     # Panel de vista previa proporcional del PDF
│   └── queue_view.py        # Vista interactiva de la cola de tareas (Play / Eliminar / Mover)
├── img/                     # Recursos gráficos y activos de marca
│   ├── screenshots/         # Capturas de pantalla para el README
│   ├── logo.ico             # Ícono para la aplicación y ejecutable (.exe)
│   └── logo.png             # Logotipo en alta resolución
├── tests/                   # 🧪 Suite de Pruebas Automatizadas
│   ├── test_core.py         # Pruebas unitarias de servicios core y generación PDF
│   ├── test_cli.py          # Pruebas de integración de comandos CLI
│   └── test_ui.py           # Pruebas de inicialización e interfaz de usuario
├── CLI_DOCUMENTATION.md     # Documentación completa y guía de uso del CLI
├── README.md                # Documentación principal del proyecto en Español
├── requirements.txt         # Dependencias de ejecución de Python
├── requirements-dev.txt     # Dependencias de desarrollo y compilación (PyInstaller)
└── .env.example             # Plantilla de variables de entorno
```

---

## 📄 Licencia

Distribuido bajo la licencia MIT. Desarrollado por [Ayrton QJ](https://github.com/ayrtonqj).
