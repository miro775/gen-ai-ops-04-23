---
agent: agent
---
# Bug Report Helper

Use the report-helper skill to build a complete bug report and submit it as a GitHub issue.

## Instructions
1. **Parse the user's input** and extract all already-provided details.
2. **Map to questions**: Match provided info against the 8 core reporter questions in `docs/bug-reporting/report-helper.md`.
3. **Ask only missing questions**: Identify unanswered questions and ask ONLY those—never re-ask for already-provided info.
4. **Auto-infer severity** based on impact and reproducibility:
   - **Critical**: Blocks all users or destroys data; reproducible consistently
   - **High**: Significant feature broken; reproducible consistently
   - **Medium**: Feature partially broken; reproducible sometimes
   - **Low**: Minor issue; rarely reproducible or cosmetic
5. **Check for duplicates** using GitHub Issues search (keywords from Q1, Q2, Q8). If found, ask user to confirm before proceeding.
6. **Format the report** with these sections:
   - Problem (Q1)
   - Steps to Reproduce (Q3)
   - Actual Behavior (Q2)
   - Expected Behavior (Q7)
   - Environment (Q8)
   - Test Data / Inputs (Q6, if applicable)
   - Frequency (Q4)
   - Evidence (Q5, if applicable)
   - Impact (inferred from Q7)
7. **Submit via GitHub Issues API**: Use `mcp_my-mcp-server_issue_write` to create the issue with:
   - Title: Combined summary from Q1 & Q2
   - Labels: `["bug", "severity:<level>", "type:bug"]`
   - Severity label: `severity:critical`, `severity:high`, `severity:medium`, or `severity:low`
   - Body: Formatted report from step 6
8. **Preserve language**: Use Slovak if the input is in Slovak; otherwise use English.

## Reporter Questions (Q1–Q8)
- Q1: Čo je problémom? (Problem statement)
- Q2: Čo presne sa stalo? (Actual behavior)
- Q3: Čo som robil predtým než nastal problém? (Steps/context)
- Q4: Objavil sa problém viackrát? (Reproducibility)
- Q5: Mám k tomu nejaké snímky obrazovky? (Evidence)
- Q6: Použil som nejaké data alebo špecifické vstupy? (Test data)
- Q7: Prečo to považujem za problém? (Expected behavior / Impact)
- Q8: Akú verziu a kde som narazil na problém? (Environment / Version)
