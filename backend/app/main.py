from fastapi import FastAPI

app = FastAPI(title="GitHub Tracker")


@app.get("/health")
def health():
    return {"status": "ok"}