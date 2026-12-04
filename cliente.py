"""Cliente TCP de tecnojob (practicas 7 y 8: programacion de sockets).

consola.py y main.py no llaman directamente a la logica: le piden la consulta al
servidor (servidor.py) a traves de un socket TCP con estas funciones.

Si el servidor no esta en marcha en este ordenador, se arranca automaticamente
en segundo plano, de modo que la aplicacion funciona tambien con un solo comando.
"""
import json
from socket import AF_INET, SOCK_STREAM, socket

import servidor

SERVIDOR = 'localhost'      # se puede cambiar por la IP de otro ordenador
PUERTO = servidor.PUERTO
ESPERA_MAXIMA = 300         # segundos (el scraping y la actualizacion tardan un poco)


def enviarPeticion(peticion, host=None, puerto=PUERTO):
    """Envia una peticion de texto al servidor y devuelve su respuesta (diccionario)."""
    host = host or SERVIDOR
    socket_cliente = socket(AF_INET, SOCK_STREAM)
    socket_cliente.settimeout(ESPERA_MAXIMA)
    try:
        socket_cliente.connect((host, puerto))
    except ConnectionRefusedError:
        socket_cliente.close()
        if host not in ('localhost', '127.0.0.1'):
            raise                      # un servidor remoto no lo podemos arrancar nosotros
        print('[cliente] No hay servidor en marcha: lo arranco en segundo plano.')
        servidor.arrancarEnSegundoPlano(puerto)
        socket_cliente = socket(AF_INET, SOCK_STREAM)
        socket_cliente.settimeout(ESPERA_MAXIMA)
        socket_cliente.connect((host, puerto))

    # Enviamos la peticion terminada en salto de linea (marca el final del mensaje)
    socket_cliente.sendall((peticion + '\n').encode('utf-8'))

    # Recibimos la respuesta por trozos hasta que el servidor cierra la conexion
    recibido = b''
    while True:
        trozo = socket_cliente.recv(4096)
        if not trozo:
            break
        recibido = recibido + trozo
    socket_cliente.close()
    return json.loads(recibido.decode('utf-8'))


def consultar(puesto, ciudad, host=None):
    # El ';' separa los campos de la peticion, asi que lo quitamos del texto del usuario
    puesto = puesto.replace(';', ' ').strip()
    ciudad = ciudad.replace(';', ' ').strip()
    return enviarPeticion(f'CONSULTA;{puesto};{ciudad}', host)


def actualizar(host=None):
    return enviarPeticion('ACTUALIZAR', host)
