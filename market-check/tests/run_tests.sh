#!/bin/bash
# Stop-check regression tests. Writes ONLY under creative/_test-stopcheck/run-all/ . Needs network (Pionex).
# A: real inputs -> all four NOT ACTIVE, gate PASS.  B: faked stops -> active/not-active mix, gate PASS.  C: gate must FAIL on an active-drawn card.
set -u; R=/workspace/elite-intel-market-check; C=$R/creative; T=$C/_test-stopcheck/run-all; BRIEF=${1:-$R/research/2026-12-07-pm.md}; rm -rf "$T"; mkdir -p $T/A $T/B $T/C; fail=0
python3 $C/render_market_check.py --brief "$BRIEF" --out $T/A >/dev/null && python3 $C/qa_stop_check.py $T/A --brief "$BRIEF" | tail -1 | grep -q PASS && echo "A PASS" || { echo "A FAIL"; fail=1; }
python3 - "$BRIEF" "$T/B/brief.md" <<'PY'
import re,sys; s=open(sys.argv[1]).read()
def sub(c,f,v):
    global s; s=re.sub(r"(- coin: %s\n(?:  .*\n|  - .*\n)*?  %s: )([^\n]+)"%(c,f), lambda m:m.group(1)+str(v), s, count=1)
sub("BTC","stop",1); sub("SOL","stop",1)      # stops far below price -> must stay ACTIVE
open(sys.argv[2],"w").write(s)
PY
python3 $C/render_market_check.py --brief $T/B/brief.md --out $T/B | grep -E "BTC|SOL" | grep -q " active" && python3 $C/qa_stop_check.py $T/B --brief $T/B/brief.md | tail -1 | grep -q PASS && echo "B PASS" || { echo "B FAIL"; fail=1; }
cp $T/A/stop-check.json $T/C/; cp ${2:-$R/creative/2026-12-07-pm/big-four.orig.png} $T/C/big-four.png
python3 $C/qa_stop_check.py $T/C --brief "$BRIEF" --no-network | tail -1 | grep -q FAIL && echo "C PASS (gate correctly FAILED an active-drawn card)" || { echo "C FAIL"; fail=1; }
exit $fail
