from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Any

from .logging_system import SimulationLogger, LogCategory


@dataclass
class Frame:
    frame_id: int
    process_id: Optional[str] = None
    page_number: Optional[int] = None
    referenced: int = 0  # for Clock


class ReplacementPolicy:
    def select_victim(self, frames: List[Frame]) -> int:
        raise NotImplementedError

    def on_access(self, frame: Frame) -> None:
        pass


class LRUReplacement(ReplacementPolicy):
    def __init__(self) -> None:
        self.age: Dict[int, int] = {}
        self.tick: int = 0

    def select_victim(self, frames: List[Frame]) -> int:
        # Choose the frame with the oldest age (least recent)
        oldest_frame_id = min((f.frame_id for f in frames), key=lambda fid: self.age.get(fid, -1))
        return oldest_frame_id

    def on_access(self, frame: Frame) -> None:
        self.tick += 1
        self.age[frame.frame_id] = self.tick


class ClockReplacement(ReplacementPolicy):
    def __init__(self) -> None:
        self.hand: int = 0

    def select_victim(self, frames: List[Frame]) -> int:
        n = len(frames)
        while True:
            frame = frames[self.hand]
            if frame.referenced == 0:
                victim = frame.frame_id
                self.hand = (self.hand + 1) % n
                return victim
            frame.referenced = 0
            self.hand = (self.hand + 1) % n

    def on_access(self, frame: Frame) -> None:
        frame.referenced = 1


class PagedMemory:
    def __init__(self, num_frames: int, page_size: int, replacement: ReplacementPolicy, logger: SimulationLogger) -> None:
        self.frames: List[Frame] = [Frame(frame_id=i) for i in range(num_frames)]
        self.page_size = page_size
        self.replacement = replacement
        self.logger = logger

        self.page_table: Dict[tuple[str, int], int] = {}
        self.page_faults: int = 0
        self.encrypted_swaps: int = 0

    def access_page(self, process_id: str, page_number: int, time: int) -> None:
        key = (process_id, page_number)
        if key in self.page_table:
            frame_index = self.page_table[key]
            self.replacement.on_access(self.frames[frame_index])
            self.logger.log(LogCategory.MEMORY, f"t={time} HIT {process_id}:page{page_number} -> frame{frame_index}")
            return

        # Page fault
        self.page_faults += 1
        empty = next((i for i, f in enumerate(self.frames) if f.process_id is None), None)
        if empty is None:
            victim_id = self.replacement.select_victim(self.frames)
            victim_index = next(i for i, f in enumerate(self.frames) if f.frame_id == victim_id)
            victim = self.frames[victim_index]
            if victim.process_id is not None:
                # "Encrypted" swap out event (logical counter)
                self.encrypted_swaps += 1
                self.logger.log(LogCategory.SECURITY, f"Encrypted swap out: {victim.process_id}:page{victim.page_number} from frame{victim.frame_id}")
            # Evict
            if victim.process_id is not None and victim.page_number is not None:
                self.page_table.pop((victim.process_id, victim.page_number), None)
            target_index = victim_index
        else:
            target_index = empty

        self.frames[target_index].process_id = process_id
        self.frames[target_index].page_number = page_number
        self.frames[target_index].referenced = 1
        self.page_table[key] = target_index
        self.replacement.on_access(self.frames[target_index])
        self.logger.log(LogCategory.MEMORY, f"t={time} MISS {process_id}:page{page_number} -> frame{target_index}")

    def snapshot(self, time: int) -> Dict[str, Any]:
        return {
            "time": time,
            "frames": [
                {
                    "frame": f.frame_id,
                    "pid": f.process_id,
                    "page": f.page_number,
                    "ref": f.referenced,
                }
                for f in self.frames
            ],
        }
