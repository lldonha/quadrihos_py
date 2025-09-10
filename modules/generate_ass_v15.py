
import json
from pathlib import Path
from typing import List, Tuple, Dict
from modules.util import secs_to_ass_time

ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.601

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: SUB, {font}, {fontsize}, {fontcolor}, &H000000FF, {outlinecolor}, &H00000000, 0, 0, 0, 0, 100, 100, 0, 0.00, 1, {outline}, {shadow}, 7, 40, 40, 40, 1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def estimate_lines(text: str, max_chars: int) -> List[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if len(cur)+len(w)+1 <= max_chars:
            cur = (cur+" "+w).strip()
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def auto_font_and_wrap(text: str, area_w: int, area_h: int, base_font: int, line_spacing: float) -> Tuple[int, List[str]]:
    for fsize in range(base_font, 22, -2):
        avg_char = 0.55 * fsize
        max_chars = max(8, int(area_w / max(1,avg_char)))
        lines = estimate_lines(text, max_chars)
        line_h = int(fsize * line_spacing)
        max_lines = max(1, area_h // line_h)
        if max_lines >= min(len(lines), 3):
            return fsize, lines
    return 22, estimate_lines(text, 40)

def build_dialogues(lines: List[str], start_t: float, end_t: float, x0:int, y0:int, area_w:int, area_h:int, fsize:int, line_spacing:float, align_left=True):
    dur = max(0.1, end_t - start_t)
    per_line = dur / max(1, len(lines))
    events = []
    line_h = int(fsize * line_spacing)
    max_lines = max(1, area_h // line_h)
    t = start_t
    idx=0
    while idx < len(lines):
        for row in range(max_lines):
            if idx >= len(lines): break
            ly = y0 + row*line_h
            al = 7 if align_left else 9
            st = t
            et = min(end_t, st + per_line*1.05)
            txt = lines[idx].replace("{","(").replace("}",")")
            events.append((st, et, al, x0, ly, txt))
            t = et
            idx += 1
    return events

def generate_ass_file(cfg: Dict, out_ass: str, video_w=1920, video_h=1080):
    styles = cfg["styles"]
    scenes = cfg["scenes"]
    total_dur = cfg["audio_duration"]
    base_font = styles["font_size"]
    line_spacing = styles.get("line_spacing", 1.18)
    margins = styles["margin_percent"]
    left_area = [int(video_w*margins["left"]), int(video_h*margins["top"]),
                 int(video_w*(0.5 - margins["left"]) - 24), int(video_h*(1 - margins["top"] - margins["bottom"]))]
    right_area = [int(video_w*(0.5 + margins["right"]) + 24), int(video_h*margins["top"]),
                  int(video_w*(1 - margins["right"]) - int(video_w*0.02)), int(video_h*(1 - margins["top"] - margins["bottom"]))]

    total_chars = sum(len(s["text"]) for s in scenes)
    cur_t = 0.0
    dialogues = []
    for sc in scenes:
        share = len(sc["text"]) / max(1,total_chars)
        dur = total_dur * share
        st, et = cur_t, min(total_dur, cur_t + dur)
        cur_t = et
        side = sc.get("side","left")
        if side=="left":
            x, y, w, h = left_area
            align_left = True
        else:
            x, y, w, h = right_area
            align_left = False

        fsize, lines = auto_font_and_wrap(sc["text"], w, h, base_font, line_spacing)
        evts = build_dialogues(lines, st, et, x, y, w, h, fsize, line_spacing, align_left=align_left)
        dialogues.extend(evts)

    header = ASS_HEADER.format(
        w=video_w, h=video_h, font=styles["font_name"], fontsize=styles["font_size"],
        fontcolor=styles["font_color"], outlinecolor=styles["outline_color"],
        outline=styles["outline"], shadow=styles["shadow"]
    )
    lines_out = [header]
    for (st, et, al, x, y, txt) in dialogues:
        lines_out.append(f"Dialogue: 0,{secs_to_ass_time(st)},{secs_to_ass_time(et)},SUB,,0000,0000,0000,,{{\\an{al}\\pos({x},{y})}}{txt}")
    Path(out_ass).parent.mkdir(parents=True, exist_ok=True)
    Path(out_ass).write_text("\n".join(lines_out), encoding="utf-8")
    return out_ass
