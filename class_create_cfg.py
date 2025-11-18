from jinja2 import Environment, FileSystemLoader
from netmiko import ConnectHandler
import yaml, os, json

class CreateConfig:
    # Leer el yaml start
    def read_yaml(self, file_path: str) -> dict:
        try:
            with open(file_path, 'r') as boostrap_model:
                return yaml.safe_load(boostrap_model)
        except Exception as e:
            print(f"Error al leer el archivo {file_path}: {e}")
            exit(1)

    # Renderizar la plantilla con datos proporcionados
    def render_template(self, template_name: str, data: dict, template_dir: str = 'templates') -> str:
        loader = FileSystemLoader(template_dir)
        env = Environment(loader= loader)
        plantilla = env.get_template(template_name)
        return plantilla.render(data)
    
    # Guardar la configuración generada en archivo
    def save_config(self, filename: str, config: str, file_dir: str = '.\\configs') -> None:
        os.makedirs(file_dir, exist_ok=True)
        file_path = os.path.join(file_dir, filename)
        try:
            with open(file_path, 'w') as archivo:
                archivo.write(config)
            print(f"Configuracion guardada en {file_path}")
        except Exception as e:
            print(f"Error al guardar la config el archivo en {file_path}: {e}")
            exit(1)
        
    # Escribir los datos en formato JSON
    def write_json(self, data:dict, file_path: str) -> None:
        try: 
            with open(file_path, 'w') as json_file:
                json.dump(data, json_file, indent= 10)
        except Exception as e:
            print(f"Error al escribir el archivo JSON: {e}")
