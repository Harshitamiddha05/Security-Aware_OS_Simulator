from app.simulator.pipeline import SimulationPipeline
from app.simulator.logging_system import SimulationLogger
from pathlib import Path


def test_smoke():
    logger = SimulationLogger(simulation_id="test", artifacts_dir=Path("artifacts"))
    pipeline = SimulationPipeline(
        scheduler="round_robin",
        quantum=2,
        paging_policy="lru",
        num_frames=4,
        page_size=4096,
        logger=logger,
        seed=42,
    )
    result = pipeline.run([
        {"pid": "P1", "burst_time": 5, "priority": 2, "arrival_time": 0, "trust": 2, "acl": ["cpu", "mem"]},
        {"pid": "P2", "burst_time": 3, "priority": 1, "arrival_time": 1, "trust": 1, "acl": ["cpu"]},
    ])
    assert "stats" in result and result["stats"]["total_time"] >= 1


if __name__ == "__main__":
    test_smoke()
    print("OK")
