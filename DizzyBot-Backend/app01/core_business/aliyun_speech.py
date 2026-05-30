# api/services/aliyun_speech.py
import os
import json
import requests
from typing import Tuple, Dict, Any

ALIYUN_TTS_URL = os.getenv("ALIYUN_TTS_URL", "https://nls-gateway-cn-shanghai.aliyuncs.com/stream/v1/tts")
ALIYUN_ASR_URL = os.getenv("ALIYUN_ASR_URL", "https://nls-gateway-cn-shanghai.aliyuncs.com/stream/v1/asr")
ALIYUN_APPKEY  = os.getenv("ALIYUN_APPKEY",  "MXERJ0XzJCdD7NLu")
ALIYUN_TOKEN   = os.getenv("ALIYUN_TOKEN",   "28a961e5bf384d15927860894e09e1d0")
DEFAULT_TIMEOUT = int(os.getenv("ALIYUN_HTTP_TIMEOUT", "30"))

def tts_synthesize(
    text: str,
    *,
    voice: str = "zhixiaobai",
    audio_format: str = "wav",
    sample_rate: int = 16000,
    volume: int = 50,
    speech_rate: int = 0,
    pitch_rate: int = 0,
    timeout: int | None = None,
) -> Tuple[bytes, str]:

    if not text:
        raise ValueError("文本内容不能为空")

    payload = {
        "appkey": ALIYUN_APPKEY,
        "token": ALIYUN_TOKEN,
        "text": text,
        "format": audio_format,
        "sample_rate": sample_rate,
        "voice": voice,
        "volume": volume,
        "speech_rate": speech_rate,
        "pitch_rate": pitch_rate,
    }

    try:
        resp = requests.post(
            ALIYUN_TTS_URL,
            json=payload,                                 
            timeout=timeout or DEFAULT_TIMEOUT
        )
    except Exception as e:
        raise RuntimeError(f"TTS 网络异常: {e}") from e

    if resp.status_code != 200:
        raise RuntimeError(f"TTS HTTP {resp.status_code}: {resp.text}")

    ctype = resp.headers.get("content-type", "")
    if "audio" not in ctype:
        # 阿里云错误通常以 JSON / 文本返回
        raise RuntimeError(f"TTS 服务错误: {resp.text}")

    return resp.content, (ctype or "audio/wav")


def asr_recognize(
    audio_bytes: bytes,
    *,
    fmt: str = "wav",
    sample_rate: int = 16000,
    timeout: int | None = None,
) -> Dict[str, Any]:

    if not audio_bytes:
        raise ValueError("音频内容为空")

    params = {
        "appkey": ALIYUN_APPKEY,
        "format": fmt,
        "sample_rate": str(sample_rate),
        "enable_punctuation_prediction": "true",
        "enable_inverse_text_normalization": "true",
        "enable_voice_detection": "false",
    }
    qs = "&".join(f"{k}={v}" for k, v in params.items())
    url = f"{ALIYUN_ASR_URL}?{qs}"

    headers = {
        "X-NLS-Token": ALIYUN_TOKEN,
        "Content-Type": "application/octet-stream",
        "Content-Length": str(len(audio_bytes)),
    }

    try:
        resp = requests.post(url, headers=headers, data=audio_bytes, timeout=timeout or DEFAULT_TIMEOUT)
    except Exception as e:
        raise RuntimeError(f"ASR 网络异常: {e}") from e

    if resp.status_code != 200:
        raise RuntimeError(f"ASR HTTP {resp.status_code}: {resp.text}")

    try:
        body = resp.json()
    except Exception:
        raise RuntimeError(f"ASR 响应非 JSON: {resp.text[:200]}")

    status = body.get("status")
    if status == 20000000:
        return {"success": True, "text": body.get("result", ""), "status": status, "raw": body}
    else:
        # 保持与原 Flask 一致的语义：把服务端返回的 message 暴露出去
        msg = body.get("message", "识别失败")
        raise RuntimeError(f"ASR 识别失败(status={status}): {msg}")
