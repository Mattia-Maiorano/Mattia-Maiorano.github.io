## [SpikeWM](https://github.com/Mattia-Maiorano/SpikeWM)
tier: core
context: Preprint · Zenodo & GitHub
badge: Code
preprint_url: https://zenodo.org/records/24979025
stack: PyTorch, ALIF / SNN, MPPI, Symplectic Euler, 2026
thesis: Decouples a frozen dual-timescale ALIF spiking state estimator (`20 Hz`) from a dissipative phase-space surrogate for batched CPU MPPI (`768` rollouts/step).
- **Systems & Regularization:** Trained offline with contact-window rollouts, symplectic Jacobian alignment, and null-space gauge invariance over the frozen decoder's 26-D null space—sustaining `23.0 ms/step` (`1.74×` faster than Deep GRU) at `22.99 mW` active planning power.
- **Closed-Loop Outcome:** Matches Deep GRU on nominal 31-step 6-DOF tasks (`74.0%` vs. `72.0%`; Continuous RSSM `≤ 10.3%`) while outperforming it under unfiltered `1.0%` background event noise (`+44.0 pp`) and zero-shot `4.80 kg` payload shifts (`+13.3 pp` pooled).

## [Fiber-Gauge Dynamics](https://github.com/Mattia-Maiorano/fiber-gauge-dynamics)
tier: core
context: Follow-up to SpikeWM
badge: Code
figure: assets/cover_cards/null_gauge.jpeg
figure_alt: Double pendulum and coupled Van der Pol phase portrait for Fiber-Gauge Dynamics
stack: PyTorch, Float64, v0.2.1, 2026
thesis: Isolates null-space gauge invariance in decoupled latent dynamical models with frozen nonlinear decoders (`D = 32 → d = 4`).
- **Numerical Precision:** Implemented exact `float64` Modified Gram–Schmidt projectors to evaluate `null_finite` regularization across 5 seeds and 100-step rollouts on planar double pendulum and coupled Van der Pol oscillators.
- **Key Finding:** Cuts null-space distortion sharply (`0.2013` vs. `0.4689` on double pendulum; `0.0076` vs. `0.0114` on Van der Pol), while increasing autonomous open-loop MSE (`1.477` vs. `1.175` and `0.0433` vs. `0.0044`)—pinpointing external contact impulses and payload shifts as the regime where null-space invariance pays off.

## [Clumsy Dishwasher](https://github.com/Mattia-Maiorano/clumsy-dishwasher)
tier: core
context: MSc Project
badge: Code
figure: assets/cover_cards/robot_arm.jpeg
figure_alt: Articulated robotic arm for Clumsy Dishwasher teleoperation stack
stack: ROS 2, C++, MuJoCo, PyQt6, v0.14.0, 2026
thesis: Multimodal teleoperation stack for handling fragile tableware in first-person view without haptic hardware.
- **Control & Interface:** Maps voice input (`Faster-Whisper`) to 3D direction and RMS energy to speed, `MediaPipe` 5-finger curl to continuous grip force, and renders a PyQt6 force-halo cockpit over a `100 Hz` C++ adaptive DLS inverse-kinematics controller.
- **Real-Time Simulation:** Closed-loop `500 Hz` MuJoCo physics simulation preventing both Coulomb slip and tableware breakage via visual breakage-threshold feedback.

## CrossView Part Matching
tier: systems
context: Academic Challenge (AML 2026/27)
badge: Private
figure: assets/cover_cards/cross_view.jpeg
figure_alt: Cross-view semantic correspondence between two views of a kettle
stack: PyTorch, DINOv2 / DINOv3, Spatial Softmax, 2026
thesis: Cross-view semantic correspondence and affordance mapping pipeline pairing a frozen DINOv2/DINOv3 backbone with a hybrid affordance decoder.
- **Architecture:** Combines 4-head cross-attention, a convolutional pyramid, and Spatial Softmax, refined with multi-scale TTA and Layer-11 feature blending.
- **Quantitative Outcome:** Lifts zero-shot DINOv2 from `50.20%` PCK@0.10 (`26.10%` PCK@0.05) to `70.14%` (`56.16%` PCK@0.05), reaching `70.96%` PCK@0.10 (`-10.5%` mean pixel error: `39.03 px` vs. `41.95 px`).

## [M.A.R.K. — Anti-Occlusion Face Verification](https://github.com/Mattia-Maiorano/MARK-anti-occlusion-face-verification)
tier: systems
context: MSc Project
badge: Code
figure: assets/cover_cards/mark.jpeg
figure_alt: Hat, sunglasses, and coat silhouette illustrating occluded face verification for M.A.R.K.
stack: OpenCV, ONNX, 2025
thesis: Occlusion-aware biometric verification system combining 4-zone anatomical slicing, YCrCb/Sobel exposure estimation, and learned score-level gating.
- **Rejection Gating:** Adaptive rejection gate (`68.6%` FTA) intercepts `485` of `1,176` degraded impostors on ChokePoint that bypassed the holistic CNN baseline.
- **Verification Outcome:** Reduces EER over the holistic CNN baseline on clean (`1.58%` vs. `2.33%`), upper-occluded (`9.25%` vs. `10.00%`), and dual-occluded faces (`32.95%` vs. `42.00%`).

## [Multicore DNA Sequencing](https://github.com/Mattia-Maiorano/Multicore-DNA-Sequencing)
tier: systems
context: BSc Project (Sapienza)
badge: Code
figure: assets/cover_cards/dna.jpeg
figure_alt: DNA double helix illustration for Multicore DNA Sequencing
stack: C++, CUDA, MPI, OpenMP, 2025
thesis: Parallel DNA sequence sampling implementations for Multicore Programming (A.Y. 2024/2025), comparing shared-memory OpenMP against hybrid CUDA + MPI.
- **Shared-Memory & Single-GPU:** OpenMP with `reduction` reaches `10.5×–11×` speedup on 16 threads (`100k` sequence / `10k` patterns); single-process CUDA with pinned memory achieves `58.10×` speedup (`13.46 s` → `0.23 s` on `100k`/`100k`) and `24.14×–26.06×` on asymmetric workloads.
- **Multi-GPU Scaling:** Adds `1.54×–2.23×` multi-GPU scaling across two MPI processes using `MPI_Reduce`.
