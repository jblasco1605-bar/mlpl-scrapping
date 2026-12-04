# Genera los diagramas de la memoria (PNG a 220 ppp) en esta misma carpeta:
#     python3 diagramas/generar_diagramas.py
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

SALIDA = os.path.dirname(os.path.abspath(__file__))

# Colores por capa (relleno, borde)
INTERFAZ = ('#E0E7FF', '#4F46E5')
SOCKET = ('#FFE4E6', '#E11D48')
LOGICA = ('#EDE9FE', '#7C3AED')
LIMPIEZA = ('#DCFCE7', '#15803D')
SCRAPER = ('#FEF3C7', '#B45309')
DATOS = ('#E0F2FE', '#0369A1')
EXTERNO = ('#F3F4F6', '#6B7280')
SALIDA_C = ('#FCE7F3', '#BE185D')
TEXTO = '#1E1B4B'
GRIS = '#4B5563'


def caja(ax, x, y, w, h, titulo, detalle='', colores=EXTERNO, tam=12, mono=True):
    relleno, borde = colores
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.4,rounding_size=1.2',
                                linewidth=1.8, edgecolor=borde, facecolor=relleno))
    if detalle:
        if h >= 10:
            y_titulo, y_detalle = y + h - 2.6, y + (h - 4.2) / 2
        else:
            y_titulo, y_detalle = y + h * 0.68, y + h * 0.30
        ax.text(x + w / 2, y_titulo, titulo, ha='center', va='center', fontsize=tam,
                fontweight='bold', color=TEXTO, family='monospace' if mono else None)
        ax.text(x + w / 2, y_detalle, detalle, ha='center', va='center', fontsize=tam - 3,
                color=GRIS, linespacing=1.35)
    else:
        ax.text(x + w / 2, y + h / 2, titulo, ha='center', va='center', fontsize=tam,
                fontweight='bold', color=TEXTO, family='monospace' if mono else None)


def flecha(ax, x1, y1, x2, y2, texto='', color='#374151', lado='right', tam=9):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='-|>', color=color, lw=1.8,
                                shrinkA=2, shrinkB=2, mutation_scale=16))
    if texto:
        dx = 1.2 if lado == 'right' else -1.2
        ax.text((x1 + x2) / 2 + dx, (y1 + y2) / 2, texto, fontsize=tam, color=color,
                ha='left' if lado == 'right' else 'right', va='center', style='italic')


def lienzo(ancho, alto, titulo):
    fig, ax = plt.subplots(figsize=(ancho, alto))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100 * alto / ancho)
    ax.axis('off')
    fig.patch.set_facecolor('white')
    ax.text(50, 100 * alto / ancho - 2.5, titulo, ha='center', va='center', fontsize=17,
            fontweight='bold', color=TEXTO)
    return fig, ax


# ---------------------------------------------------------------------------
# 1. Arquitectura: clientes, socket TCP, servidor y modulos
# ---------------------------------------------------------------------------
fig, ax = lienzo(14, 13, 'tecnojob · Arquitectura del proyecto')

caja(ax, 38, 80, 24, 6, 'Usuario', 'escribe un puesto y una ciudad', EXTERNO, mono=False)
caja(ax, 8, 67, 30, 8, 'consola.py', 'cliente · terminal\nmenú con input() / print()', INTERFAZ)
caja(ax, 62, 67, 30, 8, 'main.py', 'cliente · página web\nStreamlit (navegador)', INTERFAZ)
flecha(ax, 45, 79.4, 25, 75.6)
flecha(ax, 55, 79.4, 75, 75.6)

caja(ax, 30, 55, 40, 7, 'cliente.py', 'enviarPeticion(): connect · sendall · recv', SOCKET)
flecha(ax, 25, 66.4, 38, 62.6)
flecha(ax, 75, 66.4, 62, 62.6)
caja(ax, 76, 55.5, 20, 6, 'resultado.json', 'lo guarda el cliente', SALIDA_C, tam=11)
flecha(ax, 70.4, 58.5, 75.6, 58.5, color='#BE185D')

# Comunicacion por el socket
flecha(ax, 42, 54.4, 42, 47.6, 'CONSULTA;puesto;ciudad\nACTUALIZAR', color='#E11D48', lado='left')
flecha(ax, 58, 47.6, 58, 54.4, 'respuesta en JSON', color='#E11D48', lado='right')
ax.text(50, 51, 'socket TCP\npuerto 10000', ha='center', va='center', fontsize=9.5,
        fontweight='bold', color='#E11D48', linespacing=1.3)

caja(ax, 28, 40, 44, 7, 'servidor.py',
     'socket · bind · listen · accept · un hilo por cliente', SOCKET)
flecha(ax, 50, 39.4, 50, 35.6, 'procesarPeticion()')

caja(ax, 28, 28, 44, 7, 'consulta.py', 'hacerConsulta() · actualizarCosteVida()', LOGICA)

caja(ax, 1, 13, 28, 10, 'limpieza.py',
     'normalizar_ciudad · normalizar_ccaa\nparecido_puesto · coincidencia_ubicacion\nparsear_salario · salario_neto_mensual',
     LIMPIEZA)
caja(ax, 33, 13, 28, 10, 'scrapers/',
     'ticjob.py → buscarOfertas()\ntecnoempleo.py → scrapear()\n(requests + BeautifulSoup)', SCRAPER)
caja(ax, 70, 13, 28, 10, 'datos/  (CSV)',
     'serpavi_alquiler_*.csv\nine_salario_ccaa.csv · numbeo_ciudades.csv\nticjob.csv · tecnoempleo.csv', DATOS)
