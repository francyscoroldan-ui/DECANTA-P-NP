// Prior-knowledge experiment: independently solve every catalogue entry first,
// then query a canonical digit-relabeling index. A miss is never UNSAT.
#include "sudoku.hpp"
#include <sys/resource.h>
using namespace std;
using Clock=chrono::steady_clock;
using Key=array<uint16_t,17>;using Ans=array<uint8_t,81>;
struct Hash{size_t operator()(const Key&k)const{uint64_t h=0x9e3779b97f4a7c15ULL;for(auto x:k)h=(h^x)*0x100000001b3ULL;return h;}};
struct Entry {array<int,81>g,a;};
struct Query{Key key;array<int,9>inv;};
Query canonical(const array<int,81>&g){
 Query z;int direct[9];fill(direct,direct+9,-1);int k=0,j=0;for(int i=0;i<81;i++)if(g[i]>=0){int d=g[i];if(direct[d]<0){direct[d]=k;z.inv[k++]=d;}if(j>=17)throw runtime_error("not 17 clues");z.key[j++]=uint16_t(i*9+direct[d]);}
 if(j!=17)throw runtime_error("not 17 clues");for(int d=0;d<9;d++)if(direct[d]<0){direct[d]=k;z.inv[k++]=d;}
 return z;
}
Ans normalize(const array<int,81>&a,const Query&q){int mp[9];for(int i=0;i<9;i++)mp[q.inv[i]]=i;Ans z;for(int i=0;i<81;i++)z[i]=mp[a[i]];return z;}
int main(int argc,char**argv){
 if(argc<2)return 1;ifstream in(argv[1]);string p,w;int unique;vector<Entry>rows;auto t=Clock::now();
 while(in>>p>>w>>unique){Entry x;for(int i=0;i<81;i++){x.g[i]=p[i]=='.'||p[i]=='0'?-1:p[i]-'1';x.a[i]=w[i]-'1';}rows.push_back(x);}
 double read=chrono::duration<double>(Clock::now()-t).count();rusage ru;getrusage(RUSAGE_SELF,&ru);auto rss_before=ru.ru_maxrss;
 unordered_map<Key,Ans,Hash>index;index.reserve(rows.size()*1.2);
 t=Clock::now();long long nodes=0,dec=0;int solved=0;
 for(const auto&x:rows){
  int a[81];sudoku::Solve sol(2,3000,a);int r=sol.run(x.g.data(),false);
  if(r!=1||!equal(a,a+81,x.a.begin())||!sudoku::verify(x.g.data(),a)){cerr<<"wrong/unknown "<<solved<<"\n";return 2;}
  nodes+=sol.nodes;dec+=sol.decisions;auto q=canonical(x.g);auto ans=normalize(x.a,q);auto [it,ok]=index.emplace(q.key,ans);if(!ok&&it->second!=ans)return 3;solved++;
 }
 double prepare=chrono::duration<double>(Clock::now()-t).count();getrusage(RUSAGE_SELF,&ru);auto rss_after=ru.ru_maxrss;
 mt19937 rng(98231);vector<Entry>renamed=rows;
 for(auto&x:renamed){array<int,9>perm; iota(perm.begin(),perm.end(),0);shuffle(perm.begin(),perm.end(),rng);for(int i=0;i<81;i++){if(x.g[i]>=0)x.g[i]=perm[x.g[i]];x.a[i]=perm[x.a[i]];}}
 auto lookup=[&](const array<int,81>&g,array<int,81>&out){auto q=canonical(g);auto it=index.find(q.key);if(it==index.end())return false;for(int i=0;i<81;i++)out[i]=q.inv[it->second[i]];return true;};
 auto measure=[&](const vector<Entry>&data){
    array<int,81>a;long long count=0;volatile uint64_t sink=0;
    auto start=Clock::now();for(const auto&x:data){if(!lookup(x.g,a)||a!=x.a){cerr<<"invalid lookup\n";exit(4);}count++;sink+=a[0];}
    double lookup_us=chrono::duration<double,micro>(Clock::now()-start).count()/data.size();
    start=Clock::now();for(const auto&x:data){if(!sudoku::verify(x.g.data(),x.a.data()))exit(5);sink+=x.a[0];}
    double verify_us=chrono::duration<double,micro>(Clock::now()-start).count()/data.size();
    return pair<double,double>{lookup_us,verify_us};
 };
 auto [l1,v1]=measure(rows);auto [l2,v2]=measure(renamed);
 // Encounter unknown layout: row swaps within a band; the answer remains known
 // for validation but not supplied to finder. Count misses and solve them.
 int hit=0,miss=0;t=Clock::now();
 for(int k=0;k<min(1000,(int)rows.size());k++){
  Entry x=rows[(k*47)%rows.size()];int b=rng()%3,a=b*3+(rng()%3),c=b*3+(rng()%3);if(a==c)c=b*3+(c+1)%3;
  for(int j=0;j<9;j++){swap(x.g[a*9+j],x.g[c*9+j]);swap(x.a[a*9+j],x.a[c*9+j]);}
  array<int,81>out;if(lookup(x.g,out)){hit++;if(out!=x.a)return 6;}else{miss++;sudoku::Solve s(2,3000,out.data());if(s.run(x.g.data(),false)!=1||out!=x.a)return 7;}
 }
 double transformed_us=chrono::duration<double,micro>(Clock::now()-t).count()/(hit+miss);
 cout<<setprecision(12)<<"{\n"
 <<"\"entries\":"<<rows.size()<<",\"unique_keys\":"<<index.size()<<",\"parse_seconds\":"<<read<<",\"generate_and_index_seconds\":"<<prepare<<",\"nodes\":"<<nodes<<",\"branches\":"<<dec<<",\"rss_before_kib\":"<<rss_before<<",\"rss_after_kib\":"<<rss_after<<",\"buckets\":"<<index.bucket_count()<<",\"key_and_value_payload_bytes\":"<<index.size()*(sizeof(Key)+sizeof(Ans))<<",\"original_lookup_us\":"<<l1<<",\"original_verify_us\":"<<v1<<",\"digit_relabel_lookup_us\":"<<l2<<",\"digit_relabel_verify_us\":"<<v2<<",\"row_transform_hit\":"<<hit<<",\"row_transform_miss\":"<<miss<<",\"row_transform_solve_us\":"<<transformed_us<<"\n}\n";
}
