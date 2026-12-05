#pragma once
namespace generic4 {
using M=uint32_t;
struct Rule {vector<int>vs;vector<vector<int>>rows;bool distinct=false;};
struct Solver{
 int n,q;vector<Rule>r;vector<vector<int>>inc;vector<int>weights;long long nodes=0,checks=0;int*out;chrono::steady_clock::time_point end;bool budget=false;
 Solver(int n,int q,int ms,int*out):n(n),q(q),inc(n),out(out),end(chrono::steady_clock::now()+chrono::milliseconds(ms)){}
 bool expired(){return nodes>200000||chrono::steady_clock::now()>end;}
 bool support(const Rule&rule,const vector<M>&d,vector<M>&s){
  int k=rule.vs.size();s.assign(k,0);
  if(rule.distinct){
   // square all-different: matching + alternating-cycle reachability.
   vector<int>owner(q,-1),order(k);iota(order.begin(),order.end(),0);
   sort(order.begin(),order.end(),[&](int a,int b){return __builtin_popcount(d[rule.vs[a]])<__builtin_popcount(d[rule.vs[b]]);});
   auto augment=[&](auto&&self,int i,M&seen)->bool{M x=d[rule.vs[i]]&~seen;while(x){int v=__builtin_ctz(x);x&=x-1;if(seen&(M(1)<<v))continue;seen|=M(1)<<v;if(owner[v]<0||self(self,owner[v],seen)){owner[v]=i;return true;}}return false;};
   for(int i:order){M seen=0;if(!augment(augment,i,seen))return false;}
   vector<M>reach(k);
   for(int i=0;i<k;i++)for(M x=d[rule.vs[i]];x;x&=x-1)reach[i]|=M(1)<<owner[__builtin_ctz(x)];
   for(int j=0;j<k;j++)for(int i=0;i<k;i++)if(reach[i]&(M(1)<<j))reach[i]|=reach[j];
   for(int i=0;i<k;i++)for(M x=d[rule.vs[i]];x;x&=x-1){int v=__builtin_ctz(x);if(reach[owner[v]]&(M(1)<<i))s[i]|=M(1)<<v;}
   return true;
  }
  for(auto&a:rule.rows){bool ok=true;for(int i=0;i<k;i++)if(!(d[rule.vs[i]]&(M(1)<<a[i]))){ok=false;break;}if(ok)for(int i=0;i<k;i++)s[i]|=M(1)<<a[i];}
  return all_of(s.begin(),s.end(),[](M x){return x!=0;});
 }
 bool propagate(vector<M>&d,vector<int>queue){
  vector<uint8_t>queued(r.size());for(int j:queue)queued[j]=1;vector<M>sup;
  for(size_t k=0;k<queue.size();k++){
   if(++checks%512==0&&expired()){budget=true;return false;}
   int j=queue[k];queued[j]=0;if(!support(r[j],d,sup)){weights[j]++;return false;}
   for(int i=0;i<(int)sup.size();i++){int v=r[j].vs[i];if(d[v]!=sup[i]){d[v]=sup[i];for(int u:inc[v])if(!queued[u]){queued[u]=1;queue.push_back(u);}}}
  }return true;
 }
 bool dfs(vector<M>&d){
  nodes++;if(expired()){budget=true;return false;}
  int v=-1;double score=1e99;
  for(int i=0;i<n;i++){int k=__builtin_popcount(d[i]);if(k>1){int w=0;for(int j:inc[i])w+=weights[j];double s=k/double(max(1,w));if(s<score){score=s;v=i;}}}
  if(v<0){for(int i=0;i<n;i++)out[i]=__builtin_ctz(d[i]);return true;}
  for(M x=d[v];x;x&=x-1){vector<M>t=d;t[v]=x&-x;if(propagate(t,inc[v])&&dfs(t)){d=move(t);return true;}if(budget)return false;}return false;
 }
};
}
