#!/usr/bin/env python3
from decantar import parse, verify, templates, decant, baseline
from time import perf_counter_ns
import zipfile, random, json, statistics, sys, hashlib

def time(fn):
    t=perf_counter_ns(); r=fn(); return r,(perf_counter_ns()-t)/1e6

def sample(path,name,n,rng):
    with zipfile.ZipFile(path) as z:
        candidates=[]
        for line in z.read(name).decode().splitlines():
            try: p=parse(line.strip().split()[0])
            except (IndexError,ValueError): continue
            candidates.append(p)
    return rng.sample(candidates,min(n,len(candidates))),len(candidates)

def run(path,out):
    rng=random.Random(20261204)
    _,pre=time(templates)
    report={'precompute_ms':pre,'dataset_sha256':hashlib.sha256(open(path,'rb').read()).hexdigest(),'seed':20261204,'groups':{}}
    for group,n,path_in in [('17_pistas',256,'data/puzzles2_17_clue'),('extremos',32,'data/puzzles6_forum_hardest_1106')]:
        puzzles,population=sample(path,path_in,n,rng)
        rows=[]
        for k,p in enumerate(puzzles):
            (sr,ss),single_ms=time(lambda:baseline(p,branch=False))
            a,ms_a=time(lambda:decant(p,0))
            b,ms_b=time(lambda:decant(p,256))
            (sol,stat),ms_search=time(lambda:baseline(p,limit=1))
            (all_s,all_stat),ms_unique=time(lambda:baseline(p,limit=2))
            assert len(sol)==1 and len(all_s)==1 and verify(p,sol[0])
            assert all(not x['board'] or x['board']==sol[0] for x in (a,b))
            assert not sr or sr[0]==sol[0]
            t=perf_counter_ns()
            for _ in range(50): assert verify(p,sol[0])
            ms_verify=(perf_counter_ns()-t)/1e6/50
            rows.append({'puzzle':''.join(map(str,p)), 'solution':''.join(map(str,sol[0])),'clues':sum(bool(x) for x in p),
                'singles':bool(sr),'singles_ms':single_ms,'decant':a['status'],'decant_ms':ms_a,
                'pairs':b['status'],'pairs_ms':ms_b,'initial_patterns':a['initial'],
                'remaining_patterns':a['remaining'],'remaining_with_pairs':b['remaining'],'rounds':a['rounds'],
                'paired_checks':b['pair_checks'],'trace':a['trace'],'paired_trace':b['trace'],
                'branch_attempts':stat['branches'],'branch_ms':ms_search,'unique_ms':ms_unique,'verify_ms':ms_verify})
            if (k+1)%32==0: print(group,k+1,'done',flush=True)
        def med(key):return statistics.median(x[key] for x in rows)
        report['groups'][group]={'sample_size':len(rows),'population_in_download':population,'source_path':path_in,
            'singles_solved':sum(x['singles'] for x in rows),'decant_solved':sum(x['decant']=='solved' for x in rows),
            'pairs_solved':sum(x['pairs']=='solved' for x in rows),'reference_solved':len(rows),
            'median_ms':{k:med(k) for k in ['singles_ms','decant_ms','pairs_ms','branch_ms','unique_ms','verify_ms']},
            'median_initial_patterns':med('initial_patterns'),'median_remaining_patterns':med('remaining_patterns'),
            'median_remaining_with_pairs':med('remaining_with_pairs'),'median_branches':med('branch_attempts'),
            'max_branches':max(x['branch_attempts'] for x in rows),'rows':rows}
        with open(out,'w') as f: json.dump(report,f,indent=2)
        print(group,{k:v for k,v in report['groups'][group].items() if k!='rows'},flush=True)
    return report
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
