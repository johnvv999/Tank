# Top view: rear cover top and the antenna pod cup's floor, with the 3 screws and the cable hole lined up.
import sys, numpy as np, trimesh, shapely.geometry as g
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Circle
cov, cup, out = sys.argv[1:4]
c = (-62, 60)
def sec(f, z):
    m = trimesh.load(f); s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]); P, _ = s.to_2D(to_2D=np.eye(4)); return P.polygons_full
fig, ax = plt.subplots(figsize=(10, 10)); ax.set_aspect('equal')
for poly in sec(cov, 1):
    ax.add_patch(MP(np.array(poly.exterior.coords), fc='#3b3f45', ec='k'))
    for h in poly.interiors: ax.add_patch(MP(np.array(h.coords), fc='white', ec='k'))
for poly in sec(cup, 1):
    ax.add_patch(MP(np.array(poly.exterior.coords) + c, fc='none', ec='#c96a1b', lw=2, ls='--'))
    for h in poly.interiors: ax.add_patch(MP(np.array(h.coords) + c, fc='none', ec='#c96a1b', lw=2))
for p, lab in [((-62, 104), '1'), ((-23.9, 38), '2'), ((-80, 38), '3 (moved)')]:
    ax.annotate(lab, p, (p[0] + 6, p[1] + 6), fontsize=13, fontweight='bold', color='green' if 'moved' in lab else 'k')
ax.add_patch(Circle((-100.1, 38), 1.7, fc='none', ec='red', lw=2)); ax.annotate('old 3rd hole:\noff the cover', (-100.1, 38), (-128, 10), color='red', fontsize=11, arrowprops=dict(arrowstyle='->', color='red'))
ax.annotate('antenna cable hole', (-62, 86), (-40, 120), fontsize=11, arrowprops=dict(arrowstyle='->'))
ax.text(-45, -2, 'grey = rear cover top (from the STL)\norange dashed = pod cup outline and its holes (from the STL)', fontsize=11, ha='center', va='top')
ax.text(-2, 64, 'plate edge ->', fontsize=10, ha='right', rotation=90)
ax.set_xlim(-130, 10); ax.set_ylim(-15, 135); ax.axis('off')
ax.set_title('Rear cover + antenna pod: 3 screws and the cable hole line up', fontsize=14)
fig.savefig(out, dpi=100, bbox_inches='tight')
