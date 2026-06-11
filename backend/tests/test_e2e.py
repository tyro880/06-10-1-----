"""
End-to-end integration test: upload image → diagnosis → generate report.
Tests the full pipeline including non-RGB image handling.
Run with: cd backend && python -m tests.test_e2e
"""
import asyncio
import io
import sys
sys.path.insert(0, '.')

from PIL import Image
import numpy as np


async def run_e2e():
    from app.database import async_session_factory, engine, Base
    from app.models import *
    from app.services import auth_service, diagnosis_service, report_service, sensor_service
    from app.services import prediction_service
    from app.schemas.user import UserRegister
    from app.core.security import get_password_hash

    # Setup DB
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    print("=" * 60)
    print("END-TO-END TEST: Full Diagnosis Pipeline")
    print("=" * 60)

    async with async_session_factory() as db:
        # 1. Register user
        print("\n[1/7] Registering test user...")
        reg_data = UserRegister(
            username="e2e_farmer",
            email="e2e@test.com",
            password="testpass123",
            role="farmer",
            region="山东省济南市",
        )
        user = await auth_service.register_user(db, reg_data)
        await db.commit()
        print(f"  ✓ User created: {user.username} (id={user.id})")

        # 2. Upload RGB image
        print("\n[2/7] Uploading RGB leaf image...")
        img_rgb = Image.new("RGB", (640, 480))
        pixels = np.array(img_rgb)
        # Simulate a leaf with brown spots on green background
        pixels[100:400, 100:540, 1] = 150  # green background
        pixels[150:250, 200:350, 0] = 160  # brown spot R
        pixels[150:250, 200:350, 1] = 80   # brown spot G
        pixels[150:250, 200:350, 2] = 30   # brown spot B
        img_rgb = Image.fromarray(pixels)
        buf = io.BytesIO()
        img_rgb.save(buf, format="JPEG")
        rgb_bytes = buf.getvalue()

        diag1 = await diagnosis_service.create_diagnosis(db, user, rgb_bytes, "leaf_green_brown.jpg")
        await db.commit()
        print(f"  ✓ Diagnosis completed: {diag1.top1_disease} ({diag1.top1_confidence:.4f})")
        print(f"    Top2: {diag1.top2_disease} ({diag1.top2_confidence:.4f})")
        print(f"    Top3: {diag1.top3_disease} ({diag1.top3_confidence:.4f})")
        print(f"    Inference time: {diag1.inference_time_ms}ms")
        assert diag1.status.value == "completed"
        assert diag1.inference_time_ms is not None

        # 3. Upload RGBA image (the bug case)
        print("\n[3/7] Uploading RGBA PNG (non-RGB format test)...")
        img_rgba = Image.new("RGBA", (480, 480), (0, 0, 0, 0))
        pixels_rgba = np.array(img_rgba)
        # Simulate yellow/rust colored leaf
        pixels_rgba[50:430, 50:430, 0] = 200  # R high
        pixels_rgba[50:430, 50:430, 1] = 180  # G high
        pixels_rgba[50:430, 50:430, 2] = 40   # B low
        pixels_rgba[50:430, 50:430, 3] = 255  # opaque
        img_rgba = Image.fromarray(pixels_rgba, "RGBA")
        buf2 = io.BytesIO()
        img_rgba.save(buf2, format="PNG")
        rgba_bytes = buf2.getvalue()

        diag2 = await diagnosis_service.create_diagnosis(db, user, rgba_bytes, "leaf_rgba.png")
        await db.commit()
        print(f"  ✓ RGBA handled successfully: {diag2.top1_disease} ({diag2.top1_confidence:.4f})")
        assert diag2.status.value == "completed"

        # 4. Upload P-mode (palette) image
        print("\n[4/7] Uploading palette-mode PNG...")
        img_p = Image.new("P", (320, 320))
        img_p.putpalette([i % 256 for i in range(768)])
        buf3 = io.BytesIO()
        img_p.save(buf3, format="PNG")
        p_bytes = buf3.getvalue()

        diag3 = await diagnosis_service.create_diagnosis(db, user, p_bytes, "leaf_palette.png")
        await db.commit()
        print(f"  ✓ P-mode handled successfully: {diag3.top1_disease} ({diag3.top1_confidence:.4f})")

        # 5. Verify different images get DIFFERENT results
        print("\n[5/7] Verifying classification varies by image content...")
        assert not (
            diag1.top1_disease == diag2.top1_disease == diag3.top1_disease and
            abs(diag1.top1_confidence - diag2.top1_confidence) < 0.001
        ), "FAIL: All images returning identical results!"
        print(f"  ✓ Results vary:")
        print(f"    Image 1 (green+brown): {diag1.top1_disease}")
        print(f"    Image 2 (yellow/rust): {diag2.top1_disease}")
        print(f"    Image 3 (palette):     {diag3.top1_disease}")

        # 6. Generate diagnosis report
        print("\n[6/7] Generating diagnosis report...")
        report = await report_service.generate_report(db, diag1.id, user)
        await db.commit()
        print(f"  ✓ Report generated: id={report.id}")
        assert report.content_json is not None
        assert "diagnosis_result" in report.content_json
        assert report.content_json["diagnosis_result"]["primary_diagnosis"] == diag1.top1_disease

        # 7. Sensor data + anomaly detection + risk prediction
        print("\n[7/7] Testing sensor → anomaly → risk prediction pipeline...")
        from app.schemas.sensor import DeviceCreate
        device = await sensor_service.create_device(db, user, {
            "device_name": "E2E-Station-01",
            "device_type": "weather",
            "region": "山东省济南市",
            "location_lat": 36.65,
            "location_lng": 117.12,
        })
        await db.commit()

        # Insert 30 days of sensor readings with a spike at the end
        readings_data = []
        for i in range(48):
            temp = 26.0 + (i % 5) * 0.5
            humid = 72.0 + (i % 3) * 2.0
            if i >= 46:  # spike in last 2 readings
                temp = 42.0
                humid = 95.0
            readings_data.append({
                "device_id": device.id,
                "temperature": temp,
                "humidity": humid,
                "soil_moisture": 55.0 + i * 0.1,
                "rainfall": 2.0 if i % 10 == 0 else 0.0,
            })
        await sensor_service.create_readings(db, readings_data)
        await db.commit()

        # Run anomaly detection
        alerts = await sensor_service.run_anomaly_detection(db, device.id)
        await db.commit()
        print(f"  ✓ Anomaly detection found {len(alerts)} alerts")
        for alert in alerts:
            print(f"    - {alert.anomaly_type}: severity={alert.severity.value}, {alert.description}")
        assert len(alerts) > 0, "FAIL: Anomaly detection should have caught the temperature spike!"

        # Run risk prediction
        predictions = await prediction_service.trigger_prediction(db, ["山东省济南市"])
        await db.commit()
        print(f"  ✓ Risk prediction generated {len(predictions)} predictions")
        if predictions:
            p = predictions[0]
            print(f"    First prediction: risk_level={p.predicted_risk_level}, date={p.target_date}")
            assert p.predicted_risk_level > 0, "FAIL: Risk prediction returned 0!"

    print("\n" + "=" * 60)
    print("ALL TESTS PASSED ✓")
    print("=" * 60)

    # Cleanup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(run_e2e())
