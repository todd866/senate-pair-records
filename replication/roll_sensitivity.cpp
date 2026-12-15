// Deterministic 32-roll diagnostics. C++17. No random sampling.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <vector>
using namespace std;
using Bits = uint32_t;
using Count = int64_t;
using Four = array<int,4>;
Count binom[33][33];
int pop(Bits x) { return __builtin_popcount(x); }

// Width from single and pair margins only.
int width(Bits a, Bits b, Bits c, Bits mask) {
    a &= mask; b &= mask; c &= mask;
    int x=pop(a&b), y=pop(a&c), z=pop(b&c);
    int u=pop(a), v=pop(b), w=pop(c);
    return min({x,y,z,pop(mask)+x+y+z-u-v-w})-max({0,x+y-u,x+z-v,y+z-w});
}

// Independent of the tail-sum algorithm. Enumerate counts drawn in four
// parity cells and complete the first half from the remaining positions.
Count expected(Four v) {
    if (!v[0] || !v[1] || !v[2] || !v[3]) return 0;
    static map<Four,Count> saved;
    sort(v.begin(),v.end());
    auto p=saved.find(v);
    if(p!=saved.end()) return p->second;
    int rest=32-v[0]-v[1]-v[2]-v[3];
    Count r=0;
    for(int i=1;i<=v[0];++i)
    for(int j=1;j<=v[1];++j)
    for(int k=1;k<=v[2];++k)
    for(int l=1;l<=v[3];++l) {
        int q=16-i-j-k-l;
        if(q>=0 && q<=rest)
            r += min({i,j,k,l})*binom[v[0]][i]*binom[v[1]][j]*
                 binom[v[2]][k]*binom[v[3]][l]*binom[rest][q];
    }
    return saved[v]=2*r;
}

#ifndef ATTENDANCE
int main() {
    for(int n=0;n<=32;++n) {
        binom[n][0]=1;
        for(int i=1;i<=n;++i) binom[n][i]=binom[n-1][i]+binom[n-1][i-1];
    }
    int eligible;
    while(cin>>eligible) {
        vector<Bits> m(eligible);
        set<Bits> observed;
        for(auto& x:m) { cin>>x; observed.insert(x); observed.insert(~x); }
        Count pooled=0, ambiguous=0,narrowed=0,resolved=0,random_sum=0,witness=0,covered=0;
        array<Count,16> rotation{};
        for(int i=0;i<eligible;++i)
        for(int j=0;j<i;++j)
        for(int k=0;k<j;++k) {
            Bits a=m[i],b=m[j],c=m[k];
            int w=width(a,b,c,~Bits(0));
            if(!w) continue;
            ++ambiguous;
            pooled+=w;
            if(observed.count(a&b)||observed.count(a&c)||observed.count(b&c)) {
                ++witness; covered+=w;
            }
            random_sum+=expected({pop(~(a|b|c)),pop(a&b&~c),pop(a&~b&c),pop(~a&b&c)});
            random_sum+=expected({pop(a&~b&~c),pop(~a&b&~c),pop(~a&~b&c),pop(a&b&c)});
            for(int s=0;s<16;++s) {
                Bits mask=Bits(65535)<<s;
                int r=width(a,b,c,mask)+width(a,b,c,~mask);
                assert(r>=0 && r<=w);
                rotation[s]+=r;
                if(s==0) { narrowed+=r<w; resolved+=r==0; }
            }
        }
        cout<<ambiguous<<" "<<pooled<<" "<<narrowed<<" "<<resolved<<" "<<witness<<" "<<covered<<" "<<random_sum;
        for(auto v:rotation) cout<<" "<<v;
        cout<<endl;
    }
}
#endif
