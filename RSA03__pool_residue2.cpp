#include <gmpxx.h>
#include <bits/stdc++.h>
using namespace std;using U=uint64_t;using Clock=chrono::steady_clock;
double t_us(Clock::time_point t){return chrono::duration<double,micro>(Clock::now()-t).count();}
using Bits=array<U,2>;
struct Pool{
 int n;vector<mpz_class>p,tree;vector<unsigned>mods;vector<vector<Bits>>idx;vector<vector<unsigned>>pr;
 Pool(int k,const char**ps):n(k),p(k),tree(2*k),mods(k<=64?vector<unsigned>{257,263,269}:vector<unsigned>{521,523,541}){
  for(int i=0;i<n;i++)p[i]=mpz_class(ps[i]);sort(p.begin(),p.end());copy(p.begin(),p.end(),tree.begin()+n);
  for(int i=n-1;i;i--)tree[i]=tree[i*2]*tree[i*2+1];
  for(unsigned m:mods){
   vector<Bits>t(m);vector<unsigned>r(n);for(int i=0;i<n;i++)r[i]=mpz_fdiv_ui(p[i].get_mpz_t(),m);
   for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){auto &b=t[r[i]*r[j]%m];b[i/64]|=1ULL<<(i%64);b[j/64]|=1ULL<<(j%64);}
   idx.push_back(move(t));pr.push_back(move(r));
  }
 }
 int modfilter(const mpz_class&a,mpz_class&g,long long*st){
  Bits mask={~0ULL,n==128?~0ULL:0};for(int j=0;j<3;j++){
   unsigned k=mpz_fdiv_ui(a.get_mpz_t(),mods[j]);for(int b=0;b<2;b++)mask[b]&=idx[j][k][b];
   st[j]=__builtin_popcountll(mask[0])+__builtin_popcountll(mask[1]);
  }
  st[3]=0;for(int b=0;b<2;b++)for(U x=mask[b];x;x&=x-1){int i=b*64+__builtin_ctzll(x);st[3]++;if(mpz_divisible_p(a.get_mpz_t(),p[i].get_mpz_t())&&p[i]<a){g=p[i];return 1;}}
  return 0;
 }
 int pair_filter(const mpz_class&N,mpz_class&a,mpz_class&b,long long*st){
  Bits mask={~0ULL,n==128?~0ULL:0};unsigned rem[3]={};int used=0;
  for(int j=0;j<3;j++){
   rem[j]=mpz_fdiv_ui(N.get_mpz_t(),mods[j]);used++;for(int z=0;z<2;z++)mask[z]&=idx[j][rem[j]][z];
   st[j]=__builtin_popcountll(mask[0])+__builtin_popcountll(mask[1]);
   if(st[j]<=2){for(int z=j+1;z<3;z++)st[z]=st[j];break;}
  }
  int cand[128],k=0;for(int z=0;z<2;z++)for(U x=mask[z];x;x&=x-1)cand[k++]=z*64+__builtin_ctzll(x);
  st[3]=0;mpz_class product;
  for(int i=0;i<k;i++)for(int j=i+1;j<k;j++){
   bool ok=true;for(int z=0;z<used;z++)if(pr[z][cand[i]]*pr[z][cand[j]]%mods[z]!=rem[z]){ok=false;break;}
   if(ok){st[3]++;mpz_mul(product.get_mpz_t(),p[cand[i]].get_mpz_t(),p[cand[j]].get_mpz_t());if(product==N){a=p[cand[i]];b=p[cand[j]];return 1;}}
  }return 0;
 }
 int binary(const mpz_class&n0,mpz_class&g,long long*st){
  int i=1;st[3]=0;while(i<n){i*=2;mpz_gcd(g.get_mpz_t(),n0.get_mpz_t(),tree[i].get_mpz_t());st[3]++;
   if(g>1&&g<n0)return 1;if(g==1)i++;
  }return 0;
 }
 int interval(const mpz_class&n0,mpz_class&g,long long*st){
  mpz_class lo,hi;mpz_cdiv_q(lo.get_mpz_t(),n0.get_mpz_t(),p.back().get_mpz_t());mpz_sqrt(hi.get_mpz_t(),n0.get_mpz_t());
  int a=lower_bound(p.begin(),p.end(),lo)-p.begin()+n,b=upper_bound(p.begin(),p.end(),hi)-p.begin()+n;
  st[0]=max(0,b-a);st[3]=0;int nodes[32],k=0;while(a<b){if(a&1)nodes[k++]=a++;if(b&1)nodes[k++]=--b;a/=2;b/=2;}sort(nodes,nodes+k);
  for(int j=0;j<k;j++){mpz_gcd(g.get_mpz_t(),n0.get_mpz_t(),tree[nodes[j]].get_mpz_t());st[3]++;if(g>1&&g<n0)return 1;}
  return 0;
 }
};
extern "C" void* pool_create(int k,const char**ps,double*st){
 auto a=Clock::now();auto p=new Pool(k,ps);st[0]=t_us(a);size_t mem=0,tm=0,pm=0;
 for(auto&v:p->idx)mem+=v.capacity()*sizeof(Bits);for(auto&v:p->pr)mem+=v.capacity()*sizeof(unsigned);
 for(auto&x:p->p)pm+=mpz_size(x.get_mpz_t())*sizeof(mp_limb_t)+sizeof(mpz_class);
 for(auto&x:p->tree)tm+=mpz_size(x.get_mpz_t())*sizeof(mp_limb_t)+sizeof(mpz_class);
 st[1]=mem;st[2]=pm;st[3]=tm;return p;
}
extern "C" void pool_free(void*p){delete static_cast<Pool*>(p);}
extern "C" int pool_query(void*p,const char*ns,int method,int reps,char*out,long long*st,double*dt){
 auto x=static_cast<Pool*>(p);mpz_class n(ns),g;auto t=Clock::now();int ans=0;
 for(int i=0;i<reps;i++){ans=method==0?x->binary(n,g,st):method==1?x->interval(n,g,st):x->modfilter(n,g,st);}
 dt[0]=t_us(t)/reps;if(ans){auto s=g.get_str();memcpy(out,s.c_str(),s.size()+1);}return ans;
}
extern "C" int mul_verify(const char*ns,const char*pa,const char*pb,int reps,double*dt){
 mpz_class n(ns),a(pa),b(pb),r;volatile int good=0;auto t=Clock::now();for(int i=0;i<reps;i++){mpz_mul(r.get_mpz_t(),a.get_mpz_t(),b.get_mpz_t());good+=r==n;}dt[0]=t_us(t)/reps;return good==reps;
}

extern "C" int pool_pair(void*p,const char*ns,int reps,char*aa,char*bb,long long*st,double*dt){
 auto x=static_cast<Pool*>(p);mpz_class n(ns),a,b;auto t=Clock::now();int ans=0;
 for(int i=0;i<reps;i++)ans=x->pair_filter(n,a,b,st);
 dt[0]=t_us(t)/reps;if(ans){auto s=a.get_str(),z=b.get_str();memcpy(aa,s.c_str(),s.size()+1);memcpy(bb,z.c_str(),z.size()+1);}return ans;
}
