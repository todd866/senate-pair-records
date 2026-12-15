// Exact sums of remaining widths conditional on s rolls moving in each direction.
#define ATTENDANCE
#include "roll_sensitivity.cpp"
using Result=array<Count,17>;
using Key=array<pair<int,int>,4>;
using Grid=array<Result,17>;

// First-half minimum by summing the counts for all positive levels it attains.
// The other half contributes the same sum with s replaced by 16-s.
const Result& sums(Key key) {
    static map<Key,Result> memo;
    static const Result empty{};
    for(auto [a,b]:key) if(a+b==0) return empty;
    sort(key.begin(),key.end());
    auto [it,added]=memo.try_emplace(key,Result{});
    Result& out=it->second;
    if(!added) return out;
    for(int level=1;level<=4;level++) {
        Grid ways{};
        ways[0][0]=1;
        int left=0,right=0;
        for(auto [a,b]:key) {
            if(a+b<level) return out;
            Grid after{};
            for(int i=0;i<=left;i++) for(int j=0;j<=right;j++) if(ways[i][j]) {
                for(int u=0;u<=a;u++) for(int v=max(0,level-u);v<=b;v++)
                    after[i+u][j+v]+=ways[i][j]*binom[a][u]*binom[b][v];
            }
            ways=after;
            left+=a;
            right+=b;
        }
        for(int i=0;i<=left;i++) for(int j=0;j<=right;j++) if(ways[i][j]) {
            for(int s=j;s<=16-i;s++) {
                Count count=ways[i][j]*binom[16-left][16-s-i]*binom[16-right][s-j];
                out[s]+=count;
                out[16-s]+=count;
            }
        }
    }
    return out;
}

int main() {
    for(int n=0;n<=32;++n) {
        binom[n][0]=1;
        for(int i=1;i<=n;++i) binom[n][i]=binom[n-1][i]+binom[n-1][i-1];
    }
    int size;
    while(cin>>size) {
        vector<Bits> m(size);
        for(auto& x:m) cin>>x;
        Result total{};
        for(int i=0;i<size;i++) for(int j=0;j<i;j++) for(int k=0;k<j;k++) {
            Bits a=m[i],b=m[j],c=m[k];
            if(!width(a,b,c,~Bits(0))) continue;
            auto add=[&](array<Bits,4> masks) {
                Key key;
                for(int p=0;p<4;p++) key[p]={pop(masks[p]&65535u),pop(masks[p]>>16)};
                const auto& counts=sums(key);
                for(int h=0;h<=16;h++) total[h]+=counts[h];
            };
            add({~(a|b|c),a&b&~c,a&~b&c,~a&b&c});
            add({a&~b&~c,~a&b&~c,~a&~b&c,a&b&c});
        }
        for(auto x:total) cout<<x<<' ';
        cout<<endl;
    }
}
