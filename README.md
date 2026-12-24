 # Real-Time Worker PPE Compliance Monitoring System

An end-to-end full-stack computer vision and web application that detects Personal Protective Equipment (PPE) violations—such as missing hardhats and safety vests—in real time, logs alerts to MySQL via a Spring Boot REST API, and displays live analytics with evidence snapshots on a web dashboard.

## Features
- **Real-Time AI Detection:** Runs YOLOv8 models (`yolov8n.pt`, `vest_best.pt`, `helmet_best.pt`) with OpenCV on live webcam or video feeds.
- **Automated Alerting:** Captures `.jpg` evidence snapshots, triggers local beep alerts, logs to CSV, and asynchronously sends JSON alerts to the backend.
- **Full-Stack REST API:** Java Spring Boot + Spring Data JPA backend with MySQL persistence, CRUD operations, and static snapshot serving.
- **Interactive Dashboard:**
  - Live auto-refreshing violation feed (`LIVE MONITORING`)
  - Summary KPI cards (**Total**, **Open**, **Resolved**)
  - Interactive **Chart.js** graphs (Violation Breakdown & Violations by Date)
  - Inline evidence snapshot thumbnails with click-to-enlarge modal
  - Status filters, date picker, search bar, **Export CSV**, and **Resolve / Delete / Clear Resolved / Delete All** controls

## Tech Stack
- **AI & Computer Vision:** Python, OpenCV, Ultralytics YOLOv8, PyTorch
- **Backend:** Java, Spring Boot, Spring Data JPA (Hibernate), Maven
- **Database:** MySQL
- **Frontend:** HTML5, CSS3, JavaScript (Fetch API), Chart.js

## System Architecture
`Webcam / Video Feed` -> `Python + YOLOv8 + OpenCV` -> `Async HTTP POST (JSON)` -> `Spring Boot REST API` -> `MySQL Database` -> `Live Web Dashboard`

## Screenshots

### Live Dashboard & Analytics
![Dashboard Preview](screenshots/dashboard.png)

### Enlarged Violation Evidence Snapshot (YOLOv8 Detections)
![Violation Snapshot Modal](screenshots/snapshot-modal.png)

## How to Run Locally

### 1. Database Setup (MySQL)
Create a database named `ppe_monitoring_db` in MySQL and set your credentials in `ppe-backend/src/main/resources/application.properties`.

### 2. Start the Spring Boot Backend
1. Open `ppe-backend` in IntelliJ IDEA.
2. Update the local snapshot folder path in `WebConfig.java` if needed.
3. Run `PpeBackendApplication.java`.
4. Open `http://localhost:8080/` in your browser.

### 3. Run the Python PPE Detector
```bash
cd ppe-detector
pip install -r requirements.txt
python PPE_monitor.py
```
*(Place `yolov8n.pt`, `vest_best.pt`, and `helmet_best.pt` inside the `ppe-detector` folder before running.)*

## Author
**Satyam Yadav** — B.Tech CSE
## Author
**Satyam Yadav** — B.Tech CSE

## License
Copyright © 2026 Satyam Yadav. All rights reserved. Shared for portfolio showcase only—do not copy, redistribute, or submit as your own work without permission.
