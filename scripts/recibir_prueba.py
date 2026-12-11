import socket

with open("prueba_recibida.txt", "xb") as archivo:
    with socket.create_server(("192.168.77.1", 9000)) as servidor:
        print("Esperando el archivo de Kali 1...", flush=True)
        conexion, origen = servidor.accept()
        with conexion:
            while True:
                datos = conexion.recv(4096)
                if not datos:
                    break
                archivo.write(datos)
    print("Recepción terminada.")
