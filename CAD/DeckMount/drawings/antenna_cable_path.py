# Schematic of the antenna cable path through the pod (side cut, not to scale in detail).
import sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle, Polygon
out = sys.argv[1] if len(sys.argv) > 1 else 'images/43_antenna_cable_path.png'
fig, ax = plt.subplots(figsize=(14, 10)); ax.set_aspect('equal'); ax.axis('off')
R = '#d32f2f'
# rear cover top + walls, rear tray, GPS
ax.add_patch(Rectangle((-70, -4), 140, 4, fc='#3b3f45')); ax.text(66, -2, 'rear cover top', ha='right', va='center', color='white', fontsize=10)
ax.add_patch(Rectangle((-70, -60), 4, 56, fc='#3b3f45')); ax.add_patch(Rectangle((66, -60), 4, 56, fc='#3b3f45'))
ax.add_patch(Rectangle((-70, -64), 140, 4, fc='#555a62')); ax.text(0, -62, 'rear tray floor', ha='center', va='center', color='white', fontsize=10)
ax.add_patch(Rectangle((-25, -48), 40, 2, fc='#c62828')); ax.text(18, -44, 'GPS board', ha='left', fontsize=11)
for x in [-22, 12]: ax.add_patch(Rectangle((x, -60), 3, 12, fc='#777'))
ax.add_patch(Circle((-5, -47), 1.6, fc='gold', ec='k')); ax.text(-1, -53, 'antenna plug', fontsize=10)
# pod cup
ax.add_patch(Rectangle((-54, 0), 108, 2.4, fc='#2b2d31')); ax.add_patch(Rectangle((-54, 0), 2.4, 14, fc='#2b2d31')); ax.text(-58, 18, 'rim\nnotch', ha='right', fontsize=9); ax.add_patch(Rectangle((51.6, 0), 2.4, 22, fc='#2b2d31'))
ax.add_patch(Rectangle((-20, 2.4), 2.4, 13.6, fc='#2b2d31')); ax.add_patch(Rectangle((17.6, 2.4), 2.4, 13.6, fc='#2b2d31'))
ax.text(0, 8, '40 mm hub', ha='center', fontsize=10)
ax.text(60, 8, 'pod cup', fontsize=11)
# hole through cup floor + cover (10 mm), shown left of the hub
ax.add_patch(Rectangle((-40, -4.5), 10, 7.5, fc='white', ec='none')); ax.text(-38, -9, '10 mm hole', ha='right', fontsize=10)
# lid, plate, antenna
ax.add_patch(Rectangle((-51.6, 16), 103.2, 8, fc='#45494f')); ax.text(30, 20, 'lid', color='white', fontsize=11, va='center')
ax.add_patch(Rectangle((-3.5, 18.5), 7, 5.5, fc='#bbb', ec='k')); ax.text(6, 26.5, 'nut pocket', fontsize=9, ha='left')
ax.add_patch(Rectangle((-51, 24), 102, 1.6, fc='#9e9e9e', ec='k')); ax.text(56, 25, 'steel plate', fontsize=11, va='center')
ax.add_patch(FancyBboxPatch((-41, 25.6), 82, 20, boxstyle='round,pad=0,rounding_size=8', fc='#333', ec='k')); ax.text(0, 36, 'antenna', color='white', ha='center', fontsize=13)
# notch in lid rim + cup rim (left side)
ax.add_patch(Rectangle((-51.6, 16), 3, 8, fc='white', ec='none'))   # notch in the lid edge
# cable path
import numpy as np
path = [(-41, 29), (-50, 29), (-51.5, 26), (-51.5, 15), (-47, 12), (-30, 12), (-23, 13)]
for x in [-23, 23]:
    for y in [4.5, 8.5, 12.5]: ax.add_patch(Circle((x, y), 1.8, fc=R, ec='white', lw=.8, zorder=5))
path2 = [(-23, 4.5), (-30, 4), (-35, 3), (-35, -6), (-35, -20), (-20, -38), (-5, -45.5)]
ax.plot(*zip(*path2), color=R, lw=3.5, solid_capstyle='round', zorder=5)
xs, ys = zip(*path); ax.plot(xs, ys, color=R, lw=3.5, solid_capstyle='round', zorder=5)
for (x, y, n, tx, ty) in [(-45, 29, '1', -78, 40), (-53, 22, '2', -80, 22), (-30, 8, '3', -80, 6), (-35, -10, '4', -80, -14), (-12, -42, '5', -80, -38)]:
    ax.add_patch(Circle((x, y), 2.6, fc=R, ec='white', zorder=6)); ax.text(x, y, n, color='white', ha='center', va='center', fontsize=11, fontweight='bold', zorder=7)
steps = ["1  Cable leaves the antenna's boot and runs over the EDGE of the steel plate",
         "2  Down through the notch in the lid rim and the matching notch in the cup rim",
         "3  Under the lid: wind the spare cable round the 40 mm hub",
         "4  Down through the 10 mm hole in the cup floor and the rear cover",
         "5  Into the rear tray to the GPS board's antenna plug"]
fig.subplots_adjust(bottom=0.33)
fig.text(0.07, 0.30, '\n'.join(steps), fontsize=13, va='top', linespacing=1.8)
fig.text(0.07, 0.035, 'The nut pocket is in the middle of the lid, under the plate. The cable never goes near it.\nTurn the plate so the antenna\'s cable end points at the lid\'s rim notch.', fontsize=11.5, color='0.3')
ax.set_title('Antenna cable path through the pod (side cut, simplified)', fontsize=16)
ax.set_xlim(-85, 85); ax.set_ylim(-70, 52)
fig.savefig(out, dpi=100, bbox_inches='tight')
