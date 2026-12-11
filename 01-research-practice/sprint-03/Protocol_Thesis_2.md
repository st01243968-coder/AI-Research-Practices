# Experimental Protocol — Speech Digit Recognition over Simulated IP-Telephony Channels

Fixed before the main run (2026-12-09). The pilot runs listed in section 9 were used only to check that the code and tools work.

## 1. Problem and scope

A review of AI functions in IP telephony names two open problems for speech functions: accuracy on real calls (codecs, packet loss) and delay. We test the first one on a small, fully reproducible task: recognition of spoken digits, which is the typical content of an IVR dialog (PIN, account number, menu choice). We also measure the processing delay (second problem) descriptively. Scope: one data set, two recognizers, simulated channel. We do not use real calls and do not test large language models.

## 2. Data

Free Spoken Digit Dataset (FSDD), git commit `26eb9aaf76e81b692f806f9140c2d2777410d7a1`: 3,000 recordings, digits 0–9, 6 speakers (george, jackson, lucas, nicolas, theo, yweweler), 50 recordings per digit and speaker, 8 kHz, 16 bit, mean duration about 0.55 s. License CC BY-SA 4.0. The data are not modified or redistributed in our package; the commit is cited.

## 3. Test channel conditions (21)

| Group | Conditions | Processing |
|---|---|---|
| clean | `clean` | original recording |
| codecs, no loss (6) | `pcmu`, `pcma`, `g726_32`, `gsm`, `opus_12`, `opus_6` | encode and decode with ffmpeg: G.711 mu-law, G.711 A-law, G.726 32 kbit/s, GSM-FR 13 kbit/s, Opus 12 and 6 kbit/s (VoIP mode, 8 kHz) |
| i.i.d. loss (10) | `iid{2,5,10,20,30}_{none,rep}` | after the `pcmu` round trip, the signal is cut into 20 ms frames (160 samples, one RTP packet each); each frame is lost independently with the given percent |
| burst loss (4) | `ge{10,20}_{none,rep}` | the same, with a two-state Gilbert–Elliott process; mean loss 10% or 20%, mean burst length 3 frames (loss in the bad state 100%, no loss in the good state) |

Concealment: `none` fills a lost frame with zeros. `rep` repeats the last received frame with gain 1.0 for the first lost frame, 0.5 for the second, and zeros from the third consecutive lost frame (a simplified waveform substitution in the spirit of G.711 Appendix I). A lost first frame is zero-filled. Loss patterns are seeded by `crc32(recording name | condition)`, so every run produces the same patterns, and `none` and `rep` of a pair use the same lost frames. The simulation is a simplification: loss is applied to decoded G.711 audio, not to packets of every codec, and delay variation (jitter) is not simulated.

## 4. Recognizers

**R1 (own, trained).** 13 MFCC per 25 ms frame (hop 10 ms, 26 mel filters, 100–3999 Hz, pre-emphasis 0.97), per-utterance mean–variance normalization, averaging in 8 equal time segments (104 values), standardization, then a multilayer perceptron (scikit-learn `MLPClassifier`, hidden layers 128 and 64, ReLU, Adam, L2 weight 0.001, up to 300 iterations). Leave-one-speaker-out: 6 folds; in each fold the model is trained on 5 speakers and tested on the sixth. 5 random initializations (seeds 0–4) per fold and training type.
- `T0`: trained on clean recordings only.
- `T1`: trained on clean recordings plus 2 copies of each training recording, each processed by a condition drawn uniformly from the 20 non-clean conditions (seeded).

**R2 (third-party, pretrained, no training on FSDD).** pocketsphinx 5 with its English (en-us) acoustic model and a grammar that allows exactly one of the ten digit words; the 8 kHz audio is resampled to 16 kHz. No recognition result counts as an error. R2 is a secondary check of the conclusions on R1.

The design of R1 (number of segments, deltas, layer sizes) was compared on two speakers (george, theo) in the pilot, see section 9; no variant was clearly better, and the simplest one was kept.

