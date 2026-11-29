# 5-Minute Presentation Speaker Script (Google Slides)

**Google Slides Deck:** https://docs.google.com/presentation/d/1qwRNDPHPfH5-jFe2WOtuV5YQt5orJaKMTFuhKdNiD6k/edit  
**Total Slides:** 12  
**Target Duration:** ~5 minutes (~730 spoken words at ~145 words/minute)  
*(All speaker notes below are also embedded directly inside each slide's Google Slides Speaker Notes.)*

---

## Slide 1 — Title `[0:00 – 0:15]` (~15 sec)
> Hello everyone. Today I am presenting our research on human speed misperception in driving simulation and our plan to mitigate it using peripheral AR visual cues.

---

## Slide 2 — Contents `[0:15 – 0:30]` (~15 sec)
> Here is today's agenda. I will begin with a quick project overview and our proposed method, then show our current simulator and data pipeline progress—including speed, throttle, and steering analysis—followed by our future AR work, limitations, and a short summary.

---

## Slide 3 — Project Overview `[0:30 – 1:05]` (~35 sec)
> When drivers travel without checking a speedometer, their perceived speed often drifts depending on surrounding road geometry. Enclosed tunnels, open bridges, rural highways, and dense urban streets each shift peripheral optical flow differently, causing unintentional speeding or slowing.
>
> We quantify this error with the **Speed Gap**: actual vehicle speed minus a target speed of 80 kilometers per hour. Our goal is to measure baseline speed misperception on a standardized route, add constantly present AR peripheral cues in VR, and re-test on the same map to see whether speed perception improves.

---

## Slide 4 — Proposed Method `[1:05 – 1:40]` (~35 sec)
> Our experimental protocol uses a direct within-subjects comparison across four stages. First, participants complete a three-to-five-minute preparation drive on a separate practice road with gauges visible, so they get used to the controls and learn what 80 kilometers per hour looks and feels like.
>
> Second, they drive our 20-kilometer Tokyo C1 test course in a blind cockpit with both speedometer and RPM needles hidden to capture baseline Speed Gap. Third, they repeat the exact same 20-kilometer map with constantly present AR peripheral cues enabled. Finally, we compare Speed Gap, throttle, and steering behavior before and after.

---

## Slide 5 — Current Progress: Course & Vehicle Setup `[1:40 – 2:10]` (~30 sec)
> Looking at our progress so far: we customized and mapped a 20-kilometer route on the Tokyo Shuto Expressway C1 in BeamNG.drive. On the left are actual simulator views of our core environments—tunnel, bridge, rural expressway, and urban road—and on the right is our ground-truth 2D course map with over 4,400 annotated centerline points across six zones.
>
> We standardized on the Bruckell Bastion and built a live in-game toggle on the **G** key, which instantly hides or shows the 3D speedometer needle, RPM needle, and center digital speed readout without reloading.

---

## Slide 6 — Current Progress: Telemetry Pipeline `[2:10 – 2:35]` (~25 sec)
> To automate trials and post-processing, we built a native 10-hertz UDP telemetry pipeline inside BeamNG.drive. Our Python runner receives live vehicle position, speed, throttle, brake, and steering angle, snaps the vehicle to the route in under a millisecond via a 2D KDTree, and automatically terminates at the 20-kilometer finish line.
>
> All participant logs feed into an automated analysis suite that generates individual and cohort-averaged figures.

---

## Slide 7 — Current Progress: Speed & Zone Gap Analysis `[2:35 – 3:00]` (~25 sec)
> Here are sample outputs from a pilot validation run verifying our speed analysis pipeline. On the left is the 20-kilometer longitudinal speed profile against the dashed 80-kilometer-per-hour target line, shaded by environmental zone.
>
> On the right is the zone-by-zone Speed Gap boxplot, separating over-speeding above zero from under-speeding below zero so we can immediately pinpoint which road environments cause the largest drift.

---

## Slide 8 — Current Progress: Throttle Profile `[3:00 – 3:25]` (~25 sec)
> Alongside speed, our pipeline plots the driver's longitudinal throttle input from 0 to 100 percent across the entire 20-kilometer course.
>
> Tracking throttle modulation helps us distinguish steady cruising behavior from corrective surges or hesitation—especially at zone transitions like entering tunnels or exiting bridges onto surface streets.

---

## Slide 9 — Current Progress: Steering Angle Profile `[3:25 – 3:50]` (~25 sec)
> We also log and visualize steering wheel angle in degrees relative to neutral across the full route.
>
> This lets us compare straight high-speed expressway sections—where steering stays close to zero—against curved segments and urban roads with frequent steering demand, helping us check whether road curvature correlates with perceived speed drift.

---

## Slide 10 — Future Work: AR Peripheral Cue Implementation `[3:50 – 4:25]` (~35 sec)
> For our future work, our plan follows three clear steps. First, we will collect initial baseline speed misperception data from participants on the Tokyo C1 map with no AR cues.
>
> Second, we will add constantly present AR peripheral cues inside a VR headset—as illustrated on the left, keeping the central road view completely clear while providing a steady peripheral visual speed reference along the left and right edges. Third, we will re-measure speed misperception on the exact same 20-kilometer map with these AR cues active to evaluate whether speed control improves.

---

## Slide 11 — Limitations `[4:25 – 4:45]` (~20 sec)
> There are four main limitations to note. First, simulator driving lacks physical vestibular and G-force cues, increasing reliance on visual feedback. Second, testing on the same 20-kilometer course before and after AR can introduce route-learning effects, which we plan to address through counterbalancing or washout spacing.
>
> Third, the track has no AI traffic, isolating road geometry from traffic pacing. Fourth, testing is standardized to one vehicle and an 80-kilometer-per-hour baseline.

---

## Slide 12 — Summary `[4:45 – 5:00]` (~15 sec)
> To summarize: our 20-kilometer mapped Tokyo C1 course, Bruckell Bastion live gauge toggle, and 10-hertz speed, throttle, and steering analysis pipeline are complete. Next, we will collect baseline misperception data, add constantly present AR peripheral cues in VR, and evaluate improvement on the same map. Thank you—I am happy to take any questions.
