# 💻 Documentación de Línea de Comandos (CLI)

El **Conversor de Imágenes a PDF (v2.0)** incluye una interfaz de línea de comandos (CLI) completa y autónoma que permite realizar conversiones de imágenes y archivos comprimidos a PDF directamente desde la consola de comandos (PowerShell, CMD, Bash) o automatizarlas mediante scripts sin necesidad de abrir la interfaz gráfica (GUI).

---

## 🚀 Formas de Ejecución

Puedes invocar el modo CLI tanto ejecutando el script nativo de Python como utilizando el ejecutable portable compilado (`.exe`).

### 1. Desde Python
```powershell
python main.py -i "C:\Ruta\Carpeta" [OPCIONES]
# O alternativamente:
python main.py --cli -i "C:\Ruta\Carpeta" [OPCIONES]
```

### 2. Desde el Ejecutable Portable (.exe)
```powershell
.\imagenes-a-pdf-qj-v2.0.1-portable-win64.exe --cli -i "C:\Ruta\Carpeta" [OPCIONES]
```

---

## 🎛️ Parámetros y Opciones del CLI

| Parámetro Corto | Parámetro Largo | Requerido | Valores Permitidos | Valor por Defecto | Descripción |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `-i` | `--input` | **Sí** | Ruta a carpeta, imagen o `.zip`/`.rar` | *Ninguno* | Ruta del archivo o directorio de origen a convertir. |
| `-o` | `--output` | No | Ruta/Nombre de archivo `.pdf` | `<input_name>.pdf` | Nombre o ruta completa del archivo PDF de salida. |
| `-s` | `--size` | No | `A4`, `Letter`, `Legal`, `Original` | `A4` | Tamaño de las páginas en el documento PDF. |
| `-r` | `--orientation` | No | `Portrait`, `Landscape` | `Portrait` | Orientación de las páginas (`Portrait` = Vertical, `Landscape` = Horizontal). |
| `-q` | `--quality` | No | Entero de `1` a `100` | `95` | Calidad de compresión JPEG aplicada a las imágenes procesadas. |
| `-m` | `--original-mode` | No | `fit_width`, `max_1920`, `raw` | `fit_width` | Modo de escalado aplicable **solo** cuando `--size` es `Original`. |
| *N/A* | `--cli` | No | Flag sin valor | `False` | Activa explícitamente el modo CLI cuando no se usa `-i`. |
| `-h` | `--help` | No | Flag sin valor | N/A | Muestra el mensaje de ayuda con todas las opciones disponibles. |

> 📌 **Notas Importantes**:
> - **Flexibilidad de Mayúsculas/Minúsculas**: Los parámetros `-s`, `-r` y `-m` son **insensibles a mayúsculas**. Puedes escribir `-s a4`, `-s letter`, `-r portrait`, etc., y el sistema los procesará correctamente.
> - **En Parámetro Corto (`N/A`)**: Indica que la opción no posee una versión abreviada de una sola letra (por ejemplo, `--cli` solo se puede escribir con su nombre largo).
> - **En Valor por Defecto (`N/A`)**: Indica que la opción no guarda ni utiliza un valor por defecto (como `--help`, que interrumpe la ejecución e imprime el menú de ayuda).

---

## 📐 Modos de Tamaño de Página (`--size`)

### 1. Tamaños Estándar (`A4`, `Letter`, `Legal`)
- **A4**: 210 × 297 mm (595.28 × 841.89 pt). Estándar internacional.
- **Letter (Carta)**: 8.5 × 11 pulgadas (612 × 792 pt). Común en América.
- **Legal (Oficio)**: 8.5 × 14 pulgadas (612 × 1008 pt). Formato extendido.

En los tamaños estándar, las imágenes se centran automáticamente dentro de la página guardando la relación de aspecto original sin distorsionarse.

### 2. Tamaño `Original` y sus Submodos (`--original-mode`)
Permite conservar las dimensiones de las imágenes de origen. Ofrece tres opciones a través de `-m` / `--original-mode`:

- **`fit_width`** *(Recomendado para lecturas y cómics)*:
  Mantiene los píxeles nativos intactos y ajusta el marco visual a un ancho uniforme (600pt). Esto evita que al cambiar entre imágenes de diferentes dimensiones el visor de PDF requiera zoom manual constante.
