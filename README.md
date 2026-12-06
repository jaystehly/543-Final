# Spacecraft attitude control | MMAE 543 first draft

Open report.pdf for the first IEEE conference-format draft. The platform is an illustrative rigid body with three ideal torque inputs and full-state sensing. The data are simulated.

## Reproduce the results

From this directory, run:

    node simulate.mjs
    tectonic report.tex

Use Node.js 18 or newer. The simulator has no third-party dependencies. Tectonic may download standard LaTeX packages on its first run. A TeX Live installation with IEEEtran and PGFPlots can also build the paper with pdflatex (run twice).

The script integrates six deterministic nonlinear trajectories and writes metrics.dat, history.dat, PP.dat and LQR.dat. Method PP denotes pole placement. The last two tables feed the time plots. The frequency plot evaluates the analytic sensitivity directly in LaTeX. The manuscript table contains rounded values from metrics.dat; update it after changing simulation parameters.

history.dat reports time in seconds, principal angle in degrees, and torque norm in N m at 0.1 s intervals. metrics.dat reports final settling time (s), RMS angle (degrees), peak torque (N m), and integrated squared torque ((N m)^2 s). Metrics use the full 0.02 s integration grid. The energy column denotes squared torque effort.

The manuscript is a preliminary draft. Wheel saturation, finite momentum capacity, and noisy sensing remain possible extensions.
