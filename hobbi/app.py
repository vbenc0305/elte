import os
import sys
import time
import json
import random
import datetime
import threading
from collections import deque
from http.server import HTTPServer, SimpleHTTPRequestHandler
import psutil

PORT = 5050
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

# Process state tracker for delta calculation (Disk I/O rate, CPU rate, history)
_lock = threading.Lock()
_prev_proc_io = {}  # pid -> (read_bytes, write_bytes, timestamp)
_prev_proc_mem = {}  # pid -> (rss, timestamp)
_prev_proc_threads = {}  # pid -> threads
_prev_proc_conns = {}  # pid -> set of raddr
_prev_sys_io = (0, 0, time.time())
_known_pids = set()
_spawn_history = []  # list of {pid, name, created_at, formatted_time}
_process_logs = {}  # pid -> deque of log items

# Global cached snapshot updated in a background thread for instant web response
_cached_data = {
    "system": {},
    "processes": [],
    "top_cpu": [],
    "newest_processes": [],
    "fun_facts": [],
    "updated_at": 0
}

SYSTEM_TRIVIA = [
    "PID 0 (System Idle Process) isn't a real program — it represents CPU cycles spent doing nothing!",
    "On Windows, PID 4 is always the NT Kernel ('System') managing drivers and system threads.",
    "Modern browsers like Chrome and Edge run each tab and extension in a separate isolated process.",
    "A single process can spawn thousands of threads to do work concurrently across all your CPU cores.",
    "When a process performs 'Read' activity, it might be loading textures, reading cache, or streaming data.",
    "Disk write spikes often happen when apps auto-save documents, flush log buffers, or update caches.",
    "Windows assigns virtual memory address space up to 128 Terabytes for 64-bit user processes!",
    "Process priority classes determine which app gets CPU time first when your system is under heavy load."
]

def format_bytes(b):
    if b is None or b < 0:
        return "0 B"
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if b < 1024.0:
            return f"{b:.1f} {unit}"
        b /= 1024.0
    return f"{b:.1f} PB"

def format_rate(bps):
    if bps is None or bps < 0:
        return "0 B/s"
    for unit in ['B/s', 'KB/s', 'MB/s', 'GB/s']:
        if bps < 1024.0:
            return f"{bps:.1f} {unit}"
        bps /= 1024.0
    return f"{bps:.1f} PB/s"

def format_uptime(seconds):
    if seconds < 0:
        return "just now"
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    d, h = divmod(h, 24)
    if d > 0:
        return f"{d}d {h}h {m}m"
    elif h > 0:
        return f"{h}h {m}m {s}s"
    elif m > 0:
        return f"{m}m {s}s"
    return f"{s}s"

def append_proc_log(pid, log_type, message):
    global _process_logs
    if pid not in _process_logs:
        _process_logs[pid] = deque(maxlen=60)
    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    _process_logs[pid].append({
        "time": now_str,
        "type": log_type,  # CPU, READ, WRITE, MEMORY, THREAD, NET, IDLE
        "message": message
    })

