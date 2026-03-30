import os
from pathlib import Path
from typing import List

import numpy as np
from PIL import Image
import yaml

from label_studio_ml.model import LabelStudioMLBase
from label_studio_ml.utils import get_single_tag_keys, get_image_local_path

try:
    import tflite_runtime.interpreter as tflite
    TFLITE_INTERPRETER = tflite.Interpreter
except Exception:
    import tensorflow as tf
    TFLITE_INTERPRETER = tf.lite.Interpreter


def load_metadata(path: Path):
    data = yaml.safe_load(path.read_text())
    names = data.get("names", {}) or {}
    items = sorted(((int(k), v) for k, v in names.items()), key=lambda x: x[0])
    labels = [v for _, v in items]
    imgsz = data.get("imgsz", [640, 640])
    if isinstance(imgsz, (list, tuple)) and len(imgsz) >= 2:
        input_size = int(max(imgsz[0], imgsz[1]))
    else:
        input_size = int(imgsz) if imgsz else 640
    return labels, input_size


def letterbox(img: Image.Image, size: int, color=(136, 136, 136)):
    src_w, src_h = img.size
    scale = min(size / src_w, size / src_h)
    new_w = int(round(src_w * scale))
    new_h = int(round(src_h * scale))
    resized = img.resize((new_w, new_h), Image.BILINEAR)
    out = Image.new("RGB", (size, size), color)
    pad_x = (size - new_w) / 2.0
    pad_y = (size - new_h) / 2.0
    out.paste(resized, (int(round(pad_x)), int(round(pad_y))))
    return out


def undo_letterbox_norm_box(norm_box, input_size, orig_w, orig_h):
    left, top, right, bottom = norm_box
    input_left = left * input_size
    input_top = top * input_size
    input_right = right * input_size
    input_bottom = bottom * input_size

    scale = min(input_size / orig_w, input_size / orig_h)
    new_w = orig_w * scale
    new_h = orig_h * scale
    pad_x = (input_size - new_w) / 2.0
    pad_y = (input_size - new_h) / 2.0

    left = (input_left - pad_x) / scale
    top = (input_top - pad_y) / scale
    right = (input_right - pad_x) / scale
    bottom = (input_bottom - pad_y) / scale

    left = max(0.0, min(orig_w, left))
    top = max(0.0, min(orig_h, top))
    right = max(0.0, min(orig_w, right))
    bottom = max(0.0, min(orig_h, bottom))

    return [left / orig_w, top / orig_h, right / orig_w, bottom / orig_h]


def nms_sorted(dets, iou_thresh):
    picked = []
    areas = [max(0.0, d[2] - d[0]) * max(0.0, d[3] - d[1]) for d in dets]
    for i, a in enumerate(dets):
        keep = True
        for j in picked:
            b = dets[j]
            inter_left = max(a[0], b[0])
            inter_top = max(a[1], b[1])
            inter_right = min(a[2], b[2])
            inter_bottom = min(a[3], b[3])
            inter_w = max(0.0, inter_right - inter_left)
            inter_h = max(0.0, inter_bottom - inter_top)
            inter_area = inter_w * inter_h
            union = areas[i] + areas[j] - inter_area
            if union > 0.0 and inter_area / union > iou_thresh:
                keep = False
                break
        if keep:
            picked.append(i)
    return picked


def decode(output, labels, conf_thresh, iou_thresh, max_det, input_size, orig_w, orig_h):
    num_classes = len(labels)
    scores = output[4:4 + num_classes, :]
    class_ids = scores.argmax(axis=0)
    confs = scores.max(axis=0)

    keep = confs > conf_thresh
    idxs = np.where(keep)[0]
    if idxs.size == 0:
        return []

    dets = []
    for i in idxs:
        dx = float(output[0, i])
        dy = float(output[1, i])
        dw = float(output[2, i])
        dh = float(output[3, i])
        left = dx - dw / 2.0
        top = dy - dh / 2.0
        right = dx + dw / 2.0
        bottom = dy + dh / 2.0
        dets.append((left, top, right, bottom, float(confs[i]), int(class_ids[i])))

    dets.sort(key=lambda x: x[4], reverse=True)
    picked = nms_sorted(dets, iou_thresh)
    picked = picked[:max_det]

    results = []
    for i in picked:
        left, top, right, bottom, conf, cls = dets[i]
        norm_box = [left, top, right, bottom]
        norm_box = undo_letterbox_norm_box(norm_box, input_size, orig_w, orig_h)
        label = labels[cls] if cls < len(labels) else f"cls_{cls}"
        results.append({
            "label": label,
            "score": conf,
            "box_norm": norm_box,
            "class_id": cls,
        })
    return results


