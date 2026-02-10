from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from .logging_system import SimulationLogger, LogCategory


@dataclass
class Process:
    pid: str
    burst_time: int
    priority: int
    arrival_time: int
    trust: int
    acl: List[str]


class Scheduler:
    def __init__(self, logger: SimulationLogger) -> None:
        self.logger = logger

    def select_next(self, ready: List[Process], now: int) -> Optional[Process]:
        raise NotImplementedError

    def time_slice_for(self, process: Process) -> int:
        return 1

    def on_process_yield(self, process: Process, now: int) -> None:
        pass

    def on_process_finish(self, process: Process, now: int) -> None:
        self.logger.log(LogCategory.SCHEDULER, f"Process {process.pid} finished at t={now}")


class RoundRobinScheduler(Scheduler):
    def __init__(self, time_quantum: int, logger: SimulationLogger) -> None:
        super().__init__(logger)
        self.time_quantum = max(1, time_quantum)
        self._last_index = -1

    def select_next(self, ready: List[Process], now: int) -> Optional[Process]:
        if not ready:
            return None
        self._last_index = (self._last_index + 1) % len(ready)
        proc = ready[self._last_index]
        self.logger.log(LogCategory.SCHEDULER, f"RR select {proc.pid} at t={now}")
        return proc

    def time_slice_for(self, process: Process) -> int:
        return self.time_quantum

    def on_process_yield(self, process: Process, now: int) -> None:
        self.logger.log(LogCategory.SCHEDULER, f"RR yield {process.pid} at t={now}")


class PriorityScheduler(Scheduler):
    def select_next(self, ready: List[Process], now: int) -> Optional[Process]:
        if not ready:
            return None
        proc = sorted(ready, key=lambda p: (p.priority, p.arrival_time))[0]
        self.logger.log(LogCategory.SCHEDULER, f"PRIO select {proc.pid} (prio={proc.priority}) at t={now}")
        return proc

    def on_process_yield(self, process: Process, now: int) -> None:
        self.logger.log(LogCategory.SCHEDULER, f"PRIO yield {process.pid} at t={now}")
