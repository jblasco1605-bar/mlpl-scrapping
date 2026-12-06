"""tecnojob: ¿compensa trabajar de X en la ciudad Y? (pagina web)

Es otro cliente del servidor de sockets (servidor.py), igual que consola.py, pero
con una pagina web hecha con Streamlit. Las consultas se envian al servidor por
un socket TCP con cliente.py y la respuesta llega en JSON.

Se puede arrancar de dos formas:
    - python3 main.py (o el boton Play): el propio fichero lanza Streamlit.
    - streamlit run main.py
Si el servidor no esta en marcha, cliente.py lo arranca en segundo plano.
Para usar el proyecto solo en la terminal, sin pagina web: python3 consola.py
"""
import json
import os
import sys

import pandas as pd
import streamlit as st

import cliente
import limpieza
from consulta import CARPETA, euros

# ---------------------------------------------------------------------------
# Arranque con el boton Play (python main.py)
# ---------------------------------------------------------------------------
# Streamlit necesita su propio servidor web. Si ejecutamos el fichero con Python
# "normal", lo relanzamos con "streamlit run" (que abre el navegador).
if __name__ == '__main__':
    from streamlit import runtime
    if not runtime.exists():
        import subprocess
        subprocess.run([sys.executable, '-m', 'streamlit', 'run', __file__])
        sys.exit()


# ---------------------------------------------------------------------------
# Pagina web
# ---------------------------------------------------------------------------
LOGO = os.path.join(CARPETA, 'logo', 'logo_tecnojob.png')
ICONO = os.path.join(CARPETA, 'logo', 'icono_tecnojob.png')

st.set_page_config(page_title='tecnojob', page_icon=ICONO, layout='wide')
st.image(LOGO, width=340)
st.write('¿Compensa trabajar aquí? Busca ofertas en **Ticjob** y **Tecnoempleo** y compara el '
         'sueldo neto con el alquiler de la ciudad (**SERPAVI**, **Numbeo** e **INE**).')

col1, col2 = st.columns(2)
puesto = col1.text_input('Puesto de trabajo', placeholder='Programador Python, Data Scientist...')
ciudad_escrita = col2.text_input('Ciudad española', placeholder='Madrid, Valencia, Sevilla...')
buscar = st.button('🔎 Buscar', type='primary')

with st.expander('Actualizar los datos de coste de vida (SERPAVI, INE y Numbeo)'):
    st.caption('Pide al servidor que vuelva a ejecutar sus scrapers. Numbeo tarda alrededor '
               'de un minuto.')
    if st.button('Actualizar ahora'):
        with st.spinner('Actualizando...'):
            try:
                respuesta = cliente.actualizar()
            except OSError as e:
                respuesta = {'error': f'No se ha podido comunicar con el servidor ({e}).'}
            if respuesta.get('error'):
                st.error(respuesta['error'])
            else:
                for mensaje in respuesta.get('mensajes', []):
                    st.write(mensaje)

if buscar and (puesto.strip() == '' or ciudad_escrita.strip() == ''):
    st.error('Escribe un puesto y una ciudad.')

elif buscar:
    with st.spinner('Enviando la consulta al servidor y descargando ofertas...'):
        try:
            r = cliente.consultar(puesto, ciudad_escrita)
        except OSError as e:
            r = {'error': f'No se ha podido comunicar con el servidor ({e}).'}

    if r['error']:
        st.error(r['error'])
    else:
        for aviso in r['avisos']:
            st.warning(aviso)

        # --- Resumen ---
        st.header(f'{r["puesto"]} en {r["ciudad"]}')
        st.caption(f'Provincia de {r["provincia"]} · {r["comunidad"]} · '
                   f'retención aplicada: {limpieza.RETENCION:.0%}')
        m1, m2, m3, m4 = st.columns(4)
        m1.metric('Ofertas con salario', len(r['ofertas']))
        m2.metric('Neto / mes', euros(r['neto_mensual']))
        m3.metric('Alquiler / mes', euros(r['alquiler_mensual']))
        m4.metric('Te queda / mes', euros(r['te_queda']))
        st.caption(f'Neto: {r["origen_neto"]} · Alquiler: mediana SERPAVI {r["anio_alquiler"]}')
        if r['veredicto'] == 'compensa':
            st.success('✅ ' + r['texto_veredicto'])
        elif r['veredicto'] == 'justo':
            st.warning('⚖️ ' + r['texto_veredicto'])
        elif r['veredicto']:
            st.error('❌ ' + r['texto_veredicto'])

        # --- Ofertas ---
        st.subheader('Ofertas')
        ofertas = pd.DataFrame(r['ofertas'])
        if len(ofertas) == 0:
            st.info('No hay ofertas de este puesto con salario publicado en la zona. '
                    'Se usa el salario medio del INE como referencia.')
        else:
            grafico = pd.DataFrame({
                'Oferta': [f'{i + 1:02d}. {p[:50]}' for i, p in enumerate(ofertas['Puesto'])],
                'Neto mensual': ofertas['Neto mensual']})
            st.bar_chart(grafico, x='Oferta', y='Neto mensual', horizontal=True)
            st.dataframe(ofertas, hide_index=True,
                         column_config={'Enlace': st.column_config.LinkColumn('Enlace')})
        st.caption(f'{r["sin_salario"]} ofertas del puesto descartadas por no publicar salario.')

        # --- Coste de vida ---
        st.subheader('Coste de vida')
        c1, c2, c3 = st.columns(3)
        c1.markdown(f'**SERPAVI (oficial)**  \nAlquiler mediano de un piso: '
                    f'{euros(r["alquiler_mensual"])}/mes ({r["anio_alquiler"]})')
        if r['numbeo']:
            c2.markdown(f'**Numbeo**  \n1 hab. centro: {euros(r["numbeo"]["centro"])}/mes  \n'
                        f'1 hab. afueras: {euros(r["numbeo"]["afueras"])}/mes')
        else:
            c2.markdown('**Numbeo**  \nSin datos de esta ciudad.')
        if r['salario_bruto_ine']:
            c3.markdown(f'**INE (oficial)**  \nSalario medio en {r["comunidad"]}: '
                        f'{euros(r["salario_bruto_ine"])} brutos/año')

        st.subheader('Evolución del alquiler (SERPAVI)')
        st.line_chart(pd.DataFrame(r['evolucion_alquiler']), x='Año', y='Alquiler (€/mes)')

        st.subheader('¿En qué ciudad compensa más?')
        st.caption('Salario medio del INE de cada comunidad (neto) menos el alquiler de SERPAVI.')
        ranking = pd.DataFrame(r['ranking_ciudades'])
        st.bar_chart(ranking, x='Ciudad', y='Te queda', horizontal=True)
        st.dataframe(ranking, hide_index=True)

        # --- La respuesta del servidor, tal cual, en JSON ---
        st.download_button('⬇️ Descargar el resultado en JSON',
                           json.dumps(r, indent=4, ensure_ascii=False),
                           file_name='resultado.json', mime='application/json')
