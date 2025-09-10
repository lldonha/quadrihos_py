
import subprocess, sys
from pathlib import Path

def run_ffmpeg_long(bg_path, image_path, mask_path, audio_path, ass_path, out_path, side="right", fps=30):
    import wave
    with wave.open(audio_path, 'rb') as w:
        nframes = w.getnframes(); rate = w.getframerate()
        dur = nframes/float(rate)

    overlay_pos = "x=1180:y=108" if side=="right" else "x=68:y=108"
    ass_escaped = ass_path.replace("\\","/")
    filter_complex = (
        f"[1]format=rgba[fg];"
        f"[2]alphaextract[a];"
        f"[fg][a]alphamerge[fgm];"
        f"[0][fgm]overlay={overlay_pos}:format=auto:shortest=1[v];"
        f"[v]subtitles='{ass_escaped}'[vout]"
    )
    cmd = [
        "ffmpeg","-y",
        "-loop","1","-i", bg_path,
        "-i", image_path,
        "-i", mask_path,
        "-i", audio_path,
        "-filter_complex", filter_complex,
        "-map","[vout]","-map","3:a",
        "-c:v","libx264","-pix_fmt","yuv420p","-r", str(fps),
        "-t", f"{dur:.2f}",
        out_path
    ]
    print("FFmpeg:", " ".join(cmd))
    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    Path("output").mkdir(exist_ok=True, parents=True)
    run_ffmpeg_long("assets/book_frame_16x9.png","media/scene1.png","assets/masks/mask_right_672x864.png","data/voice.wav","output/subs.ass","output/scene_demo.mp4","right",30)
    print("Vídeo gerado em output/scene_demo.mp4")
