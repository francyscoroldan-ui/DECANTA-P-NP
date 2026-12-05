#include <bits/stdc++.h>
using namespace std;using U=uint64_t;
struct Rel{vector<int> vars;vector<array<U,16>> support;U full;};
struct Cat {
 int n,q,root,N,m;const int*lev,*ed,*ord;
 vector<Rel> rs;vector<vector<pair<int,int>>> inc;
 vector<U> initial;vector<uint32_t> dom;vector<int>w,order,pref;
 vector<array<U,16>> fil;long long nodes=0,prop=0;bool budget=false;
 Cat(int n,int q,int root,int N,const int*lev,const int*ed,const int*ord,int m,const U*init,const int*offs,const int*rr,const U*ff)
 :n(n),q(q),root(root),N(N),m(m),lev(lev),ed(ed),ord(ord),rs(m),inc(n),initial(init,init+m),w(n){
  for(int i=0;i<m;i++)rs[i].full=init[i];
  for(int k=0;k<n;k++)for(int j=offs[k];j<offs[k+1];j++){
   int r=rr[j],i=rs[r].vars.size();rs[r].vars.push_back(k);array<U,16>a{};for(int v=0;v<q;v++)a[v]=ff[j*q+v];rs[r].support.push_back(a);inc[k].emplace_back(r,i);
  }
 }
 bool prune_rel(vector<uint32_t>&d,bool &changed,bool &entailed){
  entailed=true;
  for(auto &r:rs){
   U valid=r.full;U prod=1;
   for(int j=0;j<(int)r.vars.size();j++){
    U a=0;uint32_t x=d[r.vars[j]];prod*=__builtin_popcount(x);
    for(;x;x&=x-1)a|=r.support[j][__builtin_ctz(x)];
    valid&=a;if(!valid)return false;
   }
   if(prod!=U(__builtin_popcountll(valid)))entailed=false;
   for(int j=0;j<(int)r.vars.size();j++){
    int v=r.vars[j];uint32_t z=0;
    for(uint32_t x=d[v];x;x&=x-1){int k=__builtin_ctz(x);if(valid&r.support[j][k])z|=1u<<k;}
    if(!z)return false;if(z!=d[v]){d[v]=z;changed=true;}
   }
  }return true;
 }
 bool base(const vector<uint32_t>&d,vector<uint8_t>&ok){
  ok.assign(N,0);ok[1]=1;
  for(int i=2;i<N;i++){int k=lev[i];for(uint32_t x=d[k];x;x&=x-1)if(ok[ed[i*q+__builtin_ctz(x)]]){ok[i]=1;break;}}
  return ok[root];
 }
 bool prune_base(vector<uint32_t>&d,bool &changed,vector<uint8_t>&ok){
  if(!base(d,ok))return false;
  vector<uint32_t>sup(n);vector<int>skip(n+1);vector<uint8_t>reach(N);reach[root]=1;
  auto gap=[&](int a,int b){if(a<b){skip[a]++;skip[b]--;}};
  gap(0,lev[root]);
  for(int i=N-1;i>=2;i--)if(reach[i]){
   int k=lev[i];for(uint32_t x=d[k];x;x&=x-1){int v=__builtin_ctz(x),c=ed[i*q+v];if(ok[c]){sup[k]|=1u<<v;reach[c]=1;gap(k+1,lev[c]);}}
  }
  int s=0;for(int k=0;k<n;k++){s+=skip[k];uint32_t x=s?d[k]:(d[k]&sup[k]);if(!x)return false;if(x!=d[k]){d[k]=x;changed=true;}}
  return true;
 }
 void witness(const vector<uint32_t>&d,const vector<uint8_t>&ok){
  int node=root;
  for(int k=0;k<n;k++){int a=__builtin_ctz(d[k]);if(lev[node]==k){for(uint32_t x=d[k];x;x&=x-1){int v=__builtin_ctz(x),c=ed[node*q+v];if(ok[c]){a=v;node=c;break;}}}w[ord[k]]=a;}
 }
 bool search(vector<uint32_t>&d){
  if(++nodes>20000){budget=true;return false;}vector<uint8_t>ok;bool entailed=false;
  for(int step=0;;step++){prop++;bool changed=false;
   if(!prune_rel(d,changed,entailed))return false;
   if(entailed){if(!base(d,ok))return false;witness(d,ok);return true;}
   if(!prune_base(d,changed,ok))return false;
   if(!changed)break;
  }
  int best=-1;double score=-1;
  // Query constraints only; variables irrelevant to the query can be extracted.
  for(int j=0;j<n;j++)if(__builtin_popcount(d[j])>1&&!inc[j].empty()){
    double s=inc[j].size()/double(__builtin_popcount(d[j]));if(s>score){score=s;best=j;}
  }
  if(best<0){if(!base(d,ok))return false;witness(d,ok);return true;}
  for(uint32_t x=d[best];x;x&=x-1){auto z=d;z[best]=x&-x;if(search(z))return true;if(budget)return false;}return false;
 }
 int solve(int*out,long long*st){
  nodes=prop=0;budget=false;vector<uint32_t>d(n,(1u<<q)-1);bool ans=search(d);st[0]=nodes;st[1]=prop;if(ans)copy(w.begin(),w.end(),out);return budget?-1:int(ans);
 }
};
extern "C" int navigate6(int n,int q,int root,int N,const int*lev,const int*ed,const int*ord,int m,const U*init,const int*offs,const int*rr,const U*ff,int*out,int reps,long long*st){
 Cat c(n,q,root,N,lev,ed,ord,m,init,offs,rr,ff);int a=0;for(int i=0;i<reps;i++){a=c.solve(out,st);if(a<0)break;}return a;
}
