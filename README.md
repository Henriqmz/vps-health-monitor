# VPS Health Monitor & Disk Auditor

![Interface VPS Health Monitor](docs/preview.png)

Utilitário leve em Python (zero dependências externas, com **Console Web em `--serve`** e CLI) para monitoramento de servidores Linux/VPS e estações locais: verifica **espaço em disco, ranking das maiores pastas em GB, status de serviços `systemd`** e exporta o relatório tanto para terminal formatado quanto em **JSON**.

## Recursos

- **Auditoria de Disco em GB:** escaneia diretórios configurados e exibe o Top N de maiores pastas em GB (prevenindo lotação silenciosa por logs ou caches).
- **Verificação de Serviços:** consulta `systemctl is-active` em Linux ou roda em modo `--demo` no Windows/macOS.
- **Saída Estruturada (`--json`):** fácil de plugar em alertas Telegram, Grafana ou dashboards internos.

## Como Executar

```bash
python -m src.cli --serve   # Abre o Console Web em http://127.0.0.1:8027
python -m src.cli --demo
python -m src.cli --demo --json
pytest -v
```
