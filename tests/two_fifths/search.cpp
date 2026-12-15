// C++20. One simple cubic graph per graph6 line, order 4..62.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>

using Mask = std::uint64_t;
using Adj = std::array<Mask, 62>;
Mask bit(int i) { return Mask(1) << i; }
int first(Mask x) { return std::countr_zero(x); }
void check(bool ok, const char* message) {
    if (!ok) throw std::runtime_error(message);
}

struct Graph {
    int n;
    Mask all;
    Adj a{};
    explicit Graph(const std::string& row) {
        check(!row.empty(), "empty line");
        n = row[0] - 63;
        check(n >= 4 && n <= 62 && n % 2 == 0, "invalid order");
        all = bit(n) - 1;
        int bits = n * (n - 1) / 2;
        check(int(row.size()) == 1 + (bits + 5) / 6, "wrong length");
        for (char c : row) check(c >= 63 && c <= 126, "invalid graph6");
        int k = 0;
        for (int v = 1; v < n; ++v)
            for (int u = 0; u < v; ++u, ++k)
                if ((row[1 + k/6] - 63) & (1 << (5 - k%6))) {
                    a[u] |= bit(v);
                    a[v] |= bit(u);
                }
        for (int u = 0; u < n; ++u)
            check(std::popcount(a[u]) == 3, "noncubic input");
    }

    // Articulation-point DFS, with an optional vertex omitted.
    bool biconnected(int omit = -1) const {
        int time = 0;
        std::array<int, 62> tin{};
        auto visit = [&](auto&& dfs, int u, int parent) -> int {
            int low = tin[u] = ++time, children = 0;
            for (Mask m = a[u]; m; m &= m-1) {
                int v = first(m);
                if (v == omit || v == parent) continue;
                if (tin[v]) low = std::min(low, tin[v]);
                else {
                    ++children;
                    int child = dfs(dfs, v, u);
                    if (child < 0 || (parent >= 0 && child >= tin[u])) return -1;
                    low = std::min(low, child);
                }
            }
            return parent < 0 && children > 1 ? -1 : low;
        };
        return visit(visit, omit == 0 ? 1 : 0, -1) >= 0 && time == n - (omit >= 0);
    }

    bool connected(Mask vertices) const {
        Mask seen = 0, todo = bit(first(vertices));
        while (todo) {
            int u = first(todo);
            seen |= bit(u);
            todo = (todo | a[u]) & vertices & ~seen;
        }
        return seen == vertices;
    }

    bool triconnected() const {
        for (int i = 0; i < n; ++i) if (!biconnected(i)) {
            // Certify every exclusion by an actual separating pair.
            for (int j = 0; j < n; ++j)
                if (i != j && !connected(all ^ bit(i) ^ bit(j))) return false;
            throw std::runtime_error("unconfirmed exclusion");
        }
        return true;
    }

    // On success a is the remaining graph. A free vertex may instead be skipped.
    bool find(Mask free, int need) {
        if (!need) return biconnected();
        if (std::popcount(free) < 2*need) return false;
        int u = first(free), degree = 4;
        for (Mask m = free; m; m &= m-1) {
            int v = first(m), d = std::popcount(a[v] & free);
            if (d < degree) { u = v; degree = d; }
            if (d <= 1) break;
        }
        free ^= bit(u);
        for (Mask m = a[u] & free; m; m &= m-1) {
            int v = first(m);
            a[u] ^= bit(v);
            a[v] ^= bit(u);
            if (find(free ^ bit(v), need - 1)) return true;
            a[u] ^= bit(v);
            a[v] ^= bit(u);
        }
        return find(free, need);
    }

