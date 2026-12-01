# 1:1 drilling template. Needs hitch_world.stl (hitch as printed before 2026-12-01, world coords) and rear_tray_world.stl (rear_tray() placed) in the cwd.
import trimesh, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle
IN=25.4; PW,PH=11,8.5
def page(x0,y0,title):
    fig=plt.figure(figsize=(PW,PH))
    l,b,w,h=0.5/PW,0.5/PH,(PW-1)/PW,(PH-1.7)/PH
    ax=fig.add_axes([l,b,w,h]); ax.set_xlim(x0,x0+w*PW*IN); ax.set_ylim(y0,y0+h*PH*IN)
    ax.set_aspect("equal"); ax.axis("off")
    fig.text(0.5,0.955,title,ha="center",fontsize=15,weight="bold")
    fig.text(0.5,0.915,"PRINT AT 100% / ACTUAL SIZE (turn off 'Fit to page'). Check the 100 mm bar with a ruler before drilling.",ha="center",fontsize=10.5,color="#c03010")
    return fig,ax
def outline(ax,mesh,z,**kw):
    s=mesh.section(plane_origin=[0,0,z],plane_normal=[0,0,1]); p,_=s.to_2D(to_2D=np.eye(4))
    for poly in p.polygons_full:
        for ring in [poly.exterior,*poly.interiors]:
            x,y=ring.xy; ax.plot(x,y,**kw)
def bar(ax,x,y):
    ax.plot([x,x+100],[y,y],"k",lw=2)
    for t in range(0,101,10): ax.plot([x+t,x+t],[y,y+(4 if t%50==0 else 2)],"k",lw=1)
    ax.text(x+50,y-5,"this bar must measure 100 mm",ha="center",va="top",fontsize=9)
def mark(ax,x,y,d,col,txt,dx,dy):
    ax.add_patch(Circle((x,y),d/2,fill=False,ec=col,lw=1.6))
    ax.plot([x-d/2-3,x+d/2+3],[y,y],color=col,lw=0.7); ax.plot([x,x],[y-d/2-3,y+d/2+3],color=col,lw=0.7)
    if txt: ax.annotate(txt,(x,y),xytext=(x+dx,y+dy),fontsize=8.5,ha="center",color=col,
        arrowprops=dict(arrowstyle="-",color=col,lw=0.7),bbox=dict(fc="white",ec=col,lw=0.8))
pdf=PdfPages("/home/user/tank/CAD/DeckMount/drawings/hitch_drill_template.pdf")
# ---- page 1: hitch, seen from above
H=trimesh.load("hitch_world.stl")
fig,ax=page(95,-25,"Template 1 of 2: hitch, seen from above (nut pockets)")
outline(ax,H,-4.5,color="#999",lw=0.8)
outline(ax,H,1.0,color="k",lw=1.4)
for x in (172,212): mark(ax,x,76.5,3.4,"#1060c0","",0,0)
ax.annotate("existing M3 holes in the beam:\npush a 3 mm drill bit or screw through\nthese to line the paper up",(212,76.5),xytext=(300,135),fontsize=8.5,ha="center",color="#1060c0",arrowprops=dict(arrowstyle="-",color="#1060c0",lw=0.7))
ax.annotate("",(172,76.5),(282,136),arrowprops=dict(arrowstyle="-",color="#1060c0",lw=0.7))
P=[("A",170.0,58.7,"8 deep",-30,-35),("B",195.3,77.8,"8 deep",-10,45),("C",222.0,63.8,"8 deep",10,-45),("D",233.4,77.8,"4 deep\n(head top, lower)",75,22)]
for n,x,y,dep,dx,dy in P: mark(ax,x,y,10,"#d02000",f"{n}: 10 mm pocket, {dep}",dx,dy)
for y in (32,103): mark(ax,138.5,y,2.2,"#d02000","",0,0)
ax.annotate("E, F: 2.2 mm pilot, 12 deep, on the flange\n(11.5 mm nearer the beam end than the old holes)\nM2.5 x 20 threads straight into the plastic",(138.5,103),xytext=(120,140),fontsize=8.5,ha="center",color="#d02000",arrowprops=dict(arrowstyle="-",color="#d02000",lw=0.7),bbox=dict(fc="white",ec="#d02000",lw=0.8))
ax.annotate("",(138.5,32),(112,128),arrowprops=dict(arrowstyle="-",color="#d02000",lw=0.7))
ax.text(152.5,-3,"beam end (at the plate edge)",fontsize=8,ha="center"); ax.plot([152.5,152.5],[0,40],"k:",lw=0.8)
ax.text(100,-12,"Black = top of the beam. Grey = flange and servo head (lower).\nCut out along the black outline if it helps, lay it on the beam, line up the 2 blue holes, then centre-punch the red crosses.",fontsize=8.5,va="top")
bar(ax,240,-8)
pdf.savefig(fig); plt.close(fig)
# ---- page 2: rear tray, seen from above, as fitted
T=trimesh.load("rear_tray_world.stl")
fig,ax=page(95,-28,"Template 2 of 2: rear tray, seen from above as fitted (hitch screws)")
outline(ax,T,2.5,color="k",lw=1.2)
for x,y in [(138.5,7.5),(138.5,127.5)]: mark(ax,x,y,3.4,"#1060c0","",0,0)
ax.annotate("existing corner-screw holes in the tongue:\nline the paper up on these",(138.5,127.5),xytext=(300,128),fontsize=8.5,ha="center",color="#1060c0",arrowprops=dict(arrowstyle="-",color="#1060c0",lw=0.7))
for y in (32,103): mark(ax,138.5,y,2.9,"#d02000","",0,0)
ax.annotate("2x 2.9 mm (M2.5), countersink on top, IN LINE\nwith the corner holes. They go into the long slot.\nDrill the base through these holes too,\nwith the tray clamped in place",(138.5,32),xytext=(300,30),fontsize=8.5,ha="center",color="#d02000",arrowprops=dict(arrowstyle="-",color="#d02000",lw=0.7),bbox=dict(fc="white",ec="#d02000",lw=0.8))
ax.annotate("",(138.5,103),(262,38),arrowprops=dict(arrowstyle="-",color="#d02000",lw=0.7))
for x in (172,212): mark(ax,x,76.5,3.4,"#d02000","",0,0)
ax.annotate("2x 3.4 mm (M3), countersink on top.\nThese screw into the hitch beam",(212,76.5),xytext=(300,85),fontsize=8.5,ha="center",color="#d02000",arrowprops=dict(arrowstyle="-",color="#d02000",lw=0.7),bbox=dict(fc="white",ec="#d02000",lw=0.8))
ax.annotate("",(172,76.5),(268,88),arrowprops=dict(arrowstyle="-",color="#d02000",lw=0.7))
ax.plot([152,152],[-5,140],"k:",lw=0.8); ax.text(152,-8,"plate edge",fontsize=8,ha="center")
ax.text(250,-12,"Trays printed before 2026-12-01 have the M2.5 holes 11.5 mm\ntoo far in (the slot was mis-measured): ignore those.\nThe UNO and GPS holes are drawn too: use them to check the fit.",fontsize=8.5,va="center")
bar(ax,120,-15)
pdf.savefig(fig); plt.close(fig); pdf.close()
