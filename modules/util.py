
from pathlib import Path

def secs_to_ass_time(t: float):
    if t<0: t=0
    h=int(t//3600); t-=h*3600
    m=int(t//60); t-=m*60
    s=int(t)
    cs=int(round((t-s)*100))
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"
