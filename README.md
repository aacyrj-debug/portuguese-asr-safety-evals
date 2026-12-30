# Portuguese ASR Safety Evals — release candidate
A reproducible non-clinical evaluation of safety-relevant transcription failures in Brazilian Portuguese: numbers, corrections, negation, and overlapping voices. This is an exploratory engineering study, not medical evidence or production software.

## What was actually tested
On 2026-12-30, 40 synthetic WAV cases (80 engine calls) were evaluated with local ASR configurations: Cohere Nano Q8_0 Portuguese verbatim and faster-whisper 1.2.1 Base int8, Portuguese beam 5. Four CPU threads; a file-level Silero VAD was used, not an overlap detector. See RESULTS.md. **The existing workflow failed the proposed safety criteria.** The aggregate results are historical; the release tests do not replay those ASR calls.

## Recreate the 26 new cases
Python 3 standard library only for fixture construction and transcript comparison. Put 13 user-controlled, explicitly authorized mono signed 16-bit 16 kHz PCM WAV clips in a new directory named partes: 1a.wav through 6b.wav and h.wav, following the text in partes.json. Use your own recordings or locally licensed synthetic voices. The listed Windows voice names document the original generation only; Microsoft-generated WAV files and voice models are deliberately excluded because redistribution permission was not established. No original clips, trained models, executable launchers, host information, patient records, raw logs or private data are distributed.

From a fresh working directory with the files, create empty directories partes, stems, novos; fill partes; run python montar.py. The script refuses overwriting outputs. It requires speech clips longer than 0.8s after trimming; it creates 24 paired mixes, 48 stems, a deterministic noise control (seed 3012), a hesitation control and interval/energy metadata. Source timings are signal-support intervals, not word alignment or guaranteed simultaneous speech. Different voice synthesis will not reproduce identical audio or ASR results.

Evaluate the generated WAV cases with your own installed engines and keep two independent hypotheses. The comparator module accepts textual outputs; it never infers omitted content. A textual divergence is not a temporal warning, and identical outputs are not confirmation. Use contrato.py to exercise a simulated detector interface; no acoustic detector is included or measured.

## Test the included modules
Run python -B contrato.py and python -B test_release.py in the candidate directory. These validate simulated fail-closed behavior, text comparisons and fixture construction with disposable non-speech tones. Tones are software unit-test input, not research evidence. No ASR or clinical tests are performed by these release checks.

Do not use this candidate to approve prescriptions, confirm transcriptions or send messages without independent human review. No clinical audio was used for the historical study, and no clinical deployment was approved. The project owner granted MIT for project-owned fixture and evaluation code listed in LICENSE-SCOPE.md; this permission does not extend to voice outputs or engine weights. No rights to third-party voices or model weights are asserted.