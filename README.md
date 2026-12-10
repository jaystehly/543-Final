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

Present Spacecraft_Attitude_Control_Themed.pptx in Slide Show or Presenter View. The 11-slide talk runs about nine minutes. Use presentation_script.md to rehearse or read the embedded speaker notes. On slide 10, use Insert > Pictures > This Device to place your GIF over the editable 16:9 box. The scenario and comparison values are on the right. The original interactive replay is available through python demo.py.

In the interactive demo, choose a scenario and click **Export GIF** to save its full 40-second simulation as a roughly 20-second animation. The export uses the same chart renderer as the demo window and works at any point in the replay. Both the window and GIF export require Pillow (`python -m pip install Pillow`). You can also export without opening Tk:

    python demo.py --case combined --export-gif combined_simulation.gif

To rebuild the presentation after generating simulation results:

    python -m pip install Pillow PyMuPDF python-pptx
    tectonic presentation.tex
    python export_presentation.py

The LaTeX source contains the editable slide content. The PowerPoint packages the rendered slides and speaker notes, with editable scenario information and a GIF insertion area on slide 10.

The paper is prepared as an individual project. All plant parameters are simulation assumptions.

