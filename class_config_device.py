from netmiko import ConnectHandler, NetmikoAuthenticationException, NetmikoTimeoutException
import yaml

class ConfigDevice:
    # Conectar al dispositivo y return conn
    def connect_device(self, parametros: dict) -> ConnectHandler:
        try:
            conexion = ConnectHandler(**parametros)
            return conexion
        except (NetmikoTimeoutException, NetmikoAuthenticationException) as exc:
            print(f"Error de conexion al dispositivo {parametros.get('hostname')}: {exc}")
            exit(1)

    # 
    def send_host(self, conexion: ConnectHandler, hostname: str):
        try:
            conexion.send_config_set([f"hostname {hostname}"])
        except Exception as e:
            print(f"Hubo un error cambiando el hostname")
            exit(1)

    # Aca vendria el de mandar la configuración grande al device, 
    # Leer archivo de configuración
    def read_config_file(self, file_name: str, file_dir: str ='./configs') -> str:
        try:
            file_path = f"{file_dir}/{file_name}"
            with open (file_path, 'r') as config_file:
                return config_file.read()
        except Exception as exc:
            print(f"Error al leer el archivo de config: {exc}")
            exit(1)

    # Aca la secuencia sigue con mandar configuración, como el bootstrap
    def send_config_commands(self, conexion: ConnectHandler, config_commands: list = None, config_file: str = None, config_dir: str = "./configs") -> str:
        try:
            if config_commands:
                output = conexion.send_config_set(config_commands)
                return output
            elif config_file:
                file_path = f"{config_dir}/{config_file}"
                output = conexion.send_config_from_file(file_path)
                return output
        except Exception as e:
            print(f"Ocurrió un error al enviar comandos de config: {e}")
            exit(1)

    # Verificar errores en la salida
    def check_output_for_errors(self, output: str) -> bool:
        error_indicators = ['% Invalid input', '% Incomplete command', '% Ambiguous command']
        for line in output.splitlines():
            if any (error in line for error in error_indicators):
                return True
        return False
    
    # Guardar la configuración
    def save_config(self, conexion: ConnectHandler) -> None:
        try:
            conexion.save_config()
        except Exception as e:
            print(f"Error al guardar la configuracion: {e}")
            exit(1)

    # Desconectar el dispositivo
    def disconnect_device(self, conexion: ConnectHandler) -> None:
        try:
            conexion.disconnect()
        except Exception as e:
            print(f"Ocurrio un error al desconectar el device: {e}")


    