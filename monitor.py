
import psutil
import csv
import time
from datetime import datetime
from pathlib import Path

THRESHOLD = 80
LOG_FILE = Path("health_log.csv")


def collect_resources():
    return {
        "CPU": psutil.cpu_percent(interval=1),
        "RAM": psutil.virtual_memory().percent,
        "Linux Disk": psutil.disk_usage("/").percent,
        "Windows C Drive": psutil.disk_usage("/mnt/c").percent
    }


def check_health(resources):
    alerts = []

    for name, usage in resources.items():
        if usage >= THRESHOLD:
            alerts.append(name)

    return alerts


def monitor():
    resources = collect_resources()
    alerts = check_health(resources)
    timestamp = datetime.now().isoformat(timespec="seconds")
    status = "WARNING" if alerts else "HEALTHY"

    print("\n" + "=" * 45)
    print("LINUX SYSTEM HEALTH MONITOR")
    print("Timestamp:", timestamp)
    print("=" * 45)

    for name, usage in resources.items():
        print(f"{name:<20}: {usage:.1f}%")

    print("System Status:", status)

    for name in alerts:
        print(f"ALERT: {name} usage is {resources[name]}%")

    new_file = not LOG_FILE.exists()

    with LOG_FILE.open("a", newline="") as file:
        writer = csv.writer(file)

        if new_file:
            writer.writerow([
                "Timestamp", "CPU", "RAM",
                "Linux Disk", "Windows C Drive",
                "Status", "Alerts"
            ])

        writer.writerow([
            timestamp,
            *resources.values(),
            status,
            ", ".join(alerts)
        ])

    print("Report saved to health_log.csv")


if __name__ == "__main__":
    try:
        for i in range(5):
            monitor()

            if i < 4:
                time.sleep(5)

        print("\nMonitoring completed successfully.")

    except KeyboardInterrupt:
        print("\nMonitoring stopped by user.")


