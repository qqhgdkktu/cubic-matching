#!/usr/bin/env bash
# Use a fresh scratch directory, or reuse the verified inputs from an earlier run.
set -euo pipefail
export LC_ALL=C
here=$(cd "$(dirname "$0")" && pwd)
cd "${1:?pass an existing scratch directory}"
data=https://houseofgraphs.org/data
fetch() {
    if [[ ! -s "$2" ]]; then
        curl -fsSL "$data/$1" -o "$2.part"
        mv "$2.part" "$2"
    fi
}
for n in 16 18 20; do
    if [[ ! -s $n.g6 ]]; then
        geng -qcd3D3 "$n" > "$n.g6.part"
        mv "$n.g6.part" "$n.g6"
    fi
    fetch "cubics/cub$n.g6" "house$n.g6"
done
fetch cubics/cub22.g6.gz house22.g6.gz
for n in 26 28; do
    fetch "snarks/Generated_graphs.$n.04.sn.cyc4.g6" "w$n.g6"
done
fetch snarks/Generated_graphs.34.05.sn.cyc4.g6.gz g34.g6.gz
shasum -a 256 -c "$here/inputs.sha256"
for n in 16 18 20; do
    labelg -q "$n.g6" | sort > "$n.sorted"
    labelg -q "house$n.g6" | sort > "house$n.sorted"
    cmp "$n.sorted" "house$n.sorted"
    echo "n=$n canonical lists agree"
done

"${CXX:-c++}" -std=c++20 -O3 -Wall -Wextra -pedantic "$here/search.cpp" -o search-two-fifths
echo 'Connected cubic graphs'
cat "$here"/../fixtures/*.g6 16.g6 18.g6 20.g6 | ./search-two-fifths
gzip -dc house22.g6.gz | ./search-two-fifths | tee census22.log
echo 'Petersen substitutions'
cat 18.g6 20.g6 | ./search-two-fifths --one
./search-two-fifths --two < 18.g6
sed -n 's/^  minimum-example base=\([^ ]*\) Q=$/\1/p' census22.log | ./search-two-fifths --two
echo 'House of Graphs snark lists'
cat w26.g6 w28.g6 | ./search-two-fifths
gzip -dc g34.g6.gz | ./search-two-fifths
echo 'Three order-34 snarks with maximum 15, one-based row numbers 1056813 3442054 3442055'
gzip -dc g34.g6.gz | sed -n '1056813p;3442054p;3442055p' > minima34.g6
./search-two-fifths < minima34.g6
./search-two-fifths --one < minima34.g6
echo 'Direct search in four expanded examples'
./search-two-fifths < "$here/tight.g6"
