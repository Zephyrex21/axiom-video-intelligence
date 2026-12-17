"""Validation and timestamp-preserving evidence processing; no model inference."""
import hashlib
import html
import json
import math
import re
from urllib.parse import urlsplit,parse_qs
from dataclasses import dataclass,asdict
from .errors import AxiomError

VIDEO_ID=re.compile(r"^[A-Za-z0-9_-]{11}$")
HOSTS={"youtube.com","www.youtube.com","m.youtube.com","music.youtube.com"}
TS=re.compile(r"(?:(\d+):)?([0-5]\d):([0-5]\d)[,.](\d{3})")
DURATION=re.compile(r"^P(?:([0-9]+)D)?T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$")

def validate_video(value:str)->str:
    value=value.strip()
    if VIDEO_ID.fullmatch(value):return value
    try:
        p=urlsplit(value)
        if p.scheme not in ("http","https") or p.username or p.password or p.port:
            raise ValueError()
        if p.hostname=="youtu.be":
            vid=p.path.strip("/")
        elif p.hostname in HOSTS:
            if p.path=="/watch":vid=parse_qs(p.query).get("v",[""])[0]
            elif re.fullmatch(r"/(?:shorts|live|embed)/[A-Za-z0-9_-]{11}/?",p.path):vid=p.path.split("/")[2]
            else:raise ValueError()
        else:raise ValueError()
        if VIDEO_ID.fullmatch(vid):return vid
    except (ValueError,IndexError):
        pass
    raise AxiomError(400,"Enter a valid YouTube video URL or 11-character video ID.")

def video_url(vid:str,start:float|None=None)->str:
    if not VIDEO_ID.fullmatch(vid):raise AxiomError(400,"Invalid video ID.")
    return "https://www.youtube.com/watch?v="+vid+(f"&t={int(start)}s" if start is not None else "")

def duration_seconds(value:str)->int:
    match=DURATION.fullmatch(value)
    if not match or not any(match.groups()):
        raise AxiomError(422,"Video duration is unavailable or unsupported.")
    d,h,m,s=(int(x or 0) for x in match.groups())
    return d*86400+h*3600+m*60+s

@dataclass(frozen=True)
class Segment:
    start:float
    end:float
    text:str

def normalize_segments(rows, duration:float)->list[Segment]:
    if not isinstance(rows,list) or not 1<=len(rows)<=5000:
        raise AxiomError(422,"Expected between 1 and 5,000 timestamped segments.")
    out=[]
    for row in rows:
        try:
            a=row["start"]; b=row["end"] if "end" in row else a+row["duration"]; raw=row["text"]
            if type(a) not in (float,int) or type(b) not in (float,int) or not isinstance(raw,str):raise ValueError()
            text=" ".join(raw.split())
            if not math.isfinite(a) or not math.isfinite(b) or not 0<=a<b<=duration+1 or a>=duration or len(text)>2000:raise ValueError()
            if text:out.append(Segment(round(float(a),3),round(min(float(b),duration),3),text))
        except (TypeError,KeyError,ValueError,OverflowError):
            raise AxiomError(422,"Invalid caption or video evidence segment.")
    out=[r for r in out if r.end>r.start]
    if not out:raise AxiomError(422,"No usable timestamped evidence was found.")
    out.sort(key=lambda r:(r.start,r.end))
    # Coalesce exact duplicates (often present in rolling captions).
    return list(dict.fromkeys(out))

def parse_captions(content:str,fmt:str,duration:int)->list[Segment]:
    if len(content.encode("utf-8"))>500_000:raise AxiomError(413,"Caption file exceeds 500 KB.")
    if fmt=="json":
        try:
            data=json.loads(content)
            return normalize_segments(data.get("segments") if isinstance(data,dict) else data,duration)
        except (ValueError,TypeError):
            raise AxiomError(422,"Invalid caption JSON.")
    if fmt not in ("srt","vtt"):raise AxiomError(400,"Use SRT, VTT or JSON.")
    def seconds(raw):
        match=TS.fullmatch(raw.strip())
        if not match:raise AxiomError(422,"Invalid caption timecode.")
        h,m,s,ms=match.groups()
        return int(h or 0)*3600+int(m)*60+int(s)+int(ms)/1000
    out=[]
    for block in re.split(r"\n\s*\n",content.replace("\r","").strip("\ufeff\n ")):
        lines=block.splitlines()
        for i,line in enumerate(lines):
            if "-->" not in line:continue
            a,b=line.split("-->",1);tokens=b.strip().split()
            if not tokens:raise AxiomError(422,"Invalid caption cue.")
            raw=html.unescape(re.sub(r"<[^>]+>",""," ".join(lines[i+1:])))
            out.append({"start":seconds(a),"end":seconds(tokens[0]),"text":raw});break
    return normalize_segments(out,duration)

def make_chunks(rows:list[Segment],limit=32)->list[Segment]:
    """Greedy bounded chunks; never split a timestamped segment or truncate evidence silently."""
    out=[];i=0
    while i<len(rows):
        j=i+1
        size=len(rows[i].text)
        while j<len(rows) and rows[j].end-rows[i].start<=50 and size+len(rows[j].text)+1<=1800 and rows[j].start-rows[j-1].end<=20:
            size+=len(rows[j].text)+1;j+=1
        group=rows[i:j]
        out.append(Segment(group[0].start,max(s.end for s in group)," ".join(s.text for s in group)))
        if len(out)>limit:raise AxiomError(422,"Source creates too many passages for the free workspace. Import a shorter excerpt.")
        i=j
    return out

def fingerprint(vid,kind,content,model,video_model=""):
    payload=json.dumps([vid,kind,content,model,video_model,"v1"],ensure_ascii=False,separators=(",",":"))
    return hashlib.sha256(payload.encode()).hexdigest()

def as_rows(rows):return [asdict(r) for r in rows]
