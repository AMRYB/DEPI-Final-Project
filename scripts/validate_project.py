from __future__ import annotations
import csv
import json
import py_compile
import sys
import tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.eurosat_pipeline import run_pipeline
REQUIRED_FILES = ['README.md', 'config/eurosat_pipeline_config.json', 'docs/data_engineering_architecture.md', 'docs/eurosat_data_dictionary.md', 'docs/kaggle_run_guide.md', 'notebooks/eurosat_efficientnetv2_kaggle.ipynb', 'pipelines/eurosat_medallion_pipeline.json', 'reports/eurosat_metrics.json', 'reports/classification_report.csv', 'reports/data_engineering_validation.md', 'reports/final_report.md', 'src/eurosat_predict.py', 'app/streamlit_app.py', 'models/README.md', 'requirements.txt', 'requirements-kaggle.txt', 'requirements-app.txt', 'scripts/validate_model_artifacts.py']

def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)

def load_json(relative_path: str):
    return json.loads((ROOT / relative_path).read_text(encoding='utf-8'))

def validate_required_files() -> None:
    missing = [path for path in REQUIRED_FILES if not (ROOT / path).exists()]
    assert_true(not missing, f'Missing required files: {missing}')

def validate_notebook() -> None:
    notebook = load_json('notebooks/eurosat_efficientnetv2_kaggle.ipynb')
    cells = notebook.get('cells', [])
    assert_true(notebook.get('nbformat') == 4, 'Notebook must be nbformat v4')
    assert_true(len(cells) >= 15, 'Notebook should contain the full training workflow')
    code_cells = [cell for cell in cells if cell.get('cell_type') == 'code']
    assert_true(len(code_cells) >= 10, 'Notebook should contain executable code cells')
    errors = []
    for index, cell in enumerate(code_cells, start=1):
        for output in cell.get('outputs', []):
            if output.get('output_type') == 'error':
                errors.append((index, output.get('ename'), output.get('evalue')))
    assert_true(not errors, f'Notebook contains error outputs: {errors}')

def validate_metrics() -> None:
    metrics = load_json('reports/eurosat_metrics.json')
    assert_true(metrics['image_count'] == 27000, 'Unexpected image count')
    assert_true(metrics['num_classes'] == 10, 'Unexpected class count')
    assert_true(metrics['split'] == {'train': 18900, 'validation': 4050, 'test': 4050}, 'Unexpected split')
    assert_true(metrics['best_validation_accuracy'] >= 0.97, 'Validation accuracy below target')
    assert_true(metrics['test_accuracy'] >= 0.96, 'Test accuracy below target')
    assert_true(metrics['tta_test_accuracy'] >= 0.965, 'TTA accuracy below target')
    assert_true(metrics['test_top3_accuracy'] >= 0.998, 'Top-3 accuracy below target')
    assert_true(len(metrics['class_report']) == 10, 'Class report must include 10 classes')
    assert_true(sum((row['support'] for row in metrics['class_report'])) == metrics['split']['test'], 'Class supports must sum to test set size')

def validate_classification_report_csv() -> None:
    with (ROOT / 'reports/classification_report.csv').open(newline='', encoding='utf-8') as handle:
        rows = list(csv.DictReader(handle))
    assert_true(len(rows) == 10, 'CSV classification report must include 10 classes')
    assert_true({row['class_name'] for row in rows} == {'AnnualCrop', 'Forest', 'HerbaceousVegetation', 'Highway', 'Industrial', 'Pasture', 'PermanentCrop', 'Residential', 'River', 'SeaLake'}, 'CSV class names are incomplete')

def validate_docs() -> None:
    readme = (ROOT / 'README.md').read_text(encoding='utf-8')
    report = (ROOT / 'reports/final_report.md').read_text(encoding='utf-8')
    guide = (ROOT / 'docs/kaggle_run_guide.md').read_text(encoding='utf-8')
    architecture = (ROOT / 'docs/data_engineering_architecture.md').read_text(encoding='utf-8')
    for expected in ['Bronze', 'Silver', 'Gold', 'src/eurosat_pipeline.py', '96.72%']:
        assert_true(expected in readme, f'README missing {expected}')
    assert_true('data engineering pipeline' in report.lower(), 'Final report missing data engineering framing')
    assert_true('97.11%' in report and '96.17%' in report, 'Final report missing core metrics')
    assert_true('apollo2506/eurosat-dataset' in guide, 'Kaggle guide missing dataset slug')
    assert_true('medallion architecture' in architecture.lower(), 'Architecture doc missing medallion framing')

def validate_pipeline_definition() -> None:
    config = load_json('config/eurosat_pipeline_config.json')
    pipeline = load_json('pipelines/eurosat_medallion_pipeline.json')
    assert_true(config['dataset']['slug'] == 'apollo2506/eurosat-dataset', 'Config dataset slug mismatch')
    assert_true(config['dataset']['expected_image_count'] == 27000, 'Config image count mismatch')
    assert_true(len(config['dataset']['expected_classes']) == 10, 'Config should include 10 expected classes')
    assert_true(len(pipeline['activities']) >= 6, 'Pipeline definition should include all major stages')
    assert_true({'bronze', 'silver', 'gold'}.issubset({activity['layer'] for activity in pipeline['activities']}), 'Pipeline definition must include bronze, silver, and gold layers')

def create_sample_dataset(root: Path) -> Path:
    dataset_root = root / 'EuroSAT' / '2750'
    for class_name in ['AnnualCrop', 'Forest', 'River']:
        class_dir = dataset_root / class_name
        class_dir.mkdir(parents=True, exist_ok=True)
        for index in range(4):
            (class_dir / f'{class_name}_{index}.jpg').write_bytes(f'{class_name}-{index}'.encode('utf-8'))
    return dataset_root

def validate_sample_pipeline_run() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        input_root = create_sample_dataset(root)
        output_dir = root / 'pipeline_output'
        outputs = run_pipeline(input_root, output_dir, ROOT / 'reports/eurosat_metrics.json')
        for path in outputs.values():
            if path.endswith('2750'):
                continue
            assert_true(Path(path).exists(), f'Missing pipeline output: {path}')
        quality = json.loads((output_dir / 'silver' / 'data_quality_report.json').read_text(encoding='utf-8'))
        summary = json.loads((output_dir / 'gold' / 'dataset_summary.json').read_text(encoding='utf-8'))
        kpis = json.loads((output_dir / 'gold' / 'project_kpis.json').read_text(encoding='utf-8'))
        assert_true(quality['passed'], 'Sample pipeline quality gate failed')
        assert_true(summary['row_count'] == 12, 'Sample pipeline summary row count mismatch')
        assert_true(summary['class_count'] == 3, 'Sample pipeline summary class count mismatch')
        assert_true(kpis['tta_test_accuracy'] == 0.96716, 'Gold KPI did not include model metrics')

def validate_python_syntax() -> None:
    for relative_path in ['src/eurosat_pipeline.py', 'src/eurosat_predict.py', 'app/streamlit_app.py', 'scripts/validate_model_artifacts.py', 'scripts/validate_submission_package.py', 'scripts/validate_project.py', 'scripts/build_static_dashboard.py']:
        py_compile.compile(str(ROOT / relative_path), doraise=True)

def main() -> None:
    checks = [validate_required_files, validate_notebook, validate_metrics, validate_classification_report_csv, validate_docs, validate_pipeline_definition, validate_sample_pipeline_run, validate_python_syntax]
    for check in checks:
        check()
        print(f'OK: {check.__name__}')
    print('Project validation passed.')
if __name__ == '__main__':
    main()
