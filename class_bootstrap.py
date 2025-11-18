import yaml, json, os
class DeviceBootstrap():
    
            
    def __init__(self, connection):
        self.connection = connection

    def enable_ssh(self, path="./configs/crypto.txt"):
        """
        Ejecuta los comandos de bootstrap para habilitar SSH.
        Solo requiere una conexión Netmiko (telnet en tu caso).
        """
        print("[BOOTSTRAP] Enviando configuración inicial...")

        try:
            output = self.connection.send_config_from_file(path)            
            print("[BOOTSTRAP] Configuración enviada.")
            return output 

        except Exception as e:
            print(f"[BOOTSTRAP] Error enviando la configuración: {e}")
            return str(e)
        