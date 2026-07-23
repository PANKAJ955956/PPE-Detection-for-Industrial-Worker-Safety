# Pretrained YOLOv11 Checkpoint Storage

Store trained model weight files (`best.pt`, `yolo11n.pt`, `yolo11l.pt`, `best.onnx`) inside this folder directory.

The application config looks for weights in this directory by default, as configured via the environment variable `YOLO_MODEL_PATH`.

To seed the initial weights for testing:
1. Copy `yolo11n.pt` here.
2. If running fine-tuning, the best checkpoint from `runs/train/ppe_model_v1/weights/best.pt` can be moved here.
