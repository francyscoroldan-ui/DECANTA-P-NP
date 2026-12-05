"""Compile/test a known 17-clue collection from output of compilar_catalogo.cpp.
Input is generated locally from Tdoku data.zip; source not bundled."""
from catalogo import Catalog,transformed
from decantar import parse,verify
from time import perf_counter_ns
import random,statistics,resource,sys,json,hashlib
def main(path,results):
    t=perf_counter_ns()
    examples=[]
    for line in open(path):
        p,s,n=line.split()
        assert n=='1'
        p,s=parse(p),parse(s)
        assert sum(bool(x) for x in p)==17 and verify(p,s)
        examples.append((p,s))
    verify_all=(perf_counter_ns()-t)/1e6
    t=perf_counter_ns(); cat=Catalog(examples); init=(perf_counter_ns()-t)/1e6
    print('compiled',len(examples),'keys',len(cat.index),'ms',init,flush=True)
    rng=random.Random(20261204)
    hits=bad=0; misses=[]; durations=[]; verifies=[]
    for i,(p,s) in enumerate(examples):
        pp,ss=transformed(p,s,rng)
        t=perf_counter_ns(); got=cat.query(pp); durations.append((perf_counter_ns()-t)/1e6)
        if got is None:misses.append(i)
        else:
            hits+=1
            if tuple(got)!=ss:bad+=1
            t=perf_counter_ns(); assert verify(pp,got); verifies.append((perf_counter_ns()-t)/1e6)
        if (i+1)%10000==0:print('tested',i+1,'hits',hits,'bad',bad,flush=True)
    report=json.load(open(results))
    ret={'source_count':len(examples),'index_keys':len(cat.index),'index_entries':sum(map(len,cat.index.values())),
         'reference_validated':len(examples),'reference_counted_unique':len(examples),'validation_ms':verify_all,
         'index_build_ms':init,'transformed_hits':hits,'transformed_errors':bad,'miss_indices':misses,
         'median_query_ms':statistics.median(durations),'median_verify_ms':statistics.median(verifies),
         'p95_query_ms':statistics.quantiles(durations,n=20)[18],'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
         'offline_catalogue_sha256':hashlib.sha256(open(path,'rb').read()).hexdigest()}
    print({k:v if k!='miss_indices' else len(v) for k,v in ret.items()},flush=True)
    report['full_catalog_demo']=ret
    json.dump(report,open(results,'w'),indent=2)
if __name__=='__main__':main(*sys.argv[1:])
