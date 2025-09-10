
import os, pathlib, requests, sys

API_BASE = "https://api.elevenlabs.io/v1"

def synth_elevenlabs(text: str, voice_id: str, api_key: str, out_wav: str, model_id: str="eleven_multilingual_v2"):
    headers = {"xi-api-key": api_key, "accept":"audio/wav", "Content-Type":"application/json"}
    payload = {
        "text": text,
        "model_id": model_id,
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.3, "use_speaker_boost": True}
    }
    url = f"{API_BASE}/text-to-speech/{voice_id}"
    r = requests.post(url, headers=headers, json=payload, timeout=120)
    r.raise_for_status()
    pathlib.Path(out_wav).parent.mkdir(parents=True, exist_ok=True)
    with open(out_wav, "wb") as f:
        f.write(r.content)
    return out_wav

if __name__ == "__main__":
    text = "Teste de voz ElevenLabs para o pipeline Caminhinho."
    voice_id = os.environ.get("ELEVEN_VOICE_ID","21m00Tcm4TlvDq8ikWAM")
    api_key = os.environ.get("ELEVEN_API_KEY")
    if not api_key:
        print("Defina ELEVEN_API_KEY no ambiente.", file=sys.stderr); sys.exit(1)
    out = "data/voice.wav"
    synth_elevenlabs(text, voice_id, api_key, out)
    print("WAV salvo em:", out)
