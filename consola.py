"""tecnojob en la terminal: cliente del servidor de sockets (sin pagina web).

Ejecutar desde la carpeta del proyecto (o con el boton Play de VS Code / Spyder):
    python3 consola.py                 # servidor en este ordenador
    python3 consola.py 192.168.1.20    # servidor en otro ordenador (su IP)

Lo ideal es arrancar antes el servidor en otra terminal (python3 servidor.py);
si no esta en marcha en este ordenador, cliente.py lo arranca en segundo plano.

Menu con tres opciones:
    1. Consultar: envia CONSULTA;puesto;ciudad al servidor, muestra todo el
       resultado en la terminal y lo guarda en resultado.json.
    2. Actualizar los datos de coste de vida (envia ACTUALIZAR al servidor).
    3. Salir.
"""
import json
import os
import sys

import pandas as pd

import cliente
import limpieza
from consulta import CARPETA, euros

# Para que las tablas de pandas se vean enteras en la terminal
pd.set_option('display.width', 200)
pd.set_option('display.max_columns', 20)
pd.set_option('display.max_colwidth', 45)

# IP del servidor: la que se pase al ejecutar o, si no, este mismo ordenador
HOST = sys.argv[1] if len(sys.argv) > 1 else 'localhost'


def titulo(texto):
    print()
    print(texto.upper())
    print('-' * len(texto))


def mostrarResultado(r):
    """Muestra en la terminal la respuesta JSON que ha enviado el servidor."""
    titulo(f'{r["puesto"]} en {r["ciudad"]}')
    print(f'Provincia de {r["provincia"]} · {r["comunidad"]} · '
          f'retención aplicada: {limpieza.RETENCION:.0%}')
    for aviso in r['avisos']:
        print('AVISO:', aviso)

    titulo('Resumen')
    print('Ofertas con salario:', len(r['ofertas']))
    print('Neto / mes:         ', euros(r['neto_mensual']), f'({r["origen_neto"]})')
    print('Alquiler / mes:     ', euros(r['alquiler_mensual']),
          f'(mediana SERPAVI {r["anio_alquiler"]})')
    print('Te queda / mes:     ', euros(r['te_queda']))
    if r['texto_veredicto']:
        print('>>>', r['texto_veredicto'])

    titulo('Ofertas')
    ofertas = pd.DataFrame(r['ofertas'])
    if len(ofertas) == 0:
        print('No hay ofertas de este puesto con salario publicado en la zona.')
        print('Se usa el salario medio del INE como referencia.')
    else:
        print(ofertas[['Fuente', 'Puesto', 'Empresa', 'Coincide en', 'Bruto anual',
                       'Neto mensual']].to_string(index=False))
        print('\nEnlaces:')
        for i, enlace in enumerate(ofertas['Enlace']):
            print(f'  {i + 1}. {enlace}')
    print(f'\n{r["sin_salario"]} ofertas del puesto descartadas por no publicar salario.')

    titulo('Coste de vida')
    print('SERPAVI (oficial): alquiler mediano de un piso', euros(r['alquiler_mensual']),
          f'({r["anio_alquiler"]})')
    if r['numbeo']:
        print('Numbeo: 1 hab. centro', euros(r['numbeo']['centro']),
              '· 1 hab. afueras', euros(r['numbeo']['afueras']))
    else:
        print('Numbeo: sin datos de esta ciudad.')
    if r['salario_bruto_ine']:
        print(f'INE (oficial): salario medio en {r["comunidad"]}',
              euros(r['salario_bruto_ine']), 'brutos/año')

    titulo('Evolución del alquiler (SERPAVI)')
    print(pd.DataFrame(r['evolucion_alquiler']).to_string(index=False))

    titulo('¿En qué ciudad compensa más? (neto INE - alquiler SERPAVI)')
    print(pd.DataFrame(r['ranking_ciudades']).to_string(index=False))


def opcionConsultar():
    # Opcion 1: consulta de un puesto en una ciudad
    puesto = input('\nPuesto de trabajo (ej. Programador Python): ').strip()
    ciudad = input('Ciudad española (ej. Valencia): ').strip()
    if puesto == '' or ciudad == '':
        print('Escribe un puesto y una ciudad.')
        return

    print(f'Enviando la consulta al servidor ({HOST}:{cliente.PUERTO})...')
    respuesta = cliente.consultar(puesto, ciudad, HOST)
    if respuesta['error']:
        print(respuesta['error'])
        return
    mostrarResultado(respuesta)
    # Guardamos la respuesta del servidor en JSON (como en la practica de APIs REST)
    ruta = os.path.join(CARPETA, 'resultado.json')
    with open(ruta, 'w', encoding='utf-8') as f:
        f.write(json.dumps(respuesta, indent=4, ensure_ascii=False))
    print('\nResultado guardado en', ruta)


def opcionActualizar():
    # Opcion 2: el servidor vuelve a descargar el coste de vida (SERPAVI, INE y Numbeo)
    print(f'\nPidiendo al servidor ({HOST}:{cliente.PUERTO}) que actualice el coste de vida...')
    respuesta = cliente.actualizar(HOST)
    for mensaje in respuesta.get('mensajes', [respuesta.get('error')]):
        print('  ', mensaje)


# ---------------------------------------------------------------------------
# Programa principal: menu
# ---------------------------------------------------------------------------
if __name__ == '__main__':
    print('=' * 46)
    print('  tecnojob · ofertas IT y coste de vida')
    print('  ¿Compensa trabajar aquí?')
    print('=' * 46)
    opcion = ''
    while opcion != '3':
        print('\n1. Consultar un puesto en una ciudad')
        print('2. Actualizar los datos de coste de vida (SERPAVI, INE y Numbeo)')
        print('3. Salir')
        opcion = input('Elige una opción (1, 2 o 3): ').strip()
        try:
            if opcion == '1':
                opcionConsultar()
            elif opcion == '2':
                opcionActualizar()
            elif opcion != '3':
                print('Opción no válida.')
        except OSError as e:                 # servidor apagado, IP incorrecta, tiempo agotado...
            print(f'No se ha podido comunicar con el servidor ({e}).')
    print('¡Hasta luego!')
