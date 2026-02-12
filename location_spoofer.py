import logging

# Configure logging to print to console
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

import tkinter as tk
from tkinter import messagebox, scrolledtext
import threading
import sys
import asyncio
from pymobiledevice3.usbmux import list_devices
from pymobiledevice3.lockdown import LockdownClient
from pymobiledevice3.services.simulate_location import DtSimulateLocation
from pymobiledevice3.services.mobile_image_mounter import auto_mount

class LocationSpooferApp:
    def __init__(self, root):
        self.root = root
        self.root.title("iPhone Location Spoofer")
        self.root.geometry("500x550") # Increased size for logs
        
        self.lockdown = None

        # UI Elements
        tk.Label(root, text="iPhone Location Spoofer", font=("Arial", 16)).pack(pady=10)

        # Connection Section
        self.connect_btn = tk.Button(root, text="Conectar Dispositivo", command=self.start_connect_thread, bg="#ddd")
        self.connect_btn.pack(pady=5)
        
        self.device_label = tk.Label(root, text="Status: Desconectado", fg="red")
        self.device_label.pack(pady=5)

        # Location Section
        frame_coords = tk.Frame(root)
        frame_coords.pack(pady=10)

        tk.Label(frame_coords, text="Latitude:").grid(row=0, column=0, padx=5)
        self.lat_entry = tk.Entry(frame_coords)
        self.lat_entry.grid(row=0, column=1, padx=5)
        self.lat_entry.insert(0, "-23.5505") # Example: Sao Paulo

        tk.Label(frame_coords, text="Longitude:").grid(row=1, column=0, padx=5)
        self.lon_entry = tk.Entry(frame_coords)
        self.lon_entry.grid(row=1, column=1, padx=5)
        self.lon_entry.insert(0, "-46.6333")

        self.set_loc_btn = tk.Button(root, text="Definir Localização", command=self.set_location, state=tk.DISABLED, bg="#4CAF50", fg="white")
        self.set_loc_btn.pack(pady=10)
        
        self.stop_loc_btn = tk.Button(root, text="Parar/Resetar", command=self.stop_location, state=tk.DISABLED, bg="#f44336", fg="white")
        self.stop_loc_btn.pack(pady=5)

        # Timer Section
        self.timer_label = tk.Label(root, text="Tempo Decorrido: 00:00:00", font=("Arial", 10))
        self.timer_label.pack(pady=5)
        self.running = False
        self.start_time = None

        # Log Area
        tk.Label(root, text="Log:").pack(anchor="w", padx=10)
        self.log_area = scrolledtext.ScrolledText(root, height=12, state='disabled')
        self.log_area.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)

    def log(self, message):
        print(message) # Print to console as well
        self.log_area.config(state='normal')
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.log_area.config(state='disabled')

    def start_connect_thread(self):
        self.connect_btn.config(state=tk.DISABLED)
        threading.Thread(target=self.connect_device, daemon=True).start()

    def connect_device(self):
        self.log("Procurando dispositivos...")
        try:
            devices = list_devices()
            if not devices:
                self.log("Nenhum dispositivo encontrado via USB.")
                self.root.after(0, lambda: self.connect_btn.config(state=tk.NORMAL))
                return

            # Connect to the first device found
            device = devices[0]
            self.log(f"Dispositivo encontrado: {device.serial}")
            
            # Updated: Use create_using_usbmux factory instead of direct instantiation
            from pymobiledevice3.lockdown import create_using_usbmux
            self.lockdown = create_using_usbmux(serial=device.serial)
            device_name = self.lockdown.all_values.get("DeviceName", "Unknown Device")
            self.log(f"Conectado a: {device_name}")
            
            # Check for Developer Mode (iOS 16+)
            try:
                if self.lockdown.developer_mode_status:
                    self.log("Modo Desenvolvedor: ATIVADO")
                else:
                    self.log("AVISO: Modo Desenvolvedor NÃO está ativado! A localização pode falhar.")
                    self.log("Vá em Ajustes -> Privacidade e Segurança -> Modo Desenvolvedor.")
            except Exception as e:
                self.log(f"Não foi possível verificar Modo Dev: {e}")

            self.log("Verificando Imagem de Desenvolvedor (DDI)...")
            try:
                # auto_mount is async, so we need to run it in an event loop
                asyncio.run(auto_mount(self.lockdown))
                self.log("DDI montada/verificada com sucesso.")
            except Exception as e:
                self.log(f"ERRO CRÍTICO ao montar DDI: {e}")
                self.log("Detalhe: Se for 'DeveloperModeIsNotEnabled', ative no iPhone.")
                self.log("Tentando continuar mesmo assim... (Provavelmente falhará)")

            self.root.after(0, self.on_connected)

        except Exception as e:
            self.log(f"Erro ao conectar: {e}")
            import traceback
            traceback.print_exc()
            self.log("Verifique se o iTunes está instalado e o dispositivo confiou no PC.")
            self.root.after(0, lambda: self.connect_btn.config(state=tk.NORMAL))

    def on_connected(self):
        device_name = self.lockdown.all_values.get("DeviceName", "Unknown Device")
        self.device_label.config(text=f"Conectado: {device_name}", fg="green")
        self.set_loc_btn.config(state=tk.NORMAL)
        self.stop_loc_btn.config(state=tk.NORMAL)
        self.connect_btn.config(state=tk.NORMAL)

    def update_timer(self):
        if self.running and self.start_time:
            import time
            elapsed = int(time.time() - self.start_time)
            hours, remainder = divmod(elapsed, 3600)
            minutes, seconds = divmod(remainder, 60)
            time_str = f"{hours:02}:{minutes:02}:{seconds:02}"
            self.timer_label.config(text=f"Tempo Decorrido: {time_str}")
            self.root.after(1000, self.update_timer)

    def set_location(self):
        try:
            lat = float(self.lat_entry.get())
            lon = float(self.lon_entry.get())
        except ValueError:
            messagebox.showerror("Erro", "Coordenadas inválidas.")
            return

        self.log(f"Definindo localização para: {lat}, {lon}")
        
        # Strategy 1: Try using python library with a FRESH connection
        try:
            from pymobiledevice3.lockdown import create_using_usbmux
            # Create a fresh connection to avoid stale state
            lockdown = create_using_usbmux(serial=self.lockdown.identifier if self.lockdown else None)
            
            service = DtSimulateLocation(lockdown)
            service.set(lat, lon)
            self.log("Localização enviada via Biblioteca Python!")
        except Exception as e:
            self.log(f"Falha via biblioteca Python: {e}")
            
            # Check if likely iOS 17+ issue (Tunneld required)
            if "InvalidService" in str(e) or "Unable to connect to Tunneld" in str(e):
                self.log("Detectado possível iOS 17+. Tentando iniciar túnel RSD...")
                try:
                    # Attempt to start tunneld in background if not running
                    # On Windows, sudo is not needed, user is likely admin or doesn't need it for network binding if high port
                    # But tunneld needs to be running.
                    self.log("Iniciando serviço de túnel (pode levar alguns segundos)...")
                    import subprocess
                    # Start tunneld in a separate process if not running
                    # It listens on 127.0.0.1:49151 by default
                    subprocess.Popen([sys.executable, "-m", "pymobiledevice3", "remote", "tunneld"], 
                                     creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
                    # Wait a bit for it to start
                    import time
                    time.sleep(5)
                    
                    self.log("Conectando ao túnel RSD...")
                    # Native Python implementation for iOS 17+ DVT
                    from pymobiledevice3.tunneld.api import get_tunneld_device_by_udid
                    from pymobiledevice3.services.dvt.dvt_secure_socket_proxy import DvtSecureSocketProxyService
                    from pymobiledevice3.services.dvt.instruments.location_simulation import LocationSimulation
                    
                    udid = self.lockdown.identifier if self.lockdown else ""
                    if not udid:
                         self.log("Erro: UDID não encontrado.")
                         return

                    # Get RSD service from tunnel
                    rsd = get_tunneld_device_by_udid(udid)
                    if not rsd:
                        self.log("Erro: Dispositivo não encontrado no túnel RSD (tunneld).")
                        return
                    
                    self.log("Dispositivo encontrado no túnel. Iniciando simulação DVT persistente...")
                    
                    # Store clients in self to keep connection alive
                    # Close previous if exists
                    if hasattr(self, 'dvt_client') and self.dvt_client:
                        try:
                            self.dvt_client.close()
                        except:
                            pass
                    
                    self.dvt_client = DvtSecureSocketProxyService(rsd)
                    self.dvt_client.perform_handshake()
                    
                    self.location_sim = LocationSimulation(self.dvt_client)
                    self.location_sim.set(lat, lon)
                    
                    # Start Timer
                    self.running = True
                    self.start_time = time.time()
                    self.update_timer()
                    self.device_label.config(text="Status: RODANDO (Falsa Localização)", fg="blue")
                    
                    self.log("Localização enviada via DVT (iOS 17+) com Sucesso!")
                    return

                except Exception as e_dvt:
                    self.log(f"Falha ao usar DVT nativo: {e_dvt}")
                    # Last resort: try CLI as before? No, let's trust DVT.
                    messagebox.showerror("Erro", f"Falha DVT/RSD: {e_dvt}\nVerifique se o tunneld está rodando.")

            # self.log("Tentando via linha de comando (CLI) padrão como fallback...")
            # Removed old CLI fallback to avoid confusion failures.

    def stop_location(self):
        self.log("Parando simulação...")
        
        # Stop Timer
        self.running = False
        self.timer_label.config(text="Tempo Decorrido: 00:00:00")
        device_name = self.lockdown.all_values.get("DeviceName", "Unknown Device") if self.lockdown else "Unknown"
        self.device_label.config(text=f"Conectado: {device_name}", fg="green")

        try:
            from pymobiledevice3.lockdown import create_using_usbmux
            lockdown = create_using_usbmux(serial=self.lockdown.identifier if self.lockdown else None)
            
            service = DtSimulateLocation(lockdown)
            service.clear()
            self.log("Simulação parada via Biblioteca Python (Padrão).")
        except Exception as e:
            self.log(f"Falha via lib Python padrão: {e}")
            
            try:
                self.log("Tentando parar via DVT (iOS 17+)...")
                
                # Native Python implementation for iOS 17+ DVT
                from pymobiledevice3.tunneld.api import get_tunneld_device_by_udid
                from pymobiledevice3.services.dvt.dvt_secure_socket_proxy import DvtSecureSocketProxyService
                from pymobiledevice3.services.dvt.instruments.location_simulation import LocationSimulation
                import time
                
                # STRATEGY: Keep Alive.
                # Don't close the connection. Just send the Stop command.
                # Closing the socket might be confusing locationd.

                if hasattr(self, 'location_sim') and self.location_sim and hasattr(self, 'dvt_client') and self.dvt_client:
                     try:
                        self.log("Enviando comando de PARAR na conexão ativa...")
                        self.location_sim.clear()
                        self.log("Comando enviado. A conexão será mantida para estabilidade.")
                        # Do NOT close self.dvt_client
                        self.log("Reset realizado.")
                        return
                     except Exception as e_sim:
                        self.log(f"Erro ao limpar na conexão ativa: {e_sim}")
                        # If failed, maybe connection is dead. fall through to new connection.
                        self.dvt_client = None
                        self.location_sim = None

                # If no active connection, establish one just to stop.
                self.log("Conexão inativa. Criando nova para parar...")
                
                udid = self.lockdown.identifier if self.lockdown else ""
                rsd = get_tunneld_device_by_udid(udid)
                if not rsd:
                     self.log("Tunnel não encontrado. Reiniciando...")
                     import subprocess
                     import sys
                     subprocess.Popen([sys.executable, "-m", "pymobiledevice3", "remote", "tunneld"], 
                                     creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
                     time.sleep(5)
                     rsd = get_tunneld_device_by_udid(udid)
                
                if not rsd:
                    self.log("Erro: Dispositivo não encontrado no túnel RSD.")
                    return

                # Create persistent client even for stop
                self.dvt_client = DvtSecureSocketProxyService(rsd)
                self.dvt_client.perform_handshake()
                self.location_sim = LocationSimulation(self.dvt_client)
                self.location_sim.clear()
                
                self.log("Reset realizado (nova conexão mantida).")

            except Exception as e2:
                self.log(f"Erro ao parar simulação via DVT: {e2}")
                messagebox.showerror("Erro", f"Falha ao parar simulação: {e2}")

if __name__ == "__main__":
    root = tk.Tk()
    app = LocationSpooferApp(root)
    root.mainloop()
