#include <bits/stdc++.h>
using namespace std;
#include "sudoku.hpp"
namespace cdcl {
#define main cdcl_main
#include "cdcl.cpp"
#undef main
}
namespace reg {
#define main regular_main
#include "regular_alt.cpp"
#undef main
}
extern "C" {
int sudoku_solve(const int*g,int lim,int ms,int mode,int*out,long long*stats){
 sudoku::Solve s(lim,ms,out);int r=s.run(g,mode!=0);stats[0]=s.nodes;stats[1]=s.decisions;return r;
}
int sudoku_verify(const int*g,const int*a,int repeat){
 int v=0;for(int i=0;i<repeat;i++)v+=sudoku::verify(g,a);return v;
}
int native_cdcl(int n,int m,const int*offset,const int*lit,int ms,int*out,long long*stats){
 cdcl::Solver s(n,ms);for(int j=0;j<m;j++)s.add(vector<int>(lit+offset[j],lit+offset[j+1]));
 int r=s.solve();stats[0]=s.conflicts;stats[1]=s.decisions;if(r==1)for(int i=0;i<n;i++)out[i]=s.a[i+1]==1;return r;
}
int native_regular(int n,int m,const int*vo,const int*vs,const int*co,const int*cl,int ms,int mode,int*out,long long*stats){
 reg::MODE=mode;reg::Solver s(n,ms);
 for(int j=0;j<m;j++){vector<int>v(vs+vo[j],vs+vo[j+1]),c(cl+co[j],cl+co[j+1]);s.r.emplace_back(v,c);for(int x:v)s.inc[x].push_back(j);}
 s.weight.assign(m,1);vector<unsigned char>d(n,3);vector<int>q(m);iota(q.begin(),q.end(),0);
 bool ok=s.propagate(d,q)&&s.search(d);stats[0]=s.nodes;stats[1]=s.checks;stats[2]=s.probes;if(ok)for(int i=0;i<n;i++)out[i]=d[i]==2;return ok?1:s.budget?0:-1;
}
int native_verify_cnf(int n,int m,const int*off,const int*lit,const int*a,int repeat){
 int ok=0;for(int t=0;t<repeat;t++){
  bool good=true;for(int j=0;j<m&&good;j++){bool sat=false;for(int k=off[j];k<off[j+1]&&!sat;k++){int x=lit[k];sat=a[abs(x)-1]==(x>0);}good=sat;}
  ok+=good;
 }return ok;
}
int native_verify_regular(int m,const int*vo,const int*vs,const int*co,const int*cl,const int*a,int repeat){
 int ok=0;for(int t=0;t<repeat;t++){bool good=true;for(int j=0;j<m&&good;j++){int b=co[j],run=0;for(int k=vo[j];k<vo[j+1];k++){if(a[vs[k]])run++;else if(run){if(b>=co[j+1]||cl[b++]!=run){good=false;break;}run=0;}}if(run&&(b>=co[j+1]||cl[b++]!=run))good=false;if(b!=co[j+1])good=false;}ok+=good;}return ok;
}
}
#include "local.hpp"
#include "graph.hpp"
#include "generic.hpp"
extern "C" {
int native_sat(int n,int m,const int*off,const int*lit,int ms,int*out,long long*stats){
 auto t=chrono::steady_clock::now();vector<vector<int>>clauses;clauses.reserve(m);for(int j=0;j<m;j++)clauses.emplace_back(lit+off[j],lit+off[j+1]);
 bool eligible=n>=120;for(auto &c:clauses)if(c.size()<2)eligible=false;
 if(eligible&&local_sat(n,clauses,max(1,ms*4/10),out,stats+1)){stats[0]=1;return 1;}
 int remain=ms-chrono::duration_cast<chrono::milliseconds>(chrono::steady_clock::now()-t).count();if(remain<=0)return 0;
 cdcl::Solver s(n,remain);for(auto&c:clauses)s.add(c);int r=s.solve();stats[0]=2;stats[1]=s.conflicts;stats[2]=s.decisions;if(r==1)for(int i=0;i<n;i++)out[i]=s.a[i+1]==1;return r;
}
int native_graph(int n,const int*off,const int*ed,int ms,int*out,long long*stats){
 graph4::Graph g(n,off,ed,ms);return g.solve(out,stats);
}
int native_verify_graph(int n,const uint8_t*adj,const int*a,int repeat){
 int count=0;for(int t=0;t<repeat;t++){bool good=true;uint64_t seen[8]={};for(int i=0;i<n;i++){int x=a[i];if(x<0||x>=n||seen[x/64]>>(x%64)&1||(i&&!adj[a[i-1]*n+x])){good=false;break;}seen[x/64]|=1ULL<<(x%64);}count+=good;}return count;
}
int native_matching(int g,int r,const int*off,const int*resources,const int*vars,int n,int*out,int*hall,long long*stats){
 vector<int>owner(r,-1),chosen(g,-1);vector<uint8_t>seen(r),reached(g);
 auto aug=[&](auto&&self,int i)->bool{reached[i]=1;for(int k=off[i];k<off[i+1];k++){int j=resources[k];if(seen[j])continue;seen[j]=1;if(owner[j]<0||self(self,owner[j])){owner[j]=i;chosen[i]=vars[k];return true;}}return false;};
 for(int i=0;i<g;i++){fill(seen.begin(),seen.end(),0);fill(reached.begin(),reached.end(),0);if(!aug(aug,i)){int k=0;for(int j=0;j<g;j++)if(reached[j])hall[k++]=j;stats[0]=k;return -1;}}
 fill(out,out+n,0);for(int i:chosen)out[i]=1;return 1;
}
int native_verify_tables(int n,int q,int m,const int*vo,const int*vs,const int*ti,const int*to,const uint64_t*allowed,const int*a,int repeat){
 int count=0;for(int t=0;t<repeat;t++){bool ok=true;for(int i=0;i<n;i++)if(a[i]<0||a[i]>=q){ok=false;break;}for(int j=0;j<m&&ok;j++){uint64_t k=0;for(int i=vo[j];i<vo[j+1];i++)k=k*q+a[vs[i]];int id=ti[j];ok=binary_search(allowed+to[id],allowed+to[id+1],k);}count+=ok;}return count;
}
int native_generic(int n,int q,int m,const int*vo,const int*vs,const int*ro,const int*rows,const int*distinct,int ms,int*out,long long*stats){
 generic4::Solver s(n,q,ms,out);
 for(int j=0;j<m;j++){generic4::Rule r;r.vs.assign(vs+vo[j],vs+vo[j+1]);r.distinct=distinct[j];int k=r.vs.size();if(!r.distinct)for(int p=ro[j];p<ro[j+1];p+=k)r.rows.emplace_back(rows+p,rows+p+k);for(int v:r.vs)s.inc[v].push_back(j);s.r.push_back(move(r));}
 s.weights.assign(m,1);vector<uint32_t>d(n,(1u<<q)-1);vector<int>queue(m);iota(queue.begin(),queue.end(),0);bool ok=s.propagate(d,queue)&&s.dfs(d);stats[0]=s.nodes;stats[1]=s.checks;return ok?1:s.budget?0:-1;
}
int native_verify_sum(int m,const uint64_t*w,uint64_t target,const int*a,int repeat){
 int count=0;for(int t=0;t<repeat;t++){uint64_t s=0;bool ok=true;for(int i=0;i<m;i++){if(a[i]!=0&&a[i]!=1){ok=false;break;}if(a[i])s+=w[i];}count+=ok&&s==target;}return count;
}
}
extern "C" {
int native_subset(int n,const uint64_t*weights,uint64_t target,int ms,int*out,long long*stats){
 using U=uint64_t;vector<U>w(weights,weights+n);U total=0,g=0,d=0;for(U x:w){total+=x;g=gcd(g,x);d=gcd(d,x>=w[0]?x-w[0]:w[0]-x);}
 if(target>total||(g&&target%g)){stats[0]=1;return -1;}
 if(!target){fill(out,out+n,0);stats[0]=2;return 1;}
 if(d){bool ok=false;for(int i=0;i<=n;i++)if(((__uint128_t)i*w[0])%d==target%d){ok=true;break;}if(!ok){stats[0]=3;return -1;}}
 auto end=chrono::steady_clock::now()+chrono::milliseconds(ms);
 if(target<=5000000&&target*U(n)<=300000000){
  stats[0]=4;size_t k=(target>>6)+1;vector<vector<U>>p(n+1,vector<U>(k));p[0][0]=1;
  for(int i=0;i<n;i++){
   p[i+1]=p[i];if(w[i]<=target){size_t shift=w[i]>>6;int b=w[i]&63;for(size_t j=0;j+shift<k;j++){U z=p[i][j];p[i+1][j+shift]|=z<<b;if(b&&j+shift+1<k)p[i+1][j+shift+1]|=z>>(64-b);}}
   if(chrono::steady_clock::now()>end)return 0;
  }
  if(!(p[n][target>>6]>>(target&63)&1))return -1;
  U t=target;for(int i=n-1;i>=0;i--){out[i]=!(p[i][t>>6]>>(t&63)&1);if(out[i])t-=w[i];}return 1;
 }
 if(n>46 && !(ms>=15000&&n<=50))return 0;
 stats[0]=5;int m=n/2;vector<pair<U,uint32_t>>lo;
 lo.reserve(1u<<m);lo.emplace_back(0,0);
 for(int i=0;i<m;i++){size_t k=lo.size();for(size_t j=0;j<k;j++){auto [s,b]=lo[j];if(w[i]<=target-s)lo.emplace_back(s+w[i],b|(1u<<i));}if(chrono::steady_clock::now()>end)return 0;}
 stats[1]=lo.size();sort(lo.begin(),lo.end());U sum=0;uint32_t prev=0;
 for(uint32_t k=0;k<(1u<<(n-m));k++){
  if((k&4095)==0&&chrono::steady_clock::now()>end)return 0;uint32_t z=k^(k>>1);
  if(k){int i=__builtin_ctz(z^prev);if(z&(1u<<i))sum+=w[m+i];else sum-=w[m+i];}prev=z;
  if(sum>target)continue;
  auto it=lower_bound(lo.begin(),lo.end(),make_pair(target-sum,0u));
  if(it!=lo.end()&&it->first==target-sum){for(int i=0;i<m;i++)out[i]=(it->second>>i)&1;for(int i=0;i<n-m;i++)out[m+i]=(z>>i)&1;stats[2]=k+1;return 1;}
 }return -1;
}
}
extern "C" {
int native_index_query(int n,int q,int count,const uint64_t*bits,int m,const int*vo,const int*vs,const int*ro,const int*rows,const int*mode,int limit,int*first,const uint8_t*solutions,int*answer,int repeat){
 int blocks=(count+63)/64;int result=0;
 for(int t=0;t<repeat;t++){
  int total=0;*first=-1;
  for(int b=0;b<blocks;b++){
   uint64_t live=b==blocks-1&&count%64?((1ULL<<(count%64))-1):~0ULL;
   auto get=[&](int v,int x){return bits[(v*q+x)*blocks+b];};
   for(int j=0;j<m&&live;j++){
    int k=vo[j+1]-vo[j],p=ro[j];auto v=vs+vo[j];uint64_t a=0;
    if(mode[j]==1){a=~0ULL;for(int i=0;i<k;i++)a&=get(v[i],rows[p+i]);a=~a;}
    else if(mode[j]==2){for(int x=0;x<q;x++)a|=get(v[0],x)&get(v[1],x);a=~a;}
    else{for(int r=p;r<ro[j+1];r+=k){uint64_t z=live;for(int i=0;i<k&&z;i++)z&=get(v[i],rows[r+i]);a|=z;}}
    live&=a;
   }
   if(live){if(*first<0)*first=b*64+__builtin_ctzll(live);total+=__builtin_popcountll(live);if(total>=limit){total=limit;break;}}
  }
  if(*first>=0)for(int i=0;i<n;i++)answer[i]=solutions[(*first)*n+i];
  result=total;
 }return result;
}
}
namespace sumindex4 {
struct Index {int n;vector<uint64_t>w;uint64_t sum=0;vector<int16_t>pred;vector<uint64_t>packed;int type=0;
 Index(int n,const uint64_t*p):n(n),w(p,p+n){for(auto x:w)sum+=x;}
 bool build(int ms){
  auto end=chrono::steady_clock::now()+chrono::milliseconds(ms);
  if(sum<=2000000){
   type=1;pred.assign(sum+1,-1);pred[0]=-2;uint64_t reach=0;
   for(int i=0;i<n;i++){for(long long t=reach;t>=0;t--)if(pred[t]!=-1&&pred[t+w[i]]==-1)pred[t+w[i]]=i;reach+=w[i];if(chrono::steady_clock::now()>end)return false;}
  }else if(n<=24 && (sum>>(64-n))==0){
   type=2;packed.reserve(1ULL<<n);packed.push_back(0);
   for(int i=0;i<n;i++){size_t k=packed.size();uint64_t add=(w[i]<<n)|(1ULL<<i);for(size_t j=0;j<k;j++)packed.push_back(packed[j]+add);}
   sort(packed.begin(),packed.end());if(chrono::steady_clock::now()>end)return false;
  }else return false;
  return true;
 }
 bool query(uint64_t t,int*out){
  if(t>sum)return false;fill(out,out+n,0);
  if(type==1){if(pred[t]==-1)return false;while(t){int i=pred[t];if(i<0)return false;out[i]=1;t-=w[i];}return true;}
  uint64_t key=t<<n;auto it=lower_bound(packed.begin(),packed.end(),key);if(it==packed.end()||(*it>>n)!=t)return false;uint64_t mask=*it&((1ULL<<n)-1);for(int i=0;i<n;i++)out[i]=(mask>>i)&1;return true;
 }
 size_t bytes(){return sizeof(Index)+w.capacity()*sizeof(uint64_t)+pred.capacity()*sizeof(int16_t)+packed.capacity()*sizeof(uint64_t);}
};
}
extern "C" {
void* sum_index_build(int n,const uint64_t*w,int ms,long long*stats){
 auto p=make_unique<sumindex4::Index>(n,w);if(!p->build(ms))return nullptr;stats[0]=p->type;stats[1]=p->bytes();return p.release();
}
void sum_index_delete(void*p){delete static_cast<sumindex4::Index*>(p);}
int sum_index_query(void*p,uint64_t target,int*out,int repeat){
 auto q=static_cast<sumindex4::Index*>(p);int ans=0;for(int i=0;i<repeat;i++)ans+=q->query(target,out);return ans;
}
}
extern "C" {
int sudoku_batch(const int*g,int count,int limit,int mode,int*out,int*counts,int repeat){
 int good=0;for(int t=0;t<repeat;t++){good=0;for(int j=0;j<count;j++){sudoku::Solve sol(limit,3000,out+81*j);int k=sol.run(g+j*81,mode!=0);counts[j]=k;good+=k>0;}}return good;
}
int sudoku_verify_batch(const int*g,const int*a,int count,int repeat){
 int good=0;for(int t=0;t<repeat;t++){good=0;for(int j=0;j<count;j++)good+=sudoku::verify(g+j*81,a+j*81);}return good;
}
}
