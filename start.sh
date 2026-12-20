
#!/usr/bin/env bash

set -e

cd "$(dirname "$0")"

echo "=================================="
echo "       PipeCounter Launcher"
echo "=================================="

PYTHON="./.venv/Scripts/python.exe"

if [ ! -f "$PYTHON" ]; then
    echo "ERROR: Python environment not found"
    exit 1
fi

if ! command -v cloudflared >/dev/null 2>&1; then
    echo "ERROR: cloudflared not found"
    exit 1
fi

SERVER_PID=""
TUNNEL_PID=""

cleanup() {
    echo ""
    echo "Stopping PipeCounter..."

    if [ -n "$TUNNEL_PID" ]; then
        kill "$TUNNEL_PID" 2>/dev/null || true
    fi

    if [ -n "$SERVER_PID" ]; then
        kill "$SERVER_PID" 2>/dev/null || true
    fi
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

echo "Starting Flask server..."

"$PYTHON" app.py &

SERVER_PID=$!

echo "Waiting for server..."

READY=0

for i in {1..60}; do

    if ! kill -0 "$SERVER_PID" 2>/dev/null; then
        echo "ERROR: Flask stopped"
        exit 1
    fi

    if curl --silent --fail --max-time 2 \
        http://127.0.0.1:5000/ >/dev/null; then

        READY=1
        break
    fi

    sleep 1

done

if [ "$READY" -ne 1 ]; then
    echo "ERROR: Server startup timeout"
    exit 1
fi

echo ""
echo "Flask is ready!"
echo "Local: http://127.0.0.1:5000"
echo ""
echo "Starting Cloudflare Tunnel..."
echo ""

cloudflared tunnel \
    --protocol http2 \
    --url http://127.0.0.1:5000 &

TUNNEL_PID=$!

wait -n "$SERVER_PID" "$TUNNEL_PID"
