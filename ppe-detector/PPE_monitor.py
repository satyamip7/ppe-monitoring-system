import csv
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

import cv2
import requests
from ultralytics import YOLO

# ===================== SETTINGS =====================
BASE_DIR = Path(__file__).resolve().parent

# Video check ke liye test.mp4 ON hai | Webcam ke liye '#' ulta kar do
SOURCE = 0
# SOURCE = BASE_DIR / "test.mp4"

# Backend API settings
API_URL = "http://localhost:8080/api/violations"
CAMERA_ID = "CAM-01"

IMGSZ = 640               # 3 models ke saath CPU par smoother speed ke liye
COOLDOWN_SEC = 5.0        # Alert log, snapshot aur beep ke beech ka gap (seconds)
ENABLE_BEEP = True        # Windows beep sound on/off
SHOW_PERSON_BOXES = True  # False karoge to sirf total PERSONS count dikhega

# Person pehle rakha hai taaki Helmet/Vest boxes hamesha upar saaf dikhein
MODEL_CONFIGS = [
    {"name": "Person", "path": BASE_DIR / "yolov8n.pt", "conf": 0.40, "classes": [0]},
    {"name": "Vest", "path": BASE_DIR / "vest_best.pt", "conf": 0.40, "classes": None},
    {"name": "Helmet", "path": BASE_DIR / "helmet_best.pt", "conf": 0.40, "classes": None},
]

LOG_CSV = BASE_DIR / "violations_log.csv"
VIOLATIONS_DIR = BASE_DIR / "violations"
# ====================================================