class RooterTFLiteBackend(LabelStudioMLBase):
    def _ensure_setup(self):
        if hasattr(self, "input_size") and hasattr(self, "interpreter"):
            return
        self.setup()

    def setup(self):
        base_dir = Path(__file__).parent
        repo_dir = base_dir.parent.parent.parent
        default_base_data_dir = repo_dir / "data" / "label_studio"
        self.model_path = Path(os.getenv("ROOTER_MODEL_PATH", str(base_dir / "models" / "best_float16_7_oct.tflite")))
        self.metadata_path = Path(os.getenv("ROOTER_METADATA_PATH", str(base_dir / "models" / "metadata_7_oct.yaml")))
        self.conf_thresh = float(os.getenv("ROOTER_CONF", "0.25"))
        self.iou_thresh = float(os.getenv("ROOTER_IOU", "0.45"))
        self.max_det = int(os.getenv("ROOTER_MAX_DET", "130"))
        self.num_threads = int(os.getenv("ROOTER_TFLITE_THREADS", "4"))
        base_data_dir = Path(os.getenv("LABEL_STUDIO_BASE_DATA_DIR", str(default_base_data_dir)))
        self.upload_dir = os.getenv("LABEL_STUDIO_UPLOAD_DIR", str(base_data_dir / "media" / "upload"))

        self.labels, self.input_size = load_metadata(self.metadata_path)
        self.allowed_labels = None
        if hasattr(self, "parsed_label_config") and self.parsed_label_config:
            from_name, to_name, value, labels = get_single_tag_keys(
                self.parsed_label_config, "RectangleLabels", "Image"
            )
            self.from_name = from_name
            self.to_name = to_name
            self.value = value
            self.allowed_labels = set(labels)

        self.interpreter = TFLITE_INTERPRETER(model_path=str(self.model_path), num_threads=self.num_threads)
        self.interpreter.allocate_tensors()
        self.input_details = self.interpreter.get_input_details()[0]
        self.output_details = self.interpreter.get_output_details()[0]

    def _ensure_label_config(self):
        if not getattr(self, "parsed_label_config", None):
            return
        if hasattr(self, "from_name"):
            return
        from_name, to_name, value, labels = get_single_tag_keys(
            self.parsed_label_config, "RectangleLabels", "Image"
        )
        self.from_name = from_name
        self.to_name = to_name
        self.value = value
        self.allowed_labels = set(labels)

    def _predict_image(self, img: Image.Image):
        orig_w, orig_h = img.size
        pp = letterbox(img, self.input_size)
        arr = np.asarray(pp, dtype=np.float32) / 255.0
        inp = arr[np.newaxis, ...]
        self.interpreter.set_tensor(self.input_details["index"], inp)
        self.interpreter.invoke()
        output = self.interpreter.get_tensor(self.output_details["index"])
        if output.ndim == 3:
            output = output[0]
        if output.shape[0] != 4 + len(self.labels) and output.shape[-1] == 4 + len(self.labels):
            output = output.T

        dets = decode(
            output,
            self.labels,
            self.conf_thresh,
            self.iou_thresh,
            self.max_det,
            self.input_size,
            orig_w,
            orig_h,
        )
        return dets

    def _normalize_image_url(self, image_url: str) -> str:
        if not image_url:
            return image_url
        if "/data/" in image_url:
            idx = image_url.find("/data/")
            return image_url[idx:]
        if image_url.startswith("http://") or image_url.startswith("https://"):
            return image_url

        base = os.getenv("LABEL_STUDIO_URL", "").strip()
        if base.endswith("/"):
            base = base[:-1]

        # Absolute path from Label Studio
        if image_url.startswith("/"):
            if base:
                return f"{base}{image_url}"
            return f"http://127.0.0.1:8080{image_url}"

        # Host/path without scheme (e.g. ip-.../data/upload/...)
        if "/" in image_url and (image_url.split("/")[0].count(".") >= 1 or image_url.startswith("ip-")):
            return f"http://{image_url}"

        # Relative path like data/upload/...
        if base:
            return f"{base}/{image_url}"
        return f"http://127.0.0.1:8080/{image_url}"

    def predict(self, tasks, **kwargs):
        self._ensure_setup()
        self._ensure_label_config()
        predictions = []
        for task in tasks:
            if not getattr(self, "value", None):
                raise ValueError("Label config is missing RectangleLabels/Image tags")
            if not hasattr(self, "upload_dir"):
                base_data_dir = Path(
                    os.getenv(
                        "LABEL_STUDIO_BASE_DATA_DIR",
                        str(Path(__file__).resolve().parents[3] / "data" / "label_studio"),
                    )
                )
                self.upload_dir = os.getenv(
                    "LABEL_STUDIO_UPLOAD_DIR", str(base_data_dir / "media" / "upload")
                )
            image_url = task["data"].get(self.value.lstrip("$"))
            if not image_url:
                predictions.append({"result": [], "score": 0.0})
                continue

            image_url = self._normalize_image_url(image_url)
            image_path = get_image_local_path(image_url, image_dir=self.upload_dir)
            img = Image.open(image_path).convert("RGB")
            dets = self._predict_image(img)

            results = []
            for det in dets:
                label = det["label"]
                if self.allowed_labels is not None and label not in self.allowed_labels:
                    continue
                left, top, right, bottom = det["box_norm"]
                results.append({
                    "from_name": self.from_name,
                    "to_name": self.to_name,
                    "type": "rectanglelabels",
                    "score": det["score"],
                    "value": {
                        "x": left * 100.0,
                        "y": top * 100.0,
                        "width": (right - left) * 100.0,
                        "height": (bottom - top) * 100.0,
                        "rectanglelabels": [label],
                    },
                })

            avg_score = float(np.mean([r["score"] for r in results])) if results else 0.0
            predictions.append({
                "result": results,
                "score": avg_score,
            })
        return predictions
