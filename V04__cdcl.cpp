// Compact, self-contained exact CDCL engine. DIMACS in, model/status out.
// Two watched literals, first UIP, activity, phase saving and restarts.
#include <bits/stdc++.h>
using namespace std;
struct Solver{
 int n; vector<vector<int>> C, W; vector<int> a,l,r,tr,lev,phase; vector<double> act;
 int qhead=0; double bump=1; long long conflicts=0,decisions=0; bool bad=false;
 chrono::steady_clock::time_point deadline;
 Solver(int n,int ms):n(n),W(2*n+2),a(n+1),l(n+1),r(n+1,-1),phase(n+1,1),act(n+1),deadline(chrono::steady_clock::now()+chrono::milliseconds(ms)){}
 int idx(int x){return 2*abs(x)+(x<0);}
 int val(int x){return x>0?a[x]:-a[-x];}
 int level(){return lev.size();}
 bool enqueue(int x,int why){int v=abs(x);if(a[v])return val(x)==1;a[v]=x>0?1:-1;l[v]=level();r[v]=why;phase[v]=a[v];tr.push_back(x);return true;}
 int add(vector<int> c,bool learnt=false){
   if(!learnt){sort(c.begin(),c.end());c.erase(unique(c.begin(),c.end()),c.end());for(int x:c)if(binary_search(c.begin(),c.end(),-x))return -1;for(int x:c)act[abs(x)]+=1.0;}
   int id=C.size();C.push_back(move(c));auto &z=C.back();
   if(z.empty())bad=true;else if(z.size()==1){if(!enqueue(z[0],id))bad=true;}
   else{W[idx(z[0])].push_back(id);W[idx(z[1])].push_back(id);}
   return id;
 }
 int propagate(){
   while(qhead<(int)tr.size()){
    int p=-tr[qhead++];auto &w=W[idx(p)];int h=0;
    for(int j=0;j<(int)w.size();j++){
      int id=w[j];auto &c=C[id];if(c[0]==p)swap(c[0],c[1]);int other=c[0];
      if(val(other)==1){w[h++]=id;continue;}
      int k=2;while(k<(int)c.size()&&val(c[k])==-1)k++;
      if(k<(int)c.size()){swap(c[1],c[k]);W[idx(c[1])].push_back(id);continue;}
      w[h++]=id;
      if(val(other)==-1 || !enqueue(other,id)){while(++j<(int)w.size())w[h++]=w[j];w.resize(h);return id;}
    }
    w.resize(h);
   }
   return -1;
 }
 void back(int d){if(level()<=d)return;int keep=lev[d];for(int i=tr.size()-1;i>=keep;i--){int v=abs(tr[i]);a[v]=0;l[v]=0;r[v]=-1;}tr.resize(keep);lev.resize(d);qhead=min(qhead,keep);}
 pair<vector<int>,int> analyze(int ci){
   vector<int> out(1,0);vector<char> seen(n+1);int p=0,paths=0,i=tr.size()-1;
   do{
     auto &c=C[ci];for(int x:c){int v=abs(x);if(v==abs(p)||seen[v]||l[v]==0)continue;seen[v]=1;act[v]+=bump;if(l[v]==level())paths++;else out.push_back(x);}
     while(i>=0&&!seen[abs(tr[i])])i--;
     if(i<0)throw runtime_error("invalid implication graph");
     p=tr[i--];seen[abs(p)]=0;paths--;ci=r[abs(p)];
   }while(paths>0);
   out[0]=-p;int bt=0;
   if(out.size()>1){int k=1;for(int j=2;j<(int)out.size();j++)if(l[abs(out[j])]>l[abs(out[k])])k=j;swap(out[1],out[k]);bt=l[abs(out[1])];}
   bump*=1.0526315789;if(bump>1e80){for(auto &x:act)x*=1e-80;bump*=1e-80;}
   return {out,bt};
 }
 int solve(){
   if(bad)return -1;
   int restart_limit=100,since=0;
   while(true){
     if(chrono::steady_clock::now()>deadline || C.size()>1500000)return 0;
     int ci=propagate();
     if(ci>=0){
       conflicts++;since++;if(level()==0)return -1;
       auto [cl,bt]=analyze(ci);back(bt);int id=add(cl,true);if(bad || !enqueue(cl[0],id))return -1;
       if(since>=restart_limit){back(0);since=0;restart_limit=min(5000,int(restart_limit*1.3)+1);}
     }else{
       int v=0;for(int i=1;i<=n;i++)if(!a[i]&&(!v||act[i]>act[v]))v=i;
       if(!v)return 1;
       lev.push_back(tr.size());decisions++;enqueue(phase[v]*v,-1);
     }
   }
 }
};
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 string s;int n,m;cin>>s>>s>>n>>m;Solver sol(n,argc>1?stoi(argv[1]):3000);
 for(int j=0;j<m;j++){vector<int> cl;int x;while(cin>>x&&x)cl.push_back(x);sol.add(move(cl));}
 int st=sol.solve();cout<<st<<" "<<sol.conflicts<<" "<<sol.decisions<<"\n";
 if(st==1){for(int i=1;i<=n;i++)cout<<(sol.a[i]==1?1:0)<<" ";cout<<"\n";}
 return 0;
}
