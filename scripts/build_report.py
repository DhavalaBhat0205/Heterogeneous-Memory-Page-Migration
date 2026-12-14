from pathlib import Path
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
R=Path(__file__).resolve().parents[1]; P=R/'results/plots'; D=R/'docs'
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyX',fontName='Times-Roman',fontSize=10.5,leading=13,spaceAfter=6))
styles.add(ParagraphStyle(name='TitleX',fontName='Times-Bold',fontSize=21,leading=25,alignment=TA_CENTER,spaceAfter=12))
styles.add(ParagraphStyle(name='MetaX',fontName='Times-Roman',fontSize=11,leading=14,alignment=TA_CENTER,spaceAfter=14))
styles.add(ParagraphStyle(name='HeadX',fontName='Times-Bold',fontSize=15,leading=18,spaceBefore=9,spaceAfter=6,textColor=colors.HexColor('#183b50')))
styles.add(ParagraphStyle(name='CaptionX',fontName='Times-Italic',fontSize=10,leading=12,spaceAfter=8,alignment=TA_CENTER))
S=[]
def p(t): S.append(Paragraph(t,styles['BodyX']))
def h(t): S.append(Paragraph(t,styles['HeadX']))
def fig(name,caption,w=5.7):
    from PIL import Image as PILImage; path=P/f'{name}.png'; iw,ih=PILImage.open(path).size; im=Image(str(path),width=w*inch,height=w*inch*ih/iw); S.append(im); S.append(Paragraph(caption,styles['CaptionX']))
def table(rows,widths):
    t=Table(rows,colWidths=[x*inch for x in widths],repeatRows=1); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#183b50')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTNAME',(0,1),(-1,-1),'Helvetica'),('FONTSIZE',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),4),('ALIGN',(1,1),(-1,-1),'RIGHT'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#edf3f5')]),('LINEBELOW',(0,-1),(-1,-1),.5,colors.HexColor('#a4b8c3'))])); S.append(t); S.append(Spacer(1,8))
def new(): S.append(PageBreak())
def footer(c,d):
    c.setStrokeColor(colors.HexColor('#a4b8c3')); c.line(54,44,558,44); c.setFont('Helvetica',9); c.setFillColor(colors.HexColor('#536571')); c.drawString(54,30,'ECSE 6320 | Track B: Page Migration'); c.drawRightString(558,30,str(d.page))
