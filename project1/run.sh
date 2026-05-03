#!/bin/bash

cd "$(dirname "$0")/demo_flask_student"

cleanup() {
    echo ""
    echo "Stopping Flask server..."
    kill $FLASK_PID 2>/dev/null
    exit 0
}
trap cleanup SIGINT SIGTERM

echo "Starting Flask app on http://127.0.0.1:5000 ..."
export FLASK_APP=app.py
export FLASK_DEBUG=1
flask run --host=127.0.0.1 --port=5000 > flask.log 2>&1 &
FLASK_PID=$!

echo "Waiting for Flask to come up..."
for i in {1..30}; do
    if curl -s -o /dev/null http://127.0.0.1:5000/; then
        echo "Flask is up."
        break
    fi
    sleep 1
done

echo "Opening browser (Safari)..."
open -a "Safari" "http://127.0.0.1:5000?ts=$(date +%s)"

echo ""
echo "============================================================"
echo "  Dashboard is running.  Press Ctrl+C to stop."
echo ""
echo "  If the tab is blank, paste this URL into any fresh browser:"
echo "      http://127.0.0.1:5000"
echo ""
echo "  Log: demo_flask_student/flask.log"
echo "============================================================"

wait
