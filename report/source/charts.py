import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd, sys
out=sys.argv[1]
plt.rcParams.update({"font.family":"Segoe UI","font.size":10,"axes.spines.top":False,"axes.spines.right":False,
  "axes.edgecolor":"#9AA5B1","axes.labelcolor":"#334155","xtick.color":"#475569","ytick.color":"#475569"})
COL={"Benign":"#2EB67D","DoS/DDoS":"#E4572E","Recon":"#2F80ED","BruteForce":"#F3A712","WebAttack":"#7B61FF","Botnet":"#334155"}
# 1 class imbalance (300k stratified sample — verified run)
cls=pd.Series({"Benign":249330,"DoS/DDoS":38295,"Recon":10793,"BruteForce":1088,"WebAttack":255,"Botnet":236})
fig,ax=plt.subplots(figsize=(6.4,2.9),dpi=220)
y=np.arange(len(cls))[::-1]
ax.barh(y,cls.values,color=[COL[k] for k in cls.index],height=0.62)
ax.set_xscale("log"); ax.set_yticks(y); ax.set_yticklabels(cls.index,fontsize=10,fontweight="semibold")
for yi,(k,v) in zip(y,cls.items()):
    ax.text(v*1.15,yi,f"{v:,}  ·  {v/cls.sum()*100:.2f}%",va="center",fontsize=9,color="#1E293B")
ax.set_xlim(100,4e6); ax.set_xlabel("Number of flows (log scale)")
ax.grid(axis="x",color="#E2E8F0",lw=.6); ax.set_axisbelow(True)
ax.spines["left"].set_visible(False); ax.tick_params(axis="y",length=0)
plt.tight_layout(); plt.savefig(f"{out}/class_imbalance.png",transparent=True); plt.close()
# 2 behavioural heatmap (normalised group means — values from notebook §8)
fm=pd.DataFrame({
 "Flow duration":[50831140.02,12163722.6,7690582.08,6266415.88,1457426.17,146488.4],
 "Fwd packets":[5.69,11.14,11.1,9.23,8.37,1.03],
 "Bwd packets":[4.54,12.7,16.85,4.37,8.49,1.01],
 "Bytes / s":[71328.33,1611921.39,15196.72,114.03,204885.58,244802.8],
 "Packets / s":[831.03,53109.48,4391.55,1933.83,30460.07,69625.91],
 "Mean pkt length":[735.4,116.09,35.19,17.41,51.72,3.54],
 "SYN flags":[0.006,0.056,0.224,0.0,0.017,0.0],
 "ACK flags":[0.547,0.29,0.252,0.055,0.369,0.001]},
 index=["DoS/DDoS","Benign","BruteForce","WebAttack","Botnet","Recon"])
n=(fm-fm.min())/(fm.max()-fm.min())
from matplotlib.colors import LinearSegmentedColormap
cm=LinearSegmentedColormap.from_list("x",["#F8FAFC","#9ED9D6","#00A6A6","#0B3B5C"])
fig,ax=plt.subplots(figsize=(6.6,2.8),dpi=220)
im=ax.imshow(n.values,cmap=cm,aspect="auto")
ax.set_xticks(range(n.shape[1])); ax.set_xticklabels(n.columns,rotation=25,ha="right",fontsize=8.5)
ax.set_yticks(range(n.shape[0])); ax.set_yticklabels(n.index,fontsize=9,fontweight="semibold")
for i in range(n.shape[0]):
    for j in range(n.shape[1]):
        v=n.values[i,j]; ax.text(j,i,f"{v:.2f}",ha="center",va="center",fontsize=7.5,color="white" if v>.55 else "#1E293B")
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
cb=plt.colorbar(im,ax=ax,fraction=.03,pad=.02); cb.outline.set_visible(False); cb.ax.tick_params(labelsize=7)
cb.set_label("min–max normalised mean",fontsize=7.5)
plt.tight_layout(); plt.savefig(f"{out}/signature_heatmap.png",transparent=True); plt.close()
# 3 feature importance (RF, verified run)
imp=pd.Series({"average_packet_size":0.0655,"bwd_packet_length_std":0.0639,"bwd_packet_length_mean":0.0529,
 "destination_port":0.0495,"packet_length_variance":0.0476,"avg_bwd_segment_size":0.0458,"max_packet_length":0.0446,
 "packet_length_mean":0.0441,"total_length_of_bwd_packets":0.0419,"bwd_packet_length_max":0.0386})[::-1]
fam=lambda f:"#E4572E" if f=="destination_port" else ("#00A6A6" if "bwd" in f else "#0B3B5C")
fig,ax=plt.subplots(figsize=(4.2,3.1),dpi=220)
ax.barh(range(len(imp)),imp.values,color=[fam(f) for f in imp.index],height=.62)
ax.set_yticks(range(len(imp))); ax.set_yticklabels(imp.index,fontsize=8)
for i,v in enumerate(imp.values): ax.text(v+.001,i,f"{v:.3f}",va="center",fontsize=7.5)
ax.set_xlim(0,.078); ax.set_xlabel("Gini importance",fontsize=8.5); ax.tick_params(axis="y",length=0)
ax.spines["left"].set_visible(False); ax.grid(axis="x",color="#E2E8F0",lw=.6); ax.set_axisbelow(True)
plt.tight_layout(); plt.savefig(f"{out}/feature_importance.png",transparent=True); plt.close()
print("ok")
