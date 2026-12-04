"""Servidor TCP de tecnojob (practicas 7 y 8: programacion de sockets).

Ejecutar en una terminal desde la carpeta del proyecto:
    python3 servidor.py

Queda a la espera de conexiones en el puerto 10000. Cada cliente (consola.py o
main.py) abre una conexion, envia UNA peticion de texto terminada en salto de
linea y recibe la respuesta en JSON. El servidor cierra la conexion al terminar
de enviar, y asi el cliente sabe que ya tiene la respuesta completa.

Peticiones (campos separados por ';', como ENVIAR;destino;mensaje en la practica 8):
    CONSULTA;puesto;ciudad   -> ejecuta consulta.hacerConsulta() y devuelve el resultado
    ACTUALIZAR               -> vuelve a descargar el coste de vida (SERPAVI, INE, Numbeo)

Se puede probar a mano, igual que en la practica 8, con:
    nc localhost 10000        (o telnet localhost 10000)
    CONSULTA;Programador Python;Madrid
"""
import json
import threading
import time
from socket import AF_INET, SO_REUSEADDR, SOCK_STREAM, SOL_SOCKET, socket

import consulta

PUERTO = 10000
TAM_BUFFER = 4096

_arrancado = False   # para no arrancar dos veces el servidor en segundo plano


def recibirPeticion(socket_conexion):
    """Lee del socket hasta el salto de linea que marca el final de la peticion."""
    recibido = b''
    while not recibido.endswith(b'\n'):
        trozo = socket_conexion.recv(TAM_BUFFER)
        if not trozo:          # el cliente cerro sin terminar la linea
            break
        recibido = recibido + trozo
    return recibido.decode('utf-8').rstrip('\r\n')


def procesarPeticion(peticion):
    """Interpreta la peticion y devuelve un diccionario con la respuesta."""
    campos = peticion.split(';')
    orden = campos[0].strip().upper()

    if orden == 'CONSULTA' and len(campos) == 3:
        puesto, ciudad = campos[1].strip(), campos[2].strip()
        if puesto == '' or ciudad == '':
            return {'error': 'La consulta necesita un puesto y una ciudad.'}
        resultado = consulta.hacerConsulta(puesto, ciudad)
        return consulta.resultadoJson(resultado)

    if orden == 'ACTUALIZAR':
        return {'error': None, 'mensajes': consulta.actualizarCosteVida()}

    return {'error': 'Petición no válida. Usa CONSULTA;puesto;ciudad o ACTUALIZAR.'}


def atenderCliente(socket_conexion, direccion):
    """Atiende una conexion: recibe la peticion, la procesa y envia la respuesta en JSON."""
    try:
        peticion = recibirPeticion(socket_conexion)
        if peticion == '':      # conexion sin peticion (p. ej. comprobar si el servidor escucha)
            return
        print(f'[servidor] Petición de {direccion[0]}:{direccion[1]} -> {peticion}')
        try:
            respuesta = procesarPeticion(peticion)
        except Exception as e:               # un error de la consulta no tumba el servidor
            respuesta = {'error': f'Error en el servidor: {e}'}
        datos = json.dumps(respuesta, ensure_ascii=False, default=float)
        socket_conexion.sendall(datos.encode('utf-8'))
        print(f'[servidor] Respuesta enviada ({len(datos)} caracteres)')
    finally:
        socket_conexion.close()


def servir(puerto=PUERTO):
    """Bucle principal del servidor TCP (como en la practica 8)."""
    socket_servidor = socket(AF_INET, SOCK_STREAM)
    socket_servidor.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)   # reutilizar el puerto al reiniciar
    socket_servidor.bind(('', puerto))
    socket_servidor.listen()
    print(f'[servidor] tecnojob escuchando en el puerto {puerto}...')
    while True:
        (socket_conexion, direccion) = socket_servidor.accept()
        # Cada cliente se atiende en su propio hilo, para que una consulta larga
        # (el scraping tarda unos segundos) no bloquee a los demas clientes
        hilo = threading.Thread(target=atenderCliente, args=(socket_conexion, direccion),
                                daemon=True)
        hilo.start()


def arrancarEnSegundoPlano(puerto=PUERTO):
    """Arranca el servidor en un hilo del mismo programa (lo usa cliente.py si no hay servidor)."""
    global _arrancado
    if not _arrancado:
        _arrancado = True
        threading.Thread(target=servir, args=(puerto,), daemon=True).start()
    # Esperamos hasta que el puerto acepte conexiones (como mucho 10 segundos)
    for _ in range(100):
        prueba = socket(AF_INET, SOCK_STREAM)
        try:
            prueba.connect(('localhost', puerto))
            return
        except OSError:
            time.sleep(0.1)
        finally:
            prueba.close()


if __name__ == '__main__':
    servir()
