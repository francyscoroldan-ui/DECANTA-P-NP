#include <bits/stdc++.h>
using namespace std;using U=uint64_t;
struct Rule{
 vector<int>v;vector<U>bit;int blocks,q;bool neq=false;U tail;
 Rule(vector<int>v,int q,const int*rows,int len,int type):v(move(v)),q(q){
  neq=type;int ar=this->v.size();int k=len/ar;blocks=(k+63)/64;tail=k%64?(1ULL<<(k%64))-1:~0ULL;
  if(neq)return;
  bit.assign(ar*q*blocks,0);
  for(int i=0;i<k;i++)for(int j=0;j<ar;j++)bit[(j*q+rows[i*ar+j])*blocks+i/64]|=1ULL<<(i%64);
 }
 bool support(const vector<uint32_t>&d,vector<uint32_t>&s){
  int ar=v.size();s.resize(ar);
  if(neq){auto a=d[v[0]],b=d[v[1]];s[0]=__builtin_popcount(b)==1?a&~b:a;s[1]=__builtin_popcount(a)==1?b&~a:b;return s[0]&&s[1];}
  if(!blocks)return false;
  U live[64];assert(blocks<=64);fill(live,live+blocks,~0ULL);live[blocks-1]=tail;
  for(int j=0;j<ar;j++){
   U tmp[64]={};for(uint32_t x=d[v[j]];x;x&=x-1){int k=__builtin_ctz(x);const U*p=&bit[(j*q+k)*blocks];for(int b=0;b<blocks;b++)tmp[b]|=p[b];}
   bool ok=false;for(int b=0;b<blocks;b++){live[b]&=tmp[b];ok|=live[b]!=0;}if(!ok)return false;
  }
  for(int j=0;j<ar;j++){
   uint32_t u=0;for(uint32_t x=d[v[j]];x;x&=x-1){int k=__builtin_ctz(x);const U*p=&bit[(j*q+k)*blocks];for(int b=0;b<blocks;b++)if(live[b]&p[b]){u|=1u<<k;break;}}
   if(!u)return false;s[j]=u;
  }return true;
 }
};
struct Solver{
 int n,q;vector<Rule>rs;vector<vector<int>>inc;vector<int>weights;int*out;long long nodes=0,checks=0;bool budget=false;chrono::steady_clock::time_point end;
 Solver(int n,int q,int ms,int*out):n(n),q(q),inc(n),out(out),end(chrono::steady_clock::now()+chrono::milliseconds(ms)){}
 bool propagate(vector<uint32_t>&d,vector<int>queue){
  vector<uint8_t>in(rs.size());for(int i:queue)in[i]=1;vector<uint32_t>s;
  for(size_t j=0;j<queue.size();j++){
   if(++checks%256==0&&chrono::steady_clock::now()>end){budget=true;return false;}
   int k=queue[j];in[k]=0;auto&r=rs[k];if(!r.support(d,s)){weights[k]++;return false;}
   for(int i=0;i<(int)s.size();i++){int v=r.v[i];if(d[v]!=s[i]){d[v]=s[i];for(int h:inc[v])if(!in[h]){in[h]=1;queue.push_back(h);}}}
  }return true;
 }
 bool dfs(vector<uint32_t>&d){
  if(++nodes>100000||chrono::steady_clock::now()>end){budget=true;return false;}
  int best=-1;double score=1e99;
  for(int v=0;v<n;v++){int k=__builtin_popcount(d[v]);if(k<=1)continue;int w=0;for(int i:inc[v])w+=weights[i];double x=k/double(max(1,w));if(x<score){score=x;best=v;}}
  if(best<0){for(int i=0;i<n;i++)out[i]=__builtin_ctz(d[i]);return true;}
  for(uint32_t x=d[best];x;x&=x-1){auto z=d;z[best]=x&-x;if(propagate(z,inc[best])&&dfs(z))return true;if(budget)return false;}return false;
 }
};
extern "C" int clustered(int n,int q,int m,const int*off,const int*vs,const int*ro,const int*rows,const int*type,int ms,int*out,long long*st){
 Solver s(n,q,ms,out);
 for(int i=0;i<m;i++){vector<int>v(vs+off[i],vs+off[i+1]);s.rs.emplace_back(v,q,rows+ro[i],ro[i+1]-ro[i],type[i]);for(int j:v)s.inc[j].push_back(i);}
 s.weights.assign(m,1);vector<uint32_t>d(n,(1u<<q)-1);vector<int>queue(m);iota(queue.begin(),queue.end(),0);
 bool ok=s.propagate(d,queue)&&s.dfs(d);st[0]=s.nodes;st[1]=s.checks;return ok?1:s.budget?-1:0;
}