- **`max_1920`** *(Optimizado para pantallas HD/4K)*:
  Redimensiona cualquier imagen que supere los 1920 píxeles de ancho o alto para reducir el tamaño final del archivo PDF manteniendo una excelente fidelidad visual.
- **`raw`** *(Nativo Sin Ajuste)*:
  Conserva las dimensiones en píxeles crudos de cada imagen sin ningún tipo de normalización.

---

## 📦 Fuentes de Entrada Soportadas (`--input`)

El CLI detecta automáticamente el tipo de fuente ingresada:
1. **Carpetas con imágenes**: Escanea la carpeta e incluye automáticamente subcarpetas y archivos en orden numérico natural (ej: `1.jpg`, `2.jpg`, `10.jpg`).
2. **Archivos Comprimidos (`.zip`, `.rar`)**: Descomprime automáticamente el archivo en un directorio temporal, extrae las imágenes soportadas y genera el PDF.
3. **Imágenes Individuales**: Soporta `.jpg`, `.jpeg`, `.png`, `.bmp`, `.gif`, `.tiff`, `.webp`.

---

## 🛡️ Mecanismo Anti-Reemplazo (Anti-Colisión)

Si el archivo PDF de salida especificado en `-o` o el generado por defecto ya existe en el directorio de destino, el conversor **no sobrescribirá** el archivo. En su lugar, agregará automáticamente un sufijo numérico incremental:
- Entrada: `documento.pdf` (ya existente)
- Generado: `documento_1.pdf`, `documento_2.pdf`, etc.

---

## 💡 Ejemplos Prácticos de Uso

### Ejemplo 1: Conversión básica rápida a A4 (Valores por defecto)
```powershell
python main.py -i "D:\Fotos\Viaje2026"
```
*Genera `D:\Fotos\Viaje2026.pdf` en tamaño A4 Vertical con calidad 95%.*

---

### Ejemplo 2: Formato Carta Horizontal con nombre personalizado
```powershell
python main.py -i "C:\Documentos\Escaner" -o "C:\PDFs\ReporteFinal.pdf" -s Letter -r Landscape
```

---

### Ejemplo 3: Convertir un archivo ZIP o RAR directamente a PDF
```powershell
python main.py -i "D:\Descargas\Comic_Vol1.zip" -o "D:\Comics\Comic_Vol1.pdf" -s Original -m fit_width
```

---

### Ejemplo 4: Modo Original Optimizado para pantallas (Max 1920px)
```powershell
python main.py -i "D:\Planos" -o "Planos_Optimizado.pdf" -s Original -m max_1920 -q 85
```

---

### Ejemplo 5: Alta Compresión (Archivos ligeros)
```powershell
python main.py -i "C:\MisEscaneos" -o "Escaneo_Ligero.pdf" -s A4 -q 60
```

---

## 🔄 Automatización mediante Scripts

### Procesamiento por Lotes en PowerShell
Convertir todas las carpetas dentro de un directorio en archivos PDF independientes:

```powershell
Get-ChildItem -Path "D:\Coleccion_Comics" -Directory | ForEach-Object {
    python main.py -i $_.FullName -o "$($_.FullName).pdf" -s Original -m fit_width
}
```

### Script de Procesamiento en Lote (Windows CMD `.bat`)
```cmd
@echo off
for /d %%D in ("C:\MisCarpetas\*") do (
    echo Procesando %%D...
    python main.py -i "%%D" -s A4 -q 90
)
echo Todos los PDFs fueron generados exitosamente.
pause
```

---

## 🚦 Códigos de Salida (Exit Codes)

El CLI devuelve códigos de retorno estándar que permiten verificar el éxito de la operación en scripts:

- **`0`**: Conversión completada exitosamente.
- **`1`**: Error durante la ejecución (ruta de entrada inexistente, imágenes no encontradas o falla durante la construcción del PDF).

---

## ❓ Solución de Problemas Frecuentes

1. **Error: `La ruta de entrada '...' no existe`**
   - Asegúrate de envolver las rutas que contienen espacios entre comillas dobles (`"C:\Ruta Con Espacios"`).

2. **No se extraen archivos `.rar`**
   - Para procesar archivos `.rar`, asegúrate de tener instalada la librería `rarfile` y la herramienta de descompresión UnRAR configurada en tu sistema.

3. **Imágenes orientadas incorrectamente**
   - El sistema detecta y aplica automáticamente la orientación EXIF de las cámaras o teléfonos para rotar la imagen correctamente antes de insertarla en el PDF.
