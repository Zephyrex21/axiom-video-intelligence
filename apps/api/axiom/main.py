from contextlib import asynccontextmanager
from secrets import compare_digest
from fastapi import FastAPI, Depends, Request, Header
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import httpx
from .config import Settings
from .errors import AxiomError

def create_app(settings=None, http_transport=None):
    cfg=(settings or Settings()).validate()

    @asynccontextmanager
    async def lifespan(app):
        async with httpx.AsyncClient(timeout=httpx.Timeout(45,connect=10),follow_redirects=False,transport=http_transport) as http:
            app.state.http=http
            yield

    app=FastAPI(title="AXIOM API",version="0.1.0",lifespan=lifespan,docs_url=None,redoc_url=None,openapi_url=None)
    app.state.settings=cfg
    app.add_middleware(CORSMiddleware,allow_origins=list(cfg.origins),allow_methods=["GET","POST","DELETE"],allow_headers=["Authorization","Content-Type"],allow_credentials=False)

    @app.exception_handler(AxiomError)
    async def handle_error(request:Request,exc:AxiomError):
        return JSONResponse({"detail":exc.message},status_code=exc.status)

    @app.exception_handler(Exception)
    async def unexpected(request:Request,exc:Exception):
        # Do not send upstream exception bodies, which might contain credentials.
        return JSONResponse({"detail":"Unexpected service error."},status_code=500)

    async def authorized(authorization:str|None=Header(default=None)):
        if not cfg.access_token:
            raise AxiomError(503,"Access is not configured.")
        if not authorization or not authorization.startswith("Bearer ") or not compare_digest(authorization[7:].encode(),cfg.access_token.encode()):
            raise AxiomError(401,"A valid workspace access token is required.")
        return cfg.owner_id

    @app.get("/health/live")
    async def live():
        return {"status":"ok","version":"0.1.0"}

    @app.get("/health/ready",dependencies=[Depends(authorized)])
    async def ready():
        return {"status":"configured" if cfg.configured else "not_configured","storage":bool(cfg.supabase_url and cfg.supabase_key),"metadata":bool(cfg.youtube_key),"embeddings":bool(cfg.gemini_key),"answers":bool(cfg.groq_key),"free_tier_confirmed":cfg.free_confirmed}

    return app

app=create_app()
