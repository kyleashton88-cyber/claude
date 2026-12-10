#!/bin/bash
# Render and gate each lesson as soon as its voice is ready. Media stays in /home/claude/out.
cd "$(dirname "$0")"
for n in "$@"; do
  while [ ! -f /home/claude/out/bp-$n/timing.json ]; do sleep 30; done
  echo "=== BP-$n render start $(date -u +%H:%M:%S)"
  python3 render.py $n || { echo "BP-$n RENDER FAILED"; continue; }
  python3 gates.py $n
  echo "=== BP-$n done $(date -u +%H:%M:%S)"
done
