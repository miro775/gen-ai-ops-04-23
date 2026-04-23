---
name: report-helper
description: "Help create and refine structured bug reports using the repository's Slovak bug-reporting helper template."
tags: ["bug-reporting", "QA", "triage", "investigation"]
---

# Bug Report Helper Skill

Use this skill to gather, structure, and format bug reports based on the repository's existing helper questions.

## When to use
- When you need to write or improve a bug report for this project
- When the issue is unclear, missing reproduction steps, or lacks impact/context
- When you want to transform raw issue notes into a polished bug report

## Workflow
1. Collect the core bug details using the reporter questions from `docs/bug-reporting/report-helper.md`:
   - Q1: Čo je problémom?
   - Q2: Čo presne sa stalo?
   - Q3: Čo som robil predtým než nastal problém? Robil som súčasne niečo iné?
   - Q4: Objavil sa problém viackrát?
   - Q5: Mám k tomu nejaké snímky obrazovky alebo video?
   - Q6: Použil som nejaké data alebo špecifické vstupy?
   - Q7: Prečo to považujem za problém?
   - Q8: Akú verziu a kde som narazil na problém?

2. Follow investigation questions to validate and enrich the report:
   - Investigation 1: Je problém už nahlásený?
   - Investigation 2: Je možné problém opakovať? Aké su kroky na zopakovanie?
   - Investigation 3: Deje sa problém aj pri variácii vstupov? Deje sa na inej platforme?
   - Investigation 4: Prejavuje sa to pri nejakých špeciálnych nastaveniach? Menil som nejak nastavenia?
   - Investigation 5: Prejavuje sa problém v iných verziách produktu?
   - Investigation 6: Viem ako by sa dalo chovanie vylepšiť?
   - Investigation 7: Aký dopad ma problém? Presahuje problém do iných častí?

3. Produce a clean bug report with the following sections:
   - Summary
   - Steps to reproduce
   - Actual behavior
   - Expected behavior
   - Environment / Version
   - Impact
   - Attachments / Evidence
   - Notes / Investigation

## Output style
- Keep the report concise and actionable.
- Preserve the original language if the report is in Slovak, otherwise use English.
- Emphasize reproduction steps and impact.
- Flag missing details clearly and request them if needed.

## Example prompts
- "Help me turn these bug notes into a structured report."
- "Use the bug-reporting helper questions to improve this issue description."
- "Summarize the incident, reproduction steps, and impact for a bug report."
