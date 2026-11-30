set -eu
lang=$1
py=/workspace/SNG_shorts/.venv/bin/python
OPENBLAS_NUM_THREADS=1 "$py" edit.py "$lang" >"$lang.render.log" 2>&1
"$py" verify.py "$lang" >"quality_$lang.txt"
python qa_framegrab.py "$lang"
