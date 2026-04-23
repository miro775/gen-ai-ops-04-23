---
name: report-helper
description: "Gather missing bug report details by asking only unanswered questions from the Slovak bug-reporting template, then submit the structured report via MCP."
tags: ["bug-reporting", "QA", "triage", "investigation", "issue-submission"]
---

# Bug Report Helper Skill

Efficiently build complete bug reports by comparing user input against the repository's helper questions, asking only for missing information, and submitting via MCP.

## When to use
- Initial bug intake: user describes an issue and you need complete details
- Incomplete reports: fill in gaps without re-asking for already-provided info
- MCP submission: auto-format and submit structured reports to the repository

## Workflow

### Phase 1: Parse User Input
1. Accept the user's raw bug description (text, screenshot notes, or partial details).
2. Extract all information already provided (e.g., version, steps, environment, frequency).
3. Map extracted details to the reporter questions (Q1–Q8).

### Phase 2: Smart Question Filtering
1. Reference the core questions from `docs/bug-reporting/report-helper.md`:
   - Q1: Čo je problémom? → **Problem statement**
   - Q2: Čo presne sa stalo? → **Actual behavior**
   - Q3: Čo som robil predtým než nastal problém? Robil som súčasne niečo iné? → **Steps/context**
   - Q4: Objavil sa problém viackrát? → **Reproducibility/frequency**
   - Q5: Mám k tomu nejaké snímky obrazovky alebo video? → **Evidence/attachments**
   - Q6: Použil som nejaké data alebo špecifické vstupy? → **Test data/inputs**
   - Q7: Prečo to považujem za problém? → **Expected behavior / Impact**
   - Q8: Akú verziu a kde som narazil na problém? → **Environment / Version**

2. Identify which questions are **NOT** answered by the user input.
3. Ask ONLY the missing questions, NOT those already answered.
4. Preserve user's original language (Slovak or English).

### Phase 3: Investigation Validation (Optional)
1. If critical details remain unclear, optionally probe investigation questions:
   - Investigation 2: Je možné problém opakovať? Aké su kroky na zopakovanie? (Can we reproduce it?)
   - Investigation 7: Aký dopad ma problém? (What is the business impact?)

### Phase 4: Severity & Priority Auto-Inference
1. **Infer severity** based on impact and reproducibility:
   - **Critical**: Blocks all users or destroys data; reproducible consistently
   - **High**: Significant feature broken; reproducible consistently
   - **Medium**: Feature partially broken or impacted; reproducible sometimes
   - **Low**: Minor issue; rarely reproducible or cosmetic

2. **Map to labels** for GitHub:
   - `severity:critical`, `severity:high`, `severity:medium`, `severity:low`
   - Add `type:bug` or appropriate type label

3. **Auto-suggest priority** if needed (e.g., `priority:urgent` for critical, `priority:high` for high severity).

### Phase 5: Duplicate Detection
1. Search existing GitHub issues for duplicates using keywords from:
   - Problem statement (Q1)
   - Key error messages or symptoms (Q2)
   - Environment specifics (Q8)

2. If potential duplicates found:
   - List them to the user with links
   - Ask for confirmation before proceeding (prevent duplicate submission)
   - Offer to add comment to existing issue instead

3. If no duplicates or user confirms, proceed to submission.

### Phase 6: GitHub Issues API Submission
1. Format the bug report as a GitHub issue using this schema:
   ```
   Title: [Summary from Q1 & Q2 combined]
   Body: 
     ## Problem
     [Q1 answer]
     
     ## Steps to Reproduce
     [Q3 answer]
     
     ## Actual Behavior
     [Q2 answer]
     
     ## Expected Behavior
     [Q7 answer]
     
     ## Environment
     [Q8 answer]
     
     ## Test Data / Inputs
     [Q6 answer, if applicable]
     
     ## Frequency
     [Q4 answer]
     
     ## Evidence
     [Q5 answer, if applicable]
     
     ## Impact
     [Inferred from Q7]
   ```

2. Submit via GitHub Issues API (`mcp_my-mcp-server_issue_write` or direct GitHub API):
   - Set labels: `["bug", "severity:<level>", "type:bug"]` (if user workspace has issue types)
   - Auto-assign to triage team if available
   - Leave open for initial review

3. Return submission confirmation with issue link and severity/priority assignment to the user.

## Output style
- **Concise but complete**: emphasize actionable steps and impact.
- **No redundancy**: never re-ask for info already provided.
- **Language preservation**: use Slovak if the report is in Slovak; English otherwise.
- **MCP-ready**: format output to match repository's issue schema.

## Example prompts
- "I have a bug: when I log in, the transaction page freezes. It happened twice today."
- "Help me submit this bug report: [description] to the repo."
- "Use the report-helper questions to complete this issue, then submit it."
