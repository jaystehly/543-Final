# Spacecraft attitude control rehearsal script

**Target finish: 9:00, including the GIF.** Insert your GIF on slide 10 before rehearsing. The 0–40 s replay takes about 20 seconds at twice simulation speed.

## 1. Opening (0:00–0:35)

> Imagine the spacecraft has to keep its pointing error under 0.2 degrees before an instrument can resume observing. The question is how quickly we can recover that accuracy and how much torque it takes. I compare pole placement and LQR, then test how the chosen tunings behave when inertia is uncertain and body rates must be estimated.

## 2. Spacecraft model (0:35–1:25)

*Point to the inputs, then the cross product.*

> We command one torque about each of three body axes. The output is roll, pitch, and yaw relative to a fixed inertial target. The six states also include the three body rates. The cross product couples the axes during rotation. Every run starts at eight degrees roll, minus five degrees pitch, and three degrees yaw, with zero rates. The simulations retain these nonlinear equations and use ideal torque inputs.

## 3. Linearization and structural analysis (1:25–2:15)

*Point first to the lower block of B, then to the upper-right block of A.*

> At the target, each angle rate equals the corresponding body rate to first order. The gyroscopic term is quadratic in rate, so it drops out of the linearization. Torque changes rate, then rate changes angle. Without feedback, a small rate makes the angle drift. The controllability and observability matrices both have rank six. That lets us control all six states and recover rates from attitude measurements near the target.

## 4. Controller design and stability (2:15–3:20)

*Point to each row, then to the poles.*

> Pole placement starts with chosen dynamics. I used a critically damped baseline at minus 0.4 per second on each axis. LQR starts with a cost on angle error, rate, and commanded acceleration. The chosen weights give a natural frequency of 0.5 radians per second and a damping ratio of about 0.866, so this tuning is faster and slightly underdamped. Those were illustrative choices. A mission requirement would give us a basis for selecting them. Both sets of closed-loop poles have negative real parts, which establishes local exponential stability for the nonlinear pointing equilibrium.

## 5. Nominal results (3:20–4:15)

*Point left at the two decay curves, then right at peak torque.*

> With the original gains, LQR settles in 8.82 seconds and pole placement in 14.70. Settling means the error enters the 0.2 degree band and stays there. LQR requires about 56 percent more peak torque and more than twice the integrated squared torque. The original LQR starts with a higher natural frequency and lower damping, so these numbers describe two specific tunings. We will control for the torque difference in a moment.

## 6. Torque pulse (4:15–5:00)

*Point to the pulse window on the time axis.*

> Both controllers get the same unexpected torque from ten to fifteen seconds. On the left you can see the pointing error rise again. The plot on the right shows only the torque the controller commands. After the pulse ends, the original LQR tuning needs 7.46 seconds to settle and the pole-placement tuning needs 12.14 seconds. Both recover from this finite disturbance.

## 7. Observer (5:00–5:50)

*Point to the spike in rate estimation error.*

> Here only attitude is measured. The Luenberger observer predicts the motion from the commanded torque and corrects its estimate using the attitude measurement. The true and estimated rates start at zero, but the estimated angle also starts at zero while the spacecraft is tilted. That initial angle difference drives the rate estimate and creates the spike. The observer poles are at minus two per second, and the numerical closed-loop poles remain stable. The observer increases LQR peak torque from about 0.109 to 0.295 newton-meters.

## 8. Matched peak torque (5:50–6:45)

*Point to the two markers near 0.070 newton-meters.*

> This sweep answers a fairer question. At each natural frequency we compare two damping ratios, and here both responses have the same measured peak torque and the same natural frequency. Lower damping settles in 11.02 seconds, versus 14.70 for critical damping, and uses about sixteen percent more integrated squared torque. This is a damping and effort trade for this maneuver and tolerance. Pole placement can choose the LQR poles. If the two methods give the same feedback gain, they give the same commands and response under the same conditions.

## 9. Unequal-inertia sensitivity (6:45–7:30)

*Point to the pitch sensitivity hump.*

> This plot shows the attitude-only loop with unequal inertias. The observer uses the nominal model, but each real axis responds differently to torque. Pitch produced the largest sampled sensitivity, 1.52 for LQR versus 1.44 for pole placement. Both designs still have all twelve numerical poles in the left half-plane at this particular mismatch. The peaks show that some disturbance frequencies can still be amplified.

## 10. Combined simulation (7:30–8:15)

*With your GIF inserted, point first to startup torque, then to the pulse interval and final entry into tolerance.*

> This replay combines attitude-only sensing, unequal inertias, and the external torque pulse. At startup, look at commanded torque. The biggest demand comes while the observer corrects its initial estimate. Now watch pointing error as the pulse acts from ten to fifteen seconds. After the pulse, both recover. LQR settles at 23.90 seconds and pole placement at 28.74. Their peak commands are 0.295 and 0.255 newton-meters.

*If the GIF does not play, give the same numbers from the slide, then use the completed curve on slide 11.*

## 11. Conclusion (8:15–9:00)

*Point to the completed combined-case curves.*

> My conclusion is that damping and torque budget drive the decision. The original LQR tuning recovers sooner but draws more torque, and the matched comparison shows what lower damping buys at the same peak. The observer startup sets the largest demand in the combined run. Before selecting flight hardware I would check wheel torque, momentum capacity, and sensor noise. These results apply to the modeled spacecraft and the tested conditions. Thank you.