def get_process_snapshot():
    global _prev_proc_io, _prev_proc_mem, _prev_proc_threads, _prev_sys_io, _known_pids, _spawn_history, _process_logs
    now = time.time()
    
    # System wide metrics
    cpu_total = psutil.cpu_percent(interval=None)
    cpu_count_logical = psutil.cpu_count(logical=True) or 1
    cpu_count_phys = psutil.cpu_count(logical=False) or 1
    cpu_per_core = psutil.cpu_percent(interval=None, percpu=True)
    
    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()
    
    # System Disk I/O Rate
    disk_io = psutil.disk_io_counters()
    prev_read_bytes, prev_write_bytes, prev_time = _prev_sys_io
    dt = max(now - prev_time, 0.001)
    
    sys_read_rate = 0
    sys_write_rate = 0
    if disk_io and prev_time > 0:
        sys_read_rate = max(0, (disk_io.read_bytes - prev_read_bytes) / dt)
        sys_write_rate = max(0, (disk_io.write_bytes - prev_write_bytes) / dt)
    
    if disk_io:
        _prev_sys_io = (disk_io.read_bytes, disk_io.write_bytes, now)

    # Process iteration
    processes = []
    current_pids = set()
    new_proc_io = {}
    new_proc_mem = {}
    new_proc_threads = {}
    
    total_threads = 0
    oldest_proc = None
    newest_proc = None
    max_threads_proc = None
    highest_io_proc = None
    highest_io_total = 0
    app_memory_map = {}

    for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info', 'memory_percent', 'num_threads', 'create_time', 'status', 'username']):
        try:
            info = p.info
            pid = info['pid']
            if pid == 0:
                continue
                
            current_pids.add(pid)
            name = info['name'] or f"PID-{pid}"
            cpu = info['cpu_percent'] or 0.0
            threads = info['num_threads'] or 1
            total_threads += threads
            
            mem_bytes = info['memory_info'].rss if info['memory_info'] else 0
            mem_percent = info['memory_percent'] or 0.0
            created_at = info['create_time'] or now
            uptime_sec = max(0, now - created_at)
            status = info['status'] or 'running'
            user = info['username'] or 'N/A'
            
            # Disk I/O calculation for process
            read_rate = 0
            write_rate = 0
            try:
                pio = p.io_counters()
                if pio:
                    new_proc_io[pid] = (pio.read_bytes, pio.write_bytes, now)
                    if pid in _prev_proc_io:
                        p_read_prev, p_write_prev, p_time_prev = _prev_proc_io[pid]
                        p_dt = max(now - p_time_prev, 0.001)
                        read_bytes_delta = pio.read_bytes - p_read_prev
                        write_bytes_delta = pio.write_bytes - p_write_prev
                        read_rate = max(0, read_bytes_delta / p_dt)
                        write_rate = max(0, write_bytes_delta / p_dt)
                        
                        # Generate live activity log events
                        if read_bytes_delta > 1024:
                            append_proc_log(pid, "READ", f"Read +{format_bytes(read_bytes_delta)} from storage (Rate: {format_rate(read_rate)})")
                        if write_bytes_delta > 1024:
                            append_proc_log(pid, "WRITE", f"Wrote +{format_bytes(write_bytes_delta)} to storage (Rate: {format_rate(write_rate)})")
            except (psutil.AccessDenied, psutil.NoSuchProcess, AttributeError):
                pass

            # Memory delta tracking
            new_proc_mem[pid] = mem_bytes
            if pid in _prev_proc_mem:
                mem_delta = mem_bytes - _prev_proc_mem[pid]
                if abs(mem_delta) > 2 * 1024 * 1024:  # > 2MB change
                    action = "Allocated +" if mem_delta > 0 else "Released -"
                    append_proc_log(pid, "MEMORY", f"{action}{format_bytes(abs(mem_delta))} RAM (Current RSS: {format_bytes(mem_bytes)})")

            # Thread delta tracking
            new_proc_threads[pid] = threads
            if pid in _prev_proc_threads:
                th_delta = threads - _prev_proc_threads[pid]
                if th_delta != 0:
                    action = f"Spawned +{th_delta} thread(s)" if th_delta > 0 else f"Terminated {abs(th_delta)} thread(s)"
                    append_proc_log(pid, "THREAD", f"{action} (Active pool: {threads} threads)")

            # CPU activity logging
            if cpu >= 5.0:
                append_proc_log(pid, "CPU", f"Heavy compute cycle: {cpu:.1f}% CPU across {threads} active threads")
            elif cpu >= 1.0:
                append_proc_log(pid, "CPU", f"Processing workload: {cpu:.1f}% CPU usage")

            # Periodic heartbeat if no logs exist yet
            if pid not in _process_logs or len(_process_logs[pid]) == 0:
                append_proc_log(pid, "SYS", f"Process initialized: {name} (PID: {pid}, Uptime: {format_uptime(uptime_sec)})")

            # Track grouped memory per app name
            app_group_name = name.lower()
            if app_group_name not in app_memory_map:
                app_memory_map[app_group_name] = {"name": name, "total_mem": 0, "count": 0}
            app_memory_map[app_group_name]["total_mem"] += mem_bytes
            app_memory_map[app_group_name]["count"] += 1

            proc_item = {
                "pid": pid,
                "name": name,
                "cpu": round(cpu, 1),
                "memory_bytes": mem_bytes,
                "memory_str": format_bytes(mem_bytes),
                "memory_percent": round(mem_percent, 1),
                "read_rate": round(read_rate),
                "read_rate_str": format_rate(read_rate),
                "write_rate": round(write_rate),
                "write_rate_str": format_rate(write_rate),
                "threads": threads,
                "created_at": created_at,
                "uptime_str": format_uptime(uptime_sec),
                "uptime_sec": int(uptime_sec),
                "status": status,
                "user": user
            }
            processes.append(proc_item)

            if oldest_proc is None or created_at < oldest_proc['created_at']:
                if created_at > 0:
                    oldest_proc = proc_item
            if newest_proc is None or created_at > newest_proc['created_at']:
                newest_proc = proc_item
            if max_threads_proc is None or threads > max_threads_proc['threads']:
                max_threads_proc = proc_item
            
            combined_io = read_rate + write_rate
            if combined_io > highest_io_total and combined_io > 1024:
                highest_io_total = combined_io
                highest_io_proc = proc_item

        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    _prev_proc_io = new_proc_io
    _prev_proc_mem = new_proc_mem
    _prev_proc_threads = new_proc_threads

    # Clean up dead PIDs from process logs
    dead_pids = set(_process_logs.keys()) - current_pids
    for dpid in dead_pids:
        del _process_logs[dpid]

    # Detect newly spawned processes
    if _known_pids:
        newly_born_pids = current_pids - _known_pids
        for npid in newly_born_pids:
            matching = next((p for p in processes if p['pid'] == npid), None)
            if matching:
                _spawn_history.insert(0, {
                    "pid": matching['pid'],
                    "name": matching['name'],
                    "spawn_time": datetime.datetime.now().strftime("%H:%M:%S"),
                    "memory_str": matching['memory_str'],
                    "cpu": matching['cpu']
                })
                append_proc_log(matching['pid'], "SYS", f"🚀 Process spawned: {matching['name']} at {datetime.datetime.now().strftime('%H:%M:%S')}")
        _spawn_history = _spawn_history[:25]
    _known_pids = current_pids

    # Top CPU consumers
    top_cpu = sorted([p for p in processes if p['cpu'] > 0.0], key=lambda x: x['cpu'], reverse=True)[:10]
    if not top_cpu:
        top_cpu = sorted(processes, key=lambda x: x['memory_bytes'], reverse=True)[:5]

    top_app_mem = None
    if app_memory_map:
        sorted_apps = sorted(app_memory_map.values(), key=lambda x: x['total_mem'], reverse=True)
        if sorted_apps:
            top_app_mem = sorted_apps[0]

    fun_facts = []
    if oldest_proc:
        fun_facts.append({
            "badge": "Veteran Process",
            "icon": "hourglass",
            "title": f"Oldest Survivor: {oldest_proc['name']}",
            "desc": f"PID {oldest_proc['pid']} has been running non-stop for {oldest_proc['uptime_str']}!"
        })
        
    if newest_proc and newest_proc['uptime_sec'] < 300:
        fun_facts.append({
            "badge": "Freshly Spawned",
            "icon": "sparkles",
            "title": f"Baby Process: {newest_proc['name']}",
            "desc": f"PID {newest_proc['pid']} was born just {newest_proc['uptime_str']} ago."
        })

    if top_app_mem and top_app_mem['total_mem'] > 100 * 1024 * 1024:
        fun_facts.append({
            "badge": "RAM King",
            "icon": "database",
            "title": f"Memory Heavyweight: {top_app_mem['name']}",
            "desc": f"Consuming {format_bytes(top_app_mem['total_mem'])} across {top_app_mem['count']} instance(s)!"
        })

    if max_threads_proc and max_threads_proc['threads'] > 20:
        fun_facts.append({
            "badge": "Multithread Champion",
            "icon": "cpu",
            "title": f"Thread Monster: {max_threads_proc['name']}",
            "desc": f"Spinning up {max_threads_proc['threads']} concurrent threads under PID {max_threads_proc['pid']}!"
        })

    if highest_io_proc:
        fun_facts.append({
            "badge": "Disk Burner",
            "icon": "hard-drive",
            "title": f"Busiest Disk Worker: {highest_io_proc['name']}",
            "desc": f"Moving {format_rate(highest_io_total)} (Read: {highest_io_proc['read_rate_str']}, Write: {highest_io_proc['write_rate_str']})."
        })

    fun_facts.append({
        "badge": "OS Fact",
        "icon": "info",
        "title": "System Trivia",
        "desc": random.choice(SYSTEM_TRIVIA)
    })

    processes.sort(key=lambda x: (x['cpu'], x['memory_bytes']), reverse=True)
    newest_list = sorted(processes, key=lambda x: x['created_at'], reverse=True)[:10]

    return {
        "system": {
            "cpu_percent": round(cpu_total, 1),
            "cpu_cores": cpu_count_logical,
            "cpu_physical_cores": cpu_count_phys,
            "cpu_per_core": [round(c, 1) for c in cpu_per_core],
            "mem_total_str": format_bytes(mem.total),
            "mem_used_str": format_bytes(mem.used),
            "mem_percent": round(mem.percent, 1),
            "swap_percent": round(swap.percent, 1),
            "disk_read_rate": round(sys_read_rate),
            "disk_read_rate_str": format_rate(sys_read_rate),
            "disk_write_rate": round(sys_write_rate),
            "disk_write_rate_str": format_rate(sys_write_rate),
            "total_processes": len(processes),
            "total_threads": total_threads,
            "boot_time_str": datetime.datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S"),
            "system_uptime_str": format_uptime(now - psutil.boot_time())
        },
        "processes": processes,
        "top_cpu": top_cpu,
        "newest_processes": newest_list,
        "spawn_history": _spawn_history,
        "fun_facts": fun_facts,
        "updated_at": round(now, 2)
    }

