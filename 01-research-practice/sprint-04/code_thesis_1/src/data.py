"""Завантаження та поділ набору circles_96x96 (як у практичному ноутбуці)."""
import hashlib
import io
import zipfile

import numpy as np
from PIL import Image
from sklearn.model_selection import train_test_split


def sha256_file(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def sha256_array(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def list_images(zip_path):
    """Повертає відсортований список (клас, ім'я файлу, шлях у архіві)."""
    items = []
    with zipfile.ZipFile(zip_path) as z:
        for name in z.namelist():
            if name.lower().endswith(".png"):
                parts = name.split("/")
                items.append((parts[-2], parts[-1], name))
    return sorted(items)


def load_dataset(zip_path, size):
    """RGB -> resize((size, size)) -> /255, як у ноутбуці. Архів не змінюється."""
    items = list_images(zip_path)
    class_names = sorted({c for c, _, _ in items})
    class_id = {c: i for i, c in enumerate(class_names)}
    images, labels = [], []
    with zipfile.ZipFile(zip_path) as z:
        for cls, _, path in items:
            img = Image.open(io.BytesIO(z.read(path))).convert("RGB")
            img = img.resize((size, size))
            images.append(np.array(img))
            labels.append(class_id[cls])
    X = np.array(images).astype("float32") / 255.0
    y = np.array(labels)
    return X, y, class_names


def split_data(X, y, split_seed, test_size=0.2):
    """Стратифікований поділ 80/20 (як train_test_split у ноутбуці)."""
    idx = np.arange(len(y))
    idx_tr, idx_te = train_test_split(
        idx, test_size=test_size, random_state=split_seed, stratify=y
    )
    return idx_tr, idx_te
