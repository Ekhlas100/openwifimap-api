import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config import settings
from src.routes.ip_routes import router as ip_router
from src.routes.property_routes import router as property_router


app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description="موتور هوشمند جستجوی املاک در کابل",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(ip_router, prefix="/api", tags=["IP"])
app.include_router(property_router, prefix="/api", tags=["Property"])


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "Ekhlas AI Core - موتور هوشمند املاک کابل فعال است"}


if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True,
    )