## 5. Metrics

Primary: accuracy (share of correctly recognized recordings). For R1 the accuracy of a recording is the share of the 5 initializations that recognized it correctly. The unit of analysis is the recording (3,000). Paired difference to a reference condition: per-recording difference of accuracies. Intervals: 95% percentile bootstrap over recordings (10,000 resamples, seed 20261209). Because recordings of one speaker are not independent, a difference is called **detected** only if (i) the interval excludes 0, and (ii) the sign of the difference is the same in at least 5 of the 6 speakers. A difference is **practically relevant** if its size is at least 2 percentage points (pp).

Delay: per-utterance processing time of R1 (features and recognition, single thread, one recording at a time), median and 95th percentile over the 3,000 recordings, together with the mean utterance duration. It is reported against the ITU-T G.114 value of 150 ms for one-way delay; no hypothesis is tested.

## 6. Research questions and hypotheses

- **RQ1.** Which codecs reduce the accuracy of a recognizer trained on clean speech?
- **RQ2.** How does packet loss affect accuracy, and does simple concealment help?
- **RQ3.** Does training with simulated channel conditions reduce the loss of accuracy?
- **RQ4.** How large is the processing delay of the recognizer compared with the delay budget?

**H1 (codecs; R1, T0).** (a) For `pcmu` and `pcma`, there is no detected drop of at least 2 pp relative to `clean`. (b) For at least one of `g726_32`, `gsm`, `opus_12`, `opus_6`, there is a detected drop of at least 2 pp. Verdict: SUPPORTED if (a) and (b); PARTIAL if one of them; NOT_SUPPORTED if neither.

**H2 (packet loss; R1, T0).** (a) `iid10_none` is detected and at least 10 pp below `clean`. (b) Mean accuracy does not increase by more than 1 pp from one level to the next along `pcmu` → `iid2_none` → `iid5_none` → `iid10_none` → `iid20_none` → `iid30_none`. (c) `iid10_rep` is detected and at least 2 pp above `iid10_none`. Verdict: SUPPORTED if (a), (b) and (c); PARTIAL if one or two; NOT_SUPPORTED if none.

**H3 (training with impaired speech; R1, T1 against T0).** (a) The mean accuracy over the 14 loss conditions is at least 5 pp higher for T1, detected. (b) On `clean`, T1 is not more than 1 pp below T0 (mean difference ≥ −1 pp). Verdict: SUPPORTED if (a) and (b); PARTIAL if one; NOT_SUPPORTED if neither.

**Secondary check with R2.** H1 and H2 are evaluated in the same way for R2 (no training); the check is "consistent" if the verdict is the same as for R1 and "not consistent" otherwise. R2 is not used for H3.

The thresholds (2 pp, 10 pp, 5 pp, 1 pp) are conventional and not derived from theory. They are not changed after the run.

## 7. Threats to validity (known in advance)

Only 6 speakers, isolated digits, English, 8 kHz studio-like recordings, not real calls. Simulated loss and concealment, no jitter, no loss for codecs other than G.711. Modest recognizers: the accuracy on clean speech is not near 100%, so the room for drops is smaller. In `T1` the training conditions include the test conditions. Bootstrap over recordings ignores speaker clustering, which the speaker-sign rule only partly corrects. Latency is measured on one CPU, with no network.

## 8. Reproducibility

Code, seeds, data commit and software versions are stored with the results (`environment.json`); a manifest with SHA-256 lists all result files; a separate script recomputes the tables from the raw predictions, and a sample of conditions is re-run and compared.

## 9. Pilot (not part of the results)

On 2026-12-09, before the main run: R1 with clean training on two held-out speakers gave 0.65 (george) and 0.87 (theo); four feature and layer variants were within 0.03 of each other; R2 on 120 clean recordings gave 0.675 with 5.5 ms per recording. These numbers are not used in the analysis.
