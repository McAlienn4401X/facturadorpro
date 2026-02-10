# Cotizador FacturadorPro (Windows .exe)

Aplicación de escritorio para crear cotizaciones, guardarlas en JSON y exportarlas a PDF.

## Funciones
- Crear cotizaciones con datos de cliente y contacto.
- Agregar/eliminar productos o servicios.
- Calcular subtotal, impuesto y total.
- Guardar y cargar cotizaciones en formato JSON.
- Exportar cotización a PDF.

## Requisitos
- Windows 10/11
- Python 3.11+ instalado (incluyendo comando `py`)

## Construir el `.exe`
1. Descomprime o clona este proyecto.
2. Ejecuta doble clic en `build_exe.bat`.
3. Al terminar, tendrás el ejecutable en:
   - `dist\CotizadorFacturadorPro.exe`

## Dejarlo listo en el escritorio
1. Ejecuta doble clic en `ejecutar_en_escritorio.bat`.
2. Se copiará automáticamente a tu Escritorio.

## Ejecución rápida (sin compilar)
Si quieres probar rápido desde código fuente:

```bat
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
