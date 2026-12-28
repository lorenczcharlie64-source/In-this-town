"""Opt-in provider bridge. Only the calling user selects an endpoint or pays for a call."""

import json
import os
from pathlib import Path
from typing import Protocol
from urllib import error, parse, request

KINDS = {
    "story": ".txt",
    "image": ".png",
    "video": ".mp4",
    "speech": ".wav",
    "alignment": ".json",
    "sound": ".wav",
    "render": ".mp4",
}


class Generator(Protocol):
    def generate(self, kind: str, payload: dict) -> bytes: ...


class Renderer(Protocol):
    def render(
        self,
        shots: list,
        characters: list,
        locations: list,
        style: str,
        width: int,
        height: int,
        fps: int,
        output: Path,
    ) -> None: ...


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class Gateway:
    def __init__(self, authorize=False):
        self.url = os.getenv("ITT_PROVIDER_URL", "")
        self.token = os.getenv("ITT_PROVIDER_TOKEN", "")
        url = parse.urlsplit(self.url)
        if (
            not authorize
            or url.scheme != "https"
            or not url.hostname
            or url.username
            or url.query
            or url.fragment
        ):
            raise ValueError(
                "Set ITT_PROVIDER_URL to a private HTTPS gateway and explicitly pass --authorize"
            )

    def generate(self, kind, payload):
        if kind not in KINDS:
            raise ValueError("Unsupported provider capability")
        body = {"kind": kind, "model": os.getenv("ITT_PROVIDER_MODEL") or None, "input": payload}
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = "Bearer " + self.token
        try:
            req = request.Request(self.url, json.dumps(body).encode(), headers)
            with request.build_opener(NoRedirect()).open(req, timeout=180) as response:
                result = response.read(128 * 1024**2 + 1)
        except (OSError, ValueError, error.URLError) as exc:
            raise ValueError(
                "Provider request failed. Check endpoint and access before retrying."
            ) from exc
        if not result or len(result) > 128 * 1024**2:
            raise ValueError("Empty or oversized provider result")
        return result


def supply(kind, payload, target, provider: Generator):
    if target.suffix.lower() != KINDS[kind]:
        raise ValueError(f"Output must end in {KINDS[kind]}")
    if target.exists():
        raise ValueError("Provider output already exists. Choose a new destination.")
    content = provider.generate(kind, payload)
    if kind == "story" and not content.decode().strip():
        raise ValueError("Empty story")
    if kind == "alignment" and not isinstance(json.loads(content), list):
        raise ValueError("Expected word array")
    target.parent.mkdir(exist_ok=True, parents=True)
    with target.open("xb") as f:
        f.write(content)
