from math import *
def cup(a):
    return 105*sin(radians(a)), -105*cos(radians(a))
def sites(a):
    return sorted(tuple(round(t,4) for t in cup(a+120*j)) for j in range(3))
def arm(a):
    x,y=42,-253
    k=hypot(x,y)
    t=radians(a)
    h=k+((11*x-77*y)/k)
    u=h*cos(t)-104*sin(t)
    return 1117+h*sin(t)+104*(cos(t)-1),hypot(h-u,104*(1-cos(t))-h*sin(t))
for a in (28,148,268):
    assert sites(28)==sites(a)
    print('INDEX',a,*(round(t,3)for t in cup(a)))
print('MATCH',[a for a in range(360)if sites(a)==sites(28) and min(cup(a))>0])
print('WIND',[(w,-135+11.25*w)for w in range(25)if 54<=-135+11.25*w<=58])
i=next(a for a in range(17)if arm(a)[0]>=1170)
for a in (i-1,i):print('ARM',a,*(round(t,3)for t in arm(a)))
