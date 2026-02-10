from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path
from typing import List, Dict, Any


class LogCategory(Enum):
    SECURITY = auto()
    SCHEDULER = auto()
    MEMORY = auto()
    VIOLATION = auto()


@dataclass
class LogEvent:
    category: LogCategory
    message: str


class SimulationLogger:
    def __init__(self, simulation_id: str, artifacts_dir: Path) -> None:
        self.simulation_id = simulation_id
        self.artifacts_dir = artifacts_dir
        self.events: List[LogEvent] = []

    def log(self, category: LogCategory, message: str) -> None:
        self.events.append(LogEvent(category=category, message=message))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "simulation_id": self.simulation_id,
            "events": [
                {"category": e.category.name, "message": e.message}
                for e in self.events
            ],
        }
