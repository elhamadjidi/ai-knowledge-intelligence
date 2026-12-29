
from fastapi import FastAPI





app = FastAPI(
    title="AI Knowledge Intelligence",
    description="An intelligent document question-answering platform.",
    version="0.1.0",
)

#in order to use the router 
from app.api.documents import router as documents_router

app.include_router(documents_router)  # plug it in

@app.get("/")
def root():
    return {
        "message": "AI Knowledge Intelligence API is running!",
        "status": "healthy",
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/hello/{name}")
def say_hello(name: str):
    return {"message": f"Hello, {name}!"}