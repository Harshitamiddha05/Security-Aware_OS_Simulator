from __future__ import annotations

from typing import List, Dict, Any
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def render_memory_map(snapshots: List[Dict[str, Any]], num_frames: int, save_path: Path) -> None:
    if not snapshots:
        fig, ax = plt.subplots(figsize=(8, 2))
        ax.text(0.5, 0.5, 'No memory activity', ha='center', va='center')
        ax.axis('off')
        fig.savefig(save_path, bbox_inches='tight')
        plt.close(fig)
        return

    times = [s["time"] for s in snapshots]
    max_time = max(times) + 1

    grid = np.zeros((num_frames, max_time))
    labels: List[List[str]] = [["" for _ in range(max_time)] for _ in range(num_frames)]

    for s in snapshots:
        t = s["time"]
        for f in s["frames"]:
            frame = f["frame"]
            pid = f["pid"] or "-"
            page = f["page"]
            grid[frame, t] = 0 if pid == "-" else 1
            labels[frame][t] = f"{pid}:{page}" if pid != "-" and page is not None else "-"

    fig, ax = plt.subplots(figsize=(max(6, max_time * 0.3), max(3, num_frames * 0.4)))
    ax.imshow(grid, aspect='auto', cmap='Greens', interpolation='nearest', origin='lower')
    ax.set_xlabel('Time')
    ax.set_ylabel('Frame')
    ax.set_title('Memory Frame Occupancy')

    fig.tight_layout()
    fig.savefig(save_path, dpi=150)
    plt.close(fig)
