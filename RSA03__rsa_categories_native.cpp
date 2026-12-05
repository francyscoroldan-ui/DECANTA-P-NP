#include <gmpxx.h>
#include <bits/stdc++.h>
using namespace std;
using Clock=chrono::steady_clock;
using U=unsigned long;
static double us(Clock::time_point t){return chrono::duration<double,micro>(Clock::now()-t).count();}
static void write_mpz(const mpz_class&x,char*out){string s=x.get_str(10);memcpy(out,s.c_str(),s.size()+1);}
static mpz_class randprime(gmp_randclass&r,int k){
 mpz_class p;
 do{
  p=r.get_z_bits(k);mpz_setbit(p.get_mpz_t(),k-1);mpz_setbit(p.get_mpz_t(),0);mpz_nextprime(p.get_mpz_t(),p.get_mpz_t());
 }while(mpz_sizeinbase(p.get_mpz_t(),2)!=size_t(k)||mpz_fdiv_ui(p.get_mpz_t(),65537)==1);
 return p;
}
extern "C" int sample_pair(int bits,int kind,unsigned long seed,unsigned long distance,char*ps,char*qs){
 gmp_randclass rng(gmp_randinit_mt);rng.seed(seed);int k=bits/2;mpz_class p,q,n,gap,root,t;
 for(int i=0;i<200;i++){
  p=randprime(rng,k);
  if(kind==0)q=randprime(rng,k);
  else{
   if(kind==1){q=p+2+rng.get_z_bits(max(2,k/5));mpz_nextprime(q.get_mpz_t(),q.get_mpz_t());}
   else{t=p*8*distance;mpz_sqrt(gap.get_mpz_t(),t.get_mpz_t());q=p+gap;mpz_nextprime(q.get_mpz_t(),q.get_mpz_t());}
  }
  n=p*q;
  if(p!=q&&mpz_sizeinbase(q.get_mpz_t(),2)==size_t(k)&&mpz_sizeinbase(n.get_mpz_t(),2)==size_t(bits)&&mpz_fdiv_ui(q.get_mpz_t(),65537)!=1){
   if(p>q)swap(p,q);write_mpz(p,ps);write_mpz(q,qs);return 1;
  }
 }return 0;
}
struct Wheel{
 unsigned m=1;vector<unsigned>r={0};
 Wheel(const mpz_class&n){
  for(unsigned p:{64u,3u,5u,7u,11u,13u}){
   vector<uint8_t>sq(p),valid(p);for(unsigned j=0;j<p;j++)sq[j*j%p]=1;unsigned a=mpz_fdiv_ui(n.get_mpz_t(),p);
   for(unsigned j=0;j<p;j++)valid[j]=sq[(j*j+p-a)%p];
   vector<unsigned>next;for(unsigned x:r)for(unsigned j=0;j<p;j++){unsigned y=x+j*m;if(valid[y%p])next.push_back(y);}
   m*=p;r.swap(next);
  }
  sort(r.begin(),r.end());
 }
};
static bool check_fermat(const mpz_class&n,const mpz_class&a,const mpz_class&diff,mpz_class&factor){
 if(!mpz_perfect_square_p(diff.get_mpz_t()))return false;
 mpz_class b;mpz_sqrt(b.get_mpz_t(),diff.get_mpz_t());factor=a-b;
 return factor>1&&factor<n;
}
// mode 0 exact conventional scan; mode 1 residue categories (same interval).
static bool fermat(const mpz_class&n,unsigned long maxstep,bool wheel,Clock::time_point end,mpz_class&factor,long long&tested,long long&advanced,long long&wheel_size){
 mpz_class a,d,tmp;mpz_sqrt(a.get_mpz_t(),n.get_mpz_t());d=a*a-n;if(d<0){a++;d=a*a-n;}
 auto jump=[&](U delta){if(!delta)return;tmp=2*a+delta;mpz_addmul_ui(d.get_mpz_t(),tmp.get_mpz_t(),delta);a+=delta;advanced+=delta;};
 auto check=[&](){tested++;return check_fermat(n,a,d,factor);};
 if(!wheel){
  for(U j=0;j<=maxstep;j++){if((j&127)==0&&Clock::now()>=end)return false;if(check())return true;if(j<maxstep)jump(1);}return false;
 }
 // Avoid constructing an index for simple instances.
 U first=min<U>(maxstep+1,64);
 for(U j=0;j<first;j++){if(check())return true;if(j<maxstep)jump(1);}
 if(U(advanced)>=maxstep)return false;
 Wheel w(n);wheel_size=w.r.size();if(w.r.empty())return false;
 unsigned residue=mpz_fdiv_ui(a.get_mpz_t(),w.m);
 auto it=lower_bound(w.r.begin(),w.r.end(),residue);size_t k=it==w.r.end()?0:it-w.r.begin();
 U delay=(it==w.r.end()?w.m-residue+w.r[0]:*it-residue);
 while(U(advanced)+delay<=maxstep){
  if((tested&127)==0&&Clock::now()>=end)return false;
  jump(delay);if(check())return true;
  size_t nx=(k+1)%w.r.size();delay=nx? w.r[nx]-w.r[k]:w.m-w.r[k]+w.r[0];k=nx;
 }
 return false;
}
static bool rho(const mpz_class&n,Clock::time_point end,mpz_class&factor,long long&steps,unsigned long seed){
 gmp_randclass rng(gmp_randinit_mt);rng.seed(seed);mpz_class x,y,c,g,Q,ys,delta,t;const U batch=128;
 auto f=[&](mpz_class&z){mpz_mul(z.get_mpz_t(),z.get_mpz_t(),z.get_mpz_t());mpz_add(z.get_mpz_t(),z.get_mpz_t(),c.get_mpz_t());mpz_mod(z.get_mpz_t(),z.get_mpz_t(),n.get_mpz_t());};
 while(Clock::now()<end){
  y=rng.get_z_range(n-1)+1;c=rng.get_z_range(n-1)+1;g=1;U r=1;
  while(g==1){
   x=y;for(U i=0;i<r;i++){f(y);++steps;if((steps&255)==0&&Clock::now()>=end)return false;}
   U k=0;while(k<r&&g==1){ys=y;Q=1;
    for(U j=0;j<min(batch,r-k);j++){f(y);++steps;delta=x-y;if(delta<0)delta=-delta;Q*=delta;Q%=n;if((steps&255)==0&&Clock::now()>=end)return false;}
    mpz_gcd(g.get_mpz_t(),Q.get_mpz_t(),n.get_mpz_t());k+=batch;
   }if(r>(1UL<<60))break;r*=2;
  }
  if(g==n){do{f(ys);++steps;delta=x-ys;if(delta<0)delta=-delta;mpz_gcd(g.get_mpz_t(),delta.get_mpz_t(),n.get_mpz_t());if((steps&255)==0&&Clock::now()>=end)return false;}while(g==1);}
  if(g>1&&g<n){factor=g;return true;}
 }
 return false;
}
extern "C" int factor_test(const char*ns,int mode,unsigned long interval,int ms,char*out,long long*st,double*timing){
 mpz_class n(ns),f;auto t=Clock::now();auto end=t+chrono::milliseconds(ms);
 long long tested=0,advanced=0,wsize=0,steps=0;int route=0;
 bool ok=false;
 if(mode<=1){ok=fermat(n,interval,mode==1,end,f,tested,advanced,wsize);route=mode+1;}
 else{
  // Fixed, small structure probe; same for every unknown input.
  auto short_end=min(end,t+chrono::milliseconds(max(1,ms/5)));
  ok=fermat(n,interval,true,short_end,f,tested,advanced,wsize);route=2;
  if(!ok&&Clock::now()<end){ok=rho(n,end,f,steps,mpz_fdiv_ui(n.get_mpz_t(),4294967291UL));route=3;}
 }
 timing[0]=us(t);st[0]=tested;st[1]=advanced;st[2]=wsize;st[3]=steps;st[4]=route;
 if(ok){if(n%f!=0||f<=1||f>=n)return -2;write_mpz(f,out);return 1;}
 return 0;
}
extern "C" int verify_factors(const char*ns,const char*ps,const char*qs,int reps,double*times){
 mpz_class n(ns),p(ps),q(qs),s;volatile int good=0;auto t=Clock::now();
 for(int i=0;i<reps;i++){mpz_mul(s.get_mpz_t(),p.get_mpz_t(),q.get_mpz_t());good+=mpz_cmp(s.get_mpz_t(),n.get_mpz_t())==0;}
 times[0]=us(t)/reps;t=Clock::now();int a=mpz_probab_prime_p(p.get_mpz_t(),25),b=mpz_probab_prime_p(q.get_mpz_t(),25);times[1]=us(t);
 return good==reps&&a>0&&b>0;
}
// Factorized, reusable mathematical knowledge. No prime or factor catalogue.
// Every coprime N residue class has the same necessary constraints on a.
struct ResidueIndex{
 static constexpr unsigned M=6720;
 vector<vector<uint16_t>>r;
 double prepare_us=0;size_t bytes=0;
 ResidueIndex(){
  auto t=Clock::now();r.resize(M);
  vector<uint8_t>sq(M);vector<unsigned>aa(M);for(unsigned a=0;a<M;a++){aa[a]=a*a%M;sq[aa[a]]=1;}
  for(unsigned n=0;n<M;n++)if(std::gcd(n,M)==1){
   auto&v=r[n];for(unsigned a=0;a<M;a++)if(sq[(aa[a]+M-n)%M])v.push_back(a);
  }
  bytes=r.capacity()*sizeof(r[0]);for(auto&v:r)bytes+=v.capacity()*sizeof(uint16_t);
  prepare_us=us(t);
 }
};
static ResidueIndex& index_small(){static ResidueIndex x;return x;}
extern "C" int prepare_residue(double*st){auto&x=index_small();st[0]=x.prepare_us;st[1]=x.bytes;return ResidueIndex::M;}
static bool prepared_fermat(const mpz_class&n,U maxstep,Clock::time_point end,mpz_class&factor,long long&tested,long long&advanced,long long&wsize){
 mpz_class a,d,tmp;mpz_sqrt(a.get_mpz_t(),n.get_mpz_t());d=a*a-n;if(d<0){a++;d=a*a-n;}
 auto jump=[&](U delta){if(!delta)return;tmp=2*a+delta;mpz_addmul_ui(d.get_mpz_t(),tmp.get_mpz_t(),delta);a+=delta;advanced+=delta;};
 auto check=[&](){tested++;return check_fermat(n,a,d,factor);};
 U first=min<U>(maxstep+1,64);for(U j=0;j<first;j++){if(check())return true;if(j<maxstep)jump(1);}
 if(U(advanced)>=maxstep)return false;
 auto &idx=index_small();unsigned nmod=mpz_fdiv_ui(n.get_mpz_t(),idx.M);auto&R=idx.r[nmod];wsize=R.size();
 if(R.empty()){ // Non-coprime modulus outside normal test input: exact fallback.
   while(U(advanced)<=maxstep&&Clock::now()<end){if(check())return true;if(U(advanced)==maxstep)break;jump(1);}return false;
 }
 unsigned n11=mpz_fdiv_ui(n.get_mpz_t(),11),n13=mpz_fdiv_ui(n.get_mpz_t(),13);
 unsigned a11=mpz_fdiv_ui(a.get_mpz_t(),11),a13=mpz_fdiv_ui(a.get_mpz_t(),13);
 array<bool,11>s11{},v11{};array<bool,13>s13{},v13{};for(int i=0;i<11;i++)s11[i*i%11]=true;for(int i=0;i<13;i++)s13[i*i%13]=true;
 for(unsigned i=0;i<11;i++)v11[i]=s11[(i*i+11-n11)%11];for(unsigned i=0;i<13;i++)v13[i]=s13[(i*i+13-n13)%13];
 U origin=advanced;unsigned res=mpz_fdiv_ui(a.get_mpz_t(),idx.M);auto it=lower_bound(R.begin(),R.end(),res);size_t k=it==R.end()?0:it-R.begin();
 U delta=it==R.end()?idx.M-res+R[0]:*it-res;
 unsigned long visits=0;
 while(origin+delta<=maxstep){
  if((++visits&255)==0&&Clock::now()>=end)return false;
  if(v11[(a11+delta)%11]&&v13[(a13+delta)%13]){
   jump(origin+delta-advanced);if(check())return true;
  }
  size_t nx=(k+1)%R.size();delta+=nx?R[nx]-R[k]:idx.M-R[k]+R[0];k=nx;
 }
 return false;
}
extern "C" int prepared_factor_test(const char*ns,int mode,U interval,int ms,char*out,long long*st,double*timing){
 mpz_class n(ns),f;auto t=Clock::now();auto end=t+chrono::milliseconds(ms);
 long long tested=0,advanced=0,wsize=0,steps=0;int route=4;
 bool ok=prepared_fermat(n,interval,mode?min(end,t+chrono::milliseconds(max(1,ms/10))):end,f,tested,advanced,wsize);
 if(mode&&!ok&&Clock::now()<end){ok=rho(n,end,f,steps,mpz_fdiv_ui(n.get_mpz_t(),4294967291UL));route=3;}
 timing[0]=us(t);st[0]=tested;st[1]=advanced;st[2]=wsize;st[3]=steps;st[4]=route;
 if(ok){if(n%f!=0||f<=1||f>=n)return -2;write_mpz(f,out);return 1;}return 0;
}