S.append(Paragraph('Cost-Aware Page Migration in DRAM–CXL Heterogeneous Memory Systems',styles['TitleX']))
S.append(Paragraph('Dhavala Bhat | ECSE 6320 Advanced Computer Systems<br/>Track B, Topic 3 | December 11, 2026',styles['MetaX']))
h('Abstract')
p('This project evaluates the trade-off between demand access latency and the cost of moving pages in a two-tier memory system. A Python trace-driven model compares static placement, an epoch-based access-count policy and a cost-aware policy that uses a migration benefit threshold and cooldown. Across 351 runs using three synthetic workload classes, three seeds and thirteen configurations, the adaptive policy reduces default modeled memory time by 58.5% for stable locality and 54.7% for longer phases relative to static placement. It increases time by 14.8% for rapid phase changes. The experiments identify the limitations of predicting future hotness from recent counts and demonstrate that migration costs and locality duration matter. Results are simulated, not measurements on real CXL devices.')
h('I. Introduction and research question')
p('A heterogeneous memory system can combine a small, fast local DRAM tier with a larger, slower CXL-attached memory tier. Page promotion can reduce access latency, but copying entire pages and evicting existing pages impose overhead. A page that is hot now may become cold before its migration pays back. The question is whether a simple cost-aware admission policy can reduce unnecessary migration without losing the benefit of locality, and under which conditions migration hurts.')
h('II. Related work and scope')
p('TPP [1] investigates operating-system-level placement of pages in CXL-enabled tiered memory, using hotness information to improve placement. Nomad [2] instead investigates non-exclusive tiering, including retaining page copies to address thrashing. Both motivate examining the relationship between access locality, migration overhead and placement changes. The present work is not an implementation of either system. Its narrower contribution is a controlled, reproducible comparison of an exclusive migration heuristic against static and access-count baselines with transparent time accounting.')
p('The scope is a serial memory-service model, not a cycle-accurate CPU, OS or CXL controller. The latency and bandwidth values are illustrative assumptions, not calibrated device specifications.')
new(); h('III. System model and policy design')
p('The simulator models 256 logical pages. The local tier initially contains the lowest-numbered pages; the remote tier holds all remaining pages. A demand access is served from its current tier. The local capacity is fixed and all pages are exclusively resident in exactly one tier. Promotion of a remote page requires demotion of a local page, so a swap copies two pages. The selected hot sets initially reside in remote memory for all tested capacities.')
table([['Parameter','Default'],['Local / remote demand latency','100 / 300 ns'],['Local capacity','32 of 256 pages (12.5%)'],['Page size','4096 bytes'],['Migration bandwidth','8 GB/s (decimal)'],['Fixed cost per transferred page','200 ns'],['Epoch / benefit horizon','512 accesses / 2 epochs'],['Margin / minimum gap / cooldown','1.25 / 4 counts / 2 epochs']], [3.5,3.5])
p('<b>Timing.</b> Let L and R denote local and remote accesses; N = L + R. If S is the number of swaps, P is page size in bytes, B is bandwidth in bytes/ns and F is fixed overhead per page, the cost of one swap is C = 2(F + P/B). At default settings C = 1424 ns. Modeled total time T = 100L + 300R + SC at default latencies. The general formula uses configured latencies. A batch of swaps blocks the final demand of its epoch; there is no migration after the final reference.')
p('<b>Static:</b> placement never changes. <b>Count:</b> after each epoch, rank remote pages by decreasing access counts and local pages by increasing counts; pair them and swap only when the incoming count exceeds the victim count. <b>Adaptive:</b> use the same ordering but exclude recently moved pages and require both a minimum count gap and estimated benefit exceeding the migration cost with a safety margin.')
p('For gap g = count(incoming) - count(victim), expected savings are H g (remote latency - local latency), where H = 2 epochs. A swap is accepted only if g is at least 4 and estimated savings are at least 1.25C. At default values this requires g of at least 5. A moved page must wait two epoch indices before it is eligible again. The prediction assumes the observed difference persists; no future accesses are consulted.')
h('IV. Correctness and evaluation methodology')
p('Eight automated unit tests cover static accounting, full-page copy cost, latency histogram conservation, rejection of expensive migration, cooldown, full local capacity, no final migration, cheap adaptive migration and ties (some checks share a test). Each simulation checks local capacity and verifies total demand plus migration time. A hand-check example uses eight references to one remote page: 4 x 300 + 30 + 4 x 100 = 1630 ns. The test confirms four local hits, one swap and two page transfers.')
new(); h('V. Workload and experimental setup')
p('Each trace contains 32,768 page references, generated using a seeded pseudorandom generator. With probability 0.9, a reference selects uniformly from 24 hot pages; otherwise it selects uniformly among the remaining pages. Stable locality uses one fixed hot set. Phase locality rotates among four disjoint sets every 8192 references; rapid locality rotates every 512 references, matching the observation epoch. Seeds 11, 29 and 47 are shared across policies and configurations. These synthetic traces deliberately isolate locality duration rather than represent real applications.')
p('Thirteen configurations consist of the default and three nondefault values for each of local capacity, remote latency, migration bandwidth and page size. This yields 3 workloads x 3 seeds x 3 policies x 13 configurations = 351 runs. Each result is retained with its parameters. Plots show means and sample standard deviations across three seeds. No confidence interval or statistical significance is claimed.')
h('VI. Default results')
fig('time','Fig. 1. Mean modeled memory time; lower is better.',4.7)
d=pd.read_csv(R/'results/raw_runs.csv'); q=d[d.factor=='default'].groupby(['workload','policy']).mean(numeric_only=True)
rows=[['Workload','Policy','Time (ms)','Local (%)','Throughput (M/s)','Swaps']]
for w in ['stable','phase','rapid']:
    for pol in ['static','count','adaptive']:
        a=q.loc[w,pol]; rows.append([w,pol,f'{a.total_ns/1e6:.3f}',f'{100*a.local_fraction:.1f}',f'{a.throughput_Maccess_s:.2f}',f'{a.swaps:.1f}'])
