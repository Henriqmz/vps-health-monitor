from __future__ import annotations

import argparse
import json
from pathlib import Path

from .monitor import collect_health_report
from .server import run_studio


def main() -> None:
    parser = argparse.ArgumentParser(description="VPS Health Monitor & Disk Auditor")
    parser.add_argument("--demo", action="store_true", help="Executa em modo demonstração multiplataforma")
    parser.add_argument("--json", action="store_true", help="Imprime saída em JSON estruturado")
    parser.add_argument("--scan-dir", default=".", help="Diretório base para auditoria de pastas")
    parser.add_argument("--serve", action="store_true", help="Inicia o console web de monitoramento")
    parser.add_argument("--port", type=int, default=8027, help="Porta do console web (padrão: 8027)")
    args = parser.parse_args()

    if args.serve:
        run_studio(scan_dir=Path(args.scan_dir), port=args.port)
        return

    report = collect_health_report(scan_dir=Path(args.scan_dir), demo=args.demo)
    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
        return

    print("=" * 56)
    print(" VPS HEALTH MONITOR — RESUMO DE RECURSOS")
    print("=" * 56)
    print(f" Disco: {report.disk_free_gb:.2f} GB livres de {report.disk_total_gb:.2f} GB ({report.disk_used_pct:.1f}% usado)")
    print(" Serviços:")
    for svc, status in report.services.items():
        print(f"   • {svc}: {status}")
    print(" Maiores pastas:")
    for item in report.top_directories:
        print(f"   • {item.path}: {item.size_gb:.4f} GB")
    print("=" * 56)


if __name__ == "__main__":
    main()
