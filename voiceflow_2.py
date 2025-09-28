#!/usr/bin/env python3
"""
VoiceFlow 2.0 - Aplicación Professional con PyQt6
Herramienta de transcripción de voz optimizada para programadores
"""

import sys
import os
import json
import threading
import time
from pathlib import Path

# PyQt6 imports
try:
    from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                                QHBoxLayout, QPushButton, QLabel, QTextEdit,
                                QSystemTrayIcon, QMenu, QTabWidget, QSlider,
                                QCheckBox, QComboBox, QSpinBox, QGroupBox,
                                QGridLayout, QFrame, QProgressBar)
    from PyQt6.QtCore import QThread, pyqtSignal, QTimer, Qt
    from PyQt6.QtGui import QIcon, QPixmap, QPainter, QFont, QAction
except ImportError:
    print("❌ PyQt6 no está instalado. Ejecuta: pip install PyQt6")
    sys.exit(1)

# Audio and Speech imports
try:
    import pyaudio
    import numpy as np
    from google.cloud import speech
    from google.oauth2 import service_account
    import pyperclip
    import pyautogui
    from pynput import keyboard

    # Configurar pyautogui
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.05

except ImportError as e:
    print(f"❌ Error importando dependencias: {e}")
    print("Ejecuta: pip install pyaudio numpy google-cloud-speech google-auth pyperclip pyautogui pynput")
    sys.exit(1)

class VoiceRecorderThread(QThread):
    """Hilo para manejar la grabación de audio"""

    # Señales para comunicarse con la UI
    recording_started = pyqtSignal()
    recording_stopped = pyqtSignal()
    transcription_ready = pyqtSignal(str, float)  # texto, confianza
    error_occurred = pyqtSignal(str)
    audio_level_updated = pyqtSignal(float)  # nivel de audio en dB

    def __init__(self, config):
        super().__init__()
        self.config = config
        self.audio = None
        self.stream = None
        self.is_recording = False
        self.audio_frames = []
        self.recognizer = None
        self._setup_recognizer()

    def _setup_recognizer(self):
        """Configurar el reconocedor de Google Speech"""
        try:
            credentials_path = self.config.get('GOOGLE_APPLICATION_CREDENTIALS', 'service-account-key.json')
            if not os.path.exists(credentials_path):
                self.error_occurred.emit(f"Credenciales no encontradas: {credentials_path}")
                return False

            credentials = service_account.Credentials.from_service_account_file(credentials_path)
            self.recognizer = speech.SpeechClient(credentials=credentials)
            return True
        except Exception as e:
            self.error_occurred.emit(f"Error configurando Google Speech: {e}")
            return False

    def start_recording(self):
        """Iniciar grabación"""
        if self.is_recording:
            return

        try:
            self.audio = pyaudio.PyAudio()
            self.stream = self.audio.open(
                format=self.audio.get_format_from_width(2),
                channels=self.config.get('AUDIO_CHANNELS', 1),
                rate=self.config.get('AUDIO_SAMPLE_RATE', 44100),
                input=True,
                frames_per_buffer=self.config.get('AUDIO_CHUNK_SIZE', 2048)
            )

            self.is_recording = True
            self.audio_frames = []
            self.recording_started.emit()
            self.start()  # Iniciar el hilo

        except Exception as e:
            self.error_occurred.emit(f"Error iniciando grabación: {e}")

    def stop_recording(self):
        """Detener grabación"""
        self.is_recording = False

    def run(self):
        """Ejecutar grabación en hilo separado"""
        try:
            start_time = time.time()
            silence_start = None

            while self.is_recording:
                try:
                    data = self.stream.read(self.config.get('AUDIO_CHUNK_SIZE', 2048),
                                          exception_on_overflow=False)
                    self.audio_frames.append(data)

                    # Calcular nivel de audio
                    samples = np.frombuffer(data, dtype=np.int16)
                    if len(samples) > 0:
                        rms = np.sqrt(np.mean(samples.astype(np.float64) ** 2))
                        dB = 20 * np.log10(rms) if rms > 0 else -60
                        self.audio_level_updated.emit(dB)

                        # Detectar silencio
                        silence_threshold = self.config.get('SILENCE_THRESHOLD', 300)
                        if dB < silence_threshold:
                            if silence_start is None:
                                silence_start = time.time()
                            elif time.time() - silence_start > self.config.get('SILENCE_DURATION', 5.0):
                                break
                        else:
                            silence_start = None

                    # Verificar tiempo máximo
                    if time.time() - start_time > self.config.get('MAX_RECORDING_TIME', 30.0):
                        break

                except Exception as e:
                    self.error_occurred.emit(f"Error en grabación: {e}")
                    break

            # Detener stream y procesar audio
            self._stop_stream()
            self._process_audio()

        except Exception as e:
            self.error_occurred.emit(f"Error en hilo de grabación: {e}")
        finally:
            self.recording_stopped.emit()

    def _stop_stream(self):
        """Detener stream de audio"""
        try:
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
                self.stream = None
            if self.audio:
                self.audio.terminate()
                self.audio = None
        except Exception as e:
            self.error_occurred.emit(f"Error cerrando audio: {e}")

    def _process_audio(self):
        """Procesar audio grabado"""
        if not self.audio_frames or not self.recognizer:
            return

        try:
            # Unir frames de audio
            audio_data = b''.join(self.audio_frames)

            # Configurar reconocimiento
            audio = speech.RecognitionAudio(content=audio_data)
            config = speech.RecognitionConfig(
                encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
                sample_rate_hertz=self.config.get('AUDIO_SAMPLE_RATE', 44100),
                language_code=self.config.get('LANGUAGE_CODE', 'es-ES'),
                alternative_language_codes=self.config.get('ALTERNATIVE_LANGUAGE_CODES', ['es-US']),
                max_alternatives=3,
                profanity_filter=False,
                enable_spoken_punctuation=False,
                model="latest_long",
                use_enhanced=True
            )

            # Realizar reconocimiento
            response = self.recognizer.recognize(config=config, audio=audio)

            if response.results and response.results[0].alternatives:
                result = response.results[0].alternatives[0]
                self.transcription_ready.emit(result.transcript, result.confidence)
            else:
                self.error_occurred.emit("No se detectó habla en el audio")

        except Exception as e:
            self.error_occurred.emit(f"Error procesando audio: {e}")

