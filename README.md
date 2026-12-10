# Spacecraft attitude control | MMAE 543

Read report.pdf for the seven-page IEEE conference paper. study.py is the reference implementation. It simulates both controllers on the same nonlinear plant and generates the tables and time-domain plots used by the paper.

## Rebuild from a fresh checkout

    git clone https://github.com/jaystehly/543-Final.git
    cd 543-Final
    python -m pip install numpy==2.5.5
    python study.py
    python comparisons.py
    tectonic report.tex

On Windows, py may replace python. The main nonlinear simulation uses only the Python standard library (verified with CPython 3.14.5). The paper was built with Tectonic 0.17.0. Its first build requires network access to obtain IEEEtran, the TeX Gyre Termes fonts, fontspec, and PGFPlots. The checked-in PDF can be read directly.

## Reproduce a specific experiment

The inputs J0, INITIAL, GAINS and CASES are defined at the top of study.py. simulate(method, case, dt) returns the history and metrics. For example, from the repository root:

    python -c "from study import simulate; print(simulate('LQR','combined',0.02)[1])"

The returned metrics are final settling time (s), RMS pointing angle (deg), peak torque norm (N m), integral of squared torque ((N m)^2 s), and RMS rate-estimation error (deg/s). Use the last metric only when the observer supplies feedback. Nominal LQR should return about 8.82 s and 0.10908 N m. Combined LQR should give 23.90 s and 0.29481 N m. The script prints refinement results for both combined cases.

results/metrics.csv includes the ten runs. results/rows.tex is generated from those metrics. Each results/METHOD_CASE.dat starts with column names. t is seconds, angle is the principal rotation angle in degrees, torque is the command norm in N m, and rateError is the rate-error norm in deg/s. Roll, pitch, yaw are degrees, p, q, r are deg/s and ux, uy, uz are body torques in N m. Case definitions, initialization, integration settings, metric conventions and uncertainty assumptions are given in the paper. The earlier JavaScript study and root .dat files belong to the first draft.

## Design comparisons and presentation

comparisons.py uses NumPy for the 12-state eigenvalues and the dynamic observer-loop return ratio. The nonlinear sweeps reuse study.simulate. In results/, the trade files record natural frequency, measured peak torque, settling time and squared effort. The band files record observer pole, settling time, peak torque and rate-error RMS. Frequency files report per-axis magnitudes for S and T on a 401-point grid in rad/s. Poles are stored as real and imaginary parts in inverse seconds. The load files compare LQR and LQI with sustained torque, with angle and roll in degrees. The supplemental paper sections and their plotting macros are in comparison_analysis.tex and comparison_plots.tex.

Present Spacecraft_Attitude_Control.pptx in Presenter View, or use presentation.pdf. The 11-slide talk is paced to finish at 9:35 including the demo. The equal-peak comparison and observer-loop sensitivity plots are slides 8 and 9. At 7:30 on slide 10, switch to the repository terminal and run python demo.py. Replay the combined case, point out the initial torque peak and the pulse from 10 to 15 seconds, then return to slide 11 at 8:50. That slide contains the fallback trajectory and limitations. Timed cues are embedded in PowerPoint and in presentation.tex. To rebuild the slide PDF run tectonic presentation.tex after generating the results.

The paper is prepared as an individual project. All plant parameters are simulation assumptions.