    // Replace v by Petersen minus 0. Keep the old label v for vertex 1.
    // In the witness delete 12, 49, 57, 68 inside the fragment.
    void substitute(int v, bool witness) {
        check(n+8 <= 62 && std::popcount(a[v]) == 3, "invalid substitution");
        auto id = [&](int i) { return i == 1 ? v : n+i-2; };
        auto toggle = [&](int u, int w) {
            a[u] ^= bit(w);
            a[w] ^= bit(u);
        };
        Mask neighbors = a[v];
        for (int port : {1,4,5}) {
            int w = first(neighbors);
            neighbors ^= bit(w);
            toggle(v,w);
            toggle(id(port),w);
        }
        // Outer path 1234, inner cycle 57968, four spokes.
        for (int e : {12,23,34,57,79,96,68,85,16,27,38,49}) {
            if (witness && (e == 12 || e == 49 || e == 57 || e == 68)) continue;
            toggle(id(e/10), id(e%10));
        }
        n += 8;
        all = bit(n) - 1;
    }

    // Independent check of a lower-bound witness by deletion and flood fill.
    void verify(const Graph& original, int size) const {
        int used = 0;
        for (int i = 0; i < n; ++i) {
            check(std::popcount(original.a[i]) == 3 && !(a[i] & ~original.a[i]), "invalid edges");
            Mask lost = original.a[i] ^ a[i];
            if (lost) {
                check(std::has_single_bit(lost) && !(a[first(lost)] & bit(i)), "not a matching");
                ++used;
            }
            check(connected(all ^ bit(i)), "witness has a cut vertex");
        }
        check(used == 2*size, "wrong matching size");
    }
};

int main(int argc, char** argv) try {
    int q = 0;
    if (argc == 2 && std::string(argv[1]) == "--one") q = 1;
    else if (argc == 2 && std::string(argv[1]) == "--two") q = 2;
    else check(argc == 1, "usage: search [--one|--two] < graphs.g6");
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    struct Stats {
        long count = 0, eligible = 0;
        std::map<int,long> hist;
        std::string example;
        Mask chosen = 0;
    };
    std::map<int,Stats> results;
    for (std::string row; std::getline(std::cin,row); ) {
        Graph base(row);
        int n = base.n + 8*q;
        auto& s = results[n];
        ++s.count;
        if (!base.triconnected()) continue;
        ++s.eligible;
        auto test = [&](Mask replaced) {
            Graph witness = base, original = base;
            Mask free = base.all ^ replaced;
            int k = std::popcount(free) / 2;
            while (k >= 0 && !witness.find(free, k)) --k;
            check(k >= 0, "no feasible matching");
            for (Mask m = replaced; m; m &= m-1) {
                original.substitute(first(m), false);
                witness.substitute(first(m), true);
                k += 4;
            }
            witness.verify(original, k);
            if (s.hist.empty() || k < s.hist.begin()->first) {
                s.example = row;
                s.chosen = replaced;
            }
            ++s.hist[k];
            if (5*k < 2*n) {
                std::cerr << "candidate n=" << n << " mu=" << k << " base=" << row
                          << " replaced-mask=" << replaced << '\n';
                throw std::runtime_error("below two fifths");
            }
        };
        if (q == 0) test(0);
        else for (int v = 0; v < base.n; ++v) {
            if (q == 1) test(bit(v));
            else for (int u = 0; u < v; ++u) test(bit(u) | bit(v));
        }
    }
    check(!results.empty() && std::cin.eof(), "empty input or read error");
    for (auto& [n,s]: results) {
        std::cout << "n=" << n << " base=" << n-8*q << " q=" << q << " input=" << s.count
                  << " 3-connected=" << s.eligible << " mu:count";
        for (auto [k,c]: s.hist) std::cout << " " << k << ":" << c;
        std::cout << '\n';
        if (!s.hist.empty() && n >= 16 && s.hist.begin()->first == (2*n+4)/5) {
            std::cout << "  minimum-example base=" << s.example << " Q=";
            for (Mask m = s.chosen; m; m &= m-1) std::cout << " " << first(m);
            std::cout << '\n';
        }
    }
} catch (const std::exception& e) {
    std::cerr << e.what() << '\n';
    return 1;
}
