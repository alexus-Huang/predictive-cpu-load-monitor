# Predictive CPU Load Monitor

A live dashboard that reads a machine's CPU and RAM usage and forecasts CPU load about 10 seconds ahead,
showing a NORMAL or WARNING status.

![Dashboard screenshot](image.png)

## How it works
1. `logger.py` records CPU, RAM and disk telemetry with psutil, about once per second, to `data/telemetry.csv`.
2. `train_model.py` builds features (CPU %, RAM %, 5-reading rolling average, CPU trend), trains a linear
   regression model and saves it to `models/thermal_model.pkl`.
3. `app.py` serves live predictions through a Flask REST API.
4. The dashboard polls every 3 seconds and plots readings with Chart.js.

## Results
Evaluated with a chronological 75/25 train/test split (no shuffling) to avoid time-series leakage.

| Approach | MAE (CPU percentage points) |
|---|---|
| Persistence baseline (load stays the same) | 8.83 |
| Linear regression | 6.72 |

Linear regression cut forecast error by 24%. A Random Forest added no meaningful gain, so I kept the simpler model.
Run `python evaluate_models.py` to compare models on your own logged session. Numbers vary between sessions.

## Tech stack
Python, psutil, pandas, scikit-learn, joblib, Flask, JavaScript, Chart.js

## Setup
```bash
git clone https://github.com/alexus-Huang/predictive-cpu-load-monitor.git
cd predictive-cpu-load-monitor
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
mkdir -p data models
python logger.py           # collects about 15 minutes of data
python train_model.py
python app.py
```
