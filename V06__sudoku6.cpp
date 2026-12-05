#include <bits/stdc++.h>
using namespace std;
constexpr uint16_t FULL=511,DONE=512;
struct Tables{
 int rs[324][9],cols[729][4],bit[729][4];
 Tables(){
  int cnt[324]={};
  for(int r=0;r<9;r++)for(int c=0;c<9;c++)for(int d=0;d<9;d++){
   int id=(r*9+c)*9+d,g[4]={r*9+c,81+r*9+d,162+c*9+d,243+(r/3*3+c/3)*9+d};
   for(int j=0;j<4;j++){int i=g[j],k=cnt[i]++;rs[i][k]=id;cols[id][j]=i;bit[id][j]=1<<k;}
  }
 }
} static T;
struct State{uint16_t masks[324];uint8_t a[81];int covered=0;State(){fill(masks,masks+324,FULL);fill(a,a+81,0);} };
struct Solver{
 int lim,count=0;long long nodes=0,branches=0;bool budget=false;uint8_t ans[81];
 Solver(int lim):lim(lim){}
 bool put(State&s,int id){
  for(int j=0;j<4;j++)if(!(s.masks[T.cols[id][j]]&T.bit[id][j]))return false;
  uint16_t old[4];for(int j=0;j<4;j++){int c=T.cols[id][j];old[j]=s.masks[c];s.masks[c]=DONE;}
  s.covered+=4;s.a[id/9]=id%9;
  for(int j=0;j<4;j++)for(int mask=old[j]&~T.bit[id][j];mask;mask&=mask-1){
   int r=T.rs[T.cols[id][j]][__builtin_ctz(mask)];for(int k=0;k<4;k++){int c=T.cols[r][k];if(s.masks[c]!=DONE){s.masks[c]&=~T.bit[r][k];if(!s.masks[c])return false;}}
  }return true;
 }
 void dfs(State s){
  if(++nodes>2000000){budget=true;return;}
  for(;;){
   if(s.covered==324){if(count++==0)copy(s.a,s.a+81,ans);return;}
   int best=-1,f=10;
   for(int j=0;j<324;j++)if(s.masks[j]!=DONE){
    int x=__builtin_popcount(s.masks[j]);if(x<f){f=x;best=j;if(x<=1)break;}
   }
   if(f==0||best<0)return;
   if(f==1){if(!put(s,T.rs[best][__builtin_ctz(s.masks[best])]))return;continue;}
   for(int x=s.masks[best];x&&count<lim&&!budget;x&=x-1){branches++;State c=s;if(put(c,T.rs[best][__builtin_ctz(x)]))dfs(c);}
   return;
  }
 }
};
extern "C" int sudoku6(const int*g,int limit,int*out,long long*st,int reps){
 int count=0;for(int i=0;i<reps;i++){
  State s;Solver a(limit);bool ok=true;for(int j=0;j<81&&ok;j++)if(g[j]>=0)ok=a.put(s,j*9+g[j]);
  if(ok)a.dfs(s);count=a.budget?-1:a.count;st[0]=a.nodes;st[1]=a.branches;if(count>0)for(int j=0;j<81;j++)out[j]=a.ans[j];
  if(count<0)break;
 }return count;
}
