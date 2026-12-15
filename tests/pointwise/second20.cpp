// Second check on a second ordering of the catalogue.
// graph20.hpp contains the unmodified Graph class from tests/two_fifths/search.cpp.
#include "graph20.hpp"

static bool avoid9(const Graph& g, int u, int v) {
    // All possibilities at u except deletion of uv.
    Graph w = g;
    Mask rest = g.all ^ bit(u);
    if(w.find(rest,9)) { w.verify(g,9); return true; }
    for(Mask st = g.a[u] ^ bit(v); st; st &= st-1) {
        int y = first(st);
        w=g;
        w.a[u]^=bit(y); w.a[y]^=bit(u);
        if(w.find(rest^bit(y),8)) {
            w.verify(g,9);
            check((w.a[u] & bit(v))!=0,"prescribed edge lost");
            return true;
        }
    }
    return false;
}

int main() {
    int rows=0, eligible=0,ten=0, nine=0, forced=0;
    for (std::string row; std::getline(std::cin,row); ) {
        Graph g(row);
        check(g.n==20,"wrong order");
        ++rows;
        if(!g.triconnected()) continue;
        ++eligible;
        Graph w=g;
        if(w.find(g.all,10)) {
            w.verify(g,10);
            ++ten; // Restoring one deletion always avoids any one prescribed edge.
            continue;
        }
        check(w.find(g.all,9),"no nine");
        w.verify(g,9);
        ++nine;
        for(int u=0;u<20;++u) for(Mask st=g.a[u];st;st&=st-1) {
            int v=first(st);
            if(u<v && !avoid9(g,u,v)) {
                ++forced;
                std::cout << "unavoidable row=" << row << " edge=" << u << "," << v << "\n";
            }
        }
    }
    std::cout<<"input="<<rows<<" eligible="<<eligible<<" ten="<<ten<<" nine="<<nine<<" forced_edges_for_size_9="<<forced<<"\n";
    check(std::cin.eof() && rows==510489 && eligible==396150 && ten==395302 && nine==848 && forced==1,"unexpected histogram");
}
