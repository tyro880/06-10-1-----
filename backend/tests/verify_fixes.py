"""Standalone verification of all fixed modules. No DB required."""
import sys
import os
import io
sys.path.insert(0, '.')

from PIL import Image
import numpy as np
from app.model_service.mock_inference import CropClassifier, AnomalyDetector, RiskPredictor


def _preprocess_image_standalone(file_content):
    """Copy of diagnosis_service._preprocess_image for standalone testing."""
    from PIL import Image, UnidentifiedImageError
    try:
        img = Image.open(io.BytesIO(file_content))
    except (UnidentifiedImageError, Exception) as e:
        raise ValueError(f"Cannot parse image: {e}")
    if img.mode in ("RGBA", "LA", "PA"):
        background = Image.new("RGB", img.size, (255, 255, 255))
        if img.mode == "RGBA":
            background.paste(img, mask=img.split()[3])
        else:
            rgba = img.convert("RGBA")
            background.paste(rgba, mask=rgba.split()[3])
        img = background
    elif img.mode == "P":
        img = img.convert("RGBA")
        background = Image.new("RGB", img.size, (255, 255, 255))
        background.paste(img, mask=img.split()[3])
        img = background
    elif img.mode != "RGB":
        img = img.convert("RGB")
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=92)
    return buffer.getvalue()


def test_image_preprocessing():
    print("=" * 60)
    print("TEST 1: Image Preprocessing (Non-RGB handling)")
    print("=" * 60)

    _preprocess_image = _preprocess_image_standalone

    # RGB
    img = Image.new("RGB", (100, 100), (100, 150, 50))
    buf = io.BytesIO(); img.save(buf, format="JPEG")
    r = _preprocess_image(buf.getvalue())
    print(f"  [PASS] RGB: {len(r)} bytes")

    # RGBA
    img = Image.new("RGBA", (100, 100), (100, 150, 50, 128))
    buf = io.BytesIO(); img.save(buf, format="PNG")
    r = _preprocess_image(buf.getvalue())
    print(f"  [PASS] RGBA: {len(r)} bytes")

    # P-mode
    img = Image.new("P", (100, 100))
    img.putpalette([i % 256 for i in range(768)])
    buf = io.BytesIO(); img.save(buf, format="PNG")
    r = _preprocess_image(buf.getvalue())
    print(f"  [PASS] P-mode: {len(r)} bytes")

    # LA mode
    img = Image.new("LA", (100, 100), (128, 200))
    buf = io.BytesIO(); img.save(buf, format="PNG")
    r = _preprocess_image(buf.getvalue())
    print(f"  [PASS] LA-mode: {len(r)} bytes")

    # Invalid data → should raise
    try:
        _preprocess_image(b"not an image at all")
        print("  [FAIL] Should have raised BadRequestException!")
        sys.exit(1)
    except Exception as e:
        print(f"  [PASS] Invalid image correctly rejected: {type(e).__name__}")
    print()


def test_classifier_differentiation():
    print("=" * 60)
    print("TEST 2: Classifier produces different results per image")
    print("=" * 60)
    classifier = CropClassifier()

    # Image 1: mostly green (healthy leaf)
    img1 = Image.new("RGB", (224, 224), (50, 150, 50))
    buf1 = io.BytesIO(); img1.save(buf1, format="JPEG")
    r1 = classifier.predict(buf1.getvalue())

    # Image 2: brown spots on green (fungal disease)
    pixels2 = np.zeros((224, 224, 3), dtype=np.uint8)
    pixels2[:, :, 1] = 130
    pixels2[50:150, 50:170, 0] = 160
    pixels2[50:150, 50:170, 1] = 80
    pixels2[50:150, 50:170, 2] = 30
    img2 = Image.fromarray(pixels2)
    buf2 = io.BytesIO(); img2.save(buf2, format="JPEG")
    r2 = classifier.predict(buf2.getvalue())

    # Image 3: yellow/rust
    pixels3 = np.zeros((224, 224, 3), dtype=np.uint8)
    pixels3[:, :, 0] = 200
    pixels3[:, :, 1] = 160
    pixels3[:, :, 2] = 30
    img3 = Image.fromarray(pixels3)
    buf3 = io.BytesIO(); img3.save(buf3, format="JPEG")
    r3 = classifier.predict(buf3.getvalue())

    # Image 4: dark/wilting
    pixels4 = np.full((224, 224, 3), 40, dtype=np.uint8)
    img4 = Image.fromarray(pixels4)
    buf4 = io.BytesIO(); img4.save(buf4, format="JPEG")
    r4 = classifier.predict(buf4.getvalue())

    results = [r1, r2, r3, r4]
    labels = ["Green(healthy)", "Brown spots(fungal)", "Yellow/rust", "Dark/wilting"]

    for label, r in zip(labels, results):
        p = r["predictions"]
        print(f"  {label}:")
        print(f"    TOP1: {p[0]['disease']} ({p[0]['confidence']:.4f})")
        print(f"    TOP2: {p[1]['disease']} ({p[1]['confidence']:.4f})")
        print(f"    TOP3: {p[2]['disease']} ({p[2]['confidence']:.4f})")
        print(f"    Time: {r['inference_time_ms']}ms")

    top1s = [r["predictions"][0]["disease"] for r in results]
    assert len(set(top1s)) > 1, f"FAIL: All results identical: {top1s}"
    print(f"\n  [PASS] {len(set(top1s))} different Top-1 results for 4 images")

    assert "健康" in r1["predictions"][0]["disease"], f"Green leaf should be healthy, got: {r1['predictions'][0]['disease']}"
    print(f"  [PASS] Green leaf correctly classified as healthy")
    print()


