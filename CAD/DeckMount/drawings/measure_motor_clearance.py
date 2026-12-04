# Two more measurements: room under the plate above the motors, at the motor end.
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
import sys
out = sys.argv[1] if len(sys.argv) > 1 else 'images/37_measure_motor_room.png'
B = '#1f4fbf'; G = '#2e7d32'
fig, bx = plt.subplots(figsize=(12, 7)); bx.set_aspect('equal'); bx.axis('off')
fig.suptitle('Motor end, side view (not to scale): 2 more measurements, N and P', fontsize=14)
def dim(p1, p2, lab, col=B, off=(0, 0)):
    bx.annotate('', p1, p2, arrowprops=dict(arrowstyle='<->', lw=1.8, color=col))
    bx.text((p1[0]+p2[0])/2+off[0], (p1[1]+p2[1])/2+off[1], lab, color=col, fontsize=17, fontweight='bold', ha='center', va='center', bbox=dict(fc='white', ec='none', pad=1))
bx.add_patch(Rectangle((40, -3), 150, 3, fc='silver', ec='k')); bx.text(45, 4, 'metal plate', fontsize=10, color='0.3')
bx.plot([190, 190], [14, -70], color='0.5', ls=':', lw=.9); bx.text(191, 10, 'plate edge', fontsize=9, color='0.4')
bx.add_patch(Rectangle((127-1.5, -3), 3, 3, fc='#ffcc80', ec='#e65100')); bx.text(127, 6, 'slot', ha='center', fontsize=9, color='#e65100')
bt, bb = (228, -27), (212, -54)
bx.add_patch(Polygon([[bt[0]-2.5, bt[1]+1.2], [bt[0]+1.5, bt[1]-1.2], [bb[0]+2.5, bb[1]-1], [bb[0]-1.5, bb[1]+1]], closed=True, fc='#8d6e63', ec='k'))
bx.text(232, -40, 'bracket', fontsize=10, color='#5d4037')
bx.add_patch(Rectangle((150, -42), 52, 24, fc='#bdbdbd', ec='k')); bx.text(176, -30, 'motors', ha='center', va='center', fontsize=10)
bx.plot([150, 150], [-18, -64], color=B, ls=':', lw=.8)
dim((165, -3), (165, -18), 'N', off=(-7, 0))
dim((150, -60), (190, -60), 'P', off=(0, -5))
bx.text(40, -80, "N   from the UNDERSIDE of the plate down to the top of the motors (the highest point of the motors or gearboxes)\n"
        "P   from the plate edge inward to the end of the motors closest to the slot (how far under the plate they reach)",
        fontsize=11.5, va='top', linespacing=1.8)
bx.set_xlim(35, 250); bx.set_ylim(-100, 16)
fig.savefig(out, dpi=110, bbox_inches='tight')
