#pragma once
// In-process focused search. A negative return is NEVER an UNSAT claim.
inline int local_sat(int n,const vector<vector<int>>&c,int ms,int*out,long long*stats){
 int m=c.size();vector<vector<int>>occ(2*n+2);auto idx=[](int x){return 2*abs(x)+(x<0);};
 for(int j=0;j<m;j++){if(c[j].empty())return 0;for(int x:c[j])occ[idx(x)].push_back(j);}
 auto end=chrono::steady_clock::now()+chrono::milliseconds(ms);
 mt19937 rng(0xDECADA);vector<int>a(n+1),sc(m),pos(m),unsat;long long flips=0,restarts=0;
 vector<double>weights(1000);double exponent=m>6*n?3.:2.1;for(int i=0;i<1000;i++)weights[i]=pow(.9+i,-exponent);
 auto sat=[&](int x){return a[abs(x)]==(x>0);};
 auto add=[&](int j){pos[j]=unsat.size();unsat.push_back(j);};
 auto rem=[&](int j){int k=pos[j],last=unsat.back();unsat[k]=last;pos[last]=k;unsat.pop_back();};
 auto rand01=[&](){return (double)rng()/4294967296.;};
 while(chrono::steady_clock::now()<end){
  restarts++;for(int i=1;i<=n;i++){int plus=occ[idx(i)].size(),minus=occ[idx(-i)].size();a[i]=(restarts%3==1&&rand01()<.8)?plus>=minus:rng()&1;}
  unsat.clear();fill(sc.begin(),sc.end(),0);for(int j=0;j<m;j++){for(int x:c[j])sc[j]+=sat(x);if(!sc[j])add(j);}
  int plateau=0,local_best=m+1;
  for(int step=0;step<max(50000,2000*n);step++){
   if(unsat.empty()){for(int i=1;i<=n;i++)out[i-1]=a[i];stats[0]=flips;stats[1]=restarts;return 1;}
   if((step&255)==0&&chrono::steady_clock::now()>end)return 0;
   if((int)unsat.size()<local_best){local_best=unsat.size();plateau=0;}else plateau++;
   if(plateau>max(20000,500*n))break;
   const auto&cl=c[unsat[rng()%unsat.size()]];int v=0;double total=0;
   for(int x:cl){int br=0;for(int j:occ[idx(-x)])br+=(sc[j]==1);double w=br<1000?weights[br]:pow(.9+br,-exponent);total+=w;if(rand01()*total<w)v=abs(x);}
   int to_true=a[v]?-v:v,to_false=-to_true;
   for(int j:occ[idx(to_false)])if(--sc[j]==0)add(j);
   for(int j:occ[idx(to_true)])if(sc[j]++==0)rem(j);
   a[v]^=1;flips++;
  }
 }return 0;
}
