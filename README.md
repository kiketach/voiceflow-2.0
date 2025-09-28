# VoiceFlow 2.0 🎙️

> **Herramienta profesional de transcripción de voz simplificada para programadores**

VoiceFlow 2.0 es una aplicación moderna con interfaz PyQt6 que convierte tu voz en texto de forma directa y eficiente. Diseñada para ser simple, rápida y efectiva.

## ✨ Características Principales

- **🎙️ Push-to-Talk** - Mantén Ctrl+Shift presionado para grabar
- **⏱️ Grabación extendida** - Hasta 2 minutos de grabación continua
- **🔤 Espacio automático** - Agrega espacio al final para separar dictados
- **🖥️ Interfaz simplificada** - Sin complicaciones, solo voz a texto
- **🔧 Diccionario técnico** - Correcciones automáticas para términos de programación
- **🎯 Funcionamiento universal** - Funciona en cualquier aplicación
- **📊 Medidor de audio** - Visualización en tiempo real del nivel de voz
- **🏠 System tray** - Se ejecuta en segundo plano

## 🚀 Instalación Rápida

### Prerrequisitos

1. **Python 3.8+**
2. **uv** (instalador de paquetes moderno)
3. **Credenciales de Google Cloud Speech API**

### Instalación

```bash
# 1. Instalar uv (si no lo tienes)
pip install uv

# 2. Sincronizar dependencias
uv sync

# 3. ¡Listo! Ejecutar la aplicación
uv run voiceflow_2.py

# O usar el launcher
VoiceFlow_2.0.bat
```

## 🛠️ Configuración de Google Cloud

### 1. Crear Proyecto y Habilitar API
1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crea un nuevo proyecto
3. Habilita **Cloud Speech-to-Text API**

### 2. Obtener Credenciales
1. Ve a **"APIs y servicios"** > **"Credenciales"**
2. **Crear credenciales** > **Cuenta de servicio**
3. Descargar archivo JSON
4. Renombrar a: `service-account-key.json`
5. Colocar en el directorio del proyecto

## 🎯 Uso - Push-to-Talk

### Funcionamiento Simple

1. **Ejecutar** VoiceFlow 2.0
2. **Colocar cursor** donde quieras el texto (Word, VS Code, navegador, etc.)
3. **Mantener presionado Ctrl+Shift** → Empieza a grabar 🔴
4. **Hablar** claramente lo que quieres transcribir
5. **Soltar Ctrl+Shift** → Para y procesa el audio ⏹️
6. **¡El texto aparece automáticamente con espacio al final!** ✨

### Ejemplo de Uso
```
Mantener Ctrl+Shift → "Hola esto es una prueba" → Soltar
Resultado: "Hola esto es una prueba "

Mantener Ctrl+Shift → "segunda parte" → Soltar
Resultado: "Hola esto es una prueba segunda parte "
```

## ⚙️ Configuración

### Archivo `config.py`

```python
# Configuración de Google Cloud
GOOGLE_APPLICATION_CREDENTIALS = "service-account-key.json"
GOOGLE_CLOUD_PROJECT = "tu-project-id"

# Configuración de audio optimizada
AUDIO_SAMPLE_RATE = 44100
AUDIO_CHUNK_SIZE = 2048
AUDIO_CHANNELS = 1

# Configuración de idioma
LANGUAGE_CODE = "es-ES"
ALTERNATIVE_LANGUAGE_CODES = ["es-US"]

# Configuración de transcripción mejorada
MAX_RECORDING_TIME = 120.0      # 2 minutos máximo
SILENCE_THRESHOLD = 200         # Más sensible
SILENCE_DURATION = 10.0         # Más tolerante al silencio
MIN_CONFIDENCE = 0.5
```

### Configuración Visual

La aplicación incluye una **interfaz simplificada** con:

#### **🗣️ Configuración de Idioma**
- Selector de idioma principal (es-ES, es-US, en-US, en-GB)
- Cambio en tiempo real

#### **🔊 Configuración de Audio**
- **Umbral de silencio**: Control deslizante (100-1000)
- **Duración de silencio**: Tiempo antes de auto-parar (1-30 seg)
- **Indicador visual** del valor actual

## 🔧 Diccionario Técnico Mejorado

Incluye **+300 correcciones automáticas** para términos técnicos:

### Lenguajes de Programación
```json
{
  "pyton": "Python",
  "javascript": "JavaScript",
  "typescript": "TypeScript",
  "reacto": "React",
  "angular": "Angular"
}
```

### Herramientas y Conceptos
```json
{
  "github": "GitHub",
  "vscode": "VS Code",
  "api": "API",
  "jason": "JSON",
  "secuela": "SQL",
  "readme": "README"
}
```

### Correcciones Específicas de Voz
```json
{
  "ritme": "README",
  "ritmo": "README",
  "redmi": "README",
  "secuel": "SQL",
  "esquema": "schema"
}
```

