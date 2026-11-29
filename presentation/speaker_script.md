# 3-Minute Presentation Speaker Script

**Deck:** `presentation/Speed_Misperception_AR_Presentation.pptx`  
**Total Slides:** 6  
**Target Duration:** ~3 minutes (~440 spoken words at ~145 words/minute)  
*(All notes below are also embedded inside each slide's PowerPoint Speaker Notes.)*

---

## Slide 1 — Title Slide `[0:00 – 0:15]` (~15 sec)
> Hello everyone. Today I will give a brief overview of our research on predictive modeling of human speed misperception, share our simulator progress so far, and outline our next steps for dynamic AR peripheral mitigation.

---

## Slide 2 — Project Overview `[0:15 – 0:50]` (~35 sec)
> When drivers travel without checking a speedometer, their perceived speed drifts depending on road geometry and visual surroundings. Tunnels, open bridges, rural highways, and tight urban curves each alter peripheral optical flow, creating a measurable **Speed Gap**—actual speed minus target speed.
>
> Our research has two phases. In **Phase 1**, we quantify and model this Speed Gap across road environments at an 80 km/h target. In **Phase 2**, we will use that model to drive subtle AR peripheral cues in VR to subconsciously correct speed without pulling the driver's eyes off the road.

---

## Slide 3 — Progress: Course & Vehicle Setup `[0:50 – 1:25]` (~35 sec)
> Here is our experimental setup in BeamNG.drive. We mapped and customized a 20-kilometer route on the Tokyo Shuto Expressway C1, segmented into six environmental zones—including tunnels, bridges, rural expressways, and dense urban roads—totaling over 4,400 ground-truth points.
>
> We standardized on the Bruckell Bastion and built a custom in-game key toggle: pressing **G** instantly hides or shows both the analog speedometer and RPM needles along with the digital readout. This lets participants do a short 80 km/h calibration drive first, then switch seamlessly into the blind test.

---

## Slide 4 — Progress: Telemetry & Analysis Pipeline `[1:25 – 2:00]` (~35 sec)
> To collect and process trials automatically, we built an end-to-end telemetry pipeline. A native BeamNG protocol streams speed, position, throttle, brake, and steering angle over UDP at 10 Hz. Our Python runner snaps the vehicle to the route in real time using a 2D KDTree and auto-stops at the 20-kilometer finish line.
>
> Below are sample outputs from a pilot validation run showing our longitudinal speed profile with zone shading and the zone-by-zone Speed Gap boxplot. The pipeline also generates throttle, steering curvature, and cohort-averaged plots automatically.

---

## Slide 5 — Phase 2: Dynamic AR Implementation Plan `[2:00 – 2:40]` (~40 sec)
> Looking ahead to Phase 2, our goal is to mitigate speed misperception using dynamic AR peripheral visual cues inside a VR headset. As shown on the left, the driver's central field of view stays completely clear; subtle optical-flow cues appear only in the left and right periphery. When the model predicts over-speeding, cue flow speeds up to nudge the driver to ease off—and slows down if they under-speed.
>
> On the right is the closed-loop architecture: live telemetry feeds our Phase 1 predictive model, which modulates an OpenXR or SteamVR peripheral overlay in real time.

---

## Slide 6 — Roadmap & Next Steps `[2:40 – 3:00]` (~20 sec)
> To summarize our roadmap: our simulator environment, gauge toggle, and 10 Hz analysis pipeline are complete. Next, we will recruit participants to collect our baseline blind-driving dataset, fit the predictive model linking Speed Gap to road zones and steering demand, and finally evaluate how effectively dynamic AR peripheral cues reduce speed drift. Thank you—I am happy to take any questions.
