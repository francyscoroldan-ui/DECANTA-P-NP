#include <bits/stdc++.h>
using namespace std;using U=uint64_t;
struct Entry{U sum,mask;};
int M=256;double LIMIT=12;
using Buckets=vector<vector<Entry>>;
Buckets groups(const vector<U>&w,int a,int b){
 vector<Entry> x={{0,0}};
 for(int i=a;i<b;i++){size_t k=x.size();for(size_t j=0;j<k;j++)x.push_back({x[j].sum+w[i],x[j].mask|(1ULL<<i)});}
 Buckets z(M);for(auto v:x)z[v.sum%M].push_back(v);return z;
}
int main(int argc,char**argv){
 int n;U target;cin>>n>>target;vector<U>w(n);for(auto &v:w)cin>>v;M=argc>1?stoi(argv[1]):max(64,1<<max(0,(n+1)/2-17));LIMIT=argc>2?stod(argv[2]):12;
 auto t=chrono::steady_clock::now();
 auto a=groups(w,0,n/4),b=groups(w,n/4,n/2),c=groups(w,n/2,3*n/4),d=groups(w,3*n/4,n);
 double prep=chrono::duration<double,micro>(chrono::steady_clock::now()-t).count();
 U base=0;for(auto p:{&a,&b,&c,&d})for(auto &x:*p)base+=x.capacity()*sizeof(Entry);
 vector<Entry>L,R;U peak=0,enumerated=0;int tried=0;bool found=false;U mask=0;
 auto fill=[&](vector<Entry>&out,const Buckets&x,const Buckets&y,int r){
  out.clear();for(int i=0;i<M;i++)for(auto p:x[i])for(auto q:y[(r-i+M)%M]){
   U s=p.sum+q.sum;if(s<=target)out.push_back({s,p.mask|q.mask});
  }
  enumerated+=out.size();sort(out.begin(),out.end(),[](auto a,auto b){return a.sum<b.sum;});
 };
 for(int r=0;r<M;r++){
  if(chrono::duration<double>(chrono::steady_clock::now()-t).count()>LIMIT)break;
  tried++;fill(L,a,b,r);fill(R,c,d,(target%M-r+M)%M);peak=max(peak,U(L.capacity()+R.capacity())*sizeof(Entry)+base);
  size_t i=0,j=R.size();
  while(i<L.size()&&j){U s=L[i].sum+R[j-1].sum;if(s==target){found=true;mask=L[i].mask|R[j-1].mask;break;}if(s<target)i++;else j--;}
  if(found)break;
 }
 U check=0;for(int i=0;i<n;i++)if(mask>>i&1)check+=w[i];
 auto us=chrono::duration<double,micro>(chrono::steady_clock::now()-t).count();
 if(found&&check!=target)return 2;
 cout<<setprecision(12)<<"{\"status\":\""<<(found?"solved":tried==M?"unsat":"budget")<<"\",\"prepare_us\":"<<prep<<",\"total_us\":"<<us<<",\"categories_checked\":"<<tried<<",\"categories_total\":"<<M<<",\"approx_peak_payload_bytes\":"<<peak<<",\"entries_enumerated\":"<<enumerated<<",\"witness_mask\":"<<mask<<",\"verified\":"<<(found?"true":"false")<<"}\n";
}
