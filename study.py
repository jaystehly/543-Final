"""Rebuild the paper's numerical tables and figures using only Python's standard library."""
from math import sin, cos, radians, degrees, acos, sqrt
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
J0 = (2., 3., 4.)
INITIAL = [radians(a) for a in (8, -5, 3)] + [0.] * 3
GAINS = {"PP": (.16, .8), "LQR": (.25, sqrt(.75))}
CASES = ("nominal", "mismatch", "pulse", "observer", "combined")


def norm(x):
    return sqrt(sum(v*v for v in x))


def simulate(method, case, dt, *, gains=None, observer_pole=2., integral_gain=0.):
    kp, kd = GAINS[method] if gains is None else gains
    estimated = case in ("observer", "combined")
    scale = {"mismatch": (1.2,)*3, "combined": (1.2, .85, 1.1)}.get(case, (1.,)*3)
    inertia = [j*s for j, s in zip(J0, scale)]
    x = INITIAL + [0.]*9
    history = []
    effort = angle_sum = rate_sum = peak = 0.
    last = -1
    steps = round(40/dt)

    def command(state):
        a = state[6:] if estimated else state[:6]
        return [-j*(kp*a[i]+kd*a[i+3]+integral_gain*state[12+i]) for i,j in enumerate(J0)]

    def rhs(state, d):
        phi, theta, _, p, q, r = state[:6]
        h = q*sin(phi)+r*cos(phi)
        u = command(state)
        gx = [(inertia[1]-inertia[2])*q*r, (inertia[2]-inertia[0])*r*p,
              (inertia[0]-inertia[1])*p*q]
        a = [(u[i]+d[i]+gx[i])/inertia[i] for i in range(3)]
        innovation = [state[i]-state[i+6] for i in range(3)]
        return ([p+h*sin(theta)/cos(theta), q*cos(phi)-r*sin(phi), h/cos(theta)]
                + a + [state[9+i]+2*observer_pole*innovation[i] for i in range(3)]
                + [u[i]/J0[i]+observer_pole**2*innovation[i] for i in range(3)]
                + list(state[:3]))

    for k in range(steps+1):
        t = k*dt
        u = command(x)
        c = [cos(v/2) for v in x[:3]]
        s = [sin(v/2) for v in x[:3]]
        angle = degrees(2*acos(min(1., abs(c[0]*c[1]*c[2]+s[0]*s[1]*s[2]))))
        rate_error = degrees(norm([x[i]-x[6+i] for i in range(3,6)]))
        weight = dt*(.5 if k in (0,steps) else 1.)
        effort += weight*norm(u)**2
        angle_sum += weight*angle**2
        rate_sum += weight*rate_error**2
        peak = max(peak,norm(u))
        if angle > .2:
            last = k
        if k % round(.1/dt) == 0:
            history.append([t,angle,norm(u),rate_error,*map(degrees,x[:6]),*u])
        if k == steps:
            break
        pulse = (case in ("pulse","combined") and 10 <= t < 15) or (case=="sustained" and t>=10)
        d = (.025,-.020,.015) if pulse else (0.,)*3
        def shift(slope, factor):
            return [v+factor*dt*w for v,w in zip(x,slope)]
        a = rhs(x,d)
        b = rhs(shift(a,.5),d)
        c = rhs(shift(b,.5),d)
        e = rhs(shift(c,1),d)
        x = [v+dt*(i+2*j+2*l+m)/6 for v,i,j,l,m in zip(x,a,b,c,e)]
    settled = (last+1)*dt if last < steps else float("nan")
    return history,[settled,sqrt(angle_sum/40),peak,effort,sqrt(rate_sum/40)]


def main():
    OUT.mkdir(exist_ok=True)
    with (OUT/"metrics.csv").open("w",newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["method","case","settling_s","rms_deg","peak_Nm","effort_N2m2s","observer_rate_rms_deg_s"])
        table = []
        for method in GAINS:
            for case in CASES:
                history,m = simulate(method,case,.02)
                writer.writerow([method,case,*m[:4],m[4] if case in ("observer","combined") else ""])
                table.append(f"{method} & {case} & {m[0]:.2f} & {m[1]:.2f} & {m[2]:.4f} & {m[3]:.4f} "+chr(92)*2)
                with (OUT/f"{method}_{case}.dat").open("w") as f:
                    print("t angle torque rateError roll pitch yaw p q r ux uy uz",file=f)
                    for row in history:
                        print(*(f"{v:.10g}" for v in row),file=f)
    (OUT/"rows.tex").write_text("\n".join(table)+"\n")
    for method in GAINS:
        _, fine = simulate(method,"combined",.01)
        _, coarse = simulate(method,"combined",.02)
        print(method,"combined coarse and refined metrics:",coarse,fine)


if __name__ == "__main__":
    main()
