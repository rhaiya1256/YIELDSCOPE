# GitHub upload guide

The public repository is https://github.com/rhaiya1256/YIELDSCOPE.

To place the complete extracted project into that repository using Git:

1. Clone the repository: `git clone https://github.com/rhaiya1256/YIELDSCOPE.git`
2. Extract the supplied `YIELDSCOPE_FINAL_SUBMISSION.zip`.
3. Copy the contents of the extracted `YIELDSCOPE` folder into the cloned repository folder, replacing the documentation files with the latest versions in this package.
4. From the cloned repository folder run:

```bash
git add .
git commit -m "Add YIELDSCOPE source, data, tests and deployment files"
git push origin main
git rev-parse HEAD
```

5. Put the official college roll number and the final commit SHA into `SUBMISSION.md`, then make one last commit and push. Use the SHA of that final commit in the coordinator submission. Do not push again after submitting the SHA.

The college roll number is intentionally left blank; do not invent it.