def ensure_storage():
    VIOLATIONS_DIR.mkdir(exist_ok=True)
    if not LOG_CSV.exists() or LOG_CSV.stat().st_size == 0:
        with open(LOG_CSV, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(["timestamp", "violations", "snapshot"])


def play_beep():
    if not ENABLE_BEEP:
        return
    try:
        import winsound
        winsound.Beep(1200, 250)
    except Exception:
        print("\a", end="", flush=True)


def send_to_backend(violation_type, person_count, snapshot_path):
    payload = {
        "cameraId": CAMERA_ID,
        "violationType": violation_type,
        "personCount": person_count,
        "snapshotPath": snapshot_path,
    }
    try:
        res = requests.post(API_URL, json=payload, timeout=3)
        if res.status_code in (200, 201):
            print(f"[DB SAVED] ID: {res.json().get('id')} | {violation_type}")
        else:
            print(f"[DB ERROR] Status: {res.status_code} | {res.text}")
    except Exception as e:
        print(f"[BACKEND OFFLINE] Could not send alert: {e}")


def load_models():
    loaded = []
    for cfg in MODEL_CONFIGS:
        path = cfg["path"]
        if not path.exists():
            print(f"ERROR: Model file nahi mili -> {path}")
            sys.exit(1)
        print(f"Loading {cfg['name']} model: {path.name}")
        loaded.append((cfg, YOLO(str(path))))
    return loaded


def main():
    ensure_storage()
    models = load_models()

    source_arg = SOURCE if isinstance(SOURCE, int) else str(SOURCE)
    if isinstance(SOURCE, Path) and not SOURCE.exists():
        print(f"ERROR: Video file nahi mili -> {SOURCE}")
        sys.exit(1)

    cap = cv2.VideoCapture(source_arg)
    if not cap.isOpened():
        print(f"ERROR: Camera/video open nahi hui -> {source_arg}")
        sys.exit(1)

    win_name = "PPE Monitor (Press Q to quit)"
    cv2.namedWindow(win_name, cv2.WINDOW_NORMAL)
    window_sized = False

    last_alert = 0.0
    prev_time = time.time()
    print("Running! Band karne ke liye video window par 'Q' dabao.")

    try:
        while True:
            ok, frame = cap.read()
            if not ok or frame is None:
                if not isinstance(SOURCE, int):
                    print("Video khatam ho gayi.")
                break

            h, w = frame.shape[:2]
            if not window_sized:
                if w > 1280:
                    scale = 1280 / w
                    cv2.resizeWindow(win_name, int(w * scale), int(h * scale))
                else:
                    cv2.resizeWindow(win_name, w, h)
                window_sized = True

            font_scale = max(0.5, w / 1600)
            thick = max(2, int(w / 640))

            person_count = 0
            violations = []

            for cfg, mdl in models:
                kwargs = {"conf": cfg["conf"], "imgsz": IMGSZ, "verbose": False}
                if cfg["classes"] is not None:
                    kwargs["classes"] = cfg["classes"]

                res = mdl.predict(frame, **kwargs)[0]
                if res.boxes is None:
                    continue

                for box in res.boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                    cls_name = mdl.names[int(box.cls[0])]
                    score = float(box.conf[0])
                    upper_name = cls_name.upper()
                    is_violation = upper_name.startswith("NO")

                    if upper_name == "PERSON":
                        person_count += 1
                        if not SHOW_PERSON_BOXES:
                            continue
                        color = (220, 140, 0)   # Blue = person
                    elif is_violation:
                        color = (0, 0, 220)     # Red = violation
                    else:
                        color = (0, 170, 0)     # Green = compliant PPE

                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, thick)
                    label = f"{cls_name} {score:.2f}"
                    (tw, th), _ = cv2.getTextSize(
                        label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, max(1, thick - 1)
                    )
                    ty1 = max(th + 8, y1)
                    cv2.rectangle(frame, (x1, ty1 - th - 8), (x1 + tw + 6, ty1), color, -1)
                    cv2.putText(
                        frame,
                        label,
                        (x1 + 3, ty1 - 4),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        font_scale,
                        (255, 255, 255),
                        max(1, thick - 1),
                    )

                    if is_violation:
                        violations.append(f"{cls_name} ({score:.2f})")

            now = time.time()
            fps = 1.0 / max(now - prev_time, 1e-6)
            prev_time = now

            hud_text = f"PERSONS: {person_count}  |  VIOLATIONS: {len(violations)}  |  FPS: {fps:.1f}"
            hud_scale = max(0.5, min(0.85, w / 1100))
            hud_thick = 2 if w >= 900 else 1
            (htw, hth), h_base = cv2.getTextSize(
                hud_text, cv2.FONT_HERSHEY_SIMPLEX, hud_scale, hud_thick
            )
            cv2.rectangle(frame, (10, 10), (22 + htw, 22 + hth + h_base), (20, 20, 20), -1)
            hud_color = (0, 70, 255) if violations else (0, 220, 0)
            cv2.putText(
                frame,
                hud_text,
                (16, 16 + hth),
                cv2.FONT_HERSHEY_SIMPLEX,
                hud_scale,
                hud_color,
                hud_thick,
            )

            if violations and (now - last_alert >= COOLDOWN_SEC):
                ts = datetime.now()
                ts_str = ts.strftime("%Y-%m-%d %H:%M:%S")
                snap_name = f"alert_{ts.strftime('%Y%m%d_%H%M%S')}.jpg"
                snap_path = VIOLATIONS_DIR / snap_name
                rel_snap = str(snap_path.relative_to(BASE_DIR))
                cv2.imwrite(str(snap_path), frame)

                violations_str = " | ".join(violations)

                with open(LOG_CSV, "a", newline="", encoding="utf-8") as f:
                    csv.writer(f).writerow([
                        ts_str,
                        violations_str,
                        rel_snap,
                    ])

                print(f"[ALERT] {ts_str} | Persons: {person_count} | Violations: {len(violations)}")

                # Background mein beep aur Spring Boot API call
                threading.Thread(target=play_beep, daemon=True).start()
                threading.Thread(
                    target=send_to_backend,
                    args=(violations_str, person_count, rel_snap),
                    daemon=True,
                ).start()

                last_alert = now

            cv2.imshow(win_name, frame)
            if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q")):
                break
    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print(f"Closed. Logs: {LOG_CSV} | Snapshots: {VIOLATIONS_DIR}")


if __name__ == "__main__":
    main()