// Offline reference solver to build catalogue. C++17 standard, no dependencies.
// Reads whitespace-delimited 81-char puzzles; outputs puzzle solution count (capped at 2).
#include <array>
#include <vector>
#include <iostream>
#include <string>
using namespace std;
using Board=array<int,81>;
array<array<int,9>,27> unit;
array<array<int,3>,81> cu;
array<vector<int>,81> peers;
void init(){
 for(int i=0;i<81;i++){
  int r=i/9,c=i%9,b=3*(r/3)+c/3;
  unit[r][c]=i; unit[9+c][r]=i; unit[18+b][3*(r%3)+c%3]=i;
  cu[i]={r,9+c,18+b};
 }
 for(int i=0;i<81;i++)for(int j=0;j<81;j++)
  if(i!=j&&(i/9==j/9||i%9==j%9||(i/27==j/27&&(i%9)/3==(j%9)/3)))peers[i].push_back(j);
}
bool assign(Board&,int,int);
bool elim(Board&a,int i,int bit){
 if(!(a[i]&bit))return true;
 a[i]^=bit;
 int v=a[i]; if(!v)return false;
 if(!(v&(v-1)))for(int j:peers[i])if(!elim(a,j,v))return false;
 for(int u:cu[i]){
  int loc=-1,count=0;
  for(int j:unit[u])if(a[j]&bit){loc=j;if(++count>1)break;}
  if(!count)return false;
  if(count==1&&!assign(a,loc,bit))return false;
 }
 return true;
}
bool assign(Board&a,int i,int bit){
 if(!(a[i]&bit))return false;
 int others=a[i]&~bit;
 while(others){ int z=others&-others;others^=z;if(!elim(a,i,z))return false;}
 return true;
}
void dfs(Board &a,int& count,string& first){
 int best=-1,sz=10;
 for(int i=0;i<81;i++){int c=__builtin_popcount((unsigned)a[i]);if(c>1&&c<sz){best=i;sz=c;}}
 if(best<0){
  if(!count){for(int i=0;i<81;i++)first+=char('1'+__builtin_ctz((unsigned)a[i]));}
  count++; return;
 }
 int choices=a[best];
 while(choices&&count<2){int v=choices&-choices;choices^=v;Board copy=a;if(assign(copy,best,v))dfs(copy,count,first);}
}
int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);init();
 string p;while(cin>>p){
  if(p.size()!=81)continue;
  Board a;a.fill(511);bool ok=true;
  for(int i=0;i<81;i++)if(p[i]>='1'&&p[i]<='9'&&!assign(a,i,1<<(p[i]-'1'))){ok=false;break;}
  string sol;int count=0;if(ok)dfs(a,count,sol);
  cout<<p<<' '<<(count?sol:"-")<<' '<<count<<'\n';
 }
}
