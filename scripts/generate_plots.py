import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results'; P=R/'plots'; P.mkdir(exist_ok=True)
ORDER=['stable','phase','rapid']; POL=['static','count','adaptive']; COLORS=['#778493','#cf792b','#167f88']

def main():
    d=pd.read_csv(R/'raw_runs.csv'); metrics=['total_ns','throughput_Maccess_s','local_fraction','remote_fraction','swaps','page_moves','migration_bytes','migration_stall_ns','mean_ns','p95_ns','p99_ns','max_ns','stall_fraction']
    g=d.groupby(['workload','factor','value','policy'])[metrics].agg(['mean','std']); g.columns=['_'.join(x) for x in g.columns]; g.reset_index().to_csv(R/'summary.csv',index=False)
    default=d[d.factor=='default'].copy(); default['time_ms']=default.total_ns/1e6; default['local_pct']=default.local_fraction*100; default['traffic_MiB']=default.migration_bytes/2**20; default['max_us']=default.max_ns/1000
    for metric, ylabel, filename in [('time_ms','Modeled memory time (ms)','time'),('local_pct','Local accesses (%)','local_hits'),('traffic_MiB','Page-copy traffic (MiB)','traffic'),('max_us','Maximum demand latency (µs)','tail')]:
        means=default.groupby(['workload','policy'])[metric].mean().unstack().reindex(index=ORDER,columns=POL)
        std=default.groupby(['workload','policy'])[metric].std().unstack().reindex(index=ORDER,columns=POL)
        ax=means.plot.bar(yerr=std, color=COLORS, figsize=(7,4),rot=0,capsize=3); ax.set_ylabel(ylabel); ax.set_xlabel('Synthetic workload'); ax.legend(title=None); ax.grid(axis='y',alpha=.2); ax.set_axisbelow(True); plt.tight_layout(); plt.savefig(P/f'{filename}.png',dpi=180); plt.close()
    for factor, xlabel, scale in [('capacity','Local capacity (pages)','linear'),('remote_ns','Remote access latency (ns)','linear'),('bandwidth_GBs','Migration bandwidth (GB/s)','log'),('page_bytes','Page size (bytes)','log')]:
        sub=d[d.factor.isin(['default',factor])].copy(); sub['x']=sub[factor]
        paired=sub.pivot(index=['workload','seed','x'],columns='policy',values='total_ns'); ratio=paired.div(paired.static,axis=0).reset_index()
        fig,axes=plt.subplots(1,3,figsize=(10,3.4),sharey=True)
        for ax,w in zip(axes,ORDER):
            q=ratio[ratio.workload==w].groupby('x')
            for pol,col in zip(POL,COLORS):
                ax.errorbar(q[pol].mean().index,q[pol].mean(),yerr=q[pol].std(),marker='o',label=pol,color=col,capsize=2)
            ax.set_xscale(scale); ax.set_title(w.capitalize()); ax.set_xlabel(xlabel); ax.grid(alpha=.2)
            if factor=='page_bytes': ax.set_yscale('log')
        axes[0].set_ylabel('Time / static (lower is better)'); axes[0].legend(fontsize=8); fig.tight_layout(); fig.savefig(P/f'sweep_{factor}.png',dpi=180); plt.close(fig)
    e=pd.read_csv(R/'default_epochs.csv'); e=e[e.workload=='phase'].copy(); e['hit_pct']=100*e.local_hits/e.accesses
    fig,ax=plt.subplots(figsize=(8,3.7));
    for p,col in zip(POL,COLORS):
        q=e[e.policy==p].groupby('epoch').hit_pct.mean(); ax.plot(q.index,q,label=p,color=col)
    for x in [16,32,48]: ax.axvline(x-.5,color='gray',linestyle=':',alpha=.7)
    ax.set(xlabel='Epoch (512 accesses)',ylabel='Local accesses (%)',title='Phase changes and recovery'); ax.legend(); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig(P/'phase_recovery.png',dpi=180); plt.close(fig)
if __name__=='__main__': main()
