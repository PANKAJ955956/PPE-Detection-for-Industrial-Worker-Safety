import os
from PIL import Image, ImageDraw

def setup_directories():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../datasets/PPE_Combined"))
    dirs = [
        "images/train", "images/val", "images/test",
        "labels/train", "labels/val", "labels/test"
    ]
    for d in dirs:
        os.makedirs(os.path.join(base_dir, d), exist_ok=True)
    print(f"Directory structure initialized under: {base_dir}")
    return base_dir

def create_synthetic_data(base_dir, num_images=15):
    """
    Generates synthetic training, validation and testing image files
    with corresponding YOLO label coordinates to verify the pipeline.
    """
    print(f"Generating {num_images} synthetic images and labels for testing...")
    splits = [
        ("train", int(num_images * 0.7)),
        ("val", int(num_images * 0.2)),
        ("test", int(num_images * 0.1))
    ]
    
    for split_name, count in splits:
        if count == 0:
            count = 1
        for i in range(count):
            # Create a blank black image
            img = Image.new("RGB", (640, 640), "black")
            draw = ImageDraw.Draw(img)
            
            # Draw a grey rectangle for person
            draw.rectangle([200, 100, 440, 580], fill="grey")
            # Draw a blue ellipse for helmet
            draw.ellipse([260, 80, 380, 150], fill="blue")
            # Draw an orange rectangle for vest
            draw.rectangle([240, 200, 400, 420], fill="orange")
            
            # Save Image
            img_path = os.path.join(base_dir, f"images/{split_name}/synthetic_{i}.jpg")
            img.save(img_path)
            
            # Save Labels in YOLO format (class_idx center_x center_y width height)
            label_path = os.path.join(base_dir, f"labels/{split_name}/synthetic_{i}.txt")
            with open(label_path, "w") as f:
                # person: class 0 (center_x=0.5, center_y=0.53125, width=0.375, height=0.75)
                f.write("0 0.5 0.53125 0.375 0.75\n")
                # helmet: class 1 (center_x=0.5, center_y=0.1796875, width=0.1875, height=0.109375)
                f.write("1 0.5 0.1796875 0.1875 0.109375\n")
                # vest: class 3 (center_x=0.5, center_y=0.484375, width=0.25, height=0.34375)
                f.write("3 0.5 0.484375 0.25 0.34375\n")
                
    print("Synthetic dataset successfully prepared using PIL!")

if __name__ == "__main__":
    base_dir = setup_directories()
    create_synthetic_data(base_dir, num_images=15)
