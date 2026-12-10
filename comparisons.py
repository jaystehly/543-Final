"""Additional design comparisons. Run after study.py; requires NumPy."""
import numpy as np
from study import GAINS, OUT, simulate


def save(name, columns, rows):
    np.savetxt(OUT/name, rows, header=columns, comments="", fmt="%.10g")


def main():
    OUT.mkdir(exist_ok=True)
    for method, damping in (("PP", 1.), ("LQR", np.sqrt(.75))):
        rows = []
        for wn in (.3,.35,.4,.45,.5,.55,.6,.65,.7):
            _, m = simulate(method,"nominal",.02,gains=(wn**2,2*damping*wn))
            rows.append([wn,m[2],m[0],m[3]])
        save(method+"_trade.dat","wn peak settle effort",rows)
        print(method,"matched at wn=.4:",rows[2])
        rows = []
        for pole in (1.,1.5,2.,3.,4.):
            _, m = simulate(method,"observer",.02,observer_pole=pole)
            rows.append([pole,m[0],m[2],m[4]])
        save(method+"_band.dat","pole settle peak rateRms",rows)
        print(method,"observer:",rows)

    # Each block is ordered as true angle, true rate, estimated angle, estimated rate.
    # Normalized command v is body torque divided by nominal principal inertia.
    A = np.array([[0.,1.],[0.,0.]])
    B = np.array([[0.],[1.]])
    C = np.array([[1.,0.]])
    H = np.array([[4.],[4.]])
    ratios = (1.20,.85,1.10)
    for method, gains in GAINS.items():
        K = np.array([gains])
        D = A-B@K-H@C
        for label, scales in (("nominal",(1.,)*3),("unequal",ratios)):
            blocks = [np.block([[A,-B@K/rho],[H@C,D]]) for rho in scales]
            matrix = np.zeros((12,12))
            for i,block in enumerate(blocks):
                matrix[4*i:4*i+4,4*i:4*i+4] = block
            poles = np.linalg.eigvals(matrix)
            save(method+"_"+label+"_poles.dat","real imag",np.c_[poles.real,poles.imag])
            print(method,label,"maximum real part:",max(poles.real))
        rows = []
        for w in np.geomspace(.01,100,401):
            s = 1j*w
            controller = (K@np.linalg.solve(s*np.eye(2)-D,H)).item()
            loop = controller/(np.array(ratios)*s**2)
            S = abs(1/(1+loop))
            T = abs(loop/(1+loop))
            rows.append([w,*S,*T])
        save(method+"_frequency.dat","w Sx Sy Sz Tx Ty Tz",rows)
        print(method,"peak |S|, |T|:",np.max(np.array(rows)[:,1:],axis=0))

    for name, gains, ki in (("LQR",GAINS["LQR"],0.),("LQI",(.4,1.),.025)):
        h,m = simulate("LQR","sustained",.02,gains=gains,integral_gain=ki)
        save(name+"_load.dat","t angle roll torque",[[r[0],r[1],r[4],r[2]] for r in h])
        print(name,"sustained load final angle, roll, peak torque:",h[-1][1],h[-1][4],m[2])


if __name__=="__main__":
    main()
