"""3D camera offsets relative to an authored tracking target. Distances scale with the set."""
import math
import numpy as np

# yaw sweep in degrees, starting and ending distance, vertical travel, extra frame width
MOVES = {
    "exact": (0,1,1,0,0),
    "establish": (13,1.19,1.02,-.13,.16),
    "pullback": (-11,1,1.23,.14,.13),
    "orbit": (22,1.06,1.01,.035,.06),
    "push": (-7,1.14,1,-.035,.025),
    "crane": (-12,1.06,1.16,.21,.14),
    "detail": (3,1.035,1,0,0),
}

def select(shot,index,precision=False):
    if "camera_move" in shot:
        return shot["camera_move"]
    if precision:
        return "exact"
    return ("push","establish","detail","orbit","push","crane","detail","pullback")[index%8]

def move_camera(eye,target,fov,u,duration,move,side=1):
    if move=="exact":
        return eye,target,fov
    yaw,start,end,rise,width=MOVES[move]
    t=min(1.,max(0.,u))
    t=t*(.25+.75*t*(3.-2.*t))
    # Limit angular speed and displacement on brief inserts.
    strength=min(1.,duration/1.65)
    angle=math.radians(yaw)*side*(t-.5)*strength
    c,s=math.cos(angle),math.sin(angle)
    target=np.asarray(target,float)
    v=np.asarray(eye,float)-target
    radius=np.linalg.norm(v)
    if radius<1e-7 or not 0<fov<180:
        raise ValueError("Invalid camera distance or lens")
    offset=np.array([c*v[0]+s*v[2],v[1],-s*v[0]+c*v[2]])
    offset*=1+(start+strength*(end-start)*t-1)
    offset[1]+=radius*rise*strength*(t if rise>0 else t-1)
    lens=math.degrees(2*math.atan(math.tan(math.radians(fov)*.5)*(1+width)))
    return target+offset,target,lens
