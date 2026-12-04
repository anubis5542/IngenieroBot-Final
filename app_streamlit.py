import uuid
import requests
import pandas as pd
import streamlit as st
from PIL import Image

st.set_page_config(
    page_title="IngenieroBot | Copiloto Multimodal",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())[:8]

if "mensajes" not in st.session_state:
    st.session_state.mensajes = [
        {
            "rol": "assistant",
            "contenido": (
                "👋 Bienvenido a **IngenieroBot**. Escribe tu consulta técnica sobre "
                "procedimientos de PLC, LG4, Particle Test, TestStand o LabVIEW, y adjunta "
                "opcionalmente una captura de pantalla HMI para diagnóstico visual."
            ),
            "meta": None
        }
    ]

# Lee credenciales desde Streamlit Cloud Secrets si están configuradas
try:
    default_url = st.secrets["API_URL"]
except Exception:
    default_url = ""

try:
    default_key = st.secrets["API_KEY"]
except Exception:
    default_key = ""

# ==============================================================================
# BARRA LATERAL: CONEXIÓN Y MONITOREO DEL BACKEND (COLAB + CLOUDFLARE)
# ==============================================================================
with st.sidebar:
    st.title("⚙️ Configuración Backend")
    st.caption(f"Sesión: `{st.session_state.session_id}`")

    api_url = st.text_input(
        "URL Pública Backend (Cloudflare Tunnel):",
        value=default_url,
        placeholder="https://xxxx.trycloudflare.com",
        help="Pega aquí la URL generada en la Sección 10 de Google Colab."
    ).rstrip("/")

    api_key = st.text_input(
        "X-API-Key:",
        value=default_key,
        type="password",
        help="Pega aquí el token generado en la Sección 8 de Google Colab."
    ).strip()

    st.divider()
    st.subheader("📡 Monitoreo del Servidor")

    if st.button("Verificar /health y /metrics", use_container_width=True):
        if not api_url:
            st.warning("Ingresa primero la URL pública del backend.")
        else:
            headers = {"X-API-Key": api_key} if api_key else {}
            try:
                r_health = requests.get(f"{api_url}/health", timeout=10)
                if r_health.status_code == 200:
                    h = r_health.json()
                    st.success(f"Backend activo ({h.get('status', 'ok').upper()})")
                    c1, c2 = st.columns(2)
                    c1.metric("Docs Drive", h.get("documents_loaded", 0))
                    c2.metric("Fragmentos", h.get("chunks_indexed", 0))
                    st.caption(f"**NLP:** `{h.get('nlp_status')}` | **Visión:** `{h.get('vision_status')}`")

                    if api_key:
                        r_metrics = requests.get(f"{api_url}/metrics", headers=headers, timeout=10)
                        if r_metrics.status_code == 200:
                            st.info("🔑 Autenticación `X-API-Key` verificada.")
                        elif r_metrics.status_code == 401:
                            st.error("🚫 `X-API-Key` inválida.")
                else:
                    st.error(f"Error HTTP {r_health.status_code} en `/health`.")
            except requests.exceptions.RequestException as e:
                st.error(f"No se pudo conectar con el servidor: {e}")

    st.divider()
    if st.button("Limpiar Conversación", use_container_width=True):
        st.session_state.mensajes = st.session_state.mensajes[:1]
        st.session_state.session_id = str(uuid.uuid4())[:8]
        st.rerun()

# ==============================================================================
# INTERFAZ PRINCIPAL MULTIMODAL
# ==============================================================================
st.header("🤖 IngenieroBot — Asistente Técnico Multimodal")
st.caption("Arquitectura Híbrida: NLP (LinearSVC) + Visión (ResNet50) + Recuperación Documental (TF-IDF Drive)")

with st.expander("📷 Adjuntar Imagen de Pantalla HMI (Opcional — activa análisis multimodal /agent)", expanded=False):
    col_u1, col_u2 = st.columns([1, 2])
    with col_u1:
        archivo_imagen = st.file_uploader(
            "Selecciona imagen (PNG, JPG, JPEG)",
            type=["png", "jpg", "jpeg"],
            key="hmi_uploader"
        )
    with col_u2:
        if archivo_imagen is not None:
            st.image(Image.open(archivo_imagen), caption=archivo_imagen.name, width=220)
        else:
            st.info("Sin imagen: consulta textual (`/chat`). Con imagen: consulta multimodal (`/agent`).")

