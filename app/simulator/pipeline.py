from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Any, Optional
import random

from .scheduler import Scheduler, RoundRobinScheduler, PriorityScheduler, Process
from .memory import PagedMemory, LRUReplacement, ClockReplacement
from .security import SecurityManager
from .logging_system import SimulationLogger, LogCategory


@dataclass
class ProcessSpec:
    pid: str
    burst_time: int
    priority: int
    arrival_time: int
    trust: int
    acl: List[str]


class SimulationPipeline:
    def __init__(
        self,
        scheduler: str,
        quantum: int,
        paging_policy: str,
        num_frames: int,
        page_size: int,
        logger: SimulationLogger,
        seed: Optional[int] = None,
    ) -> None:
        self.random = random.Random(seed)
        self.logger = logger

        if scheduler == "round_robin":
            self.scheduler: Scheduler = RoundRobinScheduler(time_quantum=quantum, logger=logger)
        elif scheduler == "priority":
            self.scheduler = PriorityScheduler(logger=logger)
        else:
            raise ValueError("Unsupported scheduler")

        if paging_policy == "lru":
            replacement = LRUReplacement()
        elif paging_policy == "clock":
            replacement = ClockReplacement()
        else:
            raise ValueError("Unsupported paging policy")

        self.memory = PagedMemory(num_frames=num_frames, page_size=page_size, replacement=replacement, logger=logger)
        self.security = SecurityManager(logger=logger)

    def run(self, processes: List[Dict[str, Any]]) -> Dict[str, Any]:
        proc_specs = [ProcessSpec(**p) for p in processes]

        for p in proc_specs:
            if not self.security.can_schedule(p.pid, p.trust, p.acl):
                self.logger.log(LogCategory.SECURITY, f"Process {p.pid} not allowed to schedule due to ACL/trust")

        reference_streams: Dict[str, List[int]] = {}
        for p in proc_specs:
            unique_pages = max(2, min(8, p.burst_time // 2))
            refs = [self.random.randrange(unique_pages) for _ in range(p.burst_time)]
            reference_streams[p.pid] = refs

        time = 0
        ready = [Process(**p.__dict__) for p in proc_specs if p.arrival_time <= time and self.security.can_schedule(p.pid, p.trust, p.acl)]
        pending = [p for p in proc_specs if p.arrival_time > time or not self.security.can_schedule(p.pid, p.trust, p.acl)]

        remaining_burst: Dict[str, int] = {p.pid: p.burst_time for p in proc_specs}
        scheduling_timeline: List[Dict[str, Any]] = []
        memory_snapshots: List[Dict[str, Any]] = []

        while ready or pending:
            newly_arrived = [p for p in list(pending) if p.arrival_time <= time and self.security.can_schedule(p.pid, p.trust, p.acl)]
            for p in newly_arrived:
                ready.append(Process(**p.__dict__))
                pending.remove(p)

            if not ready:
                memory_snapshots.append(self.memory.snapshot(time))
                time += 1
                continue

            current = self.scheduler.select_next(ready, time)
            if current is None:
                memory_snapshots.append(self.memory.snapshot(time))
                time += 1
                continue

            executed_ticks = 0
            while executed_ticks < self.scheduler.time_slice_for(current) and remaining_burst[current.pid] > 0:
                page_refs = reference_streams[current.pid]
                progress_done = proc_specs[[ps.pid for ps in proc_specs].index(current.pid)].burst_time - remaining_burst[current.pid]
                ref_index = progress_done % len(page_refs)
                page = page_refs[ref_index]
                self.memory.access_page(process_id=current.pid, page_number=page, time=time)
                memory_snapshots.append(self.memory.snapshot(time))

                remaining_burst[current.pid] -= 1
                scheduling_timeline.append({
                    "time": time,
                    "pid": current.pid,
                    "queue_state": [p.pid for p in ready if p.pid != current.pid],
                })
                time += 1
                executed_ticks += 1

            if remaining_burst[current.pid] == 0 and current in ready:
                ready.remove(current)
                self.scheduler.on_process_finish(current, time)
            else:
                self.scheduler.on_process_yield(current, time)

            if not ready and all(p.arrival_time > time or not self.security.can_schedule(p.pid, p.trust, p.acl) for p in pending):
                future_arrivals = [p.arrival_time for p in pending if p.arrival_time > time]
                if future_arrivals:
                    time = min(future_arrivals)
                else:
                    break

        total_ticks = len(scheduling_timeline)
        by_pid_ticks: Dict[str, int] = {}
        for entry in scheduling_timeline:
            by_pid_ticks[entry["pid"]] = by_pid_ticks.get(entry["pid"], 0) + 1
        cpu_utilization = 100.0 if time == 0 else round(100.0 * total_ticks / max(1, time), 2)

        stats = {
            "total_time": time,
            "cpu_busy_ticks": total_ticks,
            "cpu_utilization_pct": cpu_utilization,
            "per_process_ticks": by_pid_ticks,
            "page_faults": self.memory.page_faults,
            "swaps_encrypted": self.memory.encrypted_swaps,
        }

        return {
            "scheduling_timeline": scheduling_timeline,
            "memory_snapshots": memory_snapshots,
            "stats": stats,
        }
