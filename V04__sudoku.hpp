#pragma once
#include <bits/stdc++.h>
using namespace std;
namespace sudoku {
using M=uint16_t;
struct Layout {
 int units[27][9], group[81][3], loc[81][3], peer[81][20];
 Layout(){
   for(int i=0;i<81;i++){int r=i/9,c=i%9,b=(r/3)*3+c/3,p=(r%3)*3+c%3;group[i][0]=r;group[i][1]=9+c;group[i][2]=18+b;loc[i][0]=c;loc[i][1]=r;loc[i][2]=p;units[r][c]=units[9+c][r]=units[18+b][p]=i;}
   for(int i=0;i<81;i++){set<int> pp;for(int g:group[i])for(int x:units[g])if(x!=i)pp.insert(x);copy(pp.begin(),pp.end(),peer[i]);}
 }
};
static const Layout L;
inline int pop(M m){return __builtin_popcount((unsigned)m);}
inline int low(M m){return __builtin_ctz((unsigned)m);}
struct State { M c[81], place[27][9]; uint8_t done[81]; };
struct Solve {
 long long nodes=0,decisions=0;int count=0,cap;int *out;chrono::steady_clock::time_point end;bool budget=false;
 Solve(int lim,int ms,int *out):cap(lim),out(out),end(chrono::steady_clock::now()+chrono::milliseconds(ms)){}
 struct Queue{ pair<int,M> q[512]; size_t pos=0,len=0; void put(int i,M m){if(len>=512)throw runtime_error("queue capacity");q[len++]={i,m};} };
 bool restrict_to(State&s,int i,M keep,Queue&q){
   M old=s.c[i],nw=old&keep;
   if(nw==old)return true;if(!nw)return false;s.c[i]=nw;M rem=old^nw;
   while(rem){int d=low(rem);rem&=rem-1;for(int k=0;k<3;k++){
       int g=L.group[i][k];M &p=s.place[g][d];p &= ~(1<<L.loc[i][k]);if(!p)return false;
       if(pop(p)==1)q.put(L.units[g][low(p)],M(1<<d));
   }}
   if(pop(nw)==1)q.put(i,nw);
   return true;
 }
 bool propagate(State&s,Queue&q){
   while(q.pos<q.len){
     auto [i,bit]=q.q[q.pos++];
     if(!restrict_to(s,i,bit,q))return false;
     if(s.done[i])continue;
     if(pop(s.c[i])!=1)return false;
     s.done[i]=1;
     for(int j:L.peer[i])if(!restrict_to(s,j,M(511^bit),q))return false;
   }return true;
 }
 // Strong but cheap overlap inference: a digit constrained to one third
 // of a row/column/block cannot occur in its corresponding intersecting unit.
 bool locked(State&s){
   Queue q;bool any=true;
   while(any){
    any=false;
    for(int b=0;b<9;b++)for(int d=0;d<9;d++){
     M m=s.place[18+b][d];if(pop(m)<2)continue;
     for(int k=0;k<3;k++){
       M row=M(7<<(3*k)),col=M(73<<k);
       if(!(m&~row)){int g=(b/3)*3+k;for(int x=0;x<9;x++)if(x/3!=b%3){int i=L.units[g][x];M old=s.c[i];if(!restrict_to(s,i,M(511^(1<<d)),q))return false;any|=old!=s.c[i];}}
       if(!(m&~col)){int g=9+(b%3)*3+k;for(int x=0;x<9;x++)if(x/3!=b/3){int i=L.units[g][x];M old=s.c[i];if(!restrict_to(s,i,M(511^(1<<d)),q))return false;any|=old!=s.c[i];}}
     }
    }
    for(int g=0;g<18;g++)for(int d=0;d<9;d++){
      M m=s.place[g][d];if(pop(m)<2)continue;
      for(int k=0;k<3;k++)if(!(m&~M(7<<(3*k)))){
        int b=g<9?(g/3)*3+k:k*3+(g-9)/3;
        for(int x=0;x<9;x++)if((g<9?x/3:x%3)!=(g<9?g%3:(g-9)%3)){int i=L.units[18+b][x];M old=s.c[i];if(!restrict_to(s,i,M(511^(1<<d)),q))return false;any|=old!=s.c[i];}
      }
    }
    if(!propagate(s,q))return false;
   }return true;
 }
 void dfs(State&s,bool do_locked){
   if(++nodes%256==0&&chrono::steady_clock::now()>end){budget=true;return;}
   if(do_locked&&!locked(s))return;
   int best=10,index=-1,g=-1,d=-1;
   for(int i=0;i<81;i++){int k=pop(s.c[i]);if(k>1&&k<best){best=k;index=i;if(k==2)break;}}
   if(index<0){if(count==0)for(int i=0;i<81;i++)out[i]=low(s.c[i]);count++;return;}
   // Algorithm-X constraint choice: smallest unresolved cell OR unit-digit.
   if(best>2)for(int j=0;j<27;j++)for(int k=0;k<9;k++){int p=pop(s.place[j][k]);if(p>1&&p<best){best=p;g=j;d=k;if(p==2)break;}}
   M opts=g<0?s.c[index]:s.place[g][d];
   while(opts&&count<cap&&!budget){int k=low(opts);opts&=opts-1;State t=s;Queue q;decisions++;
     q.put(g<0?index:L.units[g][k],M(1<<(g<0?k:d)));
     if(propagate(t,q))dfs(t,do_locked);
   }
 }
 int run(const int* givens,bool do_locked){
   State s;fill(s.c,s.c+81,M(511));for(auto&g:s.place)fill(g,g+9,M(511));fill(s.done,s.done+81,0);
   Queue q;for(int i=0;i<81;i++)if(givens[i]>=0)q.put(i,M(1<<givens[i]));
   if(propagate(s,q))dfs(s,do_locked);return budget?-1:count;
 }
};
inline bool verify(const int*g,const int*a){
 M r[9]={},c[9]={},b[9]={};
 for(int i=0;i<81;i++){int d=a[i];if(d<0||d>8||(g[i]>=0&&g[i]!=d))return false;M bit=1<<d;int R=i/9,C=i%9,B=R/3*3+C/3;if((r[R]|c[C]|b[B])&bit)return false;r[R]|=bit;c[C]|=bit;b[B]|=bit;}
 return true;
}
}
