# Measurement sheet v2: only what is still needed for a hitch at the motor end.
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle, Polygon
import sys
out = sys.argv[1] if len(sys.argv) > 1 else 'images/36_measure_still_needed.png'
fig = plt.figure(figsize=(14, 16))
fig.suptitle('Still needed for a hitch at the MOTOR end   (blue = please measure, green = you already gave it)', fontsize=14, y=0.985)
B = '#1f4fbf'; G = '#2e7d32'
def dim(a, p1, p2, lab, col=B, off=(0, 0)):
    a.annotate('', p1, p2, arrowprops=dict(arrowstyle='<->', lw=1.8, color=col))
    a.text((p1[0]+p2[0])/2+off[0], (p1[1]+p2[1])/2+off[1], lab, color=col, fontsize=17, fontweight='bold',
           ha='center', va='center', bbox=dict(fc='white', ec='none', pad=1))
# ---- 1. top view
ax = fig.add_axes([0.03, 0.60, 0.94, 0.35]); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('1. Top view of the plate, motor end on the right', fontsize=13, loc='left')
ax.add_patch(FancyBboxPatch((0, 0), 152, 135, boxstyle='round,pad=0,rounding_size=4', fc='#e8eaee', ec='k', lw=1.2))
for x, y in [(13.5, 7.5), (138.5, 7.5), (13.5, 127.5), (138.5, 127.5)]: ax.add_patch(Circle((x, y), 1.8, fc='white', ec='k'))
ax.text(70, 67.5, 'plate 152 x 135', ha='center', va='center', fontsize=12, color='0.45')
sx = 152 - 25; s0, s1 = 30, 105   # slot ends are a guess, drawn only to show B and C
ax.add_patch(FancyBboxPatch((sx-1.5, s0), 3, s1-s0, boxstyle='round,pad=0,rounding_size=1.5', fc='#ffcc80', ec='#e65100', lw=1.5))
ax.text(sx-4, 67.5, 'the one\nlong slot', ha='right', va='center', fontsize=10, color='#e65100')
dim(ax, (sx, -6), (152, -6), 'A = 25', col=G, off=(0, -6))
ax.annotate('W = 3', (sx+1.5, 92), (sx+14, 100), fontsize=13, fontweight='bold', color=G, arrowprops=dict(arrowstyle='->', color=G))
ax.plot([152, 172], [0, 0], color=B, lw=.8)
for v in [s0, s1]: ax.plot([sx, 186], [v, v], color=B, ls=':', lw=.8)
dim(ax, (166, 0), (166, s0), 'B', off=(5, 0)); dim(ax, (180, 0), (180, s1), 'C', off=(5, 0))
ax.text(195, 0, 'this long\nedge', fontsize=10, color=B, va='center')
ax.set_xlim(-5, 215); ax.set_ylim(-20, 142)
# ---- 2. side view, motor end
bx = fig.add_axes([0.03, 0.27, 0.94, 0.32]); bx.set_aspect('equal'); bx.axis('off')
bx.set_title('2. Side view of the MOTOR end, looking at the left side (not to scale)', fontsize=13, loc='left')
bx.plot([40, 265], [-130, -130], color='0.3', lw=2); bx.text(42, -137, 'ground', fontsize=10, color='0.3')
bx.add_patch(Rectangle((40, -3), 150, 3, fc='silver', ec='k')); bx.text(55, 3, 'metal plate (top surface = 0)', fontsize=10, color='0.3')
bx.plot([190, 190], [14, -130], color='0.5', ls=':', lw=.9); bx.text(191, 10, 'plate edge', fontsize=9, color='0.4')
# tilted bracket: bottom inboard, top leaning outward
bt, bb = (228, -14), (205, -48)
bx.add_patch(Polygon([[bt[0]-3, bt[1]+1.5], [bt[0]+2, bt[1]-1.5], [bb[0]+3, bb[1]-1], [bb[0]-2, bb[1]+1]], closed=True, fc='#8d6e63', ec='k'))
bx.text(bb[0]-4, bb[1]+4, 'steel bracket\n(tilted out)', ha='right', fontsize=9, color='#5d4037')
bx.add_patch(Polygon([[60, -50], [205, -50], [240, -88], [220, -122], [70, -122], [50, -88]], closed=True, fc='none', ec='0.6', ls='--', lw=1.2))
bx.text(75, -75, 'side frame / track', fontsize=9, color='0.45')
bx.add_patch(Circle((210, -88), 22, fc='none', ec='0.3', lw=1.4)); bx.add_patch(Circle((210, -88), 2, fc='k'))
bx.text(210, -117, 'sprocket', ha='center', fontsize=9, color='0.3')
bx.plot([190, bt[0]], [bt[1], bt[1]], color=G, ls=':', lw=.8)
dim(bx, (190, 20), (bt[0], 20), 'F = 38', col=G, off=(0, 5)); bx.plot([bt[0], bt[0]], [20, bt[1]], color=G, ls=':', lw=.8)
dim(bx, (172, 0), (172, bt[1]), 'J', off=(-6, 0)); bx.plot([172, bt[0]], [bt[1], bt[1]], color=B, ls=':', lw=.8)
bx.plot([bb[0], 250], [bb[1], bb[1]], color=B, ls=':', lw=.8); bx.plot([bt[0], 250], [bt[1], bt[1]], color=B, ls=':', lw=.8)
dim(bx, (248, bt[1]), (248, bb[1]), 'H', off=(7, 0))
dim(bx, (190, -140), (240, -140), 'K', off=(0, -6)); bx.plot([240, 240], [-88, -142], color=B, ls=':', lw=.8)
bx.plot([220, 262], [-122, -122], color=B, ls=':', lw=.8); dim(bx, (258, -130), (258, -122), 'L', off=(7, 0))
dim(bx, (190, -64), (210, -64), 'M', off=(0, 6)); bx.plot([210, 210], [-66, -88], color=B, ls=':', lw=.8)
bx.set_xlim(35, 275); bx.set_ylim(-152, 30)
# ---- 3. GPS end, only J
cx = fig.add_axes([0.03, 0.115, 0.45, 0.15]); cx.set_aspect('equal'); cx.axis('off')
cx.set_title('3. Same at the GPS end: only J', fontsize=13, loc='left')
cx.add_patch(Rectangle((0, -3), 60, 3, fc='silver', ec='k')); cx.plot([60, 60], [8, -45], color='0.5', ls=':', lw=.9)
t2, b2 = (132, -12), (112, -40)
cx.add_patch(Polygon([[t2[0]-3, t2[1]+1.5], [t2[0]+2, t2[1]-1.5], [b2[0]+3, b2[1]-1], [b2[0]-2, b2[1]+1]], closed=True, fc='#8d6e63', ec='k'))
dim(cx, (60, 12), (t2[0], 12), 'F = 72', col=G, off=(0, 5)); cx.plot([t2[0], t2[0]], [12, t2[1]], color=G, ls=':', lw=.8)
cx.plot([45, t2[0]], [t2[1], t2[1]], color=B, ls=':', lw=.8); dim(cx, (45, 0), (45, t2[1]), 'J', off=(-6, 0))
cx.set_xlim(-5, 150); cx.set_ylim(-48, 24)
txt = ("A, W, F    done, thanks\n"
"B, C    from the same long edge of the plate to each end of the slot\n"
"J    from the TOP of the plate straight down to the top of the bracket\n"
"         (motor end AND GPS end; 0 if level with the plate top)\n"
"H    the bracket's height, measured straight up and down (top to bottom)\n"
"K    how far the tracks / side frames stick out past the plate edge\n"
"L    lowest point of the frame at that end, above the ground\n"
"M    plate edge to the centre of the sprocket axle")
fig.text(0.51, 0.255, txt, fontsize=12, va='top', linespacing=1.75)
fig.savefig(out, dpi=110)
