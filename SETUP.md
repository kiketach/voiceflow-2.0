# 🔧 Configuración Inicial - VoiceFlow 2.0

**Guía paso a paso para configurar VoiceFlow 2.0 desde GitHub**

## ⚠️ Prerrequisitos

1. **Python 3.8+** instalado
2. **uv** instalado: `pip install uv`
3. **Cuenta de Google Cloud** con facturación habilitada
4. **Micrófono** funcionando en Windows

## 🚀 Instalación Rápida

### 1. Clonar el Repositorio
```bash
git clone https://github.com/tu-usuario/voiceflow-2.0.git
cd voiceflow-2.0
```

### 2. Instalar Dependencias
```bash
# Instalar uv si no lo tienes
pip install uv

# Sincronizar dependencias del proyecto
uv sync
```

### 3. Configurar Google Cloud

#### A. Crear Proyecto en Google Cloud
1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crea un nuevo proyecto
3. Habilita **Cloud Speech-to-Text API**

#### B. Crear Credenciales de Servicio
1. Ve a **APIs y servicios** → **Credenciales**
2. **Crear credenciales** → **Cuenta de servicio**
3. Asigna rol: **Speech Client** o **Editor**
4. Descargar archivo JSON de credenciales

#### C. Configurar Credenciales en el Proyecto
```bash
# 1. Renombrar archivo descargado
mv "archivo-descargado.json" service-account-key.json

# 2. Copiar archivo de configuración
cp config.py.example config.py

# 3. Editar config.py con tu Project ID
# Reemplazar "tu-project-id-aqui" con tu Project ID real
```

### 4. Configurar config.py
Abre `config.py` y actualiza:
```python
GOOGLE_CLOUD_PROJECT = "tu-project-id-real"  # Cambiar aquí
```

### 5. ¡Ejecutar VoiceFlow 2.0!
```bash
# Usar el launcher
VoiceFlow_2.0.bat

# O ejecutar directamente
uv run voiceflow_2.py
```

## 🎙️ Uso

1. **Ejecutar VoiceFlow 2.0** (aparece ícono en system tray)
2. **Colocar cursor** donde quieras el texto (Word, VS Code, navegador, etc.)
3. **Mantener presionado Ctrl+Shift** → Empieza a grabar 🔴
4. **Hablar** claramente lo que quieres transcribir
5. **Soltar Ctrl+Shift** → Para y procesa el audio ⏹️
6. **¡El texto aparece automáticamente con espacio al final!** ✨

## 🔧 Configuración Adicional

### Idiomas Soportados
En `config.py` puedes cambiar:
```python
LANGUAGE_CODE = "es-ES"          # Español (España)
# O cambiar a:
# "es-US" - Español (Latinoamérica)
# "en-US" - Inglés (Estados Unidos)
# "en-GB" - Inglés (Reino Unido)
```

### Ajustar Sensibilidad
```python
SILENCE_THRESHOLD = 200     # Más bajo = más sensible
SILENCE_DURATION = 10.0     # Segundos de silencio antes de parar
MAX_RECORDING_TIME = 120.0  # Tiempo máximo de grabación
```

## 🐛 Solución de Problemas

### Error: "No se encuentra uv"
```bash
pip install uv
```

### Error: "Credenciales inválidas"
- Verifica que `service-account-key.json` esté en el directorio del proyecto
- Verifica que Cloud Speech-to-Text API esté habilitada
- Verifica que el Project ID en `config.py` sea correcto

### Error: "No detecta micrófono"
- Verifica permisos de micrófono en Windows
- Ajusta `SILENCE_THRESHOLD` en `config.py`
- Reinicia la aplicación

### No graba nada
- **Mantén presionado** Ctrl+Shift (no solo presionar y soltar)
- Verifica que el micrófono esté funcionando
- Ajusta `SILENCE_THRESHOLD` a un valor más bajo (ej: 100)

## 📁 Estructura de Archivos

```
voiceflow-2.0/
├── .gitignore                    # Protege credenciales
├── config.py.example             # Plantilla de configuración
├── pyproject.toml                # Configuración del proyecto
├── README.md                     # Documentación principal
├── SETUP.md                      # Esta guía de configuración
├── service-account-key.json.example  # Plantilla de credenciales
├── VoiceFlow_2.0.bat             # Launcher principal
├── voiceflow_2.py                # Aplicación principal
└── word_corrections.json         # Diccionario técnico

# Archivos que DEBES crear:
├── config.py                     # Tu configuración real
└── service-account-key.json      # Tus credenciales reales
```

## 🔒 Seguridad

**IMPORTANTE**: Los archivos `config.py` y `service-account-key.json` contienen credenciales sensibles y están excluidos del repositorio. **NUNCA** los subas a GitHub.

## 💬 Soporte

Si tienes problemas:
1. Revisa esta guía paso a paso
2. Verifica los prerrequisitos
3. Consulta la sección de solución de problemas
4. Abre un issue en GitHub con detalles del error

---

¡Disfruta transcribiendo con tu voz de forma simple y efectiva! 🎙️➡️💻