
import json, os, sys
from pathlib import Path
from modules.generate_ass_v15 import generate_ass_file
from modules.tts_elevenlabs import synth_elevenlabs

def audio_duration_sec(wav_path: str) -> float:
    import wave
    with wave.open(wav_path, 'rb') as w:
        return w.getnframes()/float(w.getframerate())

def main(mode="test2"):
    root = Path(".")
    data = json.loads((root/"data/scenes.json").read_text(encoding="utf-8"))

    # TTS (pulável)
    wav = root/"data/voice.wav"
    if not wav.exists():
        text_join = " ".join(sc["text"] for sc in data["scenes"])
        api_key = os.environ.get("ELEVEN_API_KEY")
        voice_id = os.environ.get("ELEVEN_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
        if api_key:
            print(">> TTS (ElevenLabs)...")
            synth_elevenlabs(text_join, voice_id, api_key, str(wav))
        else:
            print("[AVISO] Sem ELEVEN_API_KEY; crie data/voice.wav manualmente (mono, 16kHz).")

    if not wav.exists():
        print("[ERRO] 'data/voice.wav' não encontrado."); sys.exit(1)

    scenes = data["scenes"] if mode=="full" else data["scenes"][:2]
    styles = json.loads(Path("styles/style_packs.json").read_text(encoding="utf-8"))["classico"]
    dur = audio_duration_sec(str(wav))
    cfg = {"styles":styles, "scenes":scenes, "audio_duration":dur}
    Path("output").mkdir(parents=True, exist_ok=True)
    out_ass = "output/subs.ass"
    generate_ass_file(cfg, out_ass, video_w=1920, video_h=1080)
    print("ASS:", out_ass)

    # Render demo
    from modules.renderer import run_ffmpeg_long
    sc0 = scenes[0]
    side_text = sc0.get("side","left")
    side_img = "right" if side_text=="left" else "left"
    mask = "assets/masks/mask_right_672x864.png" if side_img=="right" else "assets/masks/mask_left_672x864.png"
    img = sc0.get("image","media/scene1.png")
    run_ffmpeg_long("assets/book_frame_16x9.png", img, mask, str(wav), out_ass, "output/scene_demo.mp4", side=side_img, fps=30)
    print("Vídeo OK:", "output/scene_demo.mp4")

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv)>1 else "test2"
    main(mode)
