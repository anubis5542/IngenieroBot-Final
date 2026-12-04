import io
import os
import requests
from PIL import Image

API_URL = os.getenv("API_URL", "https://TU-URL-DE-CLOUDFLARE.trycloudflare.com").rstrip("/")
API_KEY = os.getenv("API_KEY", "TU-API-KEY-DE-COLAB")
HEADERS = {"X-API-Key": API_KEY}

def _imagen_prueba():
    img = Image.new("RGB", (224, 224), color=(200, 30, 30))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

def ejecutar_pruebas():
    print(f"Iniciando pruebas funcionales contra: {API_URL}\n" + "=" * 60)

    r1 = requests.get(f"{API_URL}/health")
    assert r1.status_code == 200
    print(f"1. [OK] GET /health -> {r1.json()}")

    r2 = requests.post(f"{API_URL}/chat", json={"text": "Hola"})
    assert r2.status_code == 401
    print(f"2. [OK] Seguridad 401 sin clave -> {r2.json()['mensaje']}")

    r3 = requests.post(f"{API_URL}/chat", headers=HEADERS, json={"text": "Hola"})
    assert r3.status_code == 200 and r3.json()["plan"]["respuesta_directa"] is True
    print(f"3. [OK] Capa Reactiva (Saludo) -> Latencia: {r3.json()['latencia_ms']} ms")

    r4 = requests.post(f"{API_URL}/chat", headers=HEADERS, json={"text": "Procedimiento de setup del PLC"})
    assert r4.status_code == 200 and len(r4.json()["documentos"]) > 0
    print(f"4. [OK] Capa Deliberativa NLP -> Intención: {r4.json()['plan']['nlp']['intencion']} | Docs: {len(r4.json()['documentos'])}")

    r5 = requests.post(
        f"{API_URL}/agent",
        headers=HEADERS,
        data={"text": "Revisar estado de pantalla"},
        files={"image": ("test_hmi.png", _imagen_prueba(), "image/png")}
    )
    assert r5.status_code == 200 and r5.json()["vision"] is not None
    print(f"5. [OK] Flujo Multimodal (/agent) -> Clase: {r5.json()['vision']['clase']} ({r5.json()['vision']['confianza']:.2%})")

    r6 = requests.post(f"{API_URL}/chat", headers=HEADERS, json={"text": ""})
    assert r6.status_code == 400
    print(f"6. [OK] Manejo de Error HTTP 400 -> {r6.json()['error']}")

    print("=" * 60 + "\nTodas las pruebas pasaron correctamente.")

if __name__ == "__main__":
    ejecutar_pruebas()