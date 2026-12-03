# Generate facelet permutation tables (Kociemba URFDLB order) from a 3D sticker model.
import itertools, json, sys
faces = {'U':(0,1,0),'R':(1,0,0),'F':(0,0,1),'D':(0,-1,0),'L':(-1,0,0),'B':(0,0,-1)}
# For each face, define grid: row direction (down the face as seen) and col direction (right).
grid = {
 'U':((0,0,1),(1,0,0)),   # rows go toward F (+z), cols toward R
 'R':((0,-1,0),(0,0,-1)), # rows down, cols toward B
 'F':((0,-1,0),(1,0,0)),
 'D':((0,0,-1),(1,0,0)),  # rows toward B, cols toward R
 'L':((0,-1,0),(0,0,1)),
 'B':((0,-1,0),(-1,0,0)),
}
stickers=[]  # (pos, normal)
for f in 'URFDLB':
    n=faces[f]; rd,cd=grid[f]
    for r in range(3):
        for c in range(3):
            pos=tuple(n[i]*1 + rd[i]*(r-1) + cd[i]*(c-1) for i in range(3))
            stickers.append((pos,n))
idx={s:i for i,s in enumerate(stickers)}
def rot(v,axis,cw):
    # rotate 90deg clockwise looking at face from outside (axis = face normal)
    x,y,z=v; ax=axis
    # clockwise looking from +axis = rotation by -90 about axis
    if ax==(1,0,0): r=(x,z,-y)
    elif ax==(-1,0,0): r=(x,-z,y)
    elif ax==(0,1,0): r=(-z,y,x)
    elif ax==(0,-1,0): r=(z,y,-x)
    elif ax==(0,0,1): r=(y,-x,z)
    elif ax==(0,0,-1): r=(-y,x,z)
    return r
def move_perm(f):
    n=faces[f]; perm=list(range(54))
    # perm[new]=old : sticker at old moves to new
    for i,(p,nn) in enumerate(stickers):
        if sum(p[k]*n[k] for k in range(3))==1:
            np_=rot(p,n,True); nn2=rot(nn,n,True)
            perm[idx[(np_,nn2)]]=i
    return perm
P={f:move_perm(f) for f in 'URFDLB'}
def apply(state,perm): return ''.join(state[perm[i]] for i in range(54))
SOLVED=''.join(f*9 for f in 'URFDLB')
def do(state,seq):
    for t in seq.split():
        k={'':1,"'":3,'2':2}[t[1:]]
        for _ in range(k): state=apply(state,P[t[0]])
    return state
if __name__=='__main__':
    print(do(SOLVED,'R'))
    assert do(SOLVED,'R')=='UUFUUFUUFRRRRRRRRRFFDFFDFFDDDBDDBDDBLLLLLLLLLUBBUBBUBB', 'R mismatch'
    s=SOLVED
    for i in range(6): s=do(s,"R U R' U'")
    assert s==SOLVED
    s=do(SOLVED,'R U'); n=1
    while s!=SOLVED: s=do(s,'R U'); n+=1
    assert n==105, n
    print('U',do(SOLVED,'U')); print('F',do(SOLVED,'F'))
    json.dump(P,open('tables.json','w'))
