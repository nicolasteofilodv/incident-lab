#!/usr/bin/env python3
"""JSONL log investigation CLI for Incident Lab portfolio project."""
import argparse
import json
from collections import Counter
from pathlib import Path

ERROR_LEVELS = {"ERROR", "CRITICAL"}


def load_logs(path):
    events = []
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Linha {line_no}: JSON inválido: {exc.msg}") from exc
            if not isinstance(item, dict):
                raise ValueError(f"Linha {line_no}: esperado objeto JSON")
            events.append(item)
    return events


def summarize(events):
    levels = Counter(str(e.get("level", "UNKNOWN")).upper() for e in events)
    services = Counter(str(e.get("service", "unknown")) for e in events)
    return {"total": len(events), "levels": levels, "services": services,
            "errors": [e for e in events if str(e.get("level", "")).upper() in ERROR_LEVELS]}


def investigate(events, request_id=None, contains=None):
    filtered = events
    if request_id:
        filtered = [e for e in filtered if str(e.get("request_id", "")) == request_id]
    if contains:
        term = contains.casefold()
        filtered = [e for e in filtered if term in json.dumps(e, ensure_ascii=False).casefold()]
    return sorted(filtered, key=lambda e: str(e.get("timestamp", "")))


def make_report(events, request_id=None, contains=None):
    results = investigate(events, request_id, contains)
    filter_desc = f"request_id={request_id}" if request_id else (f'texto="{contains}"' if contains else "todos os eventos")
    lines = ["# Relatório de investigação", "", f"**Filtro:** {filter_desc}", f"**Eventos:** {len(results)}", "", "## Timeline", ""]
    if not results:
        lines.append("Nenhum evento correspondente encontrado.")
    for e in results:
        lines.append(f"- **{e.get('timestamp', 'sem timestamp')}** `{str(e.get('level', 'UNKNOWN')).upper()}` `{e.get('service', 'unknown')}` — {e.get('message', '(sem mensagem)')}")
        for key in ("request_id", "path", "status_code", "error", "duration_ms"):
            if key in e:
                lines.append(f"  - {key}: `{e[key]}`")
    errors = [e for e in results if str(e.get("level", "")).upper() in ERROR_LEVELS]
    lines += ["", "## Evidências", "", f"- Eventos de erro: **{len(errors)}**"]
    statuses = Counter(str(e["status_code"]) for e in results if "status_code" in e)
    if statuses:
        lines.append(f"- Status encontrados: `{dict(statuses)}`")
    lines += ["", "## Hipótese (não confirmada)", "", "A timeline sugere investigar a dependência ou serviço que registra o primeiro erro. A ferramenta não conclui causa raiz automaticamente.", "", "## Próximos passos", "", "- Comparar com requisições bem-sucedidas no mesmo período.", "- Conferir métricas e logs da dependência.", "- Registrar impacto, mitigação, causa raiz confirmada e ações preventivas no ticket."]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Analisa logs JSONL e cria relatório de investigação.")
    parser.add_argument("logfile")
    parser.add_argument("--request-id")
    parser.add_argument("--contains")
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("--output", help="Destino Markdown para o relatório")
    args = parser.parse_args()
    try:
        events = load_logs(args.logfile)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.summary:
        s = summarize(events)
        print(f"Total: {s['total']} | Níveis: {dict(s['levels'])} | Serviços: {dict(s['services'])} | Erros: {len(s['errors'])}")
    report = make_report(events, args.request_id, args.contains)
    if args.output:
        dest = Path(args.output)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(report + "\n", encoding="utf-8")
        print(f"Relatório salvo em: {dest}")
    elif not args.summary:
        print(report)

if __name__ == "__main__":
    main()
