title: SpikeWM: Decoupling Event-Based Perception from Phase-Space MPC
url: https://zenodo.org/records/24979025
doi: 10.5281/zenodo.24979025
pdf: SpikeWM.pdf
year: 2026
date: 2026-12-08
type: preprint
badge: Preprint
selected: true
authors: **Mattia Maiorano**
citation_authors: Maiorano, Mattia
venue: Preprint · Zenodo, December 2026
links: [PDF](SpikeWM.pdf), [DOI (Zenodo)](https://doi.org/10.5281/zenodo.24979025), [Preprint & Demo Videos (Zenodo)](https://zenodo.org/records/24979025), [Code (GitHub)](https://github.com/Mattia-Maiorano/SpikeWM), [Code Archive (Zenodo)](https://zenodo.org/records/24973065)

### Highlights
* **Decoupled perception and planning:** Separates a frozen dual-timescale ALIF state estimator (updated once per 20 Hz step) from a compact phase-space surrogate running batched CPU MPPI (768 rollouts/step), sustaining `23.0 ms/step` (`1.74×` faster than Deep GRU) at `22.99 mW` analytical active planning power (`1.93×` lower).
* **Symplectic stabilization and null-space regularization:** Trains the dissipative semi-implicit Euler surrogate offline with contact-window rollouts, symplectic Jacobian alignment, and null-space gauge invariance over the frozen decoder's 26-D null space—cutting unobservable momentum distortion by `66.7%` at zero inference cost.
* **Closed-loop manipulation performance:** Matches parameter-equalized Deep GRU on nominal 31-step 6-DOF tasks (`74.0%` vs. `72.0%`; Continuous RSSM `≤ 10.3%`) while outperforming it under unfiltered `1.0%` background event noise (`+44.0 pp`) and zero-shot `4.80 kg` payload shifts (`+13.3 pp` pooled; higher on `2/3` seeds), it slightly underperforms on longer horizons (`8.3%` vs. `20.0%`, with an absolute difference of `1-2cm`).
* **Mechanistic ablations and bottleneck:** Parameter-matched comparisons (`317.9k` active parameters) isolate adaptive firing thresholds—rather than binary spiking alone—as the driver of contact and noise stability (`+14.0 pp` over LIF, `+14.7 pp` over continuous-rate), while failure analysis pinpoints terminal `SO(3)` orientation error (`59.0%` of failures) as the main bottleneck on 5.0 s articulated transport.

### Abstract
Pairing event-based spiking neural networks with online model predictive control for visual manipulation poses two competing constraints: unrolling spiking recurrence inside parallel planning rollouts exceeds real-time CPU budgets, whereas dense recurrent world models propagate event noise and drift under abrupt loads. We propose SpikeWM, a decoupled spiking world model that separates a dual-timescale spiking state estimator, updated once per control step with fixed weights and adaptive thresholds, from a dissipative phase-space surrogate used for batched CPU Model Predictive Path Integral (MPPI) planning (1.74× faster than Deep GRU). To maintain closed-loop stability across contact impulses and multi-step rollouts, we train the surrogate offline with contact-window, symplectic, and null-space regularization—cutting unobservable null-space momentum distortion by two-thirds at zero inference cost—and close the visual loop through a kinematic trust region. In simulated event-camera 6-DOF manipulation spanning approach and loaded lifting, SpikeWM matches a parameter-equalized Deep GRU on nominal 31-step tasks (74.0% vs. 72.0% success; Continuous RSSM ≤10.3%) at 23.0 ms/step, while outperforming Deep GRU under unfiltered 1.0% background event noise (+44.0 pp) and achieving higher pooled success under zero-shot 4.80 kg payload shifts (+13.3 pp; higher on 2/3 seeds). Parameter-matched ablations against non-adaptive spiking (+14.0 pp) and continuous-rate SpikeWM-Rate (+14.7 pp) baselines isolate threshold adaptation as the main driver of contact and noise stability; failure analysis identifies terminal SO(3) orientation error as the primary remaining bottleneck, where Deep GRU retains an advantage on extended 5.0 s transport (20.0%–22.3% vs. 6.0%–8.3% success rate). Analytical per-operation modeling estimates 22.99 mW during active 20 Hz MPPI, matching SpikeWM-Rate while reducing planning power by 1.93× relative to Deep GRU and 1.84× relative to Continuous RSSM, with near-parity (1.02×) in full-pipeline standby.

### Videos
- Nominal 31-Step PIL | assets/videos/video1_nominal_31step.mp4 | 1.55 s closed-loop approach, palm latch, and loaded lift.
- 1.0% Event Noise (Filter OFF) | assets/videos/video2_noise_1pct_filter_off.mp4 | Zero-shot robustness under unfiltered 1.0% background event noise.
- 4.80 kg Payload OOD | assets/videos/video3_payload_4_80kg_ood.mp4 | Zero-shot payload extrapolation above the 1.20–4.50 kg training range.
- 100-Step Transport (5.0 s) | assets/videos/video4_100step_transport.mp4 | Extended articulated transport with continuous trust-region gating.
- SO(3) Failure Analysis | assets/videos/video5_so3_failure_analysis.mp4 | Terminal SO(3) orientation error bottleneck case.

### BibTeX
```bibtex
@misc{maiorano2026spikewm,
  author    = {Maiorano, Mattia},
  title     = {SpikeWM: Decoupling Event-Based Perception from Phase-Space MPC},
  year      = {2026},
  month     = {dec},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24979025},
  url       = {[https://zenodo.org/records/24979025](https://zenodo.org/records/24979025)}
}
