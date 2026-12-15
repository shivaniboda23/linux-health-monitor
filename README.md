# Linux Server Health Monitoring and Automation

A self-directed IT infrastructure lab on Windows 11 with Ubuntu running in WSL 2. The Python monitor samples four local resource metrics, flags usage at or above 80%, and appends a timestamped summary to a CSV file. One manual launch runs five cycles and then exits.

## Objectives

- Check CPU, RAM, and storage with Linux tools and compare the results with Python readings.
- Detect high resource use with an inclusive threshold and keep an auditable local report.
- Practice restricting report access with Linux file permissions and test the alert logic without creating real load.

## Architecture

```text
Manual launch (Bash → python monitor.py)
  └── Five cycles (5-second pause between cycles)
      ├── psutil: CPU (1-second sample), RAM, /, /mnt/c
      ├── check_health(): flag each reading >= 80%
      ├── Terminal: metrics, HEALTHY/WARNING, alerts
      └── health_log.csv: append one timestamped row
After the run: restrict the CSV to mode 640 with chmod
```

**Lab setup:** Windows 11, Ubuntu 26.04.1 LTS (WSL 2), Python 3.14.4, psutil 7.2.2, Bash, and Python’s standard `csv` module. The commands `top`, `free -h`, and `df -h` were used for manual checks.

## Run locally

Run these commands in Ubuntu under WSL 2 with Windows C: mounted at `/mnt/c`. Keep the checkout in the Linux home filesystem (such as `~/linux-health-monitor`) so Linux file permissions apply as shown.

```bash
cd ~
git clone https://github.com/shivaniboda23/linux-health-monitor.git
cd linux-health-monitor
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python monitor.py
chmod 640 health_log.csv
stat -c '%a %n' health_log.csv
```

`640` gives the owner read/write access, the group read access, and everyone else no access. The script does **not** set the mode itself. The CSV is written in the current directory; additional runs append rows instead of replacing the file. An empty starting directory gives five data rows and one header after a complete run. The CSV and virtual environment are excluded from version control.

## Recorded lab results

| Result | Observed |
| --- | --- |
| Resource types | CPU, RAM, Linux root filesystem `/`, Windows C: `/mnt/c` |
| Completed run | 5 cycles × 4 metrics = 20 resource measurements |
| Example cycle | CPU 0.0%, RAM 6.9%, Linux root 0.2%, Windows C: 97.5% |
| Actual alert | Windows C: at 97.5% triggered `WARNING` in all five cycles |
| Report access | `chmod 640 health_log.csv` was applied and the resulting `-rw-r-----` mode checked |
| Alert tests | 5 of 5 passed |

The 97.5% reading came from the lab machine, not a simulated alert test or a production host. The raw CSV is not published.

## Reproduce the five alert tests

```bash
python -m unittest discover -s tests -v
```

The [tests](tests/test_monitor.py) call the existing `check_health()` function directly. They do not need `/mnt/c`, create resource load, or write a CSV.

| Case | Input (%) | Expected alerts |
| --- | --- | --- |
| Healthy | CPU 20, RAM 30 | None |
| Exactly at threshold | CPU 80 | CPU |
| Above threshold | CPU 95 | CPU |
| Multiple warnings | CPU 90, RAM 85 | CPU and RAM |
| Just below threshold | Disk 79.9 | None |

## Lab screenshots

[Five-cycle monitoring run](screenshots/11-five-cycle-warning-run.png) · [CSV row count, permissions and test output](screenshots/12-csv-permissions-and-five-tests.png)

<details>
<summary>Open the remaining lab screenshots</summary>

1. [Ubuntu and WSL kernel](screenshots/01-wsl-environment.png)
2. [Process and CPU overview (`top`)](screenshots/02-process-and-cpu-overview.png)
3. [Memory and swap (`free -h`)](screenshots/03-memory-and-swap.png)
4. [Linux and Windows filesystem usage](screenshots/04-filesystem-and-drive-usage.png)
5. [Uptime, CPU count and network interfaces](screenshots/05-uptime-cpu-and-network-interfaces.png)
6. [Sample report before restricting permissions](screenshots/06-report-before-permissions.png)
7. [Sample report after applying mode 640](screenshots/07-report-mode-640.png)
8. [Python virtual environment and psutil](screenshots/08-python-venv-and-psutil.png)
9. [CPU and RAM spot checks with psutil](screenshots/09-psutil-cpu-and-memory.png)
10. [Linux root and Windows C: spot checks with psutil](screenshots/10-psutil-filesystem-measurements.png)

</details>

## Limitations

- Runs manually for five cycles; no continuous monitoring or job scheduling.
- Uses a fixed 80% threshold. Alerts are local terminal and CSV output only.
- The monitor expects both `/` and `/mnt/c`; it does not substitute another mount when `/mnt/c` is unavailable.
- CSV rows use local system time and there is no log rotation. Report permissions are managed separately with `chmod`.
- This is a single-machine learning lab, not a production deployment.
