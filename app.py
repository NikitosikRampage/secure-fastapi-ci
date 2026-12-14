from fastapi import FastAPI

app = FastAPI(title="Release Check Demo")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
