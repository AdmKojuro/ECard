#!/usr/bin/env python3
"""
Lector de Tarjetas Magnéticas - Versión Terminal (Linux)
Solo lectura de banda magnética sin interfaz gráfica
"""

import sys
import time
from datetime import datetime

try:
    from pynput import keyboard
    PYNPUT_AVAILABLE = True
except ImportError:
    print("ERROR: pynput no está instalado")
    print("Instale con: pip3 install pynput")
    sys.exit(1)


class MagneticCardReaderCLI:
    def __init__(self):
        self.card_data = ""
        self.reading = False
        self.listening = False
        self.start_chars = ['%', ';']
        self.end_char = '?'
        self.listener = None
        self.card_count = 0
        
        # Colores ANSI para terminal
        self.COLORS = {
            'reset': '\033[0m',
            'green': '\033[92m',
            'cyan': '\033[96m',
            'yellow': '\033[93m',
            'red': '\033[91m',
            'magenta': '\033[95m',
            'bold': '\033[1m'
        }
        
    def color_text(self, text, color):
        """Aplica color ANSI al texto"""
        return f"{self.COLORS.get(color, '')}{text}{self.COLORS['reset']}"
    
    def print_header(self):
        """Imprime el header del programa"""
        print("\n" + "="*80)
        print(self.color_text("LECTOR DE TARJETAS MAGNÉTICAS - VERSIÓN TERMINAL", 'cyan'))
        print(self.color_text("Sistema de lectura para banda magnética (Linux)", 'yellow'))
        print("="*80 + "\n")
    
    def print_separator(self):
        """Imprime separador visual"""
        print(self.color_text("-" * 80, 'cyan'))
    
    def start_listening(self):
        """Inicia el listener del teclado"""
        if self.listening:
            print(self.color_text("El sistema ya está escuchando", 'yellow'))
            return
        
        self.listening = True
        print(self.color_text("\n[SISTEMA INICIADO]", 'green'))
        print("Esperando tarjetas magnéticas...")
        print("Pase la tarjeta por el lector USB")
        print(self.color_text("Presione Ctrl+C para salir\n", 'yellow'))
        
        try:
            with keyboard.Listener(on_press=self.on_key_press) as listener:
                self.listener = listener
                listener.join()
        except KeyboardInterrupt:
            self.stop_listening()
    
    def stop_listening(self):
        """Detiene el listener"""
        self.listening = False
        print(self.color_text("\n\n[SISTEMA DETENIDO]", 'red'))
        print(f"Total de tarjetas procesadas: {self.card_count}")
        print("Gracias por usar el lector de tarjetas\n")
    
    def on_key_press(self, key):
        """Maneja las pulsaciones de tecla del lector magnético"""
        if not self.listening:
            return
        
        try:
            if hasattr(key, 'char') and key.char is not None:
                char = key.char
                
                # Detectar inicio de lectura
                if char in self.start_chars and not self.reading:
                    self.reading = True
                    self.card_data = char
                    print(self.color_text("\n[DETECTANDO TARJETA...]", 'yellow'), end='', flush=True)
                
                # Continuar leyendo
                elif self.reading:
                    self.card_data += char
                    
                    # Detectar fin de lectura
                    if char == self.end_char:
                        self.reading = False
                        self.process_card_data()
            
            # Alternativa: detectar Enter como fin
            elif key == keyboard.Key.enter and self.reading:
                self.reading = False
                self.process_card_data()
                
        except AttributeError:
            pass
    
    def process_card_data(self):
        """Procesa los datos de la tarjeta magnética"""
        if len(self.card_data) < 10:
            print(self.color_text(" [TARJETA VACÍA O DATOS INCOMPLETOS]", 'red'))
            self.card_data = ""
            return
        
        self.card_count += 1
        timestamp = datetime.now()
        
        print(self.color_text(" [TARJETA DETECTADA!]", 'green'))
        self.print_separator()
        
        # Header de la tarjeta
        print(self.color_text(f"\nTARJETA MAGNÉTICA #{self.card_count}", 'cyan'))
        print(f"Timestamp: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        self.print_separator()
        
        # Datos raw
        print(self.color_text("\nDATOS RAW:", 'yellow'))
        print(f"{self.card_data}")
        
        # Parsear pistas
        tracks = self.parse_tracks(self.card_data)
        
        # Mostrar pistas
        print(self.color_text("\nANÁLISIS DE PISTAS:", 'yellow'))
        
        for track_num, track_data in tracks.items():
            if track_data:
                print(f"\n{self.color_text(f'Pista {track_num}:', 'green')} {self.color_text('DETECTADA', 'bold')}")
                print(f"  Datos: {track_data}")
                print(f"  Longitud: {len(track_data)} caracteres")
                
                # Análisis específico por pista
                if track_num == 1 and '^' in track_data:
                    self.analyze_track1(track_data)
                elif track_num == 2 and '=' in track_data:
                    self.analyze_track2(track_data)
            else:
                print(f"\n{self.color_text(f'Pista {track_num}:', 'red')} NO DETECTADA")
        
        self.print_separator()
        print(self.color_text("\nEsperando siguiente tarjeta...\n", 'cyan'))
        
        # Reset
        self.card_data = ""
    
    def parse_tracks(self, data):
        """Parsea las pistas de la tarjeta magnética"""
        tracks = {1: "", 2: "", 3: ""}
        
        # Pista 1 (empieza con %)
        if '%' in data:
            start = data.find('%')
            end = data.find('?', start)
            if end > start:
                tracks[1] = data[start:end+1]
        
        # Pista 2 (empieza con ;)
        if ';' in data:
            start = data.find(';')
            end = data.find('?', start)
            if end > start:
                tracks[2] = data[start:end+1]
        
        return tracks
    
    def analyze_track1(self, track_data):
        """Analiza la pista 1 (formato IATA)"""
        try:
            # Remover caracteres de inicio/fin
            clean_data = track_data[1:-1]
            parts = clean_data.split('^')
            
            if len(parts) >= 2:
                print(f"  {self.color_text('Formato:', 'magenta')} IATA (Track 1)")
                print(f"  {self.color_text('Número:', 'magenta')} {parts[0]}")
                print(f"  {self.color_text('Nombre:', 'magenta')} {parts[1]}")
                
                if len(parts) >= 3:
                    print(f"  {self.color_text('Info adicional:', 'magenta')} {parts[2]}")
        except:
            pass
    
    def analyze_track2(self, track_data):
        """Analiza la pista 2 (formato ABA)"""
        try:
            # Remover caracteres de inicio/fin
            clean_data = track_data[1:-1]
            parts = clean_data.split('=')
            
            if len(parts) >= 2:
                print(f"  {self.color_text('Formato:', 'magenta')} ABA (Track 2)")
                print(f"  {self.color_text('Número:', 'magenta')} {parts[0]}")
                print(f"  {self.color_text('Expiración/Código:', 'magenta')} {parts[1]}")
        except:
            pass
    
    def run(self):
        """Ejecuta el lector"""
        self.print_header()
        
        print("INSTRUCCIONES:")
        print("1. Conecte su lector de tarjetas magnéticas USB")
        print("2. El sistema detectará automáticamente cuando pase una tarjeta")
        print("3. Los datos se mostrarán en pantalla inmediatamente")
        print("4. Presione Ctrl+C para salir en cualquier momento\n")
        
        input(self.color_text("Presione Enter para iniciar el sistema...", 'green'))
        
        try:
            self.start_listening()
        except KeyboardInterrupt:
            self.stop_listening()


def main():
    """Función principal"""
    try:
        reader = MagneticCardReaderCLI()
        reader.run()
    except Exception as e:
        print(f"\n{reader.color_text('ERROR FATAL:', 'red')} {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()