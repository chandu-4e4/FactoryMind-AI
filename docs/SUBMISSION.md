# Submission checklist

- [x] Architecture diagram: docs/architecture.png
- [x] Agent workflow diagram: docs/workflow.png
- [x] NVIDIA technology mapping: docs/TECHNOLOGY_MAPPING.md
- [x] Four-agent runnable prototype (Python + browser)
- [x] Automated backend / API tests
- [x] README and run instructions
- [ ] Run the dashboard in your browser and confirm the visual workflow
- [ ] Create GitHub repository and push code
- [ ] Record a 2–3 minute live demonstration, using docs/DEMO_GUIDE.md
- [ ] Verify GitHub/video links, then email info@24mediafilms.com

## GitHub publishing

Create a new empty repository (e.g. `FactoryMind-AI`) in the GitHub web interface. Do not add a README if pushing an initialized local repository. Run these commands from the extracted FactoryMind folder:

```powershell
git init -b main
git add .
git commit -m "Build FactoryMind multi-agent smart factory prototype"
git remote add origin https://github.com/YOUR-USERNAME/FactoryMind-AI.git
git push -u origin main
```

Replace YOUR-USERNAME with your account. Ensure the evaluator can access the repository.

## Suggested email (replace placeholders first)

Subject: Internship Technical Challenge Submission – FactoryMind AI

Dear Hiring Team,

Please find my submission for the Agentic AI Orchestration technical challenge. FactoryMind is a simulation-only smart factory prototype with four collaborating agents, anomaly detection, predictive maintenance, human-approved actions and an OpenUSD scene export.

GitHub repository: [YOUR REPOSITORY LINK]
Demo recording: [YOUR VIDEO LINK]

The README includes setup instructions, architecture and workflow diagrams, test instructions, and a technology mapping describing the implemented prototype and the proposed NVIDIA integrations.

Thank you for your consideration.

Regards,
[YOUR NAME]
