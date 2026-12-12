"""FastAPI app: parse and render blazon, and serve the page."""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from engine.blazon import BlazonError, parse
from engine.render import render_svg

ROOT = Path(__file__).resolve().parent.parent

app = FastAPI(title="Heraldry Engine")


@app.get("/api/render")
def render(blazon: str = ""):
    """Parse the blazon; return the parsed arms and the SVG, or a 400 with the error."""
    try:
        arms = parse(blazon)
    except BlazonError as e:
        return JSONResponse(status_code=400, content={
            "ok": False, "error": e.message, "position": e.position})
    return {"ok": True, "arms": arms.to_dict(), "svg": render_svg(arms)}


app.mount("/", StaticFiles(directory=ROOT / "web", html=True), name="web")
