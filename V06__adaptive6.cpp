#include "navigator5_legacy.cpp"
#include "navigator6.cpp"
struct Unary {
 int n,q,N,root;const int*levels,*edges,*order;
 vector<uint32_t> d;
 vector<unsigned int> bad;vector<int>w,defaults;
 unsigned epoch=0;long long nodes=0;
 Unary(int n,int q,int root,int N,const int*l,const int*ed,const int*o,const int*offs,const U*init,const int*rr,const U*filters):n(n),q(q),N(N),root(root),levels(l),edges(ed),order(o),d(n,(1u<<q)-1),bad(N),w(n),defaults(n){
  for(int k=0;k<n;k++)for(int j=offs[k];j<offs[k+1];j++){uint32_t a=0;for(int v=0;v<q;v++)if(init[rr[j]]&filters[j*q+v])a|=1u<<v;d[k]&=a;}
  for(int k=0;k<n;k++)defaults[order[k]]=d[k]?__builtin_ctz(d[k]):0;
 }
 bool walk(int node){
  if(node==0)return false;if(node==1)return true;if(bad[node]==epoch)return false;nodes++;
  int k=levels[node];for(uint32_t x=d[k];x;x&=x-1){int v=__builtin_ctz(x);if(walk(edges[node*q+v])){w[order[k]]=v;return true;}}
  bad[node]=epoch;return false;
 }
 int solve(int*out){
  nodes=0;epoch++;if(any_of(d.begin(),d.end(),[](auto x){return !x;}))return 0;
  w=defaults;bool ok=walk(root);if(ok)copy(w.begin(),w.end(),out);return ok;
 }
};
extern "C" int adaptive6(int n,int q,int root,int N,const int*l,const int*ed,const int*o,int m,const U*init,const int*offs,const int*rr,const U*filters,int*out,int reps,long long*st){
 vector<int>arity(m);for(int j=0;j<offs[n];j++)arity[rr[j]]++;bool unary=all_of(arity.begin(),arity.end(),[](int x){return x==1;});
 if(any_of(init,init+m,[](U x){return !x;})){st[2]=0;return 0;}
 int ans=0;
 if(unary){
  Unary u(n,q,root,N,l,ed,o,offs,init,rr,filters);
  for(int i=0;i<reps;i++)ans=u.solve(out);
  st[0]=u.nodes;st[1]=0;st[2]=1;return ans;
 }
 // Binary relations of arity >1: prune both directions before branching.
 if(q==2){
  Cat b(n,q,root,N,l,ed,o,m,init,offs,rr,filters);
  for(int i=0;i<reps;i++){ans=b.solve(out,st);if(ans<0)break;}
  st[2]=3;return ans;
 }
 Navigator a(n,q,root,l,ed,o,m,init,offs,rr,filters);a.cap=max(32,3*n);
 // Probe first with limited cost. If expensive, invoke stronger bidirectional
 // propagation; prepare its plan lazily, so simple queries pay little.
 unique_ptr<Cat>b;
 for(int i=0;i<reps;i++){
  a.reset();bool good=a.go(0,root);
  if(!a.budget){ans=good;if(good)copy(a.w.begin(),a.w.end(),out);st[0]=a.visited;st[1]=a.dead.size();st[2]=2;}
  else{
   if(!b)b=make_unique<Cat>(n,q,root,N,l,ed,o,m,init,offs,rr,filters);
   ans=b->solve(out,st);st[0]+=a.visited;st[2]=3;
  }
  if(ans<0)break;
 }
 return ans;
}
