from pathlib import Path

from src.monitor import collect_health_report, top_subdirectories_gb


def test_top_subdirectories_ordering(tmp_path: Path):
    big = tmp_path / "big_folder"
    small = tmp_path / "small_folder"
    big.mkdir()
    small.mkdir()
    (big / "blob.bin").write_bytes(b"x" * 200_000)
    (small / "tiny.bin").write_bytes(b"x" * 1_000)

    ranked = top_subdirectories_gb(tmp_path, limit=2)
    assert len(ranked) == 2
    assert ranked[0].path.endswith("big_folder")


def test_collect_health_report_demo(tmp_path: Path):
    report = collect_health_report(disk_mount=tmp_path, scan_dir=tmp_path, demo=True)
    assert report.disk_total_gb > 0
    assert "worker-sync.service" in report.services
