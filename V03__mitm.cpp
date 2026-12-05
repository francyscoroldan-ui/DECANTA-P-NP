// Exact subset sum, balanced sorted meet-in-middle, 64-bit positive weights.
// Memory bounded by at most 2^23 pairs (128 MiB).
#include <bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 int n;uint64_t target;cin>>n>>target;vector<uint64_t>w(n);for(auto &x:w)cin>>x;
 if(n>46){cout<<"0\n";return 0;}
 auto end=chrono::steady_clock::now()+chrono::milliseconds(argc>1?stoi(argv[1]):3000);
 int m=n/2;vector<pair<uint64_t,uint32_t>>lo;lo.reserve(1u<<m);lo.emplace_back(0,0);
 for(int i=0;i<m;i++){size_t k=lo.size();for(size_t j=0;j<k;j++){auto [s,b]=lo[j];if(w[i]<=target-s)lo.emplace_back(s+w[i],b|(1u<<i));}
 if(chrono::steady_clock::now()>end){cout<<"0\n";return 0;}}
 sort(lo.begin(),lo.end());
 uint64_t sum=0;uint32_t prev=0;
 for(uint32_t k=0;k<(1u<<(n-m));k++){
   if((k&4095)==0&&chrono::steady_clock::now()>end){cout<<"0\n";return 0;}
   uint32_t g=k^(k>>1);
   if(k){int i=__builtin_ctz(g^prev);if(g&(1u<<i))sum+=w[m+i];else sum-=w[m+i];}prev=g;
   if(sum>target)continue;
   auto it=lower_bound(lo.begin(),lo.end(),make_pair(target-sum,0u));
   if(it!=lo.end()&&it->first==target-sum){cout<<"1\n";for(int i=0;i<m;i++)cout<<((it->second>>i)&1)<<" ";for(int i=0;i<n-m;i++)cout<<((g>>i)&1)<<" ";cout<<"\n";return 0;}
 }
 cout<<"-1\n";
}
