# VPS Health Monitor & Disk Auditor

Utilitário leve em Python (zero dependências externas) para monitoramento de servidores Linux/VPS e estações locais: verifica **espaço em disco, ranking das maiores pastas em GB, status de serviços `systemd`** e exporta o relatório tanto para terminal formatado quanto em **JSON** (ideal para integrações ou alertas).

## Recursos

- **Auditoria de Disco em GB:** escaneia diretórios configurados e exibe o Top N de maiores pastas em GB (prevenindo lotação silenciosa por logs ou caches).
- **Verificação de Serviços:** consulta `systemctl is-active` em Linux ou roda em modo `--demo` no Windows/macOS.
- **Saída Estruturada (`--json`):** fácil de plugar em alertas Telegram, Grafana ou dashboards internos.

## Como Executar

```bash
python -m src.cli --demo
python -m src.cli --demo --json
pytest -v
```
