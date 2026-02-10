from flask import Flask, request, jsonify, send_file, render_template
from pathlib import Path
import uuid
import os

from app.simulator.pipeline import SimulationPipeline
from app.visualization.gantt import render_gantt_chart
from app.visualization.memory_map import render_memory_map
from app.simulator.logging_system import SimulationLogger


def create_app() -> Flask:
    app = Flask(__name__, template_folder="../web/templates", static_folder="../web/static")

    # Use an absolute path for artifacts (project_root/artifacts)
    project_root = Path(__file__).resolve().parents[1]
    artifacts_dir = project_root / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/run")
    def run_simulation():
        data = request.get_json(force=True, silent=True) or {}
        processes = data.get("processes", [
            {"pid": "P1", "burst_time": 7, "priority": 2, "arrival_time": 0, "trust": 2, "acl": ["cpu", "mem"]},
            {"pid": "P2", "burst_time": 4, "priority": 1, "arrival_time": 1, "trust": 1, "acl": ["cpu"]},
            {"pid": "P3", "burst_time": 9, "priority": 3, "arrival_time": 2, "trust": 3, "acl": ["cpu", "mem"]},
        ])
        quantum = int(data.get("quantum", 3))
        scheduler_type = data.get("scheduler", "round_robin")
        paging_policy = data.get("paging_policy", "lru")
        num_frames = int(data.get("num_frames", 6))
        page_size = int(data.get("page_size", 4096))
        seed = data.get("seed")

        sim_id = str(uuid.uuid4())[:8]
        logger = SimulationLogger(simulation_id=sim_id, artifacts_dir=artifacts_dir)
        pipeline = SimulationPipeline(
            scheduler=scheduler_type,
            quantum=quantum,
            paging_policy=paging_policy,
            num_frames=num_frames,
            page_size=page_size,
            logger=logger,
            seed=seed,
        )

        try:
            result = pipeline.run(processes)
        except TypeError as e:
            # Likely bad payload (e.g., wrong types for trust/acl)
            return jsonify({"error": str(e)}), 400
        except Exception as e:
            return jsonify({"error": "simulation failed", "detail": str(e)}), 500

        gantt_path = artifacts_dir / f"gantt_{sim_id}.png"
        memmap_path = artifacts_dir / f"memmap_{sim_id}.png"

        render_gantt_chart(result["scheduling_timeline"], save_path=gantt_path)
        render_memory_map(result["memory_snapshots"], num_frames=num_frames, save_path=memmap_path)

        response = {
            "simulation_id": sim_id,
            "scheduler": scheduler_type,
            "paging_policy": paging_policy,
            "stats": result["stats"],
            "logs": logger.to_dict(),
            "artifacts": {
                "gantt": f"/artifact/{gantt_path.name}",
                "memory_map": f"/artifact/{memmap_path.name}",
            },
        }
        return jsonify(response)

    @app.get("/artifact/<name>")
    def get_artifact(name: str):
        project_root_local = Path(__file__).resolve().parents[1]
        path = project_root_local / "artifacts" / name
        if not path.exists():
            return jsonify({"error": "artifact not found", "name": name}), 404
        return send_file(str(path), mimetype="image/png")

    return app
