# 🚀 Process Pulse — Live Windows Process Activity & Insights

A lightweight, real-time process monitoring dashboard built with Python (`psutil`) and a modern web frontend.

---

## ✨ Features

- **⚡ Live Process Activity & Disk I/O**:
  - Real-time **Disk Read Rate** and **Disk Write Rate** per process and across the whole system (e.g., `KB/s`, `MB/s`).
  - Real-time **CPU %** per process with color-coded load indicators.
  - **RAM Usage** (RSS working set, virtual memory, memory percentage).
- **🎯 CPU Radar / Active Applications Spotlight**:
  - Instantly see which applications are currently burning CPU cycles.
- **👶 Freshly Spawned Processes Feed**:
  - Live chronological radar tracking newly launched applications and background tasks as they spawn.
- **💡 Dynamic Fun Facts & System Trivia**:
  - *Veteran Process*: Identifies the oldest surviving process and its uptime.
  - *RAM King*: Aggregates memory usage by app name (e.g., Chrome/Edge tabs).
  - *Multithread Champion*: Highlights the process running the most concurrent threads.
  - *Disk Burner*: Catches the app reading/writing the most data in real time.
  - *OS Trivia*: Fun facts about Windows kernels, PID 0/4, virtual address space, and scheduler priorities.
- **🔍 Deep-Dive Process Diagnostics**:
  - Click **Inspect** on any process to view its binary executable path, full command-line arguments, parent process, open network connections/sockets (TCP/UDP), and open file handles.
  - Terminate hung/unwanted processes with one click.
- **📊 Real-time Controls**:
  - Search by name or PID.
  - Sort by any column (CPU %, Memory, Disk Read, Disk Write, Threads, Age).
  - Pause / Resume stream and adjust refresh rates (1s, 2s, 5s).

---

## 🛠️ How to Run

### Method 1: One-Click Launcher (Windows)
Double-click [`run.bat`](hobbi/run.bat). It will automatically open your default browser to `http://localhost:5050`.

### Method 2: Command Line
1. Open a terminal in the `hobbi` directory:
   ```powershell
   cd hobbi
   ```
2. (Optional) Install dependencies if not already installed:
   ```powershell
   pip install -r requirements.txt
   ```
3. Run the application:
   ```powershell
   python app.py
   ```
4. Open [http://localhost:5050](http://localhost:5050) in your web browser.

---

## 📁 Project Structure

```
hobbi/
├── app.py                # Multithreaded Python backend & telemetry engine
├── requirements.txt      # Python dependencies (psutil)
├── run.bat               # 1-click Windows batch launcher
├── README.md             # Project documentation
└── static/
    └── index.html        # Glassmorphism real-time dashboard UI
```
