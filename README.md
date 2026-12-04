# IngenieroBot — Asistente Inteligente Multimodal para Ingeniería de Pruebas

Sistema web inteligente de soporte técnico industrial que integra **Procesamiento de Lenguaje Natural (LinearSVC)**, **Visión por Computadora (ResNet50)**, **Recuperación Documental (TF-IDF sobre Google Drive)** y un **Agente Inteligente Híbrido (Reactivo + Deliberativo)**[cite: 24].

## Estructura del Repositorio

- `app_streamlit.py`: Interfaz web desarrollada en Streamlit y desplegada en Streamlit Community Cloud.
- `IngenieroBot_Backend.ipynb`: Notebook de Google Colab con la extracción documental de Google Drive, inferencia NLP/Visión, Agente Híbrido, API REST Flask y exposición mediante Cloudflare Tunnel[cite: 24, 25].
- `requirements.txt`: Dependencias del frontend en Streamlit Cloud.
- `tests/test_api.py`: Suite de pruebas funcionales sobre los endpoints `/health`, `/chat` y `/agent`.

## Instrucciones de Ejecución

1. **Iniciar Backend (Google Colab):**
   - Ejecutar `IngenieroBot_Backend.ipynb` desde la Sección 0 hasta la Sección 10[cite: 24].
   - Copiar la `API_KEY` generada en la Sección 8 y la `URL pública temporal` (`https://*.trycloudflare.com`) de la Sección 10[cite: 24].
2. **Conectar Frontend (Streamlit Community Cloud):**
   - Abrir la URL pública de Streamlit Cloud e ingresar la `URL Pública` y la `X-API-Key` en la barra lateral (o configurarlas en *App Settings -> Secrets*).

## Consideraciones Éticas y de Seguridad
IngenieroBot ofrece orientación documental de apoyo. No confirma fallas físicas ni ejecuta acciones sobre maquinaria; todo procedimiento debe verificarse con personal autorizado[cite: 24].