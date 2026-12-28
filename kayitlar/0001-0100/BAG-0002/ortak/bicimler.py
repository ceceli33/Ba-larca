"""DK2-T01. Bellekte altı görüntü dosyası biçiminden aynı piksel girdisine dön."""
from io import BytesIO

import numpy as np
from PIL import Image, features
import PIL
from sklearn.datasets import load_digits

FORMATS = {
    "PNG": {},
    "JPEG": {"quality": 60},
    "BMP": {},
    "WEBP": {"quality": 60, "lossless": False},
    "TIFF": {"compression": "raw"},
    "GIF": {},
}
LEVELS = np.rint(np.arange(17) * (255 / 16)).astype(np.uint8)


def _predict(predict, data):
    labels = np.asarray(predict(data.copy()))
    if labels.shape != (len(data),):
        raise ValueError("Her girdi için tek rakam kimliği gerekli.")
    if not np.isin(labels, np.arange(-1,10)).all():
        raise ValueError("Ret için -1, rakam için 0 ile 9 olmalı.")
    return labels.astype(np.int64)


def _roundtrip(pixels, kind, options):
    decoded = np.empty_like(pixels)
    sizes = []
    for i, plane in enumerate(pixels):
        with BytesIO() as stream:
            with Image.fromarray(plane) as source:
                source.save(stream, format=kind, **options)
            sizes.append(stream.getbuffer().nbytes)
            stream.seek(0)
            with Image.open(stream) as parsed:
                if parsed.format != kind or parsed.size != (8, 8):
                    raise ValueError("Geri okunan dosya biçimi veya boyut uyuşmadı.")
                decoded[i] = np.asarray(parsed.convert("L"), dtype=np.uint8)
    return decoded, sizes


def evaluate(predict):
    """predict, (547, 64) float64 girdisinden (547,) rakam kimliği döndürür."""
    digits = load_digits()
    if digits.data.shape != (1797, 64):
        raise ValueError("Beklenen el yazısı veri kümesi bulunamadı.")
    x = digits.data[1250:].astype(np.float64)
    y = digits.target[1250:]
    base = _predict(predict, x)
    raw = LEVELS[x.astype(np.intp)].reshape(-1, 8, 8)
    report = {
        "n": len(y),
        "first_index": 1250,
        "pillow": PIL.__version__,
        "jpeg_library": features.version("jpg"),
        "webp_library": features.version("webp"),
        "raw": {
            "correct": int((base == y).sum()),
            "bytes_gray8": int(raw.nbytes),
            "pixels": int(raw.size),
        },
        "formats": {},
    }
    for kind, options in FORMATS.items():
        decoded, sizes = _roundtrip(raw, kind, options)
        # Map exactly represented intensities to the original 17 levels.
        # Intermediate intensities retain fractional errors instead of snapping.
        reconstructed = np.interp(decoded.reshape(-1, 64), LEVELS, np.arange(17))
        labels = _predict(predict, reconstructed)
        err = reconstructed - x
        changed = decoded != raw
        result = {
            "options": options.copy(),
            "files": len(sizes),
            "bytes": int(sum(sizes)),
            "bytes_min": int(min(sizes)),
            "bytes_max": int(max(sizes)),
            "bytes_mean": round(float(np.mean(sizes)), 5),
            "identical_images": int((~changed.any(axis=(1, 2))).sum()),
            "changed_pixels": int(changed.sum()),
            "mae_0_16": round(float(np.mean(np.abs(err))), 8),
            "rmse_0_16": round(float(np.mean(err**2)**.5), 8),
            "correct": int((labels == y).sum()),
            "changed_predictions": int((labels != base).sum()),
            "lost_correct": int(((base == y) & (labels != y)).sum()),
            "gained_correct": int(((base != y) & (labels == y)).sum()),
        }
        if result["correct"] != report["raw"]["correct"] - result["lost_correct"] + result["gained_correct"]:
            raise RuntimeError("Doğru rakam sayımı tutarsız.")
        report["formats"][kind] = result
    return report
