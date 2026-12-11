# Conference Abstract v1.0

**Title:** How Much Does the Network Hurt Speech Recognition in IP Telephony? A Pre-Specified Simulation of Codecs and Packet Loss with Two Digit Recognizers  
**Authors and affiliations:** Dmytro S. Melnyk, Valerian A. Shvets — Department of Artificial Intelligence, State University of Information and Communication Technologies, Kyiv, Ukraine  
**Status:** ready for submission  
**Target venue and format requirements:** general format, about 300 words; to be adapted to the requirements of the chosen venue

## Abstract

**Problem:** Speech functions of IP telephony work on audio that has passed through a codec and a packet network, but speech models are mostly evaluated on clean audio. How much the codec and packet loss reduce recognition accuracy, and what simple concealment and training on impaired speech recover, is not measured on the same recordings with independent recognizers.

**Aim / Research Questions:** RQ1 — which codecs reduce the accuracy of a recognizer trained on clean speech; RQ2 — how random and burst packet loss affect accuracy and whether repeating the last frame helps; RQ3 — whether training on impaired speech reduces the loss; RQ4 — processing time against the 150 ms budget of ITU-T G.114. Hypotheses H1 (codecs), H2 (loss) and H3 (training) with thresholds were fixed in a protocol before the main run.

**Methods:** 3,000 recordings of spoken digits (6 speakers, 8 kHz) were passed through 6 codecs and simulated random and burst loss, with and without concealment (21 conditions). Two recognizers were tested leave-one-speaker-out: an MFCC and perceptron model (R1) and pocketsphinx (R2). Differences were estimated with bootstrap intervals and a speaker-sign rule.

**Main verified results:** R1 reached 0.720 on clean audio and 0.723 after G.711; Opus at 6 kbit/s lowered it by 2.9 points (not detected under the speaker rule) and R2 by 11.2. With 30% random loss and no concealment accuracy fell to 0.637 (R1) and 0.357 (R2); repeating the last frame recovered 3.8 and 21.1 points. Training on impaired speech gained 2.9 points on average. All three hypotheses were only partly supported. Median processing time per recording was 0.78 ms (R1) and 5.6 ms (R2).

**Conclusion / Contribution:** Packet loss hurt more than codecs, and concealment helped for both recognizers; the codec effect depended on the recognizer. The work gives a reproducible baseline limited to isolated digits, six speakers and simulated loss without jitter.

**Keywords:** IP telephony; speech recognition; codecs; packet loss concealment; robustness; reproducibility.

**Corresponding manuscript / version:** *How Much Does the Network Hurt Speech Recognition in IP Telephony? A Pre-Specified Simulation of Codecs and Packet Loss with Two Digit Recognizers* — `Short_Manuscript_v1.docx`, v1.0.

**Verified references (if required):** Kumalija and Nakamoto (2022), doi:10.3389/frsip.2022.999457; Fernández-Gallego and Toledano (2022), doi:10.3390/app12031580; Diener et al. (2022), arXiv:2204.05222 (full list in the manuscript).

**Figure / oral presentation plan (if applicable):** one main figure — Figure 2 of the manuscript (accuracy versus packet loss, `research_release_thesis_2_v1/figures/fig_loss.png`); a 5-minute talk: problem → 21 conditions and two recognizers → results by hypothesis → limits.
