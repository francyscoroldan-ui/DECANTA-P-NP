#pragma once
namespace graph4 {
struct Graph{
 int n;vector<vector<int>>adj;vector<uint8_t>matrix;vector<int>path,used,ans;long long nodes=0;bool timeout=false;chrono::steady_clock::time_point end;
 Graph(int n,const int*off,const int*edges,int ms):n(n),adj(n),matrix(n*n),used(n),end(chrono::steady_clock::now()+chrono::milliseconds(ms)){for(int i=0;i<n;i++)for(int k=off[i];k<off[i+1];k++){int v=edges[k];adj[i].push_back(v);matrix[i*n+v]=1;}}
 bool expired(){return chrono::steady_clock::now()>end;}
 int countcomp(int a=-1,int b=-1,bool residual=false){
  vector<uint8_t>vis(n);int c=0;vector<int>q;q.reserve(n);
  for(int i=0;i<n;i++){if(i==a||i==b||(residual&&used[i])||vis[i])continue;c++;q.clear();q.push_back(i);vis[i]=1;
   for(size_t j=0;j<q.size();j++)for(int v:adj[q[j]])if(v!=a&&v!=b&&(!residual||!used[v])&&!vis[v]){vis[v]=1;q.push_back(v);}
  }return c;
 }
 bool rotate(){
  auto until=min(end,chrono::steady_clock::now()+chrono::milliseconds(400));mt19937 rng(913);
  vector<int>leaves;for(int i=0;i<n;i++)if(adj[i].size()==1)leaves.push_back(i);
  for(int k=0;chrono::steady_clock::now()<until;k++){
   int u=leaves.empty()?rng()%n:leaves[0];path={u};fill(used.begin(),used.end(),0);used[u]=1;int stuck=0;
   while((int)path.size()<n&&stuck<8*n){
    if((stuck&63)==0&&chrono::steady_clock::now()>until)return false;
    auto choose=[&](int u){int best=-1,bd=n+1;for(int v:adj[u])if(!used[v]){int d=0;for(int w:adj[v])d+=!used[w];if(d<bd||(d==bd&&(rng()&1))){bd=d;best=v;}}return best;};
    int v=choose(path.back());if(v<0){v=choose(path.front());if(v>=0)reverse(path.begin(),path.end());}
    if(v>=0){path.push_back(v);used[v]=1;stuck=0;continue;}
    vector<int>moves,good;for(int i=0;i+2<(int)path.size();i++)if(matrix[path.back()*n+path[i]]){moves.push_back(i);if(choose(path[i+1])>=0)good.push_back(i);}
    if(!moves.empty()){auto &q=good.empty()?moves:good;int i=q[rng()%q.size()];reverse(path.begin()+i+1,path.end());}else reverse(path.begin(),path.end());
    if(++stuck%17==0)reverse(path.begin(),path.end());
   }
   if((int)path.size()==n){ans=path;return true;}
  }return false;
 }
 // Tarjan for original graph or G-u. Return a vertex whose removal gives
 // more than bound connected components.
 int separator(int u,int bound){
  vector<int>disc(n,-1),low(n),pieces(n);int timer=0,cc=0;
  auto dfs=[&](auto&&self,int v,int par)->void{disc[v]=low[v]=timer++;int ch=0,s=0;for(int w:adj[v])if(w!=u&&w!=par){if(disc[w]<0){ch++;self(self,w,v);low[v]=min(low[v],low[w]);s+=low[w]>=disc[v];}else low[v]=min(low[v],disc[w]);}pieces[v]=par<0?ch:s+1;};
  for(int i=0;i<n;i++)if(i!=u&&disc[i]<0){cc++;dfs(dfs,i,-1);}
  for(int i=0;i<n;i++)if(i!=u&&cc-1+pieces[i]>bound)return i;return -1;
 }
 bool dfs(int u){
  if(++nodes%128==0&&expired()){timeout=true;return false;}
  if((int)path.size()==n){ans=path;return true;}
  if(countcomp(-1,-1,true)>1)return false;int leaves=0;
  for(int v=0;v<n;v++)if(!used[v]){int d=0;for(int w:adj[v])d+=!used[w]||w==u;if(d==0)return false;if(d==1&&++leaves>1)return false;}
  vector<pair<int,int>>opts;for(int v:adj[u])if(!used[v]){int d=0;for(int w:adj[v])d+=!used[w];opts.emplace_back(d,v);}
  sort(opts.begin(),opts.end());for(auto [d,v]:opts){used[v]=1;path.push_back(v);if(dfs(v))return true;path.pop_back();used[v]=0;if(timeout)return false;}return false;
 }
 int solve(int*out,long long*stats){
  if(countcomp()>1){stats[0]=1;return -1;}
  int a=separator(-1,2);if(a>=0){stats[0]=2;stats[1]=a;return -1;}
  vector<int>leaves;for(int i=0;i<n;i++)if(adj[i].size()==1)leaves.push_back(i);
  if(leaves.size()>2){stats[0]=3;return -1;}
  // Cut-pair proof before construction avoids spending time on obvious no instances.
  if(n<=500)for(int u=0;u<n;u++){if(expired())return 0;int v=separator(u,3);if(v>=0){stats[0]=4;stats[1]=u;stats[2]=v;return -1;}}
  if(n>=25&&rotate()){copy(ans.begin(),ans.end(),out);stats[0]=5;return 1;}
  vector<int>starts(n);iota(starts.begin(),starts.end(),0);sort(starts.begin(),starts.end(),[&](int a,int b){return adj[a].size()<adj[b].size();});if(!leaves.empty())starts={leaves[0]};
  for(int u:starts){if(expired())return 0;fill(used.begin(),used.end(),0);used[u]=1;path={u};if(dfs(u)){copy(ans.begin(),ans.end(),out);stats[0]=6;stats[1]=nodes;return 1;}if(timeout)return 0;}stats[0]=7;stats[1]=nodes;return -1;
 }
};
}