st.divider()

for msg in st.session_state.mensajes:
    with st.chat_message(msg["rol"]):
        st.markdown(msg["contenido"])
        if msg.get("meta"):
            meta = msg["meta"]
            plan = meta.get("plan", {})
            nlp_info = plan.get("nlp", {})
            vision_info = meta.get("vision")
            docs = meta.get("documentos", [])

            with st.expander("🔍 Ver Plan del Agente, Métricas y Fuentes Documentales"):
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Intención NLP", nlp_info.get("intencion", "N/A"))
                m2.metric(
                    "Decision Score",
                    f"{nlp_info['decision_score']:.3f}" if nlp_info.get("decision_score") is not None else "N/A"
                )
                m3.metric(
                    "Estado Visual",
                    vision_info.get("clase", "Sin imagen") if isinstance(vision_info, dict) and vision_info.get("clase") else "Sin imagen",
                    f"{vision_info['confianza']*100:.1f}%" if isinstance(vision_info, dict) and vision_info.get("confianza") is not None else None
                )
                m4.metric("Latencia", f"{meta.get('latencia_ms', 0)} ms")

                if isinstance(vision_info, dict) and vision_info.get("probabilidades"):
                    st.markdown("**Probabilidades por clase HMI (ResNet50):**")
                    df_vis = pd.DataFrame({
                        "Clase": list(vision_info["probabilidades"].keys()),
                        "Probabilidad (%)": [round(v * 100, 2) for v in vision_info["probabilidades"].values()]
                    }).set_index("Clase")
                    st.bar_chart(df_vis, height=160)

                st.markdown("**Plan de ejecución del Agente Híbrido:**")
                st.json(plan)

                if docs:
                    st.markdown("**Fragmentos recuperados de Google Drive:**")
                    st.dataframe(pd.DataFrame(docs), use_container_width=True, hide_index=True)

prompt_usuario = st.chat_input("Escribe tu consulta técnica aquí...")

if prompt_usuario or (archivo_imagen is not None and st.button("Analizar solo imagen HMI adjunta")):
    texto_enviar = (prompt_usuario or "").strip()

    if not api_url or not api_key:
        st.error("⚠️ Configura primero la **URL Pública** y la **X-API-Key** en la barra lateral.")
    else:
        etiqueta_usuario = texto_enviar if texto_enviar else "*(Análisis visual de imagen HMI sin texto)*"
        if archivo_imagen is not None:
            etiqueta_usuario += f"\n\n📎 **Imagen adjunta:** `{archivo_imagen.name}`"

        st.session_state.mensajes.append({"rol": "user", "contenido": etiqueta_usuario, "meta": None})
        with st.chat_message("user"):
            st.markdown(etiqueta_usuario)

        with st.chat_message("assistant"):
            with st.spinner("Consultando Agente Híbrido en Colab..."):
                headers = {"X-API-Key": api_key}
                try:
                    if archivo_imagen is not None:
                        archivo_imagen.seek(0)
                        files = {"image": (archivo_imagen.name, archivo_imagen.read(), archivo_imagen.type)}
                        resp = requests.post(
                            f"{api_url}/agent",
                            headers=headers,
                            data={"text": texto_enviar},
                            files=files,
                            timeout=30
                        )
                    else:
                        resp = requests.post(
                            f"{api_url}/chat",
                            headers=headers,
                            json={"text": texto_enviar},
                            timeout=25
                        )

                    if resp.status_code == 200:
                        resultado = resp.json()
                        respuesta_texto = resultado.get("respuesta", "Sin respuesta generada.")
                        st.markdown(respuesta_texto)
                        st.session_state.mensajes.append({
                            "rol": "assistant",
                            "contenido": respuesta_texto,
                            "meta": resultado
                        })
                        st.rerun()
                    elif resp.status_code == 401:
                        st.error("🚫 Error 401: La `X-API-Key` es incorrecta o expiró.")
                    else:
                        st.error(f"⚠️ Error HTTP {resp.status_code}: {resp.text}")

                except requests.exceptions.Timeout:
                    st.error("⏱️ Tiempo de espera agotado. Verifica que Colab siga activo.")
                except requests.exceptions.RequestException as e:
                    st.error(f"❌ Error de conexión con el túnel de Cloudflare: {e}")