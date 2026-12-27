"""Smooth periodic trajectories in metres, independent of the Unreal frame rate."""
import math
from math import tau, sin, cos

# Centre, mean altitude, radius, signed turns in two minutes, phase,
# lift amplitude, thermals per lap, maximum bank, scale and wing speed.
DRAGONS = [
    (42, -262, 137, 99, 2, -1.63, 15, 2, 28, 2.14, .78),
    (0, 0, 107, 208, -1, 2.9, 13, 3, 24, 1.74, .93),
    (-14, -9, 125, 230, 1, 4.65, 12, 2, 22, 1.82, .71),
    (0, 0, 255, 423, -1, 3.17, 27, 2, 27, 2.38, .77),
    (0, 0, 575, 188, 1, .91, 23, 3, 24, 1.94, .82),
    (-12, -8, 548, 127, -2, 5.25, 13, 2, 30, 1.59, .94),
]

def position(t,cx,cy,z,r,turns,phase,lift,waves):
    # Superimpose a long lateral drift and a shorter pull-up. Integer
    # frequencies make the velocity and acceleration continuous at the seam.
    u=t*tau/120
    a=phase+turns*u+.113*sin(2*u+phase)+.061*sin(3*u-phase)
    distance=r*(1+.104*cos(2*a+.6*phase)+.056*sin(3*a-1.1*phase))
    x=cx+distance*cos(a)+r*.038*sin(u+phase)
    y=cy+distance*sin(a)+r*.052*cos(u-phase)
    h=z+lift*(.76*sin(waves*a+phase)+.24*sin(3*u-phase))
    return (x,-y,h)

def pose(t,route,max_bank):
    dt=.05
    p=position(t,*route)
    left=position(t-dt,*route)
    right=position(t+dt,*route)
    v=[(b-a)/(2*dt) for a,b in zip(left,right)]
    acc=[(a+b-2*c)/dt**2 for a,b,c in zip(left,right,p)]
    # Local Y is the nose of both GLBs. Lean into curvature, with the
    # tangential component removed before constructing the normal.
    speed=math.hypot(*v)
    fwd=[x/speed for x in v]
    tangential=sum(x*y for x,y in zip(fwd,acc))
    side=[x-tangential*y for x,y in zip(acc,fwd)]
    k=min(1,math.tan(math.radians(max_bank))*9.81/max(.01,math.hypot(*side)))
    up=(side[0]*k,side[1]*k,9.81+side[2]*k)
    return p,fwd,up,speed