table(rows,[.9,1.0,.9,.9,1.55,.8])
p('The adaptive policy reduces stable and phase time by 58.5% and 54.7% relative to static, respectively. It also reduces modeled time by 13.1% and 11.8% relative to count. Rapid phases reverse the result: adaptive is 14.8% slower than static, and count is 24.1% slower. Static is deliberately not an oracle; an informed initial placement would narrow the observed gains.')
new(); h('VII. Migration traffic, locality and latency')
fig('traffic','Fig. 2. Mean page-copy traffic; swaps include both directions.',4.8)
p('For stable locality, adaptive makes 24 swaps on average versus 451 for count, reducing page-copy traffic by 94.7%. For longer phases, it makes 96 versus 514.7 swaps, a reduction of 81.3%. Both policies reach nearly the same local fraction (88.9% stable; 84.8% phase). The count policy keeps replacing low-frequency pages after the main hot set is resident; the threshold rejects much of that activity.')
fig('phase_recovery','Fig. 3. Epoch-local hit rate (mean); dotted lines mark phase transitions.',5.8)
p('The phase plot shows a fall in local accesses when the hot set changes, followed by recovery. In rapid locality, the count window describes the set that is about to become cold, so moving pages can spend bandwidth without improving the next epoch. The adaptive heuristic is cost-aware, not phase-aware; it still suffers from this prediction error.')
p('At the default, p95 and p99 are 300 ns for all policies and workloads. Batches affect fewer than 1% of demands by construction. Maximum demand latency exposes stalls hidden by these percentiles: approximately 34.5 microseconds for adaptive versus 300 ns for static. This tail model is intentionally simplified; the results do not predict real queueing or application tail latency.')
new(); h('VIII. Sensitivity analysis: capacity and latency')
fig('sweep_capacity','Fig. 4. Local capacity sweep (16, 32, 64 and 128 pages).',6.75)
p('At 16 local pages, the tier cannot contain all 24 hot pages. The adaptive stable time rises to about 0.632 times static, compared with 0.415 at 32 pages. At 128 pages all four 24-page hot sets can fit, so rapid adaptive performance improves to about 0.437 times static. Capacity and locality interact: frequent phase changes are much less harmful once previous hot sets can remain local. The count policy can still create unnecessary swaps.')
fig('sweep_remote_ns','Fig. 5. Remote demand latency sweep (150, 200, 300 and 500 ns).',6.75)
p('When remote access is only 50 ns slower than local, stable adaptive time is about 0.716 times static. At 500 ns remote latency it falls to 0.294. The bigger latency gap creates more savings for each successful promotion. Rapid adaptive remains worse than static throughout these latency settings because the future hot set is not accurately predicted. These ratios compare policies under the same configuration; absolute times also change.')
new(); h('IX. Sensitivity analysis: bandwidth and page size')
fig('sweep_bandwidth_GBs','Fig. 6. Migration bandwidth sweep (1, 2, 8 and 32 GB/s).',6.75)
p('At 1 GB/s the adaptive threshold becomes more conservative. Stable adaptive time is 0.600 times static; count is 0.809. Interestingly rapid adaptive is about 0.914 times static at 1 GB/s, versus 1.148 at 8 GB/s. Higher cost suppresses many swaps, letting some pages survive until the hot set returns. This is a heuristic-dependent outcome, not evidence that slower hardware is generally preferable.')
fig('sweep_page_bytes','Fig. 7. Page size sweep (4 KiB, 16 KiB, 64 KiB and 2 MiB); log time axis.',6.75)
p('At 64 KiB, count migration makes stable execution about 1.188 times static, while adaptive rejects all swaps and matches static. At 2 MiB, the count policy becomes extremely costly (24.7 times static for stable locality). Adaptive again avoids swaps. Holding logical page IDs and local page count constant isolates copy cost, but changes byte capacity and does not model huge-page translation or changes in spatial locality.')
new(); h('X. Limitations and future directions')
p('The model assumes serial demand and fully blocking migration, fixed per-tier latency, perfect access counts, exclusive page placement and no compute time. Real devices may overlap migration with requests, have variable queueing delay, different transfer directions and NUMA effects. Sampling overhead, dirty-page writebacks, cache effects, TLB shootdowns and OS scheduling are absent. The workload generator creates intentionally clean patterns, with hot pages initially remote, so gains cannot be generalized to production programs. The three seeds only measure variation within this generator.')
p('Future work could evaluate randomized or hot-aware initial placement, calibrated CXL latencies, real application traces, a bandwidth budget per epoch, asynchronous migration, and a phase-aware policy. An offline oracle would help quantify the cost of incorrect hotness predictions. A more realistic page-size study would hold application byte footprint and local byte capacity constant. None of these extensions is claimed as implemented.')
h('XI. Reproducibility and AI-use transparency')
p('The repository includes Python source, experiment JSON, deterministic raw traces, per-run data, exact latency histograms, default epoch data, seed summaries, nine plots, unit tests and a README. Run python run_all.py from the root after installing requirements.txt. The report and presentation describe the supplied configuration and should be updated if it changes. ChatGPT assisted in model design, code, tests, experiment execution, plots, references and document drafts. Automated testing was performed in its environment; independent student review is not yet documented. The AI-use note identifies verification steps to complete before submission.')
h('XII. Conclusion')
p('Page migration is beneficial when hot pages remain useful long enough to repay full-page copying. In this serial model a cost threshold and cooldown preserve most of the locality benefits while reducing unnecessary traffic. Rapid phase changes and high copying costs reveal important failure regimes. The project demonstrates that higher local hit rate alone is insufficient: a useful migration decision also needs to consider movement cost and the expected persistence of locality.')
h('References')
p('[1] H. Al Maruf et al., “TPP: Transparent Page Placement for CXL-Enabled Tiered-Memory,” ASPLOS, 2023, pp. 742–755. https://arxiv.org/abs/2206.02878')
p('[2] L. Xiang et al., “Nomad: Non-Exclusive Memory Tiering via Transactional Page Migration,” OSDI, 2024, pp. 19–35. https://www.usenix.org/conference/osdi24/presentation/xiang')
SimpleDocTemplate(str(D/'Generated_Report_Draft.pdf'),pagesize=letter,rightMargin=54,leftMargin=54,topMargin=48,bottomMargin=55,title='Cost-Aware Page Migration in DRAM-CXL Heterogeneous Memory Systems',author='Dhavala Bhat').build(S,onFirstPage=footer,onLaterPages=footer)
# Proposal PDF from the Markdown text, with matching typography.
S=[]
for line in (D/'Proposal.md').read_text().splitlines():
    if line.startswith('# '): S.append(Paragraph(line[2:],styles['TitleX']))
    elif line.startswith('## '): h(line[3:])
    elif line.startswith('**'): S.append(Paragraph(line.strip('*'),styles['MetaX']))
    elif line.strip(): p(line)
SimpleDocTemplate(str(D/'Project_Proposal.pdf'),pagesize=letter,rightMargin=54,leftMargin=54,topMargin=48,bottomMargin=55,title='Project proposal',author='Dhavala Bhat').build(S,onFirstPage=footer,onLaterPages=footer)