flecha(ax, 38, 27.4, 15, 23.6, 'limpia y homogeneiza', lado='left')
flecha(ax, 50, 27.4, 47, 23.6, 'descarga ofertas')
flecha(ax, 62, 27.4, 84, 23.6, 'lee coste de vida', lado='right')
flecha(ax, 61.6, 18, 69.4, 18, color='#0369A1')
ax.text(65.5, 20.6, 'copia de\nrespaldo', fontsize=8.5, color='#0369A1', ha='center', style='italic')

caja(ax, 33, 1, 28, 7, 'ticjob.es · tecnoempleo.com', 'webs de empleo (en cada consulta)', EXTERNO, tam=11, mono=False)
caja(ax, 70, 0.5, 28, 8, 'numbeo_ciudades.py\nine_salarios.py · serpavi_alquiler.py', 'generan los CSV de coste de vida', SCRAPER, tam=9)
flecha(ax, 47, 12.4, 47, 8.6, 'requests.get()')
flecha(ax, 84, 9.1, 84, 12.4, 'guardan')

# consulta.py llama a los scrapers de coste de vida (opcion 2 / boton actualizar)
ax.plot([72.4, 99.7, 99.7], [31.5, 31.5, 4.5], color='#7C3AED', lw=1.6, linestyle='--')
flecha(ax, 99.7, 4.5, 98.8, 4.5, color='#7C3AED')
ax.text(100.6, 18, 'actualizarCosteVida()\n(petición ACTUALIZAR)', fontsize=8.5, color='#7C3AED',
        rotation=90, ha='left', va='center', style='italic')

fig.savefig(os.path.join(SALIDA, 'figura_arquitectura.png'), dpi=220, bbox_inches='tight')
plt.close(fig)


# ---------------------------------------------------------------------------
# 2. Flujo de una consulta
# ---------------------------------------------------------------------------
fig, ax = lienzo(13, 14.8, 'tecnojob · Flujo de una consulta')

pasos = [
    ('1. Petición por el socket', 'el usuario escribe puesto y ciudad (consola.py o main.py)\ncliente.py envía CONSULTA;puesto;ciudad al servidor (TCP)', SOCKET),
    ('2. Localizar la ciudad', 'servidor.py → consulta.hacerConsulta()\nnormalizar_ciudad() → localizar() en SERPAVI', LIMPIEZA),
    ('3. Descargar ofertas', 'buscarEnFuente(): ticjob.buscarOfertas()\ny tecnoempleo.scrapear()', SCRAPER),
    ('4. Limpiar y filtrar', 'prepararOfertas(): ¿es el puesto? (parecido_puesto)\n¿está en la zona? (coincidencia_ubicacion)\n¿publica salario? (parsear_salario) → neto mensual', LIMPIEZA),
    ('5. Cruzar con el coste de vida', 'alquiler SERPAVI / Numbeo · salario medio INE\n→ te queda = neto − alquiler · % del sueldo en alquiler', DATOS),
    ('6. Respuesta por el socket', 'el servidor envía el resultado en JSON (veredicto, ofertas, ranking)\nel cliente lo muestra y lo guarda en resultado.json', SOCKET),
]
x, w = 20, 50
ys = [96, 80, 64, 44, 27, 10]
hs = [11, 11, 11, 13, 11, 11]
for (titulo, detalle, col), y, h in zip(pasos, ys, hs):
    caja(ax, x, y, w, h, titulo, detalle, col, tam=13, mono=False)
for y1, y2, h2 in zip(ys[:-1], ys[1:], hs[1:]):
    flecha(ax, x + w / 2, y1 - 0.6, x + w / 2, y2 + h2 + 0.6)

caja(ax, 76, 97.5, 22, 8, '¿No hay servidor?', 'cliente.py lo arranca\nen segundo plano', EXTERNO, tam=10, mono=False)
flecha(ax, 70.5, 101.5, 75.5, 101.5, color=GRIS)

caja(ax, 76, 81.5, 22, 8, '¿No existe la ciudad?', 'el servidor responde\ncon un mensaje de error', EXTERNO, tam=10, mono=False)
flecha(ax, 70.5, 85.5, 75.5, 85.5, color='#B91C1C')

caja(ax, 76, 70, 22, 5.5, '¿La web responde?', '', SCRAPER, tam=10, mono=False)
flecha(ax, 70.5, 69.5, 75.5, 72.5, color='#B45309')
caja(ax, 76, 57.5, 10.4, 8.5, 'Sí', 'guarda las\nofertas nuevas\nen su CSV', DATOS, tam=10, mono=False)
caja(ax, 87.6, 57.5, 10.4, 8.5, 'No / error', 'usa el último\nCSV y avisa\n(try/except)', DATOS, tam=10, mono=False)
flecha(ax, 81.2, 69.4, 81.2, 66.6, color='#B45309')
flecha(ax, 92.8, 69.4, 92.8, 66.6, color='#B45309')

caja(ax, 76, 45.5, 22, 7, 'Sin salario numérico', 'la oferta se descarta', EXTERNO, tam=10, mono=False)
flecha(ax, 70.5, 49, 75.5, 49, color='#B91C1C')

caja(ax, 76, 28, 22, 9, 'Sin ofertas con salario', 'se usa el salario medio\ndel INE de la comunidad', EXTERNO, tam=10, mono=False)
flecha(ax, 75.5, 32.5, 70.5, 32.5, color=GRIS)

caja(ax, 1, 27, 16, 11, 'Veredicto', '≤ 30 %: compensa\n30–45 %: justo\n> 45 %: no compensa', SALIDA_C, tam=11, mono=False)
flecha(ax, 19.5, 32.5, 17.5, 32.5, color='#BE185D')

fig.savefig(os.path.join(SALIDA, 'figura_flujo_consulta.png'), dpi=220, bbox_inches='tight')
plt.close(fig)
print('diagramas generados en', SALIDA)
