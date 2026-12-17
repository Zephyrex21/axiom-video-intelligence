from dataclasses import dataclass, field
import os
import re
from uuid import UUID
from urllib.parse import urlsplit
from dotenv import load_dotenv

load_dotenv()
MODEL_ID = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._/-]{0,100}$")

def env(key, default=""):
    return os.getenv(key, default).strip()

@dataclass(frozen=True)
class Settings:
    access_token: str = field(default_factory=lambda: env("AXIOM_ACCESS_TOKEN"), repr=False)
    owner_id: str = field(default_factory=lambda: env("AXIOM_OWNER_ID","00000000-0000-4000-8000-000000000001"))
    supabase_url: str = field(default_factory=lambda: env("SUPABASE_URL"))
    supabase_key: str = field(default_factory=lambda: env("SUPABASE_SERVICE_ROLE_KEY"), repr=False)
    youtube_key: str = field(default_factory=lambda: env("YOUTUBE_API_KEY"), repr=False)
    gemini_key: str = field(default_factory=lambda: env("GEMINI_API_KEY"), repr=False)
    groq_key: str = field(default_factory=lambda: env("GROQ_API_KEY"), repr=False)
    free_confirmed: bool = field(default_factory=lambda: env("AXIOM_FREE_TIER_CONFIRMED").lower()=="true")
    video_model: str = field(default_factory=lambda: env("GEMINI_VIDEO_MODEL","gemini-4-hydrogen"))
    embedding_model: str = field(default_factory=lambda: env("GEMINI_EMBED_MODEL","gemini-embedding-001"))
    answer_model: str = field(default_factory=lambda: env("GROQ_MODEL","openai/gpt-oss-20b"))
    origins: tuple[str,...] = field(default_factory=lambda: tuple(x.strip() for x in env("AXIOM_WEB_ORIGINS","http://localhost:5173").split(",") if x.strip()))
    dimension: int = 768
    max_duration: int = 600
    max_sources: int = 30
    max_chunks: int = 32

    def validate(self):
        UUID(self.owner_id)
        for origin in self.origins:
            p=urlsplit(origin)
            if p.scheme not in ("http","https") or not p.hostname or p.path or p.query or p.fragment or p.username or p.password:
                raise ValueError("AXIOM_WEB_ORIGINS must contain explicit origins.")
        for model in (self.video_model,self.embedding_model,self.answer_model):
            if not MODEL_ID.fullmatch(model) or ".." in model or "//" in model:
                raise ValueError("Invalid model ID.")
        if self.supabase_url:
            p=urlsplit(self.supabase_url)
            if p.scheme!="https" or not p.hostname or not p.hostname.endswith(".supabase.co") or p.path not in ("","/") or p.username or p.password or p.query or p.fragment:
                raise ValueError("SUPABASE_URL must be the HTTPS Supabase project origin.")
        if self.access_token and len(self.access_token)<24:
            raise ValueError("Use an access token with at least 24 characters.")
        return self

    @property
    def configured(self):
        return bool(self.access_token and self.supabase_url and self.supabase_key)
