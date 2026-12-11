import socket

with open("prueba.txt", "rb") as archivo:
    with socket.create_connection(("192.168.77.1", 9000), timeout=60) as conexion:
        conexion.sendall(archivo.read())
print("Envío terminado.")
