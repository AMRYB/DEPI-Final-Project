import json
from pathlib import Path
from src.eurosat_pipeline import run_pipeline
from src.eurosat_predict import load_label_map, top_k_predictions
ROOT = Path(__file__).resolve().parents[1]

def test_eurosat_metrics_are_final_quality():
    metrics = json.loads((ROOT / 'reports/eurosat_metrics.json').read_text(encoding='utf-8'))
    assert metrics['image_count'] == 27000
    assert metrics['num_classes'] == 10
    assert metrics['split']['test'] == 4050
    assert metrics['best_validation_accuracy'] >= 0.97
    assert metrics['test_accuracy'] >= 0.96
    assert metrics['tta_test_accuracy'] >= 0.965
    assert len(metrics['class_report']) == 10

def test_notebook_has_no_error_outputs():
    notebook = json.loads((ROOT / 'notebooks/eurosat_efficientnetv2_kaggle.ipynb').read_text(encoding='utf-8'))
    errors = [output for cell in notebook['cells'] for output in cell.get('outputs', []) if output.get('output_type') == 'error']
    assert errors == []

def test_label_map_loader_supports_both_common_formats(tmp_path):
    class_to_index = tmp_path / 'class_to_index.json'
    index_to_class = tmp_path / 'index_to_class.json'
    class_to_index.write_text(json.dumps({'Forest': 1, 'SeaLake': 9}), encoding='utf-8')
    index_to_class.write_text(json.dumps({'1': 'Forest', '9': 'SeaLake'}), encoding='utf-8')
    assert load_label_map(class_to_index) == {1: 'Forest', 9: 'SeaLake'}
    assert load_label_map(index_to_class) == {1: 'Forest', 9: 'SeaLake'}

def test_top_k_predictions_are_sorted():
    labels = {0: 'AnnualCrop', 1: 'Forest', 2: 'SeaLake'}
    predictions = top_k_predictions([0.1, 0.7, 0.2], labels, top_k=2)
    assert predictions == [{'class_name': 'Forest', 'probability': 0.7}, {'class_name': 'SeaLake', 'probability': 0.2}]

def test_medallion_pipeline_generates_bronze_silver_gold(tmp_path):
    dataset_root = tmp_path / 'EuroSAT' / '2750'
    for class_name in ['AnnualCrop', 'Forest', 'River']:
        class_dir = dataset_root / class_name
        class_dir.mkdir(parents=True)
        for index in range(4):
            (class_dir / f'{class_name}_{index}.jpg').write_bytes(b'fake-image')
    output_dir = tmp_path / 'pipeline_output'
    outputs = run_pipeline(dataset_root, output_dir, ROOT / 'reports/eurosat_metrics.json')
    assert Path(outputs['bronze_manifest']).exists()
    assert Path(outputs['silver_quality_report']).exists()
    assert Path(outputs['silver_split']).exists()
    assert Path(outputs['dataset_summary']).exists()
    assert Path(outputs['class_distribution']).exists()
    assert Path(outputs['model_performance']).exists()
    assert Path(outputs['project_kpis']).exists()
    quality = json.loads((output_dir / 'silver' / 'data_quality_report.json').read_text(encoding='utf-8'))
    summary = json.loads((output_dir / 'gold' / 'dataset_summary.json').read_text(encoding='utf-8'))
    kpis = json.loads((output_dir / 'gold' / 'project_kpis.json').read_text(encoding='utf-8'))
    assert quality['passed'] is True
    assert summary['row_count'] == 12
    assert summary['class_count'] == 3
    assert kpis['dataset_images'] == 12
    assert kpis['tta_test_accuracy'] == 0.96716

def test_pipeline_definition_contains_data_engineering_layers():
    pipeline = json.loads((ROOT / 'pipelines/eurosat_medallion_pipeline.json').read_text(encoding='utf-8'))
    layers = {activity['layer'] for activity in pipeline['activities']}
    assert {'bronze', 'silver', 'gold'}.issubset(layers)
    assert pipeline['source']['dataset_slug'] == 'apollo2506/eurosat-dataset'
