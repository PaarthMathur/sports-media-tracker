import os
from PIL import Image
from hashing import get_hash

DATASET_FOLDER = "dataset"

def ensure_dataset():
    if not os.path.exists(DATASET_FOLDER):
        os.makedirs(DATASET_FOLDER)

def load_database():
    ensure_dataset()
    db = {}

    for file_name in os.listdir(DATASET_FOLDER):
        if file_name.lower().endswith((".jpg", ".jpeg", ".png")):
            path = os.path.join(DATASET_FOLDER, file_name)
            try:
                img = Image.open(path).convert("RGB")
                db[file_name] = {
                    "hash": get_hash(img),
                    "path": path
                }
            except:
                pass

    return db