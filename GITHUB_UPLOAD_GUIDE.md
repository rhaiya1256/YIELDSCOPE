# Publish the complete YIELDSCOPE source tree

Repository: https://github.com/rhaiya1256/YIELDSCOPE

The repository has the README, SUBMISSION, AI assistance audit and upload checklist committed. To add the full Java/Python source tree, tests, examples, data and Docker setup from the supplied ZIP:

1. Download and extract `YIELDSCOPE_FINAL_GITHUB_READY.zip`.
2. Clone the repository:
   ```powershell
   git clone https://github.com/rhaiya1256/YIELDSCOPE.git
   ```
3. Copy the **contents** of the extracted `YIELDSCOPE` folder into the cloned `YIELDSCOPE` folder, allowing the files to replace the existing README and documentation with the same current versions.
4. From the cloned repository folder, run:
   ```powershell
   git add .
   git status
   git commit -m "Add YIELDSCOPE source, dataset, tests and deployment files"
   git push origin main
   git rev-parse HEAD
   ```

The printed SHA is the commit to record after you have entered your official college roll number in `SUBMISSION.md`. If you edit `SUBMISSION.md` to add the roll number after the first push, commit and push that final edit, then run `git rev-parse HEAD` again and submit the newer SHA.

Do not invent the roll number. After sending the final SHA to the coordinator, do not push additional commits to the submitted branch.
