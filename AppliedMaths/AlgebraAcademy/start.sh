#!/usr/bin/env bash
set -e

# Get the root directory of Algebra Academy
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "============================================"
echo " Starting Algebra Academy..."
echo "============================================"

# 1. Locate or set up Python environment
PYTHON_BIN=""
if [ -f "$SCRIPT_DIR/.venv/bin/python" ]; then
    PYTHON_BIN="$SCRIPT_DIR/.venv/bin/python"
elif [ -f "$SCRIPT_DIR/.venv/Scripts/python.exe" ]; then
    PYTHON_BIN="$SCRIPT_DIR/.venv/Scripts/python.exe"
elif [ -f "$SCRIPT_DIR/.venv/Scripts/python" ]; then
    PYTHON_BIN="$SCRIPT_DIR/.venv/Scripts/python"
fi

if [ -z "$PYTHON_BIN" ]; then
    echo "[Backend] Virtual environment not found. Initializing .venv..."
    if command -v python3 >/dev/null 2>&1; then
        SYSTEM_PY="python3"
    elif command -v python >/dev/null 2>&1; then
        SYSTEM_PY="python"
    else
        echo "[Error] Python not found on PATH. Please install Python 3.10+."
        exit 1
    fi

    "$SYSTEM_PY" -m venv "$SCRIPT_DIR/.venv"
    if [ -f "$SCRIPT_DIR/.venv/bin/python" ]; then
        PYTHON_BIN="$SCRIPT_DIR/.venv/bin/python"
    else
        PYTHON_BIN="$SCRIPT_DIR/.venv/Scripts/python.exe"
    fi

    echo "[Backend] Installing requirements..."
    "$PYTHON_BIN" -m pip install --upgrade pip
    "$PYTHON_BIN" -m pip install -r "$SCRIPT_DIR/backend/requirements.txt"
fi

# Ensure backend dependencies (like uvicorn) are present
if ! "$PYTHON_BIN" -c "import uvicorn" >/dev/null 2>&1; then
    echo "[Backend] Installing missing requirements in .venv..."
    "$PYTHON_BIN" -m pip install -r "$SCRIPT_DIR/backend/requirements.txt"
fi

# Determine npm command name (npm or npm.cmd for Windows/MSYS)
NPM_BIN="npm"
if command -v npm.cmd >/dev/null 2>&1; then
    NPM_BIN="npm.cmd"
fi

# 2. Check and install frontend dependencies
if [ ! -d "$SCRIPT_DIR/frontend/node_modules" ]; then
    echo "[Frontend] Installing npm packages..."
    (cd "$SCRIPT_DIR/frontend" && "$NPM_BIN" install)
fi

# 3. Clean up child processes on exit
BACKEND_PID=""
FRONTEND_PID=""

cleanup() {
    echo ""
    echo "============================================"
    echo " Shutting down Algebra Academy..."
    echo "============================================"
    if [ -n "$BACKEND_PID" ]; then
        kill "$BACKEND_PID" 2>/dev/null || true
    fi
    if [ -n "$FRONTEND_PID" ]; then
        kill "$FRONTEND_PID" 2>/dev/null || true
    fi
    wait "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true
    echo "Stopped."
}

trap cleanup INT TERM EXIT

# 4. Start backend
echo "[Backend] Starting FastAPI on http://localhost:8000..."
(
    cd "$SCRIPT_DIR/backend"
    "$PYTHON_BIN" -m uvicorn app.main:app_factory --factory --port 8000 --reload
) &
BACKEND_PID=$!

# 5. Start frontend dev server
echo "[Frontend] Starting Vite on http://localhost:5173..."
(
    cd "$SCRIPT_DIR/frontend"
    "$NPM_BIN" run dev
) &
FRONTEND_PID=$!

echo ""
echo "============================================"
echo " Algebra Academy is running!"
echo " - Frontend (UI): http://localhost:5173"
echo " - Backend (API): http://localhost:8000"
echo " - API Docs:     http://localhost:8000/api/docs"
echo "============================================"
echo "Press [Ctrl+C] to stop all servers."
echo ""

# Wait for both processes
wait
