from class_create_cfg import CreateConfig
from class_config_device import ConfigDevice
from class_bootstrap import DeviceBootstrap
import json, os 
from datetime import datetime

def main():
    print("Hello from iac-try9!")
    
    creador = CreateConfig()
    configurador = ConfigDevice()

    # Leer el primer yaml
    dic_bootstrap = creador.read_yaml('./datos/start.yml')
    print(json.dumps(dic_bootstrap, indent=3))

    # Generar configuración INICIAL para cada dispositivo
    for telnetito in dic_bootstrap.get('modelo').get('infra'):
        hostname = telnetito.get('hostname')
        parametros = telnetito.get('connection')
        print(f"Conectando a {hostname}...")
        conexion = configurador.connect_device(parametros)
        iniciador = DeviceBootstrap(connection=conexion)
        
        print(f"Conectado con exito a {hostname}!!!")
        updateHost = configurador.send_host(conexion, hostname)
        outputTelnet = iniciador.enable_ssh()
        
        hubo_errores = configurador.check_output_for_errors(output=outputTelnet)

        if not hubo_errores:
            configurador.disconnect_device(conexion= conexion)
            print(f"[OK] Bootstrap finalizado para {telnetito['hostname']}")
        else:
            print(f"[ERROR] Hubo errores en {telnetito['hostname']}")
            configurador.disconnect_device(conexion)

    # Leer el modelo yaml grande
    dic_modelo = creador.read_yaml('./datos/modelo.yml')
    inventario = dic_modelo.get('modelo').get('estructura').get('infra')
    # Generando configs para cada dispositivo    
    print (f"Generando config para cada device..")
    for device in inventario:
        hostname = device.get("hostname")
        print(f"Generando config para {hostname}")
        for configuracion in device.get('config_spec'):
            iterable = configuracion.get('data_path')
            plantilla = configuracion.get('template')
            nombre_archivo = f"{hostname}_{configuracion.get('config_file')}"

            # Renderizar la plantilla
            print(f"======== Creando el archivo {nombre_archivo} usando plantilla {plantilla} para {iterable}===========")
            templateCreada = creador.render_template(template_name= plantilla, data= {iterable: device.get(iterable)})
            creador.save_config(filename= nombre_archivo, config= templateCreada)
            print(f"====== Archivo {nombre_archivo} creado exitosamente ======")  

    # Almacenar y listar archivos de configuración generados
    print(f"\n --> Archivos de config disponibles")
    cfg_files = os.listdir('./configs')
    [print (f) for f in sorted(cfg_files) if f.endswith('.cfg')]

    # Conectar y enviar configs a cada dispositivo
    print(f"--> Conectando a los devs y enviando configs...")
    tiempo_total = datetime.now()
    hora_inicio = datetime.now()
    procesados = 0

    for device in inventario:
        procesados += 1
        print(f"\n --> Procesando equipo {procesados} de {len(inventario)}")
        parametros = device.get('connection')
        ip_host = parametros.get('host')
        hostname = device.get('hostname')

        # Conectando
        conexion = configurador.connect_device(parametros= parametros)
        print(f"Conectado a {hostname} en {ip_host}")
        # Leyendo archivos y enviandolos
        print(f"\n --> Procesando los archivos para {hostname}")

        # Separando los archivos del host en cuestion
        archivos_host = [f for f in sorted(cfg_files) if f.startswith(hostname)]

        # Acá los ordeno segun orden para mandar en secuencia
        # Crear diccionario {config_file: order}
        spec_map = { spec['config_file']: spec.get("order", 999) for spec in device.get("config_spec")}

        # Ordenar los archivos del host segun order del YAML
        archivos_host = sorted(
            archivos_host, 
            key= lambda f: spec_map.get(f.split(f"{hostname}_")[-1], 999)
        )

        for archivo in archivos_host:
            print(f"--> Aplicando cfg {archivo} para {hostname}")
            output = configurador.send_config_commands(conexion= conexion, config_file= archivo)

            # Verificar errores
            hay_errores = configurador.check_output_for_errors(output= output)
            if hay_errores:
                print(f"¡¡¡ Ocurrieron errores para {hostname}. Abort the mission !!!")
                break
            else:
                print(f"Configuracion '{archivo}' aplicada exitosamente a '{hostname}'")

        # Guardar la config y si ok, calcular tiempo
        if not hay_errores:
            #configurador.save_running_config(conexion= conexion)
            print(f"Configuración guardada en dispositivo {hostname}")
            hora_fin = datetime.now()
            duracion = hora_fin - hora_inicio
            print(f"Tiempo de configuración para {hostname}: {duracion}")
        
        # Desconectar
        configurador.disconnect_device(conexion= conexion)
        print(f"... adios {hostname} \n")
        
        # Calcular e imñrimir el tiemño total empleado
        final_total = datetime.now()
        duracion_total = final_total - hora_inicio
        print(f"\n ---> Tiempo total para configurar {procesados} dispositivos: {duracion_total} <---")

if __name__ == "__main__":
    main()
