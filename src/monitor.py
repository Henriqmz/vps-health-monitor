from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class DirUsage:
    path: str
    size_gb: float


@dataclass(frozen=True)
class HealthReport:
    disk_total_gb: float
    disk_used_gb: float
    disk_free_gb: float
    disk_used_pct: float
    top_directories: list[DirUsage]
    services: dict[str, str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "disk_total_gb": self.disk_total_gb,
            "disk_used_gb": self.disk_used_gb,
            "disk_free_gb": self.disk_free_gb,
            "disk_used_pct": self.disk_used_pct,
            "top_directories": [asdict(d) for d in self.top_directories],
            "services": self.services,
        }


def compute_directory_size_bytes(directory: Path) -> int:
    total = 0
    for root, _, files in os.walk(directory):
        for fname in files:
            fpath = Path(root) / fname
            try:
                if not fpath.is_symlink():
                    total += fpath.stat().st_size
            except OSError:
                continue
    return total


def top_subdirectories_gb(base_dir: Path, limit: int = 5) -> list[DirUsage]:
    results: list[DirUsage] = []
    if not base_dir.exists():
        return results
    for entry in base_dir.iterdir():
        if entry.is_dir():
            size_bytes = compute_directory_size_bytes(entry)
            results.append(DirUsage(path=str(entry), size_gb=round(size_bytes / (1024**3), 4)))
    results.sort(key=lambda x: x.size_gb, reverse=True)
    return results[:limit]


def check_systemd_services(service_names: list[str], demo: bool = False) -> dict[str, str]:
    if demo or os.name == "nt":
        return {name: "active (demo)" for name in service_names}
    statuses: dict[str, str] = {}
    for name in service_names:
        proc = subprocess.run(["systemctl", "is-active", name], capture_output=True, text=True, check=False)
        statuses[name] = proc.stdout.strip() or "inactive"
    return statuses


def collect_health_report(
    disk_mount: Path = Path("."),
    scan_dir: Path = Path("."),
    service_names: list[str] | None = None,
    demo: bool = False,
) -> HealthReport:
    usage = shutil.disk_usage(disk_mount)
    gb = 1024**3
    total = round(usage.total / gb, 2)
    used = round(usage.used / gb, 2)
    free = round(usage.free / gb, 2)
    pct = round((usage.used / usage.total) * 100.0, 1) if usage.total else 0.0
    return HealthReport(
        disk_total_gb=total,
        disk_used_gb=used,
        disk_free_gb=free,
        disk_used_pct=pct,
        top_directories=top_subdirectories_gb(scan_dir, limit=5),
        services=check_systemd_services(service_names or ["worker-sync.service", "analytics-dashboard.service"], demo=demo),
    )
