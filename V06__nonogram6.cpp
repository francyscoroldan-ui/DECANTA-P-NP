// Binary run-length constraints on arbitrary variable scopes. Exact finite
// automata, bitset propagation and bounded lookahead search.
#include <bits/stdc++.h>
using namespace std;using U=uint64_t;
struct Rule {
 vector<int> vs,clue; U one=0,zloop=0,zshift=0,accept=0;int states=0;
 Rule(vector<int> v,vector<int> c):vs(move(v)),clue(move(c)){
  int s=0;
  for(int k:clue){zloop|=1ULL<<s;for(int j=0;j<k;j++)one|=1ULL<<(s++);zshift|=1ULL<<s;s++;}
  zloop|=1ULL<<s;accept=(1ULL<<s)|(clue.empty()?0:1ULL<<(s-1));states=s+1;
 }
 U fwd(U s,int d){return ((d&1)?((s&zloop)|((s&zshift)<<1)):0)|((d&2)?((s&one)<<1):0);}
 U bwd(U s,int d){return ((d&1)?((s&zloop)|((s>>1)&zshift)):0)|((d&2)?((s>>1)&one):0);}
 bool support(const vector<unsigned char>&d,vector<int>&sup){
  int k=vs.size();U f[64],b[64];f[0]=1;b[k]=accept;
  for(int i=0;i<k;i++){f[i+1]=fwd(f[i],d[vs[i]]);if(!f[i+1])return false;}
  if(!(f[k]&accept))return false;
  for(int i=k-1;i>=0;i--)b[i]=bwd(b[i+1],d[vs[i]]);
  sup.resize(k);
  for(int i=0;i<k;i++){int x=0,dd=d[vs[i]];if((dd&1)&&(fwd(f[i],1)&b[i+1]))x|=1;if((dd&2)&&(fwd(f[i],2)&b[i+1]))x|=2;sup[i]=x;if(!x)return false;}return true;
 }
 // Enumerate only a bounded small category set after exact automaton pruning.
 vector<U> patterns(const vector<unsigned char>&d,int cap){
  int k=vs.size();U b[64];b[k]=accept;
  for(int i=k-1;i>=0;i--)b[i]=bwd(b[i+1],d[vs[i]]);
  vector<U>out;
  auto walk=[&](auto&&self,int i,U state,U mask)->void{
   if((int)out.size()>cap)return;
   if(i==k){if(state&accept)out.push_back(mask);return;}
   for(int bit=0;bit<2;bit++)if(d[vs[i]]&(1<<bit)){
    U next=fwd(state,1<<bit);if(next&b[i+1])self(self,i+1,next,mask|(U(bit)<<i));
   }
  };walk(walk,0,1,0);return out;
 }
 // Sum-product on a single line category automaton. Extrinsic LLR
 // excludes the cell's own incoming weight.
 void messages(const vector<unsigned char>&d,const vector<double>&incoming,vector<double>&out){
  int k=vs.size();double f[64][64]={},b[64][64]={},p[64][2]={};int t[64][2];
  for(int s=0;s<states;s++)for(int e=0;e<2;e++){U x=fwd(1ULL<<s,1<<e);t[s][e]=x?__builtin_ctzll(x):-1;}
  for(int i=0;i<k;i++){
    if(d[vs[i]]==3){double z=1/(1+exp(-clamp(incoming[i],-15.,15.)));p[i][0]=1-z;p[i][1]=z;}
    else{p[i][0]=d[vs[i]]==1;p[i][1]=d[vs[i]]==2;}
  }
  f[0][0]=1;for(int s=0;s<states;s++)b[k][s]=(accept>>s)&1;
  for(int i=0;i<k;i++)for(int s=0;s<states;s++)if(f[i][s])for(int e=0;e<2;e++)if(t[s][e]>=0)f[i+1][t[s][e]]+=f[i][s]*p[i][e];
  for(int i=k-1;i>=0;i--)for(int s=0;s<states;s++)for(int e=0;e<2;e++)if(t[s][e]>=0)b[i][s]+=p[i][e]*b[i+1][t[s][e]];
  out.resize(k);
  for(int i=0;i<k;i++){if(d[vs[i]]!=3){out[i]=0;continue;}double a[2]={};
   for(int s=0;s<states;s++)if(f[i][s])for(int e=0;e<2;e++)if(t[s][e]>=0)a[e]+=f[i][s]*b[i+1][t[s][e]];
   out[i]=clamp(log((a[1]+1e-300)/(a[0]+1e-300)),-15.,15.);
  }
 }
 // Marginal counts, derived from DFA path counts.
 void odds(const vector<unsigned char>&d,vector<double>&score){
  int k=vs.size();double f[64][64]={},b[64][64]={};f[0][0]=1;
  for(int j=0;j<states;j++)if(accept>>j&1)b[k][j]=1;
  auto next=[&](int s,int bit){U x=fwd(1ULL<<s,1<<bit);return x?__builtin_ctzll(x):-1;};
  for(int i=0;i<k;i++)for(int s=0;s<states;s++)if(f[i][s])for(int e=0;e<2;e++)if(d[vs[i]]&(1<<e)){int t=next(s,e);if(t>=0)f[i+1][t]+=f[i][s];}
  for(int i=k-1;i>=0;i--)for(int s=0;s<states;s++)for(int e=0;e<2;e++)if(d[vs[i]]&(1<<e)){int t=next(s,e);if(t>=0)b[i][s]+=b[i+1][t];}
  for(int i=0;i<k;i++)if(d[vs[i]]==3){double count[2]={};for(int s=0;s<states;s++)if(f[i][s])for(int e=0;e<2;e++){int t=next(s,e);if(t>=0)count[e]+=f[i][s]*b[i+1][t];}
   if(count[0]>0&&count[1]>0)score[vs[i]]+=log(count[1]/count[0]);}
 }
};
int MODE=0;
struct Solver{
 int n;vector<Rule>r;vector<vector<int>>inc;vector<int>weight;vector<double>belief_cache;
 chrono::steady_clock::time_point end;long long nodes=0,checks=0,probes=0,line_splits=0;bool budget=false;
 Solver(int n,int ms):n(n),inc(n),end(chrono::steady_clock::now()+chrono::milliseconds(ms)){}
 bool expired(){return chrono::steady_clock::now()>end||nodes>200000;}
 bool propagate(vector<unsigned char>&d,vector<int>q){
  vector<char>queued(r.size());for(int i:q)queued[i]=1;vector<int>sup;
  for(size_t k=0;k<q.size();k++){
   if((++checks&255)==0&&expired()){budget=true;return false;}
   int j=q[k];queued[j]=0;
   if(!r[j].support(d,sup)){weight[j]++;return false;}
   for(int i=0;i<(int)sup.size();i++){int v=r[j].vs[i];if(d[v]!=sup[i]){d[v]=sup[i];for(int t:inc[v])if(!queued[t]){queued[t]=1;q.push_back(t);}}}
  }return true;
 }
 vector<double> belief(const vector<unsigned char>&d,int rounds){
  vector<vector<double>>m(r.size());for(int j=0;j<(int)r.size();j++)m[j].resize(r[j].vs.size());
  vector<double>total(n),in,out;
  for(int t=0;t<rounds;t++){
   for(int j=0;j<(int)r.size();j++){
    auto&c=r[j];in.resize(c.vs.size());
    for(int i=0;i<(int)c.vs.size();i++)in[i]=total[c.vs[i]]-m[j][i];
    c.messages(d,in,out);
    for(int i=0;i<(int)out.size();i++){double delta=.6*(out[i]-m[j][i]);m[j][i]+=delta;total[c.vs[i]]+=delta;}
   }
  }return total;
 }
 int fixed(const vector<unsigned char>&d){return count_if(d.begin(),d.end(),[](int x){return x!=3;});}
 bool search(vector<unsigned char>&d){
  nodes++;if(expired()){budget=true;return false;}
  int f=fixed(d);if(f==n)return true;
  if(MODE>=5&&(belief_cache.empty()||nodes%128==1))belief_cache=belief(d,MODE==5?4:7);
  // If a line is reduced to a handful of admissible patterns,
  // split entire categories rather than individual cells.
  int bestline=-1,unresolved=0;vector<U>bestpatterns;
  for(int j=0;j<(int)r.size();j++){
   int free=0;for(int v:r[j].vs)free+=d[v]==3;if(free<3)continue;
   auto pat=r[j].patterns(d,6);
   if(pat.empty())return false;
   if(pat.size()>1&&pat.size()<=6&&(bestline<0||double(free)/pat.size()>double(unresolved)/bestpatterns.size())){
    bestline=j;unresolved=free;bestpatterns=move(pat);
   }
  }
  if(bestline>=0){
   if(MODE>=5)sort(bestpatterns.begin(),bestpatterns.end(),[&](U a,U b){double s=0;for(int i=0;i<(int)r[bestline].vs.size();i++)s+=((int)((a>>i)&1)-(int)((b>>i)&1))*belief_cache[r[bestline].vs[i]];return s>0;});
   line_splits++;
   for(U p:bestpatterns){
    vector<unsigned char>copy=d;vector<int>queue;
    for(int k=0;k<(int)r[bestline].vs.size();k++){
     int v=r[bestline].vs[k],a=1<<((p>>k)&1);
     if(copy[v]!=a){copy[v]=a;for(int j:inc[v])queue.push_back(j);}
    }
    sort(queue.begin(),queue.end());queue.erase(unique(queue.begin(),queue.end()),queue.end());
    if(propagate(copy,queue)&&search(copy)){d=move(copy);return true;}if(budget)return false;
   }return false;
  }
  // Combine marginal odds and conflict weights. Probe a few candidate
  // variables to select a contradiction or a high-impact split.
  vector<double>scores(n);
  if(MODE>=5)scores=belief_cache;
  else if(MODE!=2&&MODE!=4)for(auto &c:r)c.odds(d,scores);
  else for(int v=0;v<n;v++)scores[v]=(v*1103515245ULL+nodes*12345ULL)%1000*.0001;
  vector<int>candidates;for(int v=0;v<n;v++)if(d[v]==3)candidates.push_back(v);
  auto priority=[&](int v){double w=0;for(int j:inc[v])w+=log1p(weight[j]);return (MODE==3?.15:1.)*abs(scores[v])+(MODE==2?1.0:.15)*w;};
  int m=min(MODE==0?8:MODE==1?48:MODE==2?80:MODE==3?24:MODE>=5?32:120,(int)candidates.size());partial_sort(candidates.begin(),candidates.begin()+m,candidates.end(),[&](int a,int b){return priority(a)>priority(b);});
  vector<unsigned char>best[2];int bv=-1;double impact=-1;
  for(int k=0;k<m;k++){
   int v=candidates[k];vector<unsigned char>copy[2]={d,d};bool ok[2];int gain[2]={};
   for(int b=0;b<2;b++){copy[b][v]=1<<b;probes++;ok[b]=propagate(copy[b],inc[v]);if(budget)return false;if(ok[b])gain[b]=fixed(copy[b])-f;}
   if(!ok[0]&&!ok[1])return false;
   if(ok[0]!=ok[1]){d=move(copy[ok[1]?1:0]);return search(d);}
   double sc=min(gain[0],gain[1])+.2*max(gain[0],gain[1])+.1*priority(v);
   if(sc>impact){impact=sc;bv=v;best[0]=move(copy[0]);best[1]=move(copy[1]);}
  }
  int preferred=(MODE==2||MODE==4)?int(fixed(best[1])>fixed(best[0])):int(scores[bv]>=0);
  // Prefer a more constrained branch if a probe made very strong progress.
  if(fixed(best[1-preferred])-fixed(best[preferred])>max(10,n/12))preferred=1-preferred;
  for(int b:{preferred,1-preferred}){if(search(best[b])){d=move(best[b]);return true;}if(budget)return false;}
  return false;
 }
};
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 int n,m;cin>>n>>m;MODE=argc>2?stoi(argv[2]):0;Solver s(n,argc>1?stoi(argv[1]):3000);
 for(int j=0;j<m;j++){int k,c;cin>>k>>c;vector<int>v(k),cl(c);for(int &x:v)cin>>x;for(int &x:cl)cin>>x;s.r.emplace_back(v,cl);for(int x:v)s.inc[x].push_back(j);}
 s.weight.assign(m,1);vector<unsigned char>d(n,3);vector<int>q(m);iota(q.begin(),q.end(),0);
 bool ok=s.propagate(d,q)&&s.search(d);
 cout<<(ok?1:s.budget?0:-1)<<" "<<s.nodes<<" "<<s.checks<<" "<<s.probes<<" "<<s.line_splits<<"\n";
 if(ok){for(int x:d)cout<<(x==2?1:0)<<" ";cout<<"\n";}
 return 0;
}
