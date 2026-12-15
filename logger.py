import os
import time
import pandas as pd
import psutil

os.makedirs("data", exist_ok=True)

end_time = time.time() + (15 * 60)
data = []

try:
    while time.time() < end_time:
        disk = psutil.disk_io_counters()
        cpu_percent = psutil.cpu_percent(interval=1)
        ram_percent = psutil.virtual_memory().percent
        timestamp = time.time()

        data.append({
            "cpu_percent": cpu_percent,
            "ram_percent": ram_percent,
            "time_stamp": timestamp,
            "read_bytes": disk.read_bytes if disk else 0,
            "write_bytes": disk.write_bytes if disk else 0,
        })
except KeyboardInterrupt:
    print("\nLogging stopped early by user. Saving collected rows...")

if data:
    output_path = os.path.join("data", "telemetry.csv")
    pd.DataFrame(data).to_csv(output_path, index=False)
    print(f"Saved {len(data)} rows to {output_path}")
else:
    print("No data collected.")