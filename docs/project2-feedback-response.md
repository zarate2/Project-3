# Project 2 feedback response

I reviewed the 237.9/300 Project 2 feedback and carried the relevant lessons into this Capstone. This file records what changed, what is still pending, and what cannot be backfilled without falsifying the evidence record.

| Feedback area | Capstone response | Status |
|---|---|---|
| One committee decision | The current decision is consistent across the app and written materials: continue paper research, authorize 0% new capital, and defer system approval for decision use. | Updated |
| Historical estimate versus future hurdle | The portfolio screen now shows a 1.00 percentage-point durability buffer. The 8.61% raw estimate clears the 8.34% target by only 0.27 points, so the buffer-aware diagnostic fails. | Updated and tested |
| Single-window evidence | The selected 60-month weights are evaluated on the earlier retained 60-month holdout. The default weights pass the raw target and 12% volatility rules on that holdout; this is still not a forecast. | Updated and tested |
| Data traceability and publication rights | Raw Yahoo responses remain local validation evidence, with hashes and a packaging warning. Redistribution/publication terms must be confirmed or the raw files replaced before a public repository is published. | Pending external check |
| Reproducibility and credentials | The Capstone has its own requirements, `.env.example`, `.gitignore`, standalone launch command, offline `run.py`, and isolated-copy test. | Updated; clean-user app walkthrough confirmed by user on December 10, 2026; exact environment details not recorded |
| Ownership voice | Runtime banners and required documents now use first-person ownership language and no longer say that ownership confirmation is pending. | Updated |
| AI prompt and disposition record | The validation record now identifies dated uses, prompt purposes, artifacts, dispositions, the exact Purdue prompt location, and a reflection on strengths and failures. | Updated |
| Two-system comparison | The validation record compares Codex/GPT-6 implementation output with Purdue GenAI evidence-review output, including where they agreed and where Purdue added challenges. | Updated |
| Locked record decision effect | The original immutable Project 2 prediction did not record an expected decision effect. I do not rewrite it after the result; the limitation is now disclosed explicitly. | Limitation disclosed |
| Clean user and final submission evidence | The automated isolated-copy test passes, and the user confirmed a clean app walkthrough. Stable GitHub URL, YouTube URLs, corrected transcripts, access checks and Brightspace receipt remain pending. | Partially complete; final submission evidence pending |

The final package must use one current set of inputs, dates, buffer status, holdout result, recommendation and system verdict. The video scripts and memo now use the same no-capital/defer decision and the same method limitations.
