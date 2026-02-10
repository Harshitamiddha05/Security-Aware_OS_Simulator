from __future__ import annotations

from typing import List

from .logging_system import SimulationLogger, LogCategory


class SecurityManager:
    def __init__(self, logger: SimulationLogger) -> None:
        self.logger = logger
        # Example trust threshold for CPU scheduling
        self.min_trust_for_cpu = 1
        self.min_trust_for_memory = 1

    def can_schedule(self, pid: str, trust: int, acl: List[str]) -> bool:
        if "cpu" not in acl or trust < self.min_trust_for_cpu:
            self.logger.log(LogCategory.SECURITY, f"Denied CPU schedule for {pid} (acl/trust)")
            return False
        return True

    def can_access_memory(self, pid: str, trust: int, acl: List[str]) -> bool:
        if "mem" not in acl or trust < self.min_trust_for_memory:
            self.logger.log(LogCategory.SECURITY, f"Denied MEM access for {pid} (acl/trust)")
            return False
        return True
