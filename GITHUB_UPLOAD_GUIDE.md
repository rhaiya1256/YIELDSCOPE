# Publish the complete YIELDSCOPE project

Repository: https://github.com/rhaiya1256/YIELDSCOPE

The complete source project, datasets, model artifacts, tests and deployment files are included in the companion archive `YIELDSCOPE_GITHUB_UPLOAD_KIT.zip`.

## Easiest publishing method (Windows)
1. Download and extract the ZIP.
2. Open the extracted `YIELDSCOPE` folder.
3. Double-click `PUBLISH_TO_GITHUB.bat`.
4. Enter your official college roll number when prompted.
5. Confirm the file list and approve the Git commit/push.
6. Copy the full commit SHA printed at the end and submit it with the repository URL to your campus coordinator.

The script clones this repository, copies the complete project into it, and pushes to `main`. Git for Windows and GitHub authentication via Git Credential Manager are required. If GitHub sign-in opens a browser, complete it using the GitHub account that owns `rhaiya1256/YIELDSCOPE`.

## Important
- Do not invent the college roll number.
- The assignment form/coordinator message should include the exact full SHA printed by the script.
- A commit cannot contain its own SHA in its own files, so the target SHA is supplied separately to the coordinator.
- After submitting the SHA, do not push any additional commits to `main`.
