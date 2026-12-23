#!/usr/bin/env python3
"""
Optional headless Antigravity CLI (`agy -p`) backend for `ingest_test.py`.

Routes vision and structured-JSON calls through your signed-in `agy` account
(plan quota / Google AI credits) instead of a prepaid `GEMINI_API_KEY`.
"""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

DEFAULT_AGY_LITE_MODEL = "gemini-4-hydrogen-low"
DEFAULT_AGY_MODEL = "gemini-helium-medium"


def to_json_schema(schema: Dict[str, Any]) -> Dict[str, Any]:
    """Convert a Gemini REST schema (uppercase type names) to standard JSON Schema."""
    if not isinstance(schema, dict):
        return schema
    out: Dict[str, Any] = {}
    for k, v in schema.items():
        if k == "type" and isinstance(v, str):
            out[k] = v.lower()
        elif k == "properties" and isinstance(v, dict):
            out[k] = {pk: to_json_schema(pv) for pk, pv in v.items()}
        elif k == "items" and isinstance(v, dict):
            out[k] = to_json_schema(v)
        elif isinstance(v, list):
            out[k] = [to_json_schema(item) if isinstance(item, dict) else item for item in v]
        else:
            out[k] = v
    return out


def _extract_json_object(text: str) -> Dict[str, Any]:
    """Best-effort parse of a JSON object from raw text (handles optional markdown fences)."""
    raw = (text or "").strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.IGNORECASE)
        raw = re.sub(r"\s*```$", "", raw).strip()
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass
    start = raw.find("{")
    end = raw.rfind("}")
    if start != -1 and end != -1 and end > start:
        return json.loads(raw[start : end + 1])
    raise ValueError(f"Could not parse JSON object from agy response: {raw[:300]!r}")


def call_agy_json(
    prompt: str,
    schema: Dict[str, Any],
    model: str = DEFAULT_AGY_LITE_MODEL,
    image_path: Optional[Path] = None,
    image_paths: Optional[Sequence[Path]] = None,
    timeout_sec: int = 180,
    max_retries: int = 3,
) -> Tuple[Dict[str, Any], Dict[str, int]]:
    """Invoke `agy -p` with `--output-format json --json-schema` and return (data, usage).

    Supports either a single `image_path` or multiple `image_paths` (batched into one turn).
    """
    std_schema = to_json_schema(schema)
    full_prompt = prompt
    cmd = [
        "agy",
        "--model",
        model,
        "--disable-slash-commands",
        "--output-format",
        "json",
        "--json-schema",
        json.dumps(std_schema),
        "--print-timeout",
        f"{timeout_sec}s",
    ]
    all_images: List[Path] = []
    if image_path is not None:
        all_images.append(Path(image_path).resolve())
    if image_paths:
        all_images.extend(Path(p).resolve() for p in image_paths)

    if all_images:
        unique_dirs = sorted({str(p.parent) for p in all_images})
        for d in unique_dirs:
            cmd.extend(["--add-dir", d])
        if len(all_images) == 1:
            full_prompt = (
                f"First call `read_file` on `{all_images[0]}` "
                f"(with ImageOptions.MediaResolution='high') to inspect the image carefully. "
                f"Do NOT modify any files or run any commands. "
                f"Then answer the following task strictly as JSON matching the required schema:\n\n{prompt}"
            )
        else:
            file_list = "\n".join(f"- `{p}`" for p in all_images)
            full_prompt = (
                f"First call `read_file` in parallel on ALL of these images "
                f"(each with ImageOptions.MediaResolution='high'):\n{file_list}\n"
                f"Do NOT modify any files or run any commands. "
                f"Then answer the following task strictly as JSON matching the required schema:\n\n{prompt}"
            )

    cmd.extend(["-p", full_prompt])

    last_err: Optional[Exception] = None
    for attempt in range(max_retries):
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout_sec + 30,
                check=False,
            )
            if proc.returncode != 0:
                stderr_tail = (proc.stderr or proc.stdout or "").strip()[-400:]
                raise RuntimeError(f"agy exited with code {proc.returncode}: {stderr_tail}")

            envelope = json.loads(proc.stdout)
            status = envelope.get("status")
            if status and status != "SUCCESS":
                raise RuntimeError(f"agy returned status={status}: {envelope.get('response', '')[:300]}")

            data = envelope.get("structured_output")
            if not isinstance(data, dict):
                data = _extract_json_object(envelope.get("response", ""))

            raw_usage = envelope.get("usage") or {}
            in_tok = int(raw_usage.get("input_tokens", 0) or 0)
            out_tok = int(raw_usage.get("output_tokens", 0) or 0)
            tot_tok = int(raw_usage.get("total_tokens", in_tok + out_tok) or (in_tok + out_tok))
            usage = {
                "promptTokenCount": in_tok,
                "candidatesTokenCount": out_tok,
                "totalTokenCount": tot_tok,
            }
            return data, usage
        except Exception as exc:
            last_err = exc
            if attempt + 1 < max_retries:
                wait = 2 ** (attempt + 1)
                print(f"  [agy retry {attempt + 1}/{max_retries}] {exc}; waiting {wait}s...")
                time.sleep(wait)

    raise RuntimeError(f"agy call failed after {max_retries} attempts: {last_err}")


def call_agy_vision_bytes(
    image_bytes: bytes,
    prompt: str,
    schema: Dict[str, Any],
    model: str = DEFAULT_AGY_LITE_MODEL,
    suffix: str = ".png",
    timeout_sec: int = 180,
    max_retries: int = 3,
) -> Tuple[Dict[str, Any], Dict[str, int]]:
    """Write image bytes to a temp file and analyze it with `agy -p`."""
    with tempfile.TemporaryDirectory(prefix="matharena_agy_") as td:
        img_path = Path(td) / f"input{suffix}"
        img_path.write_bytes(image_bytes)
        return call_agy_json(
            prompt=prompt,
            schema=schema,
            model=model,
            image_path=img_path,
            timeout_sec=timeout_sec,
            max_retries=max_retries,
        )
