from __future__ import annotations
import argparse
import csv
import html
import json
from pathlib import Path

def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))

def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline='', encoding='utf-8') as handle:
        return list(csv.DictReader(handle))

def percent(value) -> str:
    if value is None:
        return 'N/A'
    return f'{float(value) * 100:.2f}%'

def table(headers: list[str], rows: list[list[object]]) -> str:
    header_html = ''.join((f'<th>{html.escape(header)}</th>' for header in headers))
    body = []
    for row in rows:
        body.append('<tr>' + ''.join((f'<td>{html.escape(str(value))}</td>' for value in row)) + '</tr>')
    return f"<table><thead><tr>{header_html}</tr></thead><tbody>{''.join(body)}</tbody></table>"

def build_dashboard(pipeline_output: Path, output_path: Path) -> Path:
    gold_dir = pipeline_output / 'gold'
    summary = read_json(gold_dir / 'dataset_summary.json')
    kpis = read_json(gold_dir / 'project_kpis.json')
    class_distribution = read_csv(gold_dir / 'class_distribution.csv')
    model_performance = read_csv(gold_dir / 'model_performance_by_class.csv')
    class_rows = [[row['class_name'], row['train_count'], row['validation_count'], row['test_count'], row['total_count']] for row in class_distribution]
    performance_rows = [[row['class_name'], f"{float(row['precision']):.4f}", f"{float(row['recall']):.4f}", f"{float(row['f1_score']):.4f}", row['support']] for row in model_performance]
    cards = [('Images', kpis['dataset_images']), ('Classes', kpis['dataset_classes']), ('Best validation accuracy', percent(kpis['best_validation_accuracy'])), ('Test accuracy', percent(kpis['test_accuracy'])), ('TTA test accuracy', percent(kpis['tta_test_accuracy'])), ('Top-3 accuracy', percent(kpis['test_top3_accuracy']))]
    cards_html = ''.join((f"<section class='card'><span>{html.escape(label)}</span><strong>{html.escape(str(value))}</strong></section>" for label, value in cards))
    document = f"""<!doctype html>\n<html lang="en">\n<head>\n  <meta charset="utf-8">\n  <meta name="viewport" content="width=device-width, initial-scale=1">\n  <title>EuroSAT Data Engineering Dashboard</title>\n  <style>\n    body {{ font-family: Arial, sans-serif; margin: 0; background: #f6f8fb; color: #1f2937; }}\n    header {{ background: #0f172a; color: white; padding: 28px 40px; }}\n    main {{ padding: 28px 40px; max-width: 1180px; margin: 0 auto; }}\n    h1, h2 {{ margin: 0 0 14px; }}\n    p {{ line-height: 1.6; }}\n    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 14px; margin: 22px 0; }}\n    .card {{ background: white; border: 1px solid #e5e7eb; border-radius: 8px; padding: 16px; }}\n    .card span {{ display: block; color: #64748b; font-size: 13px; margin-bottom: 8px; }}\n    .card strong {{ font-size: 24px; }}\n    table {{ width: 100%; border-collapse: collapse; background: white; border: 1px solid #e5e7eb; margin-bottom: 28px; }}\n    th, td {{ padding: 10px 12px; border-bottom: 1px solid #e5e7eb; text-align: left; }}\n    th {{ background: #e2e8f0; }}\n    footer {{ color: #64748b; padding: 24px 40px 40px; max-width: 1180px; margin: 0 auto; }}\n  </style>\n</head>\n<body>\n  <header>\n    <h1>EuroSAT Data Engineering Dashboard</h1>\n    <p>Bronze/Silver/Gold pipeline summary with downstream model KPIs.</p>\n  </header>\n  <main>\n    <h2>Project KPIs</h2>\n    <div class="grid">{cards_html}</div>\n    <h2>Dataset Summary</h2>\n    <p>Generated at: {html.escape(summary.get('generated_at_utc', 'N/A'))}</p>\n    <p>Splits: {html.escape(json.dumps(summary.get('splits', {}), sort_keys=True))}</p>\n    <h2>Class Distribution</h2>\n    {table(['Class', 'Train', 'Validation', 'Test', 'Total'], class_rows)}\n    <h2>Model Performance By Class</h2>\n    {table(['Class', 'Precision', 'Recall', 'F1-score', 'Support'], performance_rows)}\n  </main>\n  <footer>\n    Built from Gold outputs under {html.escape(str(gold_dir))}.\n  </footer>\n</body>\n</html>\n"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(document, encoding='utf-8')
    return output_path

def main() -> None:
    parser = argparse.ArgumentParser(description='Build an HTML dashboard from EuroSAT Gold outputs.')
    parser.add_argument('--pipeline-output', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    output = build_dashboard(args.pipeline_output, args.output)
    print(output)
if __name__ == '__main__':
    main()
