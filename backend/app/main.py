from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings
from app.api.files import router as files_router
from app.api.analyze_image import router as analyze_image_router
from app.api.analyze_video import router as analyze_video_router
from app.api.analyze_audio import router as analyze_audio_router
from app.api.analyze_text import router as analyze_text_router
from app.api.analysis import router as analysis_router
from app.api.reports import router as reports_router
from app.api.provenance import router as provenance_router
from app.api.source import router as source_router
from app.api.cross_modal import router as cross_modal_router
from app.api.vault import router as vault_router
from app.api.cases import router as cases_router
from app.api.graph import router as graph_router
from app.api.url_scanner import router as url_scanner_router
from app.api.assistant import router as assistant_router
from app.api.intelligence import router as intelligence_router

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Multimodal AI-Powered Fake Content Detection and Digital Media Forensics API",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(files_router)
app.include_router(analyze_image_router)
app.include_router(analyze_video_router)
app.include_router(analyze_audio_router)
app.include_router(analyze_text_router)
app.include_router(analysis_router)
app.include_router(reports_router)
app.include_router(provenance_router)
app.include_router(source_router)
app.include_router(cross_modal_router)
app.include_router(vault_router)
app.include_router(cases_router)
app.include_router(graph_router)
app.include_router(url_scanner_router)
app.include_router(assistant_router)
app.include_router(intelligence_router)


@app.get("/health", tags=["System"])
async def health_check():
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env,
        "supabase_configured": bool(settings.supabase_url and settings.supabase_anon_key),
    }
