#!/usr/bin/env bash
# Run in a new scratch directory, or reuse catalogues after digest checks.
set -euo pipefail
export LC_ALL=C
export PYTHONDONTWRITEBYTECODE=1
here=$(cd "$(dirname "$0")" && pwd)
base="$here/../two_fifths"
cd "${1:?pass an existing scratch directory}"
if [[ ! -s 20.g6 ]]; then
    geng -qcd3D3 20 > 20.g6.part
    mv 20.g6.part 20.g6
fi
if [[ ! -s house20.g6 ]]; then
    curl -fsSL https://houseofgraphs.org/data/cubics/cub20.g6 -o house20.g6.part
    mv house20.g6.part house20.g6
fi
grep -E '  (house)?20\.g6$' "$base/inputs.sha256" | shasum -a 256 -c -
labelg -q 20.g6 | sort > generated.sorted
labelg -q house20.g6 | sort > house.sorted
cmp generated.sorted house.sorted
sort -uc generated.sorted
test "$(wc -l < generated.sorted)" -eq 510489
echo 'Order 20: 510489 distinct canonical rows in each list, identical lists.'
# Reuse the Graph class without the original program's main function.
sed '/^int main(/,$d' "$base/search.cpp" > graph20.hpp
for prog in check20 second20 cycles; do
    "${CXX:-c++}" -std=c++20 -O3 -Wall -Wextra -pedantic -I. "$here/$prog.cpp" -o "$prog"
done
"${CXX:-c++}" -O3 -std=c++20 "$base/search.cpp" -o search
./cycles < 20.g6 | tee cycles.log
./second20 < house20.g6 | tee second.log
./check20 < 20.g6 | tee protected.log
grep -Fxq 'rows=510489 triconnected=396150 Hamiltonian=395302 nine=848 below=0 exceptional=1 forced-pairs=1 total-thetas-on-nonHamiltonian=252352' cycles.log
grep -Fxq 'n=20 rows=510489 eligible=396150 no_feasible_9=0 nonempty_intersection=1 forced_edges=1' protected.log
python3 "$here/verify_orders.py"
python3 "$here/exception.py"
labelg -q exception.g6 > exception.canonical
test "$(sort -u exception.canonical | wc -l)" -eq 1
echo 'One canonical graph for the three order-20 descriptions'
head -1 exception.canonical
python3 "$here/verify_equality.py"
cmp "$here/witnesses.json" witnesses.json
cmp "$here/exception.g6" exception.g6
python3 "$here/audit_witnesses.py" . > certificates.log
echo 'Independent checks of the 49 witnesses and the 144 pairs in each labelling passed.'
python3 "$here/tree_cases.py"
echo 'Three controls'
./search < controls.g6
echo 'One constructed example per order, exact search'
./search < orders.g6 > optima.log
grep '^n=' optima.log
python3 - <<'PY'
from pathlib import Path
import re
rows = [tuple(map(int, pair)) for pair in re.findall(
    r'^n=(\d+) .*3-connected=1 mu:count (\d+):1$', Path('optima.log').read_text(), re.M)]
assert rows == [(n, 9 if n == 20 else (2*n+4)//5) for n in range(4,33,2)]
PY
