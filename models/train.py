import os
import argparse
import logging
from ultralytics import YOLO

# Setup custom logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("ppe_detection.train")

def run_training(
    data_yaml: str,
    model_name: str,
    epochs: int,
    batch_size: int,
    img_size: int,
    device: str,
    project_dir: str,
    run_name: str
) -> None:
    """
    Executes YOLOv11 model training on custom datasets.
    Data configurations, epochs, batch sizes, and devices are parameterized.
    """
    logger.info(f"Initializing training with model: {model_name}")
    logger.info(f"Targeting data config: {data_yaml}")
    logger.info(f"Epochs: {epochs} | Batch size: {batch_size} | Image size: {img_size}")
    
    # Load model
    try:
        model = YOLO(model_name)
    except Exception as e:
        logger.error(f"Failed to load YOLO model base checkpoint: {e}")
        return

    # Train model
    try:
        model.train(
            data=data_yaml,
            epochs=epochs,
            batch=batch_size,
            imgsz=img_size,
            device=device,
            project=project_dir,
            name=run_name,
            amp=True,              # Enable mixed precision training
            cache=False,           # Disable caching for lighter disk space footprint
            patience=20,           # Early stopping threshold
            verbose=True
        )
        logger.info(f"Model training completed successfully! Logs stored at {project_dir}/{run_name}")
    except Exception as e:
        logger.error(f"Error occurred during model training execution: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="YOLOv11 Model Training Runner")
    parser.add_argument("--data", type=str, default="models/dataset.yaml", help="Path to dataset config YAML")
    parser.add_argument("--model", type=str, default="yolo11n.pt", help="Pretrained weights checkpoint to load (e.g. yolo11n.pt, yolo11l.pt)")
    parser.add_argument("--epochs", type=int, default=10, help="Number of training epochs")
    parser.add_argument("--batch", type=int, default=8, help="Batch size for training")
    parser.add_argument("--imgsz", type=int, default=640, help="Image size resolution")
    parser.add_argument("--device", type=str, default="cpu", help="Device to train on (e.g. cpu, cuda, or GPU index)")
    parser.add_argument("--project", type=str, default="runs/train", help="Project output folder")
    parser.add_argument("--name", type=str, default="ppe_model_v1", help="Name of the training run")
    
    args = parser.parse_args()
    
    # Resolve relative paths
    current_dir = os.path.dirname(os.path.abspath(__file__))
    yaml_path = os.path.abspath(os.path.join(current_dir, "..", args.data))
    
    run_training(
        data_yaml=yaml_path,
        model_name=args.model,
        epochs=args.epochs,
        batch_size=args.batch,
        img_size=args.imgsz,
        device=args.device,
        project_dir=args.project,
        run_name=args.name
    )
