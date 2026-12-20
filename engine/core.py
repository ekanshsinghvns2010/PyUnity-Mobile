from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List


@dataclass
class EngineConfig:
    name: str = "Termux2D3DEngine"
    version: str = "0.1.0-alpha"
    target_fps: int = 60
    mode: str = "3D"
    log_level: str = "INFO"


class Logger:
    LEVELS = {"DEBUG": 10, "INFO": 20, "WARN": 30, "ERROR": 40}

    def __init__(self, level: str = "INFO"):
        self.min_level = self.LEVELS.get(level.upper(), 20)
        self.history: List[str] = []

    def _emit(self, tag: str, msg: str) -> None:
        if self.LEVELS[tag] < self.min_level:
            return
        line = f"[{tag}] {msg}"
        self.history.append(line)
        print(line)

    def debug(self, msg: str) -> None:
        self._emit("DEBUG", msg)

    def info(self, msg: str) -> None:
        self._emit("INFO", msg)

    def warn(self, msg: str) -> None:
        self._emit("WARN", msg)

    def error(self, msg: str) -> None:
        self._emit("ERROR", msg)


class EventBus:
    def __init__(self) -> None:
        self._listeners: Dict[str, List[Callable[..., None]]] = defaultdict(list)

    def subscribe(self, event_name: str, callback: Callable[..., None]) -> None:
        if callback not in self._listeners[event_name]:
            self._listeners[event_name].append(callback)

    def unsubscribe(self, event_name: str, callback: Callable[..., None]) -> None:
        if callback in self._listeners[event_name]:
            self._listeners[event_name].remove(callback)

    def emit(self, event_name: str, *args: Any, **kwargs: Any) -> None:
        for cb in list(self._listeners[event_name]):
            cb(*args, **kwargs)


@dataclass
class EngineContext:
    config: EngineConfig = field(default_factory=EngineConfig)
    logger: Logger = field(default_factory=Logger)
    events: EventBus = field(default_factory=EventBus)
    running: bool = False
    paused: bool = False
    frame_count: int = 0
    elapsed_time: float = 0.0
