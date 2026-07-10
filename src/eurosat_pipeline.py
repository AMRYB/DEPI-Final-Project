from __future__ import annotations
import argparse
import csv
import hashlib
import json
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp'}
EXPECTED_CLASSES = {'AnnualCrop', 'Forest', 'HerbaceousVegetation', 'Highway', 'Industrial', 'Pasture', 'PermanentCrop', 'Residential', 'River', 'SeaLake'}

@dataclass(frozen=True)
class PipelinePaths:
    output_dir: Path

    @property
    def bronze_dir(self) -> Path:
        return self.output_dir / 'bronze'

    @property
    def silver_dir(self) -> Path:
        return self.output_dir / 'silver'

    @property
    def gold_dir(self) -> Path:
        return self.output_dir / 'gold'

    @property
    def manifest_path(self) -> Path:
        return self.bronze_dir / 'image_manifest.csv'

    @property
    def quality_report_path(self) -> Path:
        return self.silver_dir / 'data_quality_report.json'

    @property
    def split_path(self) -> Path:
        return self.silver_dir / 'dataset_split.csv'

    @property
    def dataset_summary_path(self) -> Path:
        return self.gold_dir / 'dataset_summary.json'

    @property
    def class_counts_path(self) -> Path:
        return self.gold_dir / 'class_distribution.csv'

    @property
    def model_performance_path(self) -> Path:
        return self.gold_dir / 'model_performance_by_class.csv'

    @property
    def kpis_path(self) -> Path:
        return self.gold_dir / 'project_kpis.json'

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

def ensure_dirs(paths: PipelinePaths) -> None:
    for folder in [paths.bronze_dir, paths.silver_dir, paths.gold_dir]:
        folder.mkdir(parents=True, exist_ok=True)

def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline='', encoding='utf-8') as handle:
        return list(csv.DictReader(handle))

def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding='utf-8')

def count_images(folder: Path) -> int:
    return sum((1 for file_path in folder.rglob('*') if file_path.suffix.lower() in IMAGE_EXTENSIONS))

def find_dataset_root(input_root: Path) -> Path:
    if not input_root.exists():
        raise FileNotFoundError(f'Input root does not exist: {input_root}')
    candidates: list[tuple[int, int, str]] = []
    folders = [input_root] + [folder for folder in input_root.rglob('*') if folder.is_dir()]
    for folder in folders:
        class_dirs = [child for child in folder.iterdir() if child.is_dir()]
        counts = [count_images(class_dir) for class_dir in class_dirs]
        non_empty_counts = [count for count in counts if count > 0]
        if len(non_empty_counts) >= 2:
            candidates.append((sum(non_empty_counts), len(non_empty_counts), str(folder)))
    if not candidates:
        raise FileNotFoundError(f'No class-folder image dataset found under {input_root}')
    candidates.sort(reverse=True)
    return Path(candidates[0][2])

def image_id(source_path: Path) -> str:
    digest = hashlib.sha1(str(source_path).encode('utf-8')).hexdigest()
    return digest[:16]

def build_bronze_manifest(dataset_root: Path, output_dir: Path, source_system: str='kaggle_eurosat') -> Path:
    paths = PipelinePaths(output_dir)
    ensure_dirs(paths)
    ingested_at = utc_now()
    rows = []
    for class_dir in sorted((child for child in dataset_root.iterdir() if child.is_dir())):
        for file_path in sorted(class_dir.rglob('*')):
            if file_path.suffix.lower() not in IMAGE_EXTENSIONS:
                continue
            stat = file_path.stat()
            rows.append({'image_id': image_id(file_path), 'source_system': source_system, 'class_name': class_dir.name, 'file_name': file_path.name, 'file_extension': file_path.suffix.lower(), 'file_size_bytes': stat.st_size, 'source_path': str(file_path), 'ingested_at_utc': ingested_at})
    write_csv(paths.manifest_path, rows, ['image_id', 'source_system', 'class_name', 'file_name', 'file_extension', 'file_size_bytes', 'source_path', 'ingested_at_utc'])
    return paths.manifest_path

def validate_bronze_manifest(manifest_path: Path, output_dir: Path) -> Path:
    paths = PipelinePaths(output_dir)
    rows = read_csv(manifest_path)
    ids = [row['image_id'] for row in rows]
    class_counts = Counter((row['class_name'] for row in rows))
    missing_files = [row['source_path'] for row in rows if not Path(row['source_path']).exists()]
    empty_files = [row['source_path'] for row in rows if int(row['file_size_bytes']) <= 0]
    duplicate_ids = sorted((image for image, count in Counter(ids).items() if count > 1))
    observed_classes = set(class_counts)
    report = {'generated_at_utc': utc_now(), 'row_count': len(rows), 'class_count': len(observed_classes), 'class_distribution': dict(sorted(class_counts.items())), 'missing_file_count': len(missing_files), 'empty_file_count': len(empty_files), 'duplicate_image_id_count': len(duplicate_ids), 'unexpected_classes': sorted(observed_classes - EXPECTED_CLASSES), 'missing_expected_classes': sorted(EXPECTED_CLASSES - observed_classes), 'passed': bool(rows) and (not missing_files) and (not empty_files) and (not duplicate_ids) and (len(observed_classes) >= 2)}
    write_json(paths.quality_report_path, report)
    return paths.quality_report_path

