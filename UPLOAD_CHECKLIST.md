# Final Yubi upload checklist

## Repository
- GitHub repository: https://github.com/rhaiya1256/YIELDSCOPE
- Visibility: public
- Confirm `SUBMISSION.md` has the official college roll number before final freeze.
- The trained `.joblib` artifacts are excluded from Git; rebuild with `RUN_PHASE2.bat` on Windows or `docker compose up --build` in a Docker environment. The Python image trains the model from the committed clean dataset.

## Before submission
1. Verify the repository contents and README in a signed-out/incognito browser.
2. Confirm the official roll number is filled in `SUBMISSION.md` and in the coordinator message.
3. Run the documented tests and one-command launch on the submission machine if available.
4. After the final push, copy the exact `main` branch commit SHA from GitHub.
5. Submit candidate name, roll number, Problem 2 title, repository URL and frozen commit SHA to the campus coordinator.
6. Do not push further commits after giving the SHA to the coordinator.

## Coordinator details
- Candidate: N S Rhaiya
- College roll number: [ADD OFFICIAL COLLEGE ROLL NUMBER]
- Problem: Problem 2 — Illiquid Asset Valuation & Uncertainty Calibration
- Repository: https://github.com/rhaiya1256/YIELDSCOPE
- Frozen commit SHA: [ADD FINAL MAIN-BRANCH SHA]
