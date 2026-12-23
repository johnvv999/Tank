# Side section of the new motor-end hitch fixing, cut through one M2.5 bolt (y = 32) and the centre (y = 67.5).
import sys, numpy as np, trimesh
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
A = sys.argv[1]; out = sys.argv[2]
parts = [('frame', '#8d8d8d'), ('base', '#3b3f45'), ('trays', '#555a62'), ('h_hitch', '#c96a1b')]
fig, axs = plt.subplots(2, 1, figsize=(14, 10.5))
for ax, y, title in [(axs[0], 32.0, 'Cut through the left M2.5 bolt (32 mm from the side edge)'),
                     (axs[1], 67.5, 'Cut down the middle (hitch beam on the bracket edge)')]:
    for n, c in parts:
        m = trimesh.load(f'{A}/{n}.stl')
        s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
        if s is None: continue
        for d in s.discrete:
            ax.add_patch(MP(d[:, [0, 2]], closed=True, fc=c, ec='k', lw=.5, alpha=.95))
    ax.set_xlim(90, 300); ax.set_ylim(-80, 22); ax.set_aspect('equal'); ax.set_title(title, loc='left', fontsize=12)
    ax.grid(alpha=.25); ax.set_xlabel('mm from the plate\'s GPS-end edge'); ax.set_ylabel('mm from plate top')
    ax.axvline(152, color='0.4', ls=':', lw=.8); ax.text(153, 18, 'plate edge (motor end)', fontsize=9, color='0.3')
ax = axs[0]
ax.annotate('M2.5 x 16 countersunk:\ntongue + base + slot + flange', (127, -3), (200, -45), fontsize=10, arrowprops=dict(arrowstyle='->'))
ax.annotate('M2.5 nut, pushed up\nfrom below', (127, -12), (200, -68), fontsize=10, arrowprops=dict(arrowstyle='->'))
ax.annotate('motors: 40 mm under the plate,\n75 mm in from the edge', (110, -50), (95, -58), fontsize=9, color='white')
ax = axs[1]
ax.annotate('beam sits on the bracket\'s top edge\n(38 out, 27 down)', (190, -27), (205, -65), fontsize=10, arrowprops=dict(arrowstyle='->'))
ax.annotate('servo head + lower pins\n(unchanged)', (255, -15), (240, 12), fontsize=10)
from matplotlib.patches import Patch
fig.legend([Patch(fc=c, ec='k') for _, c in parts], ['chassis (plate, bracket, motors)', 'base', 'rear tray', 'hitch (new)'], loc='lower center', ncol=4, fontsize=11)
fig.suptitle('Hitch at the motor end: how it fixes on', fontsize=15)
fig.tight_layout(rect=[0, 0.04, 1, 0.96]); fig.savefig(out, dpi=110)
