import os
import base64
import hashlib
from os.path import dirname, abspath, join
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

current_dir = dirname(abspath(__file__))
static_path = join(current_dir, "static")

app = FastAPI()
app.mount("/ui", StaticFiles(directory=static_path), name="ui")


class TokenRequest(BaseModel):
    length: int = Field(default=20, ge=1, le=128)


class TokenResponse(BaseModel):
    token: str


class TextChecksumRequest(BaseModel):
    text: str


class ChecksumResponse(BaseModel):
    checksum: str


@app.get('/')
def root():
    html_path = join(static_path, "index.html")
    return FileResponse(html_path)


@app.post('/generate', response_model=TokenResponse)
def generate(body: TokenRequest):
    """
    Generate a pseudo-random token ID of twenty characters by default. Example POST request body:

    {
        "length": 20
    }
    """
    string = base64.b64encode(os.urandom(64))[:body.length].decode('utf-8')
    return TokenResponse(token=string)


@app.post('/checksum', response_model=ChecksumResponse)
def checksum(payload: TextChecksumRequest):
    """Return a SHA-256 checksum for the provided text."""
    checksum_value = hashlib.sha256(payload.text.encode('utf-8')).hexdigest()
    return ChecksumResponse(checksum=checksum_value)