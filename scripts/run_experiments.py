import csv, json
from pathlib import Path
from src.workloads import generate
from src.simulator import simulate, POLICIES
ROOT = Path(__file__).resolve().parents[1]

def write_csv(path, rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)

def main():
    cfg=json.loads((ROOT/'configs/experiment.json').read_text())
    default=cfg['defaults']
    configs=[('default','default',default)]
    for factor, values in cfg['sweeps'].items():
        for value in values:
            if value != default[factor]:
                configs.append((factor,str(value),dict(default,**{factor:value})))
    runs=[]; epochs=[]; hists=[]
    for workload in cfg['workloads']:
        for seed in cfg['seeds']:
            trace=list(generate(cfg,workload,seed))
            write_csv(ROOT/f'data/traces/{workload}_{seed}.csv',[{'index':i,'page':p} for i,p in enumerate(trace)])
            for factor, value, c in configs:
                for policy in POLICIES:
                    r,e,h=simulate(trace,c,policy,cfg['pages'])
                    key=dict(workload=workload,seed=seed,factor=factor,value=value,policy=policy)
                    runs.append(dict(**key,**c,**r))
                    if factor=='default':
                        epochs.extend(dict(**key,**x) for x in e)
                    hists.extend(dict(**key,latency_ns=k,count=v) for k,v in h)
    write_csv(ROOT/'results/raw_runs.csv',runs)
    write_csv(ROOT/'results/default_epochs.csv',epochs)
    write_csv(ROOT/'results/latency_histograms.csv',hists)
    print(f'{len(runs)} actual simulator runs; {len(hists)} histogram rows')
if __name__=='__main__': main()
