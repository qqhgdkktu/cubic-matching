// Order 20. Independent check by enumeration of the binary cycle space.
// No matching search, deleting vertices, lowlink, or external library.
#ifdef NDEBUG
#error Assertions must be enabled for cycle-space verification.
#endif
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <vector>
#include <utility>
using Word = std::uint32_t;
constexpr int N = 20, M = 30, D = M-N+1;
constexpr Word U = (1u<<N)-1, F = (1u<<M)-1;
constexpr Word b(int k){return 1u<<k;}
struct Cycle { Word edges, vertices; };
struct System {
    int a[M], z[M], alt[M], order[N];
    Word inc[N]={}, basis[D]={};
    System(const std::string& row){
        assert(row.size() == 33 && row[0] == 63+N);
        int e=0, p=0, q=1;
        for(int i=1;i<=32;++i){
            int x=row[i]-63; assert(0<=x && x<64);
            for(int bit=5;bit>=0;--bit){
                if (x & b(bit)){
                    assert(q<N && e<M);
                    a[e]=p; z[e]=q; alt[e]=p^q;
                    inc[p]|=b(e); inc[q]|=b(e); ++e;
                }
                if (++p==q) {p=0; ++q;}
            }
        }
        assert(e==M);
        for(Word r:inc) assert(std::popcount(r)==3);
    }
    bool connectivity(){
        // For each vertex, table of the edges on the path from the tree root.
        Word paths[N]={}, tree=0, known=1;
        order[0]=0;
        int n=1;
        for(int i=0;i<n;++i){
            int u=order[i];
            for(Word s=inc[u];s;s&=s-1){
                int e=std::countr_zero(s), v=alt[e]^u;
                if(known&b(v)) continue;
                order[n++]=v; known|=b(v);
                tree |= b(e); paths[v]=paths[u]|b(e);
            }
        }
        assert(known==U && n==N);
        Word signatures[M]={};
        int j=0;
        for(Word s=F^tree;s;s&=s-1){
            int e=std::countr_zero(s);
            Word loop=b(e)^paths[a[e]]^paths[z[e]];
            basis[j]=loop;
            for(Word p=loop;p;p&=p-1) signatures[std::countr_zero(p)] |= b(j);
            ++j;
        }
        assert(j==D);
        // A nonempty cut of size <=2 exists iff a signature is zero
        // or some two signatures coincide. Orthogonality to every cycle.
        bool taken[1<<D]={true};
        for(Word t:signatures){ if(taken[t]) return false; taken[t]=true;}
        return true;
    }
    Word single_cycle(Word sub) const {
        // Each nonempty binary cycle is a union of disjoint circuits in a
        // cubic graph. Trace one circuit. Reject if anything is left over.
        int u=a[std::countr_zero(sub)];
        Word vertices=0;
        while(Word next=sub & inc[u]){
            vertices|=b(u);
            int k=std::countr_zero(next);
            sub ^= b(k);
            u ^= alt[k];
        }
        return sub==0 ? vertices : 0;
    }
    bool hamiltonian() const {
        Word sub=0;
        for(int i=1;i<(1<<D);++i){
            sub ^= basis[std::countr_zero((unsigned)i)];
            if(std::popcount(sub)==N && single_cycle(sub)==U) return true;
        }
        return false;
    }
    std::pair<Word,unsigned> all_thetas() const {
        std::vector<Cycle> cycles;
        std::map<Word,unsigned> copies;
        Word sub=0;
        for(int i=1;i<(1<<D);++i){
            sub ^= basis[std::countr_zero((unsigned)i)];
            if(Word vertices=single_cycle(sub)){
                assert(std::popcount(vertices)==std::popcount(sub));
                for(auto other:cycles){
                    if ((vertices | other.vertices)!=U) continue;
                    Word kept = sub | other.edges;
                    if (std::popcount(kept)==N+1) ++copies[F^kept];
                }
                cycles.push_back({sub,vertices});
            }
        }
        Word forced=F;
        for(auto [missing,n]: copies){
            assert(n==3 && std::popcount(missing)==9);
            for(Word k:inc) assert(std::popcount(missing&k)<=1);
            forced &= missing;
        }
        return {forced, copies.size()};
    }
};
int main(int argc,char**){
    bool verbose=argc>1;
    int rows=0,tricon=0,ten=0,nine=0,below=0,exceptional=0,pairs=0;
    unsigned long long sum=0;
    std::string line;
    while(std::getline(std::cin,line)){
        System g(line); ++rows;
        if(!g.connectivity()) continue;
        ++tricon;
        if(g.hamiltonian()){ ++ten; continue; }
        auto [common,k]=g.all_thetas();
        if(k==0){++below; continue;}
        ++nine; sum+=k;
        if(common){ ++exceptional; pairs+=std::popcount(common);}
        if(common || verbose){
            std::cout << line << " theta=" << k << " forced=" << std::popcount(common);
            for(Word j=common;j;j&=j-1){
                int i=std::countr_zero(j);
                std::cout << " " << g.a[i] << "," << g.z[i] << " [mask=" << b(i) << "]";
            }
            std::cout << "\n";
        }
    }
    assert(std::cin.eof() && rows>0);
    std::cout << "rows=" << rows << " triconnected=" << tricon << " Hamiltonian=" << ten << " nine=" << nine
              << " below=" << below << " exceptional=" << exceptional << " forced-pairs=" << pairs
              << " total-thetas-on-nonHamiltonian=" << sum << "\n";
}