class WordCorrector:
    """Sistema de correcciones de palabras técnicas"""

    def __init__(self, corrections_file='word_corrections.json'):
        self.corrections = {}
        self.load_corrections(corrections_file)

    def load_corrections(self, file_path):
        """Cargar correcciones desde archivo JSON"""
        try:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    self.corrections = json.load(f)
        except Exception as e:
            print(f"Error cargando correcciones: {e}")

    def apply_corrections(self, text):
        """Aplicar correcciones al texto"""
        words = text.split()
        corrected_words = []

        for word in words:
            # Buscar corrección exacta
            corrected_word = self.corrections.get(word.lower(), word)
            corrected_words.append(corrected_word)

        return ' '.join(corrected_words)


class VoiceFlowMainWindow(QMainWindow):
    """Ventana principal de VoiceFlow 2.0"""

    def __init__(self):
        super().__init__()
        self.config = self.load_config()
        self.word_corrector = WordCorrector()
        self.recorder_thread = None
        self.hotkey_listener = None

        # Estado de la aplicación
        self.is_recording = False

        # Configurar UI
        self.setup_ui()
        self.setup_system_tray()
        self.setup_hotkeys()

        # Timer para actualizar UI
        self.ui_timer = QTimer()
        self.ui_timer.timeout.connect(self.update_ui)
        self.ui_timer.start(100)  # Actualizar cada 100ms

    def load_config(self):
        """Cargar configuración"""
        try:
            # Intentar importar config.py
            sys.path.append(os.path.dirname(os.path.abspath(__file__)))
            import config
            return {
                'GOOGLE_APPLICATION_CREDENTIALS': getattr(config, 'GOOGLE_APPLICATION_CREDENTIALS', 'service-account-key.json'),
                'AUDIO_SAMPLE_RATE': getattr(config, 'AUDIO_SAMPLE_RATE', 44100),
                'AUDIO_CHUNK_SIZE': getattr(config, 'AUDIO_CHUNK_SIZE', 2048),
                'AUDIO_CHANNELS': getattr(config, 'AUDIO_CHANNELS', 1),
                'LANGUAGE_CODE': getattr(config, 'LANGUAGE_CODE', 'es-ES'),
                'ALTERNATIVE_LANGUAGE_CODES': getattr(config, 'ALTERNATIVE_LANGUAGE_CODES', ['es-US']),
                'MAX_RECORDING_TIME': getattr(config, 'MAX_RECORDING_TIME', 30.0),
                'SILENCE_THRESHOLD': getattr(config, 'SILENCE_THRESHOLD', 300),
                'SILENCE_DURATION': getattr(config, 'SILENCE_DURATION', 5.0),
                'MIN_CONFIDENCE': getattr(config, 'MIN_CONFIDENCE', 0.5),
                'HOTKEY_RECORD': getattr(config, 'HOTKEY_RECORD', '<ctrl>+<shift>')
            }
        except ImportError:
            # Configuración por defecto
            return {
                'GOOGLE_APPLICATION_CREDENTIALS': 'service-account-key.json',
                'AUDIO_SAMPLE_RATE': 44100,
                'AUDIO_CHUNK_SIZE': 2048,
                'AUDIO_CHANNELS': 1,
                'LANGUAGE_CODE': 'es-ES',
                'ALTERNATIVE_LANGUAGE_CODES': ['es-US'],
                'MAX_RECORDING_TIME': 30.0,
                'SILENCE_THRESHOLD': 300,
                'SILENCE_DURATION': 5.0,
                'MIN_CONFIDENCE': 0.5,
                'HOTKEY_RECORD': '<ctrl>+<shift>'
            }

    def setup_ui(self):
        """Configurar interfaz de usuario"""
        self.setWindowTitle("VoiceFlow 2.0 - Dev Assistant")
        self.setFixedSize(650, 500)

        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Layout principal
        layout = QVBoxLayout(central_widget)

        # Título
        title_label = QLabel("🎙️ VoiceFlow 2.0")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        layout.addWidget(title_label)

        # Estado
        self.status_label = QLabel("✅ Listo para grabar")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setFont(QFont("Arial", 12))
        layout.addWidget(self.status_label)

        # Medidor de audio
        self.audio_progress = QProgressBar()
        self.audio_progress.setRange(-60, 0)
        self.audio_progress.setValue(-60)
        self.audio_progress.setTextVisible(True)
        self.audio_progress.setFormat("Audio: %v dB")
        layout.addWidget(self.audio_progress)

        # Botones de control
        button_layout = QHBoxLayout()

        self.record_button = QPushButton("🎙️ Grabar (Mantén Ctrl+Shift)")
        self.record_button.setFont(QFont("Arial", 12))
        self.record_button.setMinimumHeight(50)
        self.record_button.clicked.connect(self.manual_toggle_recording)
        button_layout.addWidget(self.record_button)

        layout.addLayout(button_layout)

        # Configuración directa (sin tabs)
        config_frame = QFrame()
        config_frame.setFrameStyle(QFrame.Shape.StyledPanel)
        config_layout = QVBoxLayout(config_frame)
        config_layout.setSpacing(20)

        # Configuración de idioma
        lang_group = QGroupBox("Configuración de Idioma")
        lang_group.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        lang_layout = QGridLayout(lang_group)
        lang_layout.setSpacing(15)

        lang_label = QLabel("Idioma principal:")
        lang_label.setFont(QFont("Arial", 10))
        lang_layout.addWidget(lang_label, 0, 0)

        self.lang_combo = QComboBox()
        self.lang_combo.addItems(['es-ES', 'es-US', 'en-US', 'en-GB'])
        self.lang_combo.setCurrentText(self.config['LANGUAGE_CODE'])
        self.lang_combo.setMinimumHeight(35)
        self.lang_combo.setFont(QFont("Arial", 10))
        lang_layout.addWidget(self.lang_combo, 0, 1)

        config_layout.addWidget(lang_group)

        # Configuración de audio
        audio_group = QGroupBox("Configuración de Audio")
        audio_group.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        audio_layout = QGridLayout(audio_group)
        audio_layout.setSpacing(15)

        # Umbral de silencio
        silence_label = QLabel("Umbral de silencio:")
        silence_label.setFont(QFont("Arial", 10))
        audio_layout.addWidget(silence_label, 0, 0)

        self.silence_slider = QSlider(Qt.Orientation.Horizontal)
        self.silence_slider.setRange(100, 1000)
        self.silence_slider.setValue(self.config['SILENCE_THRESHOLD'])
        self.silence_slider.setMinimumHeight(30)
        audio_layout.addWidget(self.silence_slider, 0, 1)

        # Valor del slider
        self.silence_value_label = QLabel(f"{self.config['SILENCE_THRESHOLD']}")
        self.silence_value_label.setFont(QFont("Arial", 10))
        self.silence_value_label.setMinimumWidth(50)
        audio_layout.addWidget(self.silence_value_label, 0, 2)

        # Duración de silencio
        duration_label = QLabel("Duración de silencio:")
        duration_label.setFont(QFont("Arial", 10))
        audio_layout.addWidget(duration_label, 1, 0)

        self.silence_duration = QSpinBox()
        self.silence_duration.setRange(1, 30)
        self.silence_duration.setValue(int(self.config['SILENCE_DURATION']))
        self.silence_duration.setSuffix(" seg")
        self.silence_duration.setMinimumHeight(35)
        self.silence_duration.setFont(QFont("Arial", 10))
        audio_layout.addWidget(self.silence_duration, 1, 1)

        # Conectar slider para mostrar valor
        self.silence_slider.valueChanged.connect(
            lambda v: self.silence_value_label.setText(f"{v}")
        )

        config_layout.addWidget(audio_group)

        # Agregar frame de configuración al layout principal
        layout.addWidget(config_frame)

        # Última transcripción
        transcription_group = QGroupBox("Última Transcripción")
        transcription_group.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        transcription_layout = QVBoxLayout(transcription_group)

        self.transcription_text = QTextEdit()
        self.transcription_text.setMinimumHeight(90)
        self.transcription_text.setMaximumHeight(90)
        self.transcription_text.setPlaceholderText("Aquí aparecerá el texto transcrito...")
        self.transcription_text.setFont(QFont("Arial", 10))
        transcription_layout.addWidget(self.transcription_text)

        layout.addWidget(transcription_group)

    def setup_system_tray(self):
        """Configurar icono en system tray"""
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return

        # Crear icono
        icon = QIcon()
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.GlobalColor.blue)

        painter = QPainter(pixmap)
        painter.setPen(Qt.GlobalColor.white)
        painter.drawEllipse(8, 4, 16, 20)
        painter.drawRect(14, 24, 4, 4)
        painter.drawRect(10, 28, 12, 2)
        painter.end()

        icon.addPixmap(pixmap)

        # Crear tray icon
        self.tray_icon = QSystemTrayIcon(icon, self)

        # Crear menú
        tray_menu = QMenu()

        # Acciones del menú
        show_action = QAction("Mostrar VoiceFlow", self)
        show_action.triggered.connect(self.show)
        tray_menu.addAction(show_action)

        record_action = QAction("🎙️ Grabar", self)
        record_action.triggered.connect(self.manual_toggle_recording)
        tray_menu.addAction(record_action)

        tray_menu.addSeparator()

        quit_action = QAction("Salir", self)
        quit_action.triggered.connect(self.quit_application)
        tray_menu.addAction(quit_action)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.setToolTip("VoiceFlow 2.0 - Dev Assistant")
        self.tray_icon.activated.connect(self.on_tray_activated)
        self.tray_icon.show()

    def setup_hotkeys(self):
        """Configurar atajos de teclado globales - Push to Talk"""
        try:
            # Configurar listener para Push-to-Talk
            self.hotkey_listener = keyboard.Listener(
                on_press=self.on_key_press,
                on_release=self.on_key_release
            )
            self.hotkey_listener.start()
            self.keys_pressed = set()
        except Exception as e:
            print(f"Error configurando hotkeys: {e}")

    def on_key_press(self, key):
        """Manejar tecla presionada"""
        try:
            # Detectar Ctrl+Shift presionado
            if hasattr(key, 'vk'):
                self.keys_pressed.add(key.vk)
            else:
                self.keys_pressed.add(key)

            # Verificar si Ctrl+Shift están presionados
            ctrl_pressed = any(k in self.keys_pressed for k in [keyboard.Key.ctrl_l, keyboard.Key.ctrl_r])
            shift_pressed = any(k in self.keys_pressed for k in [keyboard.Key.shift_l, keyboard.Key.shift_r])

            if ctrl_pressed and shift_pressed and not self.is_recording:
                self.start_recording()

        except Exception as e:
            print(f"Error en key_press: {e}")

    def on_key_release(self, key):
        """Manejar tecla liberada"""
        try:
            # Remover tecla del conjunto
            if hasattr(key, 'vk'):
                self.keys_pressed.discard(key.vk)
            else:
                self.keys_pressed.discard(key)

            # Si se liberó Ctrl o Shift, detener grabación
            if key in [keyboard.Key.ctrl_l, keyboard.Key.ctrl_r, keyboard.Key.shift_l, keyboard.Key.shift_r]:
                if self.is_recording:
                    self.stop_recording()

        except Exception as e:
            print(f"Error en key_release: {e}")

    def on_tray_activated(self, reason):
        """Manejar clic en tray icon"""
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            if self.isVisible():
                self.hide()
            else:
                self.show()
                self.raise_()
                self.activateWindow()


    def manual_toggle_recording(self):
        """Alternar grabación manualmente desde la UI"""
        if self.is_recording:
            self.stop_recording()
        else:
            self.start_recording()

    def start_recording(self):
        """Iniciar grabación"""
        if self.is_recording:
            return

        try:
            # Actualizar configuración desde UI
            self.update_config_from_ui()

            # Crear nuevo hilo de grabación
            self.recorder_thread = VoiceRecorderThread(self.config)

            # Conectar señales
            self.recorder_thread.recording_started.connect(self.on_recording_started)
            self.recorder_thread.recording_stopped.connect(self.on_recording_stopped)
            self.recorder_thread.transcription_ready.connect(self.on_transcription_ready)
            self.recorder_thread.error_occurred.connect(self.on_error)
            self.recorder_thread.audio_level_updated.connect(self.on_audio_level_updated)

            # Iniciar grabación
            self.recorder_thread.start_recording()

        except Exception as e:
            self.on_error(f"Error iniciando grabación: {e}")

    def stop_recording(self):
        """Detener grabación"""
        if self.recorder_thread and self.recorder_thread.is_recording:
            self.recorder_thread.stop_recording()

    def update_config_from_ui(self):
        """Actualizar configuración desde la UI"""
        self.config['LANGUAGE_CODE'] = self.lang_combo.currentText()
        self.config['SILENCE_THRESHOLD'] = self.silence_slider.value()
        self.config['SILENCE_DURATION'] = float(self.silence_duration.value())

    def on_recording_started(self):
        """Manejar inicio de grabación"""
        self.is_recording = True
        self.status_label.setText("🔴 Grabando... (Suelta Ctrl+Shift para detener)")
        self.status_label.setStyleSheet("color: red;")
        self.record_button.setText("⏹️ Detener")

    def on_recording_stopped(self):
        """Manejar fin de grabación"""
        self.is_recording = False
        self.status_label.setText("🔄 Procesando...")
        self.status_label.setStyleSheet("color: orange;")
        self.record_button.setText("🎙️ Grabar (Mantén Ctrl+Shift)")
        self.audio_progress.setValue(-60)

    def on_transcription_ready(self, text, confidence):
        """Manejar transcripción lista"""
        try:
            # Aplicar correcciones
            corrected_text = self.word_corrector.apply_corrections(text)

            # Mostrar en UI
            self.transcription_text.setPlainText(f"{corrected_text} (confianza: {confidence:.2f})")

            # Copiar y pegar con espacio automático al final
            final_text_with_space = corrected_text + " "
            pyperclip.copy(final_text_with_space)
            pyautogui.hotkey('ctrl', 'v')

            # Actualizar estado
            self.status_label.setText("✅ Texto pegado exitosamente")
            self.status_label.setStyleSheet("color: green;")

        except Exception as e:
            self.on_error(f"Error procesando transcripción: {e}")

    def on_error(self, error_message):
        """Manejar errores"""
        self.status_label.setText(f"❌ Error: {error_message}")
        self.status_label.setStyleSheet("color: red;")
        self.is_recording = False
        self.record_button.setText("🎙️ Grabar (Mantén Ctrl+Shift)")
        print(f"Error: {error_message}")

    def on_audio_level_updated(self, level_db):
        """Actualizar medidor de audio"""
        self.audio_progress.setValue(int(level_db))

    def update_ui(self):
        """Actualizar UI periódicamente"""
        if not self.is_recording:
            current_time = time.strftime("%H:%M:%S")
            if "Listo" in self.status_label.text() or "exitosamente" in self.status_label.text():
                pass  # No cambiar si está en estado exitoso
            elif "Error" not in self.status_label.text():
                self.status_label.setText(f"✅ Listo para grabar - {current_time}")
                self.status_label.setStyleSheet("color: green;")

    def closeEvent(self, event):
        """Manejar cierre de ventana"""
        # Minimizar a tray en lugar de cerrar
        self.hide()
        if self.tray_icon.isVisible():
            self.tray_icon.showMessage(
                "VoiceFlow 2.0",
                "La aplicación se ejecuta en segundo plano",
                QSystemTrayIcon.MessageIcon.Information,
                2000
            )
        event.ignore()

    def quit_application(self):
        """Salir completamente de la aplicación"""
        # Detener grabación
        if self.is_recording:
            self.stop_recording()

        # Detener hotkeys
        if self.hotkey_listener:
            try:
                self.hotkey_listener.stop()
            except:
                pass

        # Ocultar tray icon
        if hasattr(self, 'tray_icon'):
            self.tray_icon.hide()

        # Salir
        QApplication.quit()

def main():
    """Función principal"""
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)  # No salir al cerrar ventana

    # Verificar system tray
    if not QSystemTrayIcon.isSystemTrayAvailable():
        print("❌ System tray no disponible")
        return

    # Crear ventana principal
    window = VoiceFlowMainWindow()
    window.show()

    return app.exec()

if __name__ == "__main__":
    sys.exit(main())