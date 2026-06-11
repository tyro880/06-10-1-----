"""
Triton Inference Server client.
Supports environment-variable-driven model repository path.
Falls back to feature-based classifier when Triton is unavailable.
"""
import io
import numpy as np
from PIL import Image

from app.config import get_settings
from app.model_service.mock_inference import (
    CropClassifier,
    MultimodalFusionClassifier,
    CROP_DISEASES,
    UNKNOWN_CLASS_INDEX,
    UNKNOWN_CONFIDENCE_THRESHOLD,
)

settings = get_settings()


class TritonClient:
    def __init__(self):
        self.use_local = settings.use_mock_model
        self._classifier = CropClassifier()
        self._fusion_classifier = MultimodalFusionClassifier()
        self._triton_client = None

        if not self.use_local:
            try:
                import tritonclient.grpc as grpcclient
                self._triton_client = grpcclient.InferenceServerClient(url=settings.triton_url)
                if not self._triton_client.is_server_live():
                    self._triton_client = None
                    self.use_local = True
            except Exception:
                self._triton_client = None
                self.use_local = True

    def classify_image(self, image_data: bytes) -> dict:
        if self.use_local:
            return self._classifier.predict(image_data)
        return self._triton_infer(image_data)

    def classify_multimodal(self, image_data: bytes, env_readings: list[dict]) -> dict:
        if self.use_local:
            return self._fusion_classifier.predict(image_data, env_readings)
        return self._triton_infer_multimodal(image_data, env_readings)

    def _triton_infer(self, image_data: bytes) -> dict:
        import tritonclient.grpc as grpcclient

        img = Image.open(io.BytesIO(image_data)).convert("RGB").resize((224, 224))
        img_array = np.array(img, dtype=np.float32) / 255.0
        img_array = np.transpose(img_array, (2, 0, 1))
        img_array = np.expand_dims(img_array, axis=0)

        inputs = [grpcclient.InferInput("input", list(img_array.shape), "FP32")]
        inputs[0].set_data_from_numpy(img_array)
        outputs = [grpcclient.InferRequestedOutput("output")]

        result = self._triton_client.infer(
            model_name="crop_classifier",
            inputs=inputs,
            outputs=outputs,
        )
        logits = result.as_numpy("output")[0]
        return self._parse_logits(logits)

    def _triton_infer_multimodal(self, image_data: bytes, env_readings: list[dict]) -> dict:
        import tritonclient.grpc as grpcclient

        img = Image.open(io.BytesIO(image_data)).convert("RGB").resize((224, 224))
        img_array = np.array(img, dtype=np.float32) / 255.0
        img_array = np.transpose(img_array, (2, 0, 1))
        img_array = np.expand_dims(img_array, axis=0)

        env_data = self._prepare_env_tensor(env_readings)

        inputs = [
            grpcclient.InferInput("input", list(img_array.shape), "FP32"),
            grpcclient.InferInput("env_sequence", list(env_data.shape), "FP32"),
        ]
        inputs[0].set_data_from_numpy(img_array)
        inputs[1].set_data_from_numpy(env_data)
        outputs = [grpcclient.InferRequestedOutput("output")]

        try:
            result = self._triton_client.infer(
                model_name="fusion_classifier",
                inputs=inputs,
                outputs=outputs,
            )
            logits = result.as_numpy("output")[0]
            parsed = self._parse_logits(logits)
            parsed["model_version"] = "fusion_triton_v1.0"
            return parsed
        except Exception:
            return self._fusion_classifier.predict(image_data, env_readings)

    def _prepare_env_tensor(self, readings: list[dict]) -> np.ndarray:
        fields = ["temperature", "humidity", "soil_moisture", "light_intensity", "wind_speed", "rainfall"]
        tensor = np.zeros((1, 48, 6), dtype=np.float32)
        for i, reading in enumerate(readings[-48:]):
            row_idx = 48 - min(48, len(readings)) + i
            for j, field in enumerate(fields):
                val = reading.get(field)
                if val is not None:
                    tensor[0, row_idx, j] = float(val)
        return tensor

    def _parse_logits(self, logits: np.ndarray) -> dict:
        import time

        num_classes = len(logits)
        exp_logits = np.exp(logits - logits.max())
        probs = exp_logits / exp_logits.sum()
        top3_indices = np.argsort(probs)[-3:][::-1]

        top1_conf = float(probs[top3_indices[0]])
        is_unknown = (
            top1_conf < UNKNOWN_CONFIDENCE_THRESHOLD
            or top3_indices[0] == UNKNOWN_CLASS_INDEX
        )

        predictions = []
        for idx in top3_indices:
            if idx < len(CROP_DISEASES):
                disease = CROP_DISEASES[idx]
            else:
                disease = CROP_DISEASES[UNKNOWN_CLASS_INDEX]
            predictions.append({
                "disease": disease["name"],
                "confidence": round(float(probs[idx]), 4),
                "category": disease["category"],
                "crop": disease["crop"],
            })

        return {
            "predictions": predictions,
            "model_version": "triton_v2.0",
            "inference_time_ms": 0,
            "is_unknown": is_unknown,
            "num_classes": num_classes,
        }

    def health_check(self) -> bool:
        if self.use_local:
            return True
        try:
            return self._triton_client.is_server_live()
        except Exception:
            return False

    @property
    def model_repository_path(self) -> str:
        return settings.triton_model_repository
