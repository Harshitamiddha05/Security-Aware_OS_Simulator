from __future__ import annotations

from typing import List, Dict, Any, Optional
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def render_gantt_chart(timeline: List[Dict[str, Any]], save_path: Path) -> None:
    if not timeline:
        fig, ax = plt.subplots(figsize=(8, 2))
        ax.text(0.5, 0.5, 'No execution', ha='center', va='center')
        ax.axis('off')
        fig.savefig(save_path, bbox_inches='tight')
        plt.close(fig)
        return

    pids = sorted({e["pid"] for e in timeline})
    pid_to_y = {pid: i for i, pid in enumerate(pids)}

    fig, ax = plt.subplots(figsize=(10, 2 + len(pids) * 0.4))

    # Group consecutive times per PID
    current_pid = None
    start_t = None
    for i, e in enumerate(timeline + [None]):
        if e is None or e["pid"] != current_pid:
            if current_pid is not None:
                end_t = timeline[i - 1]["time"] + 1
                ax.barh(pid_to_y[current_pid], end_t - start_t, left=start_t, height=0.4, align='center', edgecolor='black')
            if e is not None:
                current_pid = e["pid"]
                start_t = e["time"]
        else:
            continue

    ax.set_yticks(list(pid_to_y.values()))
    ax.set_yticklabels(list(pid_to_y.keys()))
    ax.set_xlabel('Time')
    ax.set_title('CPU Scheduling Gantt Chart')
    ax.grid(True, axis='x', linestyle='--', alpha=0.3)

    fig.tight_layout()
    fig.savefig(save_path, dpi=150)
    plt.close(fig)
