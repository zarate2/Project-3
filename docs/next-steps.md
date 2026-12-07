# Next steps — work through one at a time

Status: December 6, 2026. The initial unified application, retained-data report, development checks, one account-backed Purdue API request, and one qualified student review are complete. The locked experiment and final ownership confirmation remain pending. Items below are ordered by dependency; there is no need to provide everything at once.

## Student steps

1. **Direction confirmed.** Preserve both projects’ capabilities, connect ELV downside to portfolio sizing, and add ticker research → favorites → custom portfolio testing. The initial build implements this workflow. Full generic company valuation remains a later extension; ELV retains the detailed model. See [README](../README.md).
2. **Deadline confirmed: December 10, 2026, at 11:59 p.m. EST (UTC−05:00).** The student supplied this deadline on December 6. Any additional filename prefix, grader GitHub identity/access instructions, and capstone rubric or ranked-tier instructions remain pending; development can continue without them.
3. **Review the saved Purdue GenAI evidence locally.** The key was used through the app's password field and is not retained. The December 6 request used `gemma4:26b-a4b`; its original and guard-v2 revalidated artifacts are in `outputs/ai-review/`. The response raises challenges about statutory/distributable capital, cash classification, recurring losses, tax normalization, D&A scope, legal/other adjustments, and portfolio performance/risk evidence. Do not paste the key in chat or commit it. Live ticker research accepts a session-only SEC User-Agent containing your name and real email, or `SEC_USER_AGENT` set before launch; do not commit either value. [RCAC instructions](https://docs.rcac.purdue.edu/services/genai/api/).
4. **Personal AI review — completed for one finding.** The student qualified the investment-income-as-cash assumption and preserved the note in `outputs/ai-review/2026-12-06-purdue-reviewed.json`. Retain any primary-source check used and carry the qualification into the final ownership statement.
5. **Complete the locked experiment with AI off.** After the implementation is stable and the GitHub repository is available, independently select a material change, write your prediction without AI assistance, commit and push it before execution, then perform the run with AI closed. Preserve the outputs and your reconciliation. The blank fields and sequence are in [validation-and-ai-use.md](validation-and-ai-use.md#locked-changed-input-record). We will not draft your prediction or run that selected experiment for you.
6. **Record and upload three videos.** Use the working scripts, show your face, meet the 6/10/8-minute caps, and enable captions. Provide the final YouTube links and review corrected actual transcripts. Video 3 opens with the live app.
7. **Complete final delivery.** Provide the GitHub destination/access details when needed, confirm the final recommendation, verify grader access, upload the frozen Markdown files and manifest to Brightspace, and save the receipt. Public launch-post publication and a live deployment are optional.

## Assistant work between those steps

- Implement reuse in a standalone capstone folder and disclose source files and changes.
- Establish compatible source dates and a material corporate-to-investment input with explicit units and failure behavior.
- Implement a load-bearing GenAI call, output validation, and manual fallback with retained evidence.
- Test numerical logic, integration, invalid shared inputs, AI rejection behavior, and clean startup. These are development checks, separate from the student's locked experiment.
- Save real executed output; draft the memo, approximately 800-word launch post, and accurate video scripts from that evidence.
- Assemble links, transcripts, and final files; check consistency before the student's submission.

## Existing evidence we must handle honestly

Project 2's validation record says its prediction was uploaded after the run. It is not a capstone locked record. The old ELV model and Project 2 outputs have different dates and scope; they are reuse candidates, not a completed integrated result. Prior video links, ownership confirmations, and numerical recommendations do not automatically carry forward.
