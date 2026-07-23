import os
import argparse
import logging
from ultralytics import YOLO

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("ppe_detection.export")

def export_model(model_path: str, format_type: str) -> None:
    """
    Exports a PyTorch YOLOv11 model checkpoint (.pt) to another format
    such as ONNX, TensorRT, CoreML, etc.
    """
    logger.info(f"Loading weights file for format conversion: {model_path}")
    if not os.path.exists(model_path):
        logger.error(f"Target weights file not found at: {model_path}")
        return
        
    try:
        model = YOLO(model_path)
        logger.info(f"Exporting model to format: {format_type}")
        
        # Run export
        output_filepath = model.export(format=format_type)
        
        logger.info(f"Model exported successfully! Output saved to: {output_filepath}")
    except Exception as e:
        logger.error(f"Error occurred during model export: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="YOLOv11 Model Exporter tool")
    parser.add_argument("--model", type=str, required=True, help="Path to trained PyTorch weights (.pt)")
    parser.add_argument("--format", type=str, default="onnx", choices=["onnx", "engine", "tflite", "openvino"], help="Format to convert weights into (engine=TensorRT)")
    
    args = parser.parse_args()
    
    export_model(
        model_path=args.model,
        format_type=args.format
    )
