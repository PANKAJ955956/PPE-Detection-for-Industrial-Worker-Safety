import os
import argparse
import logging
from ultralytics import YOLO

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("ppe_detection.evaluate")

def run_evaluation(
    model_path: str,
    data_yaml: str,
    split: str,
    project_dir: str,
    run_name: str
) -> None:
    """
    Evaluates YOLOv11 model weights on validation or test sets.
    Reports precision, recall, and mAP metrics.
    """
    logger.info(f"Loading model for evaluation: {model_path}")
    if not os.path.exists(model_path) and model_path == "yolo11n.pt":
        model = YOLO("yolo11n.pt")
    else:
        model = YOLO(model_path)

    logger.info(f"Starting model evaluation on {split} split of: {data_yaml}")
    
    try:
        metrics = model.val(
            data=data_yaml,
            split=split,
            project=project_dir,
            name=run_name,
            verbose=True
        )
        
        # Report core performance metrics
        logger.info("Evaluation Complete. Performance Summary:")
        logger.info(f"mAP@0.5: {metrics.results_dict.get('metrics/mAP50(B)', 0.0):.4f}")
        logger.info(f"mAP@0.5:0.95: {metrics.results_dict.get('metrics/mAP50-95(B)', 0.0):.4f}")
        logger.info(f"Precision: {metrics.results_dict.get('metrics/precision(B)', 0.0):.4f}")
        logger.info(f"Recall: {metrics.results_dict.get('metrics/recall(B)', 0.0):.4f}")
        
    except Exception as e:
        logger.error(f"Error occurred during evaluation: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="YOLOv11 Model Evaluation Runner")
    parser.add_argument("--model", type=str, default="yolo11n.pt", help="Path to trained model weights")
    parser.add_argument("--data", type=str, default="models/dataset.yaml", help="Path to dataset config YAML")
    parser.add_argument("--split", type=str, default="val", choices=["val", "test"], help="Dataset split to evaluate on")
    parser.add_argument("--project", type=str, default="runs/val", help="Project output folder")
    parser.add_argument("--name", type=str, default="ppe_evaluation", help="Name of the evaluation run")
    
    args = parser.parse_args()
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    yaml_path = os.path.abspath(os.path.join(current_dir, "..", args.data))
    
    run_evaluation(
        model_path=args.model,
        data_yaml=yaml_path,
        split=args.split,
        project_dir=args.project,
        run_name=args.name
    )
