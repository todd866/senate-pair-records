// Each trio uses the rolls it shares, preserving its actual half sizes.
#define ATTENDANCE
#include "roll_sensitivity.cpp"
using Key = array<int,6>;
Count half_sum(Four v, int n, int h) {
    if (!v[0] || !v[1] || !v[2] || !v[3]) return 0;
    static map<Key,Count> cache;
    sort(v.begin(),v.end());
    Key key={n,h,v[0],v[1],v[2],v[3]};
    auto found=cache.find(key);
    if(found!=cache.end()) return found->second;
    int rest=n-v[0]-v[1]-v[2]-v[3];
    Count total=0;
    for(int i=1;i<=v[0];++i)
    for(int j=1;j<=v[1];++j)
    for(int k=1;k<=v[2];++k)
    for(int l=1;l<=v[3];++l) {
        int q=h-i-j-k-l;
        if(q>=0 && q<=rest) total+=min({i,j,k,l})*binom[v[0]][i]*binom[v[1]][j]*
                                   binom[v[2]][k]*binom[v[3]][l]*binom[rest][q];
    }
    return cache[key]=total;
}

int main() {
    for(int n=0;n<=32;++n) {
        binom[n][0]=1;
        for(int i=1;i<=n;++i) binom[n][i]=binom[n-1][i]+binom[n-1][i-1];
    }
    int count;
    while(cin>>count) {
        vector<Bits> yes(count), valid(count);
        for(int i=0;i<count;++i) cin>>yes[i]>>valid[i];
        map<pair<int,int>,array<Count,4>> out;
        for(int i=0;i<count;++i) for(int j=0;j<i;++j) for(int k=0;k<j;++k) {
            Bits m=valid[i]&valid[j]&valid[k];
            int n=pop(m), h=pop(m&65535u);
            if(n<30) continue;
            auto& rec=out[{n,h}];
            rec[0]++;
            Bits a=yes[i]&m,b=yes[j]&m,c=yes[k]&m;
            int w=width(a,b,c,m);
            if (!w) continue;
            rec[1]+=w;
            rec[2]+=width(a,b,c,m&65535u)+width(a,b,c,m>>16<<16);
            Four even={pop(m&~(a|b|c)),pop(a&b&~c),pop(a&~b&c),pop(~a&b&c)};
            Four odd={pop(a&~b&~c),pop(~a&b&~c),pop(~a&~b&c),pop(a&b&c)};
            for(auto side:{even,odd}) rec[3]+=half_sum(side,n,h)+half_sum(side,n,n-h);
        }
        for(auto [key,r]:out) cout<<key.first<<' '<<key.second<<' '<<r[0]<<' '<<r[1]<<' '<<r[2]<<' '<<r[3]<<' ';
        cout<<endl;
    }
}
