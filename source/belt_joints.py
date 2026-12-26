"""Blend the ends of each real quarter turn into the corresponding straight run.
All connections share one projected centre and two pixels of safe overdraw.
Input rows are premultiplied RGBA in the direction order in prototypes/carry.lua.
"""
import numpy as np

def belt_joints(rows):
    straight = "EWNS"
    bends = ("WN","WS","EN","ES","SE","SW","NE","NW")
    y,x = np.mgrid[:80,:80].astype("f") + .5
    # Top of a rail is projected 5px north of the footprint. The moving bed
    # sits 3px north. Keep the lip of a horizontal run, even on the south side.
    d = dict(E=72-x, W=x-8, N=y-4, S=68-y)
    def ease(v):
        t=np.clip(v,0,1)
        return t*t*(3-2*t)
    for r,ports in enumerate(bends,4):
        dx = d[next(p for p in ports if p in "EW")]
        dy = d[next(p for p in ports if p in "NS")]
        # Trim the rest of the torus. A full circular model extends *behind*
        # both outlets, which leaves two little tabs on the inside rail.
        mask=(dx>=-1)&(dy>=-1)
        for f,a in enumerate(rows[r]):
            for i,p in enumerate(ports):
                k=straight.index(p) ^ (i==0)
                # The texture repeats twice per tile. Reuse the opposite edge
                # of the SAME moving band, including stitches and marble joints.
                near = dx if k<2 else dy
                across = dy if k<2 else dx
                w = ease((near-1)/(4+6*ease((across-6)/34)))
                w = 1-(1-w)*ease((across-near)/6)
                w = w[...,None]
                a[:] = a*w + rows[k][f]*(1-w)
            a[~mask]=0
    for r,port in enumerate(straight):
        for a in rows[r]:
            a[((x<7)|(x>73)) if r<2 else ((y<3)|(y>69))]=0
    rows.append([np.zeros_like(rows[0][0])]*len(rows[0]))
