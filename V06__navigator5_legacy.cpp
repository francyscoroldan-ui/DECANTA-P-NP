#include <bits/stdc++.h>
using namespace std;
using U=uint64_t;
struct Navigator {
 int n,q,root,m;const int*levels,*edges,*order,*offs,*rules;const U*filters;
 vector<U> masks,backup,initial_masks;vector<vector<int>> active;vector<int> w;unordered_set<string> dead;long long visited=0,cap=2000000;bool budget=false;
 Navigator(int n,int q,int root,const int*levels,const int*edges,const int*order,int m,const U*initial,const int*offs,const int*rules,const U*filters)
 :n(n),q(q),root(root),m(m),levels(levels),edges(edges),order(order),offs(offs),rules(rules),filters(filters),masks(initial,initial+m),backup(offs[n]),initial_masks(initial,initial+m),active(n+1),w(n){
  vector<int> lo(m,n),hi(m,-1);
  for(int k=0;k<n;k++)for(int j=offs[k];j<offs[k+1];j++){int r=rules[j];lo[r]=min(lo[r],k);hi[r]=k;}
  for(int k=0;k<=n;k++)for(int j=0;j<m;j++)if(lo[j]<k&&hi[j]>=k)active[k].push_back(j);
 }
 void reset(){masks=initial_masks;dead.clear();visited=0;budget=false;}
 string state(int k,int node){string key;key.append((char*)&k,sizeof(k));key.append((char*)&node,sizeof(node));for(int r:active[k])key.append((char*)&masks[r],sizeof(U));return key;}
 bool go(int k,int node){
  if(node==0)return false;if(k==n)return true;
  if(++visited>cap){budget=true;return false;}
  if(!dead.empty()&&dead.count(state(k,node)))return false;
  const int a=offs[k],b=offs[k+1];for(int j=a;j<b;j++)backup[j]=masks[rules[j]];
  for(int v=0;v<q;v++){
   int next=levels[node]==k?edges[node*q+v]:node;if(!next)continue;
   bool ok=true;for(int j=a;j<b;j++){masks[rules[j]]=backup[j]&filters[j*q+v];if(!masks[rules[j]])ok=false;}
   if(ok){w[order[k]]=v;if(go(k+1,next))return true;}
   for(int j=a;j<b;j++)masks[rules[j]]=backup[j];
   if(budget)return false;
  }
  dead.insert(state(k,node));return false;
 }
};
extern "C" int navigate(int n,int q,int root,const int*levels,const int*edges,const int*order,int m,const U*initial,const int*offs,const int*rules,const U*filters,int*out,int reps,long long*st){
 int ans=0;
 Navigator a(n,q,root,levels,edges,order,m,initial,offs,rules,filters);
 for(int i=0;i<reps;i++){
  a.reset();
  if(any_of(a.masks.begin(),a.masks.end(),[](U x){return !x;}))return 0;
  bool ok=a.go(0,root);if(a.budget)return -1;ans=ok;st[0]=a.visited;st[1]=a.dead.size();if(ok)copy(a.w.begin(),a.w.end(),out);
 }
 return ans;
}
extern "C" int verify_tables(int n,int q,int m,const int*offset,const int*variables,const int*roff,const uint64_t*allowed,const int*a,int reps){
 int good=0;
 for(int t=0;t<reps;t++){
  bool ok=true;
  for(int r=0;r<m&&ok;r++){
   U z=0;for(int j=offset[r];j<offset[r+1];j++)z=z*q+a[variables[j]];
   ok=binary_search(allowed+roff[r],allowed+roff[r+1],z);
  }
  good+=ok;
 }
 return good;
}
// Exact cover via dancing links: categories are 729 placements and constraints,
// not complete Sudoku grids. All 324 columns must be covered once.
struct DLX{
 int L[3300],R[3300],U[3300],D[3300],C[3300],S[325],rid[3300],used=325,limit,count=0,sol[81],depth=0,best[81];long long nodes=0;bool budget=false;
 DLX(int lim):limit(lim){for(int i=0;i<=324;i++){L[i]=i-1;R[i]=i+1;U[i]=D[i]=i;S[i]=0;} L[0]=324;R[324]=0;}
 void add(int id,array<int,4> cols){
  int first=-1,last=-1;for(int c:cols){int j=used++;rid[j]=id;C[j]=c;U[j]=U[c];D[j]=c;D[U[j]]=j;U[c]=j;S[c]++;
   if(first<0){first=last=j;L[j]=R[j]=j;}else{R[last]=j;L[j]=last;R[j]=first;L[first]=j;last=j;}
  }
 }
 void cover(int c){R[L[c]]=R[c];L[R[c]]=L[c];for(int i=D[c];i!=c;i=D[i])for(int j=R[i];j!=i;j=R[j]){D[U[j]]=D[j];U[D[j]]=U[j];S[C[j]]--;}}
 void uncover(int c){for(int i=U[c];i!=c;i=U[i])for(int j=L[i];j!=i;j=L[j]){S[C[j]]++;D[U[j]]=j;U[D[j]]=j;}R[L[c]]=c;L[R[c]]=c;}
 void search(){
  if(++nodes>2000000){budget=true;return;}if(R[0]==0){if(count++==0)copy(sol,sol+81,best);return;}
  int c=R[0];for(int j=R[c];j;j=R[j])if(S[j]<S[c])c=j;if(!S[c])return;
  cover(c);for(int i=D[c];i!=c&&count<limit&&!budget;i=D[i]){
   sol[depth++]=rid[i];for(int j=R[i];j!=i;j=R[j])cover(C[j]);search();for(int j=L[i];j!=i;j=L[j])uncover(C[j]);depth--;
  }uncover(c);
 }
};
extern "C" int sudoku_cat(const int*g,int limit,int*out,long long*st){
 DLX s(limit);int placements=0;
 for(int r=0;r<9;r++)for(int c=0;c<9;c++)for(int d=0;d<9;d++)if(g[r*9+c]<0||g[r*9+c]==d){
  bool ok=true;for(int j=0;j<81;j++)if(g[j]==d&&j!=r*9+c&&(j/9==r||j%9==c||(j/27==r/3&&(j%9)/3==c/3))){ok=false;break;}
  if(ok){s.add((r*9+c)*9+d,{1+r*9+c,82+r*9+d,163+c*9+d,244+((r/3)*3+c/3)*9+d});placements++;}
 }
 s.search();st[0]=s.nodes;st[1]=placements;if(s.count)for(int i:s.best)out[i/9]=i%9;return s.budget?-1:s.count;
}
extern "C" int sudoku_check(const int*g,const int*a,int reps){
 int ans=0;for(int t=0;t<reps;t++){int r[9]={},c[9]={},b[9]={};bool ok=true;
 for(int i=0;i<81;i++){int d=a[i];if(d<0||d>=9||(g[i]>=0&&g[i]!=d)){ok=false;break;}int m=1<<d,k=i/27*3+(i%9)/3;if((r[i/9]|c[i%9]|b[k])&m){ok=false;break;}r[i/9]|=m;c[i%9]|=m;b[k]|=m;}
 ans+=ok;
 }return ans;
}