def background_monitor():
    global _cached_data
    psutil.cpu_percent(interval=None)
    while True:
        try:
            snapshot = get_process_snapshot()
            with _lock:
                _cached_data = snapshot
        except Exception as e:
            print(f"[Monitor Error] {e}", file=sys.stderr)
        time.sleep(1.0)

class RequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def do_GET(self):
        if self.path == '/api/stats' or self.path.startswith('/api/stats?'):
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            self.end_headers()
            with _lock:
                payload = json.dumps(_cached_data).encode('utf-8')
            self.wfile.write(payload)
            return

        if self.path.startswith('/api/process/') and '/logs' in self.path:
            parts = self.path.split('/')
            pid_str = parts[3]
            try:
                pid = int(pid_str)
                with _lock:
                    logs = list(_process_logs.get(pid, []))
                
                # Check current live status summary
                proc = psutil.Process(pid)
                cpu = proc.cpu_percent(interval=None)
                threads = proc.num_threads()
                status = proc.status()
                
                activity_summary = "Idling (Waiting on I/O or user input)"
                if cpu >= 5.0:
                    activity_summary = f"🔥 High CPU Calculation ({cpu:.1f}%)"
                elif cpu > 0.0:
                    activity_summary = f"⚡ Active Computation ({cpu:.1f}%)"
                
                try:
                    pio = proc.io_counters()
                    if pio and pid in _prev_proc_io:
                        r_prev, w_prev, t_prev = _prev_proc_io[pid]
                        r_rate = (pio.read_bytes - r_prev) / max(time.time() - t_prev, 0.001)
                        w_rate = (pio.write_bytes - w_prev) / max(time.time() - t_prev, 0.001)
                        if w_rate > 1024 * 1024:
                            activity_summary = f"💾 Heavy Disk Writing ({format_rate(w_rate)})"
                        elif r_rate > 1024 * 1024:
                            activity_summary = f"📂 Heavy Disk Reading ({format_rate(r_rate)})"
                except Exception:
                    pass

                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({
                    "pid": pid,
                    "name": proc.name(),
                    "status": status,
                    "activity_summary": activity_summary,
                    "cpu": cpu,
                    "threads": threads,
                    "logs": logs
                }).encode('utf-8'))
                return
            except Exception as e:
                self.send_response(404)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
                return

        if self.path.startswith('/api/process/'):
            pid_str = self.path.split('/')[-1].split('?')[0]
            try:
                pid = int(pid_str)
                proc = psutil.Process(pid)
                
                p_mem = proc.memory_full_info() if hasattr(proc, 'memory_full_info') else proc.memory_info()
                exe = "N/A"
                cwd = "N/A"
                cmdline = []
                connections = []
                open_files = []
                parent_name = "None"
                parent_pid = None
                
                try:
                    exe = proc.exe()
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    pass
                try:
                    cwd = proc.cwd()
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    pass
                try:
                    cmdline = proc.cmdline()
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    pass
                try:
                    parent = proc.parent()
                    if parent:
                        parent_name = parent.name()
                        parent_pid = parent.pid
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    pass
                try:
                    get_conns = getattr(proc, 'net_connections', getattr(proc, 'connections', None))
                    conns = get_conns(kind='inet') if get_conns else []
                    connections = [{
                        "fd": c.fd,
                        "family": "IPv4" if c.family == 2 else "IPv6",
                        "type": "TCP" if c.type == 1 else "UDP",
                        "laddr": f"{c.laddr.ip}:{c.laddr.port}" if c.laddr else "",
                        "raddr": f"{c.raddr.ip}:{c.raddr.port}" if c.raddr else "-",
                        "status": c.status
                    } for c in conns[:15]]
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    pass
                try:
                    files = proc.open_files()
                    open_files = [f.path for f in files[:20]]
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    pass

                with _lock:
                    recent_logs = list(_process_logs.get(pid, []))

                details = {
                    "pid": pid,
                    "name": proc.name(),
                    "status": proc.status(),
                    "cpu_percent": proc.cpu_percent(interval=None),
                    "memory_rss": format_bytes(p_mem.rss),
                    "memory_vms": format_bytes(p_mem.vms),
                    "threads": proc.num_threads(),
                    "created_at": datetime.datetime.fromtimestamp(proc.create_time()).strftime("%Y-%m-%d %H:%M:%S"),
                    "uptime": format_uptime(time.time() - proc.create_time()),
                    "exe": exe,
                    "cwd": cwd,
                    "cmdline": " ".join(cmdline) if cmdline else "N/A",
                    "parent_name": parent_name,
                    "parent_pid": parent_pid,
                    "connections": connections,
                    "open_files": open_files,
                    "num_handles": getattr(proc, 'num_handles', lambda: 'N/A')() if hasattr(proc, 'num_handles') else 'N/A',
                    "logs": recent_logs
                }
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(details).encode('utf-8'))
                return
            except Exception as e:
                self.send_response(404)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
                return

        if self.path.startswith('/api/kill/'):
            pid_str = self.path.split('/')[-1]
            try:
                pid = int(pid_str)
                p = psutil.Process(pid)
                p.terminate()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"success": True, "message": f"Process {pid} terminated."}).encode('utf-8'))
                return
            except Exception as e:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"success": False, "error": str(e)}).encode('utf-8'))
                return

        return super().do_GET()

def main():
    os.makedirs(STATIC_DIR, exist_ok=True)
    print("=" * 65)
    print(" 🚀 PROCESS PULSE — Real-time Process Activity & Fun Facts Dashboard")
    print("=" * 65)
    print(f" Starting background telemetry collector...")
    
    monitor_thread = threading.Thread(target=background_monitor, daemon=True)
    monitor_thread.start()
    
    print(" Taking initial process snapshot...")
    time.sleep(1.2)
    
    server_address = ('127.0.0.1', PORT)
    httpd = HTTPServer(server_address, RequestHandler)
    
    print(f"\n Dashboard ready!")
    print(f" 👉 Open your browser: http://localhost:{PORT}")
    print(f" Press Ctrl+C to stop the server.\n")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n Shutting down Process Pulse server...")
        httpd.server_close()

if __name__ == '__main__':
    main()
