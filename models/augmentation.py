import torchvision.transforms as T
from PIL import Image

def get_train_transforms(image_size: int = 640) -> T.Compose:
    """
    Returns image data augmentation pipeline for training models.
    Includes random cropping, rotation, flip, and color shifts.
    """
    return T.Compose([
        T.Resize((image_size, image_size)),
        T.RandomHorizontalFlip(p=0.5),
        T.RandomRotation(degrees=15),
        T.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.1),
        T.ToTensor(),
        T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

def get_val_transforms(image_size: int = 640) -> T.Compose:
    """
    Returns data processing pipeline for validation or testing.
    Excludes stochastic distortions.
    """
    return T.Compose([
        T.Resize((image_size, image_size)),
        T.ToTensor(),
        T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

if __name__ == "__main__":
    # Print the composed transforms to confirm initialization
    train_pipe = get_train_transforms()
    val_pipe = get_val_transforms()
    print("Training Augmentation Pipeline:")
    print(train_pipe)
    print("\nValidation Processing Pipeline:")
    print(val_pipe)
