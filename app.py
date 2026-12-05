
import os
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.ai_service import router as analyze_router
from backend.admin_api import router as admin_router
from backend.admin_appointments import router as admin_appointments_router
from backend.admin_users import router as admin_users_router
from backend.configuration import (
    environment_variable_status,
    load_backend_environment,
)
from backend.doctor_directory import router as doctor_directory_router
from backend.firebase_app import get_firebase_app, initialize_firebase_app
from backend.firebase_auth import require_admin
from backend.gemini_provider import GEMINI_MODEL
from backend.medical_ai.provider_telemetry import provider_call_status
from backend.medical_records import router as medical_router
from backend.patient_assessments import router as patient_assessments_router
from backend.skinchat_service import router as skinchat_router


load_backend_environment()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize Firebase Admin before serving requests.
    initialize_firebase_app()
    yield


app = FastAPI(
    title="SkinAI Scan API",
    description=(
        "Authenticated image screening, "
        "medical records, and SkinChat AI APIs."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Register API routers.
app.include_router(analyze_router)
app.include_router(medical_router)
app.include_router(patient_assessments_router)
app.include_router(skinchat_router)
app.include_router(doctor_directory_router)
app.include_router(admin_router)
app.include_router(admin_appointments_router)
app.include_router(admin_users_router)

# CORS configuration.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-SkinAI-Error-Category"],
)


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "provider": "Ivy AI",
        "mock_mode": os.getenv("MOCK_API", "").strip() == "1",
        "skinchat_enabled": (
            environment_variable_status("GEMINI_API_KEY") == "present"
        ),
        "skinchat_history_enabled": True,
    }


@app.get("/diagnostics/providers")
def provider_diagnostics(
    _: dict = Depends(require_admin),
) -> dict[str, object]:
    try:
        firebase_configured = bool(get_firebase_app().project_id)
    except (ImportError, RuntimeError):
        firebase_configured = False

    providers = (
        ("ivy_ai", "Ivy AI", ("IVYAI_API_KEY",)),
        ("gemini", "Gemini", ("GEMINI_API_KEY",)),
        ("openfda", "OpenFDA", ()),
        ("dailymed", "DailyMed", ()),
    )
    provider_results: dict[str, object] = {}
    for provider_id, provider_name, variable_names in providers:
        configured = (
            all(
                environment_variable_status(name) == "present"
                for name in variable_names
            )
            if variable_names
            else True
        )
        last_call = provider_call_status(provider_name)
        last_category = last_call["last_error_category"]
        if not configured and last_category is None:
            last_category = "not_configured"
        provider_results[provider_id] = {
            "configured": configured,
            "configuration_variable_names": list(variable_names),
            "last_status": last_call["last_status"],
            "last_error_category": last_category,
        }

    firebase_call = provider_call_status("Firebase Admin")
    provider_results["firebase_admin"] = {
        "configured": firebase_configured,
        "configuration_variable_names": [
            "FIREBASE_PROJECT_ID",
            "GOOGLE_APPLICATION_CREDENTIALS",
            "FIREBASE_SERVICE_ACCOUNT_PATH",
        ],
        "last_status": firebase_call["last_status"],
        "last_error_category": (
            firebase_call["last_error_category"]
            if firebase_configured
            else "not_configured"
        ),
    }
    return {
        "gemini_model": GEMINI_MODEL,
        "providers": provider_results,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
    )
