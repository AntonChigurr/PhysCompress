"""Floating search diagnostics for fixed massive trees. Never a final certificate."""
import math
from itertools import product

import numpy as np
from scipy.optimize import minimize

from .geometry import root_paths
from .codec import MAX_BITS
from .codec_e2 import scale


def energy(k, b, c, d, u, v):
    return k*d*np.exp(u+v) + b*np.exp(v-u) + c*np.exp(u-v)


def edge_min(a, b, radius):
    # min a exp(t)+b exp(-t) for |t|<=radius, including zero coefficients
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(b == 0, -radius, np.where(a == 0, radius,
                     np.clip((np.log(b)-np.log(a))/2, -radius, radius)))
    return a*np.exp(z)+b*np.exp(-z)


def extrema(k, b, c, dx, dy, ax, ay, r, s):
    upper = (dx+ax)**2+(dy+ay)**2
    lower = np.maximum(0, dx-ax)**2+np.maximum(0, dy-ay)**2
    corners = np.array([energy(k,b,c,upper,i*r,j*s) for i,j in product((-1,1),repeat=2)])
    left = edge_min(k*lower*np.exp(-r)+b*np.exp(r), c*np.exp(-r), s)
    bottom = edge_min(k*lower*np.exp(-s)+c*np.exp(s), b*np.exp(-s), r)
    return np.minimum(left, bottom), corners


def in_box(reference, minimum, maximum, eps):
    return bool(np.all(maximum <= (1+eps)*reference) and np.all(minimum >= (1-eps)*reference))


class Allocation:
    def __init__(self, ctx, event):
        self.n, self.m = ctx.n, ctx.m
        self.eps = float(ctx.g.epsilon)
        self.qcap = math.log1p(float(ctx.g.energy_factor-1))
        self.caps = np.array([float(ctx.g.x_cap), float(ctx.g.y_cap)])
        if min(self.eps, self.qcap, *self.caps) <= 0 or any(map(any, ctx.forced)):
            raise ValueError("fixed or escaped fields use verified uniform search")
        self.scales = np.array([float(scale(axis,e)) for axis,ee in enumerate(ctx.exponents) for e in ee])
        paths = root_paths(ctx.parents)
        self.root = np.zeros((self.m,self.m))
        for i, path in enumerate(paths):
            self.root[i,list(path | {0})] = 1
        # Keep same-direction massive pairs, including identical slope vertices.
        self.i, self.j = np.triu_indices(self.n, 1)
        groups = np.asarray(ctx.groups)
        self.path = abs(self.root[groups[self.i]]-self.root[groups[self.j]])
        q,x,y,mu = np.array(event).T
        i,j = self.i,self.j
        self.dx,self.dy = abs(x[i]-x[j]), abs(y[i]-y[j])
        self.k,self.b,self.c = q[i]*q[j], mu[i]*q[j]/q[i], mu[j]*q[i]/q[j]
        self.d = self.dx**2+self.dy**2
        self.ref = self.k*self.d+self.b+self.c

    def residuals(self, radii, sufficient=False, check=False):
        q,x,y = np.split(radii,[self.n,self.n+self.m])
        ax, ay = self.path@x, self.path@y
        r,s = q[self.i], q[self.j]
        lo, upper = extrema(self.k,self.b,self.c,self.dx,self.dy,ax,ay,r,s)
        if sufficient:
            loss = (2*self.k*(self.dx*ax+self.dy*ay) +
                    (self.k*self.d+abs(self.b-self.c))*(r+s))
            lo = self.ref-loss
        if check and not in_box(self.ref,lo,upper,self.eps):
            return np.array([np.inf])
        denom = np.where(self.ref > 0, self.ref, 1.)
        return np.concatenate((q/self.qcap-1, (self.root@x)/self.caps[0]-1,
            (self.root@y)/self.caps[1]-1, ((upper-(1+self.eps)*self.ref)/denom).ravel(),
            ((1-self.eps)*self.ref-lo)/denom))

    def solve(self, convex, steps):
        low = self.scales * 2.**-MAX_BITS
        cap = np.minimum(self.scales, np.repeat([self.qcap,*self.caps],[self.n,self.m,self.m]))
        if np.any(low > cap) or np.max(self.residuals(low,convex)) > 0:
            return None, "width box infeasible", 0
        if convex:
            if self.n > 16:
                return None, "convex size budget", 0

            def mixed(v):
                return np.r_[v[:self.n],np.log(v[self.n:])]

            def physical(z):
                return np.r_[z[:self.n],np.exp(z[self.n:])]

            result = minimize(lambda z: -np.log(z[:self.n]).sum()-z[self.n:].sum(),
                mixed(np.maximum(low,cap/16)), method="SLSQP",
                bounds=list(zip(mixed(low),mixed(cap))),
                constraints={"type":"ineq","fun":lambda z: -self.residuals(physical(z),True)},
                options={"maxiter":steps,"ftol":1e-8})
            if not np.all(np.isfinite(result.x)):
                return None, "nonfinite solver result", result.nit
            widths = np.clip(np.ceil(np.log2(self.scales/physical(result.x))),0,MAX_BITS).astype(int)
            status, cost = f"SLSQP {result.status}", result.nit
        else:
            # Begin from a feasible common width and greedily remove bits from
            # individual slots. A failed decrement stays infeasible as radii grow.
            a, b = 0, MAX_BITS
            while a < b:
                mid = (a+b)//2
                if np.max(self.residuals(self.scales*2.**-mid)) <= 0:
                    b = mid
                else:
                    a = mid+1
            widths = np.full(len(low),b)
            cost = 0
            active = list(np.argsort(self.scales/cap,kind="stable"))
            while active and cost < steps:
                nxt = []
                for k in active:
                    if cost >= steps:
                        break
                    if not widths[k]:
                        continue
                    cost += 1
                    widths[k] -= 1
                    if np.max(self.residuals(self.scales*np.exp2(-widths))) > 0:
                        widths[k] += 1
                    else:
                        nxt.append(k)
                active = nxt
            status = "greedy limit" if cost == steps else "greedy complete"
        residual = self.residuals(self.scales*np.exp2(-widths),convex,check=True)
        if not np.all(np.isfinite(residual)) or np.max(residual) > 0:
            return None, status+" infeasible rounded box", cost
        return np.split(widths,[self.n,self.n+self.m]), status, cost
