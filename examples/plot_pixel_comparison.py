"""Generate an actual measured-source comparison, not an artist's image."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Rectangle

ROOT=Path(__file__).resolve().parents[1]
data=json.loads((ROOT/'results/pixel_replay.json').read_text())
bg='#18171b'; line='#777283'; ink='#efedee'; muted='#b6b0bc'; amber='#ffb064'
normal=LinearSegmentedColormap.from_list('brightness',['#1e2029','#fff1bb'])
diff=LinearSegmentedColormap.from_list('loss',['#8880ff','#23222b','#ffac60'])
normal.set_bad('#34333b');diff.set_bad('#34333b')
fig,axs=plt.subplots(2,4,figsize=(14,8.8),facecolor=bg)
fig.subplots_adjust(left=.11,right=.96,top=.76,bottom=.20,hspace=.65,wspace=.28)
fig.text(.05,.955,'TRANSIT LAB  /  SOURCE VERIFICATION',color=amber,fontsize=13,weight='bold')
fig.text(.05,.904,'Where did the light disappear?',color=ink,fontsize=29,weight='bold')
fig.text(.05,.859,'Real Kepler Quarter 15 pixel stacks • matched dips • no generated telescope imagery',color=muted,fontsize=14)
keys=['before','during','after','difference']
heads=['1   BEFORE','2   DURING','3   AFTER','4   MISSING LIGHT']
for i,(k,name) in enumerate([('7120108','Kepler-1825 b  •  confirmed planet reference'),('3124598','KIC 3124598  •  catalog contamination')]):
 r=data[k]['quarters']['15']
 a=[np.array(r[x],float) for x in keys[:3]]
 vmin=min(np.nanmin(x) for x in a);vmax=max(np.nanmax(x) for x in a)
 dmax=np.nanmax(np.abs(np.array(r['difference'],float)))
 ytop=.805 if i==0 else .462
 fig.text(.05,ytop,f'{name}  |  {r["events"]} matched dips  |  Peak-to-target: {r["peak"]["distance_pixels"]:.2f} px',color=ink,fontsize=13,weight='bold')
 for j,(key,ax) in enumerate(zip(keys,axs[i])):
  v=np.array(r[key],float)
  ax.set_facecolor(bg);ax.imshow(v,origin='lower',interpolation='nearest',cmap=diff if key=='difference' else normal,
                               norm=Normalize(-dmax,dmax) if key=='difference' else Normalize(vmin,vmax))
  for y,x in np.argwhere(r['aperture']):
   ax.add_patch(Rectangle((x-.5,y-.5),1,1,edgecolor=line,facecolor='none',linewidth=.6))
  ax.scatter([r['target']['x']],[r['target']['y']],marker='+',s=200,c='white',linewidths=2.0,zorder=4)
  ax.scatter([r['target']['x']],[r['target']['y']],marker='o',s=150,facecolors='none',edgecolors='white',linewidths=1.5,zorder=4)
  if key=='difference':
   z=r['peak'];ax.add_patch(Rectangle((z['x']-.46,z['y']-.46),.92,.92,facecolor='none',edgecolor="white",linewidth=2,linestyle='--'))
   ax.set_title(f'{heads[j]}\nPeak loss {z["loss"]:.2f} e⁻/s',color=amber,fontsize=10,pad=6,weight='bold')
  else:ax.set_title(heads[j],color=ink,fontsize=10,pad=8,weight='bold')
  ax.set_xticks([]);ax.set_yticks([])
  for sp in ax.spines.values():sp.set_color('#44434b')
fig.text(.05,.132,'⊕  Catalog target    ▧  Dashed loss pixel    •  Orange = missing light; violet = apparent gain.',color=ink,fontsize=13)
fig.text(.05,.093,'Compare the last column: the confirmed reference peaks near the target; the contamination example peaks away from it.',color=muted,fontsize=12)
fig.text(.05,.060,'The difference maps use independent symmetric color scales. Offset is a coarse pixel measurement, not a calibrated source location.',color=muted,fontsize=10)
fig.text(.05,.032,'MAST target-pixel FITS • gzip CRC checked, archive header CHECKSUM warnings present • exploratory comparison, not independent validation.',color=muted,fontsize=9)
fig.savefig(ROOT/'examples/Transit-Lab-Pixel-Comparison.png',dpi=145,facecolor=bg)
