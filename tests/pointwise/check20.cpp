// Independent decision test for the order-twenty exception, on graph6 input.
// For each graph test every separating pair, then search for feasible
// nine-edge matchings whose intersection is empty. This also covers a
// single prescribed edge. No use of the sharp inequality or of search.cpp.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
using U = std::uint32_t;
constexpr int n = 20;
constexpr U bit(int i) {return 1u << i;}
constexpr U all = bit(n)-1;
constexpr U edges = bit(30)-1;
int first(U x) {return std::countr_zero(x);}
void require(bool b) {if(!b)throw std::runtime_error("invalid input, state or certificate");}
struct Test {
    std::array<U,n> a{};
    U label[n][n]{};
    U common = edges;
    unsigned hits = 0;
    explicit Test(const std::string& row) {
        require(row.size()==33 && row[0]==n+63);
        for (char c:row) require(c>=63&&c<=126);
        int e=0, b=0;
        for(int j=1;j<n;++j) for(int i=0;i<j;++i,++b)
            if ((row[b/6+1]-63)&(32>>(b%6))) {
                require(e<30);
                a[i]|=bit(j); a[j]|=bit(i);
                label[i][j]=label[j][i]=bit(e++);
            }
        require(e==30);
        for(U r:a) require(std::popcount(r)==3);
    }
    bool connected(U keep) const {
        U wave = bit(first(keep)), unreached=keep^wave;
        while (wave && unreached) {
            U nbr=0;
            for (U m=wave;m;m&=m-1) nbr|=a[first(m)];
            wave=nbr&unreached; unreached^=wave;
        }
        return !unreached;
    }
    bool eligible() const {
        for(int i=1;i<n;++i) for(int j=0;j<i;++j)
            if(!connected(all^bit(i)^bit(j))) return false;
        return true;
    }
    void enumerate(U free, int target, U selected=0) {
        if (!common || std::popcount(free)<2*target) return;
        if(!target) {
            for(int i=0;i<n;++i) if(!connected(all^bit(i))) return;
            require(std::popcount(selected)==9);
            common &= selected; ++hits;
            return;
        }
        int u=first(free); free^=bit(u);
        for (U m=a[u]&free;m&&common;m&=m-1) {
            int v=first(m);
            a[u]^=bit(v); a[v]^=bit(u);
            enumerate(free^bit(v),target-1,selected|label[u][v]);
            a[u]|=bit(v); a[v]|=bit(u);
        }
        enumerate(free,target,selected);
    }
};
int main(){
    std::ios::sync_with_stdio(false); std::cin.tie(nullptr);
    long long rows=0,ok=0,none=0,forced=0,forced_inc=0;
    for(std::string row;std::getline(std::cin,row);) {
        Test g(row); ++rows;
        if(!g.eligible()) continue;
        ++ok;
        auto initial=g.a;
        g.enumerate(all,9);
        require(g.a==initial);
        if(!g.hits) ++none;
        else if(g.common) {
            ++forced; forced_inc+=std::popcount(g.common);
            if(forced<=3)std::cout<<"common edge(s): "<<row<<" mask="<<g.common<<" count="<<g.hits<<"\n";
        }
    }
    require(std::cin.eof() && rows>0);
    std::cout<<"n=20 rows="<<rows<<" eligible="<<ok<<" no_feasible_9="<<none<<" nonempty_intersection="<<forced<<" forced_edges="<<forced_inc<<"\n";
    return none ? 1:0;
}
