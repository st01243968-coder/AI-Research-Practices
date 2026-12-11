# Conference Abstract v1.0

**Title:** Teaching Image Pattern Recognition with a Simple Neural Network in Google Colab and Interactive Visualization Platforms: How Reliable Are Conclusions Drawn from a Single Run?  
**Authors and affiliations:** Dmytro S. Melnyk, Valerian A. Shvets — Department of Artificial Intelligence, State University of Information and Communication Technologies, Kyiv, Ukraine  
**Status:** ready for submission  
**Target venue and format requirements:** general format, about 270 words; to be adapted to the requirements of the chosen venue

## Abstract

**Problem:** Students who learn neural networks in Google Colab usually run each configuration once and conclude from that single result. How reliable such conclusions are for the tasks of a real teaching notebook (a multilayer perceptron recognising the colour of a circle; 300 images, 60 test images) is unknown.

**Aim / Research Questions:** RQ1 — run-to-run spread of the baseline relative to the test step 1/60; RQ2 — which comparisons assigned to students exceed that spread, and how often a single run misleads; RQ3 — whether a numerical experiment reproduces the principle shown by interactive platforms (a hidden layer is needed for circular data). Pre-registered hypothesis H1′: single-run conclusions are reliable (≥ 0.90 of seeds) for large changes and unreliable (≤ 0.70) for at least three of five small changes.

**Methods:** Nine comparisons (hidden neurons, image size, second hidden layer, noise) were repeated with 30 seeds under two designs (fixed and seed-dependent train/test split). We report accuracy, paired differences with bootstrap intervals, and the share of seeds in which a single-run conclusion matches the 30-run reference. Reproducibility was audited by recomputation and re-training of 19 runs.

**Main verified results:** Baseline accuracy varied widely (SD 0.249 with a fixed split; 5 of 30 runs failed to learn). Single-run conclusions about small changes agreed with the reference in 23–60% of seeds. H1′ was not supported with the fixed split (0.833 < 0.90) and was supported when the split varied (1.000). On two-dimensional circles, accuracy rose from 0.467 (no hidden layer) to 0.996 (8 neurons).

**Conclusion / Contribution:** A single run is a weak basis for conclusions about small parameter changes, and reliability for large changes depends on baseline stability. The work provides a reproducible reliability profile of the notebook; it does not measure student learning.

**Keywords:** neural networks; computer science education; Google Colab; interactive visualization; reproducibility; random seed variance.

**Corresponding manuscript / version:** *Teaching Image Pattern Recognition with a Simple Neural Network in Google Colab and Interactive Visualization Platforms: How Reliable Are Conclusions Drawn from a Single Run?* — `Short_Manuscript_v1.docx`, v1.0.

**Verified references (if required):** Smilkov et al. (2017), arXiv:1708.03788; Sulmont et al. (2019), doi:10.1145/3336124; Bouthillier et al. (2021), arXiv:2103.03098 (full list in the manuscript).

**Figure / oral presentation plan (if applicable):** one main figure — Figure 2 of the manuscript (share of seeds in which a single-run conclusion agrees with the reference; `sprint-07/research_release_thesis_1_v1/figures/fig_pok_designA_en.png`); a 5-minute oral presentation: problem (single runs) → method (30 seeds, two designs) → results (baseline spread, `P_ok`, verdict on H1′) → conclusion and limits (learning outcomes were not measured).