def split_counts(total: int, train_ratio: float, validation_ratio: float) -> tuple[int, int, int]:
    train_count = round(total * train_ratio)
    validation_count = round(total * validation_ratio)
    if train_count + validation_count > total:
        validation_count = max(0, total - train_count)
    test_count = total - train_count - validation_count
    return (train_count, validation_count, test_count)

def create_silver_split(manifest_path: Path, output_dir: Path, train_ratio: float=0.7, validation_ratio: float=0.15, seed: int=42) -> Path:
    paths = PipelinePaths(output_dir)
    rows = read_csv(manifest_path)
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row['class_name']].append(row)
    split_rows = []
    rng = random.Random(seed)
    for class_name in sorted(grouped):
        class_rows = list(grouped[class_name])
        rng.shuffle(class_rows)
        train_count, validation_count, _ = split_counts(len(class_rows), train_ratio, validation_ratio)
        for index, row in enumerate(class_rows):
            if index < train_count:
                split_name = 'train'
            elif index < train_count + validation_count:
                split_name = 'validation'
            else:
                split_name = 'test'
            split_rows.append({'image_id': row['image_id'], 'class_name': class_name, 'split': split_name, 'source_path': row['source_path']})
    split_rows.sort(key=lambda row: (row['split'], row['class_name'], row['image_id']))
    write_csv(paths.split_path, split_rows, ['image_id', 'class_name', 'split', 'source_path'])
    return paths.split_path

def load_model_metrics(metrics_path: Path | None) -> dict:
    if metrics_path is None or not metrics_path.exists():
        return {}
    return json.loads(metrics_path.read_text(encoding='utf-8'))

def build_gold_analytics(split_path: Path, output_dir: Path, metrics_path: Path | None=None) -> dict[str, Path]:
    paths = PipelinePaths(output_dir)
    split_rows = read_csv(split_path)
    metrics = load_model_metrics(metrics_path)
    class_split_counts = Counter(((row['class_name'], row['split']) for row in split_rows))
    class_names = sorted({row['class_name'] for row in split_rows})
    class_rows = []
    for class_name in class_names:
        train_count = class_split_counts[class_name, 'train']
        validation_count = class_split_counts[class_name, 'validation']
        test_count = class_split_counts[class_name, 'test']
        class_rows.append({'class_name': class_name, 'train_count': train_count, 'validation_count': validation_count, 'test_count': test_count, 'total_count': train_count + validation_count + test_count})
    write_csv(paths.class_counts_path, class_rows, ['class_name', 'train_count', 'validation_count', 'test_count', 'total_count'])
    model_rows = []
    for row in metrics.get('class_report', []):
        model_rows.append({'class_name': row['class_name'], 'precision': row['precision'], 'recall': row['recall'], 'f1_score': row['f1_score'], 'support': row['support']})
    write_csv(paths.model_performance_path, model_rows, ['class_name', 'precision', 'recall', 'f1_score', 'support'])
    split_counts_by_name = Counter((row['split'] for row in split_rows))
    summary = {'generated_at_utc': utc_now(), 'dataset_name': 'EuroSAT RGB', 'row_count': len(split_rows), 'class_count': len(class_names), 'splits': dict(sorted(split_counts_by_name.items())), 'classes': class_names}
    write_json(paths.dataset_summary_path, summary)
    kpis = {'generated_at_utc': utc_now(), 'pipeline_layers': ['bronze', 'silver', 'gold'], 'dataset_images': len(split_rows), 'dataset_classes': len(class_names), 'test_accuracy': metrics.get('test_accuracy'), 'tta_test_accuracy': metrics.get('tta_test_accuracy'), 'test_top3_accuracy': metrics.get('test_top3_accuracy'), 'best_validation_accuracy': metrics.get('best_validation_accuracy')}
    write_json(paths.kpis_path, kpis)
    return {'dataset_summary': paths.dataset_summary_path, 'class_distribution': paths.class_counts_path, 'model_performance': paths.model_performance_path, 'project_kpis': paths.kpis_path}

def run_pipeline(input_root: Path, output_dir: Path, metrics_path: Path | None=None) -> dict[str, str]:
    dataset_root = find_dataset_root(input_root)
    manifest_path = build_bronze_manifest(dataset_root, output_dir)
    quality_report_path = validate_bronze_manifest(manifest_path, output_dir)
    quality = json.loads(quality_report_path.read_text(encoding='utf-8'))
    if not quality['passed']:
        raise ValueError(f'Data quality checks failed. See {quality_report_path}')
    split_path = create_silver_split(manifest_path, output_dir)
    gold_outputs = build_gold_analytics(split_path, output_dir, metrics_path)
    outputs = {'dataset_root': str(dataset_root), 'bronze_manifest': str(manifest_path), 'silver_quality_report': str(quality_report_path), 'silver_split': str(split_path)}
    outputs.update({name: str(path) for name, path in gold_outputs.items()})
    return outputs

def main() -> None:
    parser = argparse.ArgumentParser(description='Run the EuroSAT medallion data engineering pipeline.')
    parser.add_argument('--input-root', required=True, type=Path, help='Dataset root or /kaggle/input mount.')
    parser.add_argument('--output-dir', default=Path('outputs/eurosat_pipeline'), type=Path, help='Pipeline output folder.')
    parser.add_argument('--metrics', default=Path('reports/eurosat_metrics.json'), type=Path, help='Optional model metrics JSON to join into gold analytics.')
    args = parser.parse_args()
    outputs = run_pipeline(args.input_root, args.output_dir, args.metrics)
    print(json.dumps(outputs, indent=2))
if __name__ == '__main__':
    main()