def test_anomaly_detection():
    print("=" * 60)
    print("TEST 3: Anomaly Detection with real Z-score")
    print("=" * 60)
    detector = AnomalyDetector(window_size=24, z_threshold=2.5)

    readings = []
    for i in range(48):
        readings.append({
            "temperature": 26.0 + (i % 3) * 0.5,
            "humidity": 70.0 + (i % 4) * 1.5,
            "soil_moisture": 55.0,
            "light_intensity": 5000.0,
            "wind_speed": 3.0,
            "rainfall": 0.0,
        })
    readings[-1]["temperature"] = 45.0
    readings[-1]["humidity"] = 98.0

    anomalies = detector.detect(readings)
    print(f"  Found {len(anomalies)} anomalies:")
    for a in anomalies:
        print(f"    {a['field']}: value={a['value']}, z_score={a['z_score']}, severity={a['severity']}")
    assert len(anomalies) > 0, "FAIL: Should detect temperature/humidity spike!"
    print(f"  [PASS] Anomaly detection correctly identified spikes")

    # Flat data → no anomalies
    flat_readings = [{"temperature": 25.0, "humidity": 70.0} for _ in range(48)]
    no_anomalies = detector.detect(flat_readings)
    assert len(no_anomalies) == 0, f"FAIL: Flat data should have 0 anomalies, got {len(no_anomalies)}"
    print(f"  [PASS] No false positives on flat data")
    print()


def test_risk_prediction():
    print("=" * 60)
    print("TEST 4: Risk Prediction with varying sensor data")
    print("=" * 60)
    predictor = RiskPredictor()

    low_risk_data = [{"temperature": 18.0, "humidity": 45.0, "soil_moisture": 30.0, "rainfall": 0.0} for _ in range(14)]
    result_low = predictor.predict_risk("低风险区", low_risk_data, [])

    high_risk_data = [{"temperature": 28.0, "humidity": 88.0, "soil_moisture": 80.0, "rainfall": 15.0} for _ in range(14)]
    result_high = predictor.predict_risk("高风险区", high_risk_data, ["稻瘟病", "纹枯病"])

    med_data = [{"temperature": 25.0, "humidity": 72.0, "soil_moisture": 55.0, "rainfall": 3.0} for _ in range(14)]
    result_med = predictor.predict_risk("中风险区", med_data, [])

    print(f"  Low risk:  level={result_low['risk_level']:.3f}, rec={result_low['recommendation']}")
    print(f"  Med risk:  level={result_med['risk_level']:.3f}, rec={result_med['recommendation']}")
    print(f"  High risk: level={result_high['risk_level']:.3f}, rec={result_high['recommendation']}")
    print(f"  High contributing factors: {result_high['contributing_factors']}")

    assert result_high["risk_level"] > result_med["risk_level"] > result_low["risk_level"], \
        f"FAIL: Risk not ordered! h={result_high['risk_level']}, m={result_med['risk_level']}, l={result_low['risk_level']}"
    print(f"\n  [PASS] Risk levels correctly ordered: high > med > low")

    assert result_high["likely_diseases"], "FAIL: Should have likely diseases"
    print(f"  [PASS] Likely diseases populated: {result_high['likely_diseases'][:3]}")
    print()


if __name__ == "__main__":
    test_image_preprocessing()
    test_classifier_differentiation()
    test_anomaly_detection()
    test_risk_prediction()
    print("=" * 60)
    print("ALL TESTS PASSED")
    print("=" * 60)
