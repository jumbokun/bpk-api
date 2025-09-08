from __future__ import annotations

import asyncio
import base64
import json
from typing import Any, Dict, Iterable, List, Optional

import websockets

from ..auth import build_auth_headers, build_signing_string, sign_ed25519_base64
from ..constants import WS_BASE, INSTRUCTION
from ..utils.logger import get_logger
from ..utils.time import now_ms


class WSClient:
    def __init__(
        self,
        *,
        api_key_b64: str | None = None,
        secret_b64: str | None = None,
        base_url: str = WS_BASE,
        window_ms: int = 5000,
    ) -> None:
        self.api_key_b64 = api_key_b64
        self.secret_b64 = secret_b64
        self.base_url = base_url
        self.window_ms = window_ms
        self.log = get_logger(self.__class__.__name__)
        self._subs: List[str] = []
        self._ws: Optional[websockets.WebSocketClientProtocol] = None
        self._task: Optional[asyncio.Task] = None
        self._stop = asyncio.Event()

    async def connect(self) -> None:
        self._ws = await websockets.connect(self.base_url)
        self.log.info("WS connected")
        # Resubscribe if we had previous subs
        if self._subs:
            await self.subscribe(self._subs)

    async def close(self) -> None:
        self._stop.set()
        if self._ws:
            await self._ws.close()
            self._ws = None

    async def subscribe(self, streams: Iterable[str]) -> None:
        subs = list(streams)
        self._subs = subs
        frame: Dict[str, Any] = {"method": "SUBSCRIBE", "params": subs}
        if self.api_key_b64 and self.secret_b64:
            ts = now_ms()
            sign_str = build_signing_string(INSTRUCTION["WS_SUBSCRIBE"], None, ts, self.window_ms)
            sig = sign_ed25519_base64(self.secret_b64, sign_str)
            frame["signature"] = [self.api_key_b64, sig, str(ts), str(self.window_ms)]
        await self._send(frame)

    async def _send(self, data: Dict[str, Any]) -> None:
        if not self._ws:
            await self.connect()
        assert self._ws is not None
        await self._ws.send(json.dumps(data))

    async def recv_loop(self, handler) -> None:
        """Receive loop; calls handler(message_dict). Reconnects on errors."""
        while not self._stop.is_set():
            try:
                if not self._ws:
                    await self.connect()
                assert self._ws is not None
                msg = await self._ws.recv()
                if isinstance(msg, bytes):
                    try:
                        msg = msg.decode("utf-8")
                    except Exception:
                        pass
                if isinstance(msg, str):
                    try:
                        data = json.loads(msg)
                    except Exception:
                        self.log.warning(f"Non-JSON message: {msg[:200]}")
                        continue
                else:
                    data = msg
                # Ping/pong
                if isinstance(data, dict) and (data.get("type") == "ping" or data.get("method") == "PING"):
                    await self._send({"method": "PONG"})
                    continue
                await handler(data)
            except (websockets.ConnectionClosed, ConnectionError) as e:
                self.log.warning(f"WS disconnected: {e}; reconnecting in 1s")
                await asyncio.sleep(1)
                self._ws = None
                # reconnect and resubscribe in connect()
            except Exception as e:
                self.log.error(f"WS error: {e}")
                await asyncio.sleep(1)


__all__ = ["WSClient"]