## 📁 Estructura del Proyecto Limpia

```
voiceflow/
├── .venv/                    # Entorno virtual (uv)
├── config.py                 # Configuración de la aplicación
├── pyproject.toml            # Configuración moderna del proyecto
├── README.md                 # Esta documentación
├── service-account-key.json  # Credenciales Google Cloud
├── uv.lock                   # Lock file de dependencias
├── VoiceFlow_2.0.bat         # Launcher principal
├── voiceflow_2.py            # Aplicación principal PyQt6
└── word_corrections.json     # Diccionario técnico extendido
```


## 🔧 Comandos de Desarrollo

```bash
# Ejecutar aplicación
uv run voiceflow_2.py

# Instalar dependencias
uv sync

# Instalar dependencias de desarrollo
uv sync --group dev

# Formatear código
uv run black .

# Linter
uv run flake8 .

# Type checking
uv run mypy voiceflow_2.py

# Crear ejecutable independiente
uv run pyinstaller --name=VoiceFlow_2.0 --onefile --windowed voiceflow_2.py
```

## 🚀 Ejecución

### Opción 1: Launcher (Recomendado)
```bash
# Doble clic en:
VoiceFlow_2.0.bat
```

### Opción 2: Comando Directo
```bash
uv run voiceflow_2.py
```

### Opción 3: Acceso Directo en Escritorio
```bash
# Copia VoiceFlow_2.0.bat al escritorio
# Funciona desde cualquier ubicación
```

## 🎮 Comportamiento del Sistema

### ✅ Al Iniciar Sesión
- **NO se inicia automáticamente** (intencionalmente)
- **Ejecutas cuando lo necesitas**: `VoiceFlow_2.0.bat`
- **Consume recursos solo cuando está activo**

### ✅ Durante el Uso
- **Icono en bandeja del sistema** - siempre visible
- **Funciona en TODAS las aplicaciones** - universal
- **Independiente del editor** - Word, VS Code, navegadores, etc.

### ✅ Al Cerrar Aplicaciones
- **VoiceFlow sigue funcionando** aunque cierres VS Code, Cursor, etc.
- **Persistente** hasta que apagues el PC o cierres VoiceFlow

## 🐛 Solución de Problemas

### Error: "uv no encontrado"
```bash
pip install uv
```

### Error: "Credenciales de Google inválidas"
- Verifica que `service-account-key.json` esté en el directorio
- Verifica que Cloud Speech-to-Text API esté habilitada

### Error: "No se detecta micrófono"
- Verifica permisos de micrófono en Windows
- Prueba con otro dispositivo de audio
- Reinicia la aplicación

### Error: "No graba nada"
- Mantén **presionado** Ctrl+Shift (no solo presionar y soltar)
- Verifica que el micrófono esté funcionando
- Ajusta el umbral de silencio en la configuración

## 📊 Rendimiento Optimizado

- **Latencia**: ~2-3 segundos desde voz hasta texto
- **Precisión**: >95% con micrófono de calidad
- **Tiempo de grabación**: Hasta 2 minutos continuo
- **Uso de memoria**: ~50-100MB
- **Compatibilidad**: Windows 10/11, Python 3.8+
- **Detección mejorada**: Mejor reconocimiento de palabras técnicas

## 🎯 Principales Mejoras en v2.0

### ✨ Push-to-Talk
- **Antes**: Toggle (presionar para encender/apagar)
- **Ahora**: Mantener presionado = grabar, soltar = parar

### ⏱️ Tiempo Extendido
- **Antes**: 30 segundos máximo
- **Ahora**: 2 minutos completos + 10 segundos de silencio

### 🔤 Espacio Automático
- **Antes**: Palabras se pegaban al dictar múltiples veces
- **Ahora**: Espacio automático al final para separar dictados

### 🖥️ Interfaz Simplificada
- **Antes**: Templates complicados y múltiples pestañas
- **Ahora**: Interfaz simple enfocada en voz → texto

### 🔧 Diccionario Técnico Extendido
- **Antes**: ~30 correcciones básicas
- **Ahora**: +300 términos técnicos y correcciones de voz

## 📄 Licencia

MIT License - Uso libre para proyectos personales y comerciales.

## 🙏 Agradecimientos

- **Google Cloud Speech-to-Text** - API de transcripción
- **PyQt6** - Framework de interfaz moderna
- **UV** - Manejo eficiente de dependencias
- **Comunidad Python** - Herramientas y librerías

---

## 🚀 ¡Comienza Ahora!

```bash
# Instalación completa en 3 comandos
pip install uv
uv sync
VoiceFlow_2.0.bat
```

**¡Disfruta transcribiendo con tu voz de forma simple y efectiva!** 🎙️➡️💻

---

*VoiceFlow 2.0 - Simplicidad y efectividad en transcripción de voz*