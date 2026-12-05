// Focused stochastic local search. SAT witnesses only; never concludes UNSAT.
#include <bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 string p,cnf;int n,m;cin>>p>>cnf>>n>>m;vector<vector<int>> c(m),occ(2*n+2);
 auto idx=[](int x){return 2*abs(x)+(x<0);};
 for(int j=0;j<m;j++){int x;while(cin>>x&&x){c[j].push_back(x);occ[idx(x)].push_back(j);}}
 for(auto &z:c)if(z.empty()){cout<<"0 0 0\n";return 0;}
 int ms=argc>1?stoi(argv[1]):1200;auto end=chrono::steady_clock::now()+chrono::milliseconds(ms);
 mt19937 rng(0xDECADA);vector<int> a(n+1),sc(m),pos(m),unsat;long long flips=0,restarts=0;
 vector<double> weights(1000);double exponent=m>6*n?3.0:2.1;for(int i=0;i<1000;i++)weights[i]=pow(.9+i,-exponent);
 int best=m+1;vector<int> best_a;
 auto sat=[&](int x){return a[abs(x)]==(x>0);};
 auto add=[&](int j){pos[j]=unsat.size();unsat.push_back(j);};
 auto rem=[&](int j){int k=pos[j],last=unsat.back();unsat[k]=last;pos[last]=k;unsat.pop_back();};
 auto rand01=[&](){return (double)rng()/4294967296.0;};
 while(chrono::steady_clock::now()<end){
  restarts++;
  for(int i=1;i<=n;i++){
   int plus=occ[idx(i)].size(),minus=occ[idx(-i)].size();
   a[i]=(restarts%3==1 && rand01()<.8)?plus>=minus:rng()&1;
  }
  unsat.clear();fill(sc.begin(),sc.end(),0);
  for(int j=0;j<m;j++){for(int x:c[j])sc[j]+=sat(x);if(!sc[j])add(j);}
  int plateau=0,local_best=m+1;
  for(int step=0;step<max(50000,2000*n);step++){
   if(unsat.empty()){cout<<"1 "<<flips<<" "<<restarts<<"\n";for(int i=1;i<=n;i++)cout<<a[i]<<" ";cout<<"\n";return 0;}
   if((step&255)==0&&chrono::steady_clock::now()>end){cout<<"0 "<<flips<<" "<<restarts<<"\n";return 0;}
   if((int)unsat.size()<best){best=unsat.size();best_a=a;}
   if((int)unsat.size()<local_best){local_best=unsat.size();plateau=0;}else plateau++;
   if(plateau>max(20000,500*n))break;
   auto &cl=c[unsat[rng()%unsat.size()]];
   int v=0;double total=0;
   // Weighted break-count sampling; use a direct sample for low-break moves.
   for(int x:cl){
     int br=0;for(int j:occ[idx(-x)])br+=(sc[j]==1);
     double w=br<1000?weights[br]:pow(.9+br,-exponent);
     total+=w;if(rand01()*total<w)v=abs(x);
   }
   int to_true=a[v]?-v:v,to_false=-to_true;
   for(int j:occ[idx(to_false)])if(--sc[j]==0)add(j);
   for(int j:occ[idx(to_true)])if(sc[j]++==0)rem(j);
   a[v]^=1;flips++;
  }
 }
 cout<<"0 "<<flips<<" "<<restarts<<"\n";
}
