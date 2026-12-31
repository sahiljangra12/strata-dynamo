import csv,pathlib,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R=pathlib.Path(__file__).resolve().parents[2]; r=[x for x in csv.DictReader((R/"public/data/research/SD-004-ranks.csv").open())]
s=[x for x in r if int(x["rank_every_pixel"])<=10 or int(x["rank_resident_weighted"])<=10]
plt.rcParams.update({"font.family":"serif","font.size":9}); f,a=plt.subplots(figsize=(5.2,3.9)); IN,OUT,ST="#b5402a","#2a6f9e","#9aa0a6"
for x in s:
    p,q=int(x["rank_every_pixel"]),int(x["rank_resident_weighted"]); c=IN if p>10 else OUT if q>10 else ST; a.plot([0,1],[p,q],color=c,lw=2 if c!=ST else 1.1,marker="o",ms=4,zorder=3 if c!=ST else 2)
    a.text(1.04,q,f"{x['tract']}  {x['community_area']}",va="center",color=c if c!=ST else "#444",fontsize=7.6); a.text(-.04,p,x["tract"],va="center",ha="right",color=c if c!=ST else "#444",fontsize=7.6)
a.axhline(10.5,xmax=.97,color="#555",lw=.7,ls=(0,(4,3))); a.text(1.75,10.7,"top ten above this line",ha="center",va="top",fontsize=7.5,color="#555"); a.set_ylim(26,0); a.set_xlim(-.25,2.05); a.set_xticks([0,1],["Every pixel","Residents"]); a.set_yticks([1,5,10,15,20,25]); a.set_ylabel("Rank (1 = hottest)")
for k in("top","right","bottom"): a.spines[k].set_visible(False)
a.tick_params(axis="x",length=0); f.tight_layout(); f.savefig(R/"research/paper/ranks.pdf")
