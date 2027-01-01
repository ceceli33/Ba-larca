set -euo pipefail
python -B exam.py "$1"/main_765301 sleep &
jobslist=($!)
for run in main_765301 tekrar_136102 tekrar_802217 common_648153 shared_765301 shared_136102 shared_802217 twins_765301; do
 python -B exam.py "$1/$run" &
 jobslist+=($!)
done
for j in "${jobslist[@]}"; do wait "$j"; done
python -B recount.py "$1"
