## [Fiber-Gauge Dynamics](https://github.com/Mattia-Maiorano/fiber-gauge-dynamics)
meta: Research Follow-Up · PyTorch · v0.2.1 · 2026

Follow-up study to *SpikeWM* isolating null-space gauge invariance in decoupled latent dynamical models with frozen nonlinear decoders ($D = 32 \to d = 4$), implemented with exact `float64` Modified Gram–Schmidt projectors. Across 5 seeds and 100-step rollouts on planar double pendulum and coupled Van der Pol oscillators, `null_finite` cuts null-space distortion sharply (`0.2013` vs. `0.4689` on double pendulum; `0.0076` vs. `0.0114` on Van der Pol), yet degrades long-horizon open-loop MSE (`1.477` vs. `1.175` and `0.0433` vs. `0.0044`). Without external contact impulses or payload shifts, enforcing null-space invariance over-constrains autonomous dynamics clarifies the regime where the regularizer pays off.

## [Clumsy Dishwasher](https://github.com/Mattia-Maiorano/clumsy-dishwasher)
meta: MSc Project · ROS 2 / C++ / MuJoCo · v0.14.0 · 2026

Multimodal teleoperation stack for handling fragile tableware in first-person view without haptic hardware. Voice input (Faster-Whisper) maps continuous semantics to 3D direction and RMS energy to speed, while MediaPipe extracts a 5-finger curl index to command continuous grip force. To prevent both Coulomb slip and breakage, a PyQt6 cockpit renders a visual force substitute (color-coded halo and breakage threshold) over a 100 Hz C++ adaptive DLS inverse-kinematics controller and a 500 Hz MuJoCo simulation.

## CrossView Part Matching
meta: Academic Challenge (AML 2026/27) · PyTorch · Private Repo · 2026

Cross-view semantic correspondence and affordance mapping pipeline pairing a frozen DINOv2/DINOv3 backbone with a hybrid affordance decoder (4-head cross-attention, convolutional pyramid, and Spatial Softmax). Lifts zero-shot DINOv2 from `50.20%` PCK@0.10 (`26.10%` PCK@0.05) to `70.14%` (`56.16%` PCK@0.05), reaching `70.96%` PCK@0.10 with multi-scale TTA and Layer-11 blending (`-10.5%` mean pixel error: `39.03 px` vs. `41.95 px`).

## [M.A.R.K. — Anti-Occlusion Face Verification](https://github.com/Mattia-Maiorano/MARK-anti-occlusion-face-verification)
meta: MSc Project · OpenCV / ONNX · 2025

Occlusion-aware biometric verification system combining 4-zone anatomical slicing, YCrCb/Sobel exposure estimation, and learned score-level gating. On ChokePoint, it reduces EER over a holistic CNN baseline on clean (`1.58%` vs. `2.33%`), upper-occluded (`9.25%` vs. `10.00%`), and dual-occluded faces (`32.95%` vs. `42.00%`), where an adaptive rejection gate (`68.6%` FTA) intercepts `485` of `1,176` degraded impostors that bypassed the baseline.

## [Multicore DNA Sequencing](https://github.com/Mattia-Maiorano/Multicore-DNA-Sequencing)
meta: BSc Project (Sapienza) · C++ / CUDA / MPI · 2025

Parallel DNA sequence sampling implementations for Multicore Programming (A.Y. 2024/2025), comparing shared-memory OpenMP against hybrid CUDA + MPI. OpenMP with `reduction` reaches `10.5×–11×` speedup on 16 threads (`100k` sequence / `10k` patterns). Single-process CUDA with pinned memory achieves `58.10×` speedup (`13.46 s` → `0.23 s` on `100k`/`100k`) and `24.14×–26.06×` on asymmetric workloads, adding `1.54×–2.23×` multi-GPU scaling across two MPI processes with `MPI_Reduce`.
