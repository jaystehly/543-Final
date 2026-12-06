# Spacecraft attitude control | MMAE 543

Read report.pdf for the six-page IEEE conference paper. study.py is the reference implementation. It simulates both controllers on the same nonlinear plant and generates the tables and time-domain plots used by the paper.

## Rebuild from a fresh checkout

    git clone https://github.com/jaystehly/543-Final.git
    cd 543-Final
    python study.py
    tectonic report.tex

On Windows, py may replace python. The numerical study uses only the Python standard library (verified with CPython 3.14.5). The paper was built with Tectonic 0.17.0. Its first build requires network access to obtain IEEEtran, the TeX Gyre Termes fonts, fontspec, and PGFPlots. The checked-in PDF can be read directly.

## Reproduce a specific experiment

The inputs J0, INITIAL, GAINS and CASES are defined at the top of study.py. simulate(method, case, dt) returns the history and metrics. For example, from the repository root:

    python -c "from study import simulate; print(simulate('LQR','combined',0.02)[1])"

The returned metrics are final settling time (s), RMS pointing angle (deg), peak torque norm (N m), integral of squared torque ((N m)^2 s), and RMS rate-estimation error (deg/s). Use the last metric only when the observer supplies feedback. Nominal LQR should return about 8.82 s and 0.10908 N m. Combined LQR should give 23.90 s and 0.29481 N m. The script prints refinement results for both combined cases.

results/metrics.csv includes the ten runs. results/rows.tex is generated from those metrics. Each results/METHOD_CASE.dat starts with column names. t is seconds, angle is the principal rotation angle in degrees, torque is the command norm in N m, and rateError is the rate-error norm in deg/s. Roll, pitch, yaw are degrees, p, q, r are deg/s and ux, uy, uz are body torques in N m. Case definitions, initialization, integration settings, metric conventions and uncertainty assumptions are given in the paper. The earlier JavaScript study and root .dat files belong to the first draft.

## Nine-minute Week 16 presentation

| Time | Topic and evidence |
| --- | --- |
| 0:00–1:00 | Explain the instrument pointing task, three body torques, desired orientation and 0.2-degree tolerance. |
| 1:00–2:30 | Derive the equilibrium Jacobian and use the six independent input directions and observability rows to justify feedback and estimation. |
| 2:30–4:00 | Compare PP and LQR gains and poles. Explain why the larger LQR angle gain demands more startup torque. |
| 4:00–5:00 | Introduce the attitude-only observer. Explain the effect of zero estimate initialization while the true platform is rotated. |
| 5:00–7:00 | Run python demo.py on a desktop Python installation with Tk. Select nominal, then combined. The replay uses the generated nonlinear trajectories at approximately twice real time. Show the disturbance entering at 10 s and leaving at 15 s. Compare reacquisition time and peak torque. |
| 7:00–8:15 | Use the sensitivity plot and mismatched-inertia results to discuss attenuation and the limits of the nominal stability result. |
| 8:15–9:00 | Summarize the torque/settling trade and what actuator or sensor data would be needed for a hardware design. |

The paper is prepared as an individual project. All plant parameters are simulation assumptions.
