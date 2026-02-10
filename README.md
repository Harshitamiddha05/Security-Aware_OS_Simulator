# Security-Aware OS Simulator

A Python/Flask web app that simulates CPU scheduling with security constraints and a paged memory subsystem with LRU/Clock replacement. Includes logging and matplotlib visualizations (Gantt chart, Memory map).

## Features
- Round Robin and Priority scheduling
- Trust-level + ACL checks for scheduling and memory
- Paged memory with LRU and Clock replacement
- Encrypted swap-out counter (simulated)
- Logging for security, scheduler, and memory events
- Gantt chart and memory map visualizations
- Simple web UI to configure and run simulations

## Setup
1. Python 3.11+
2. Create venv and install dependencies:
```bash
python -m venv .venv
. .venv/Scripts/activate  # on Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run
```bash
python run.py
```
Open http://localhost:5000 in your browser.

## API
POST /api/run with JSON:
```json
{
  "scheduler": "round_robin" | "priority",
  "quantum": 3,
  "paging_policy": "lru" | "clock",
  "num_frames": 6,
  "page_size": 4096,
  "processes": [
    {"pid":"P1","burst_time":7,"priority":2,"arrival_time":0,"trust":2,"acl":["cpu","mem"]}
  ]
}
```
