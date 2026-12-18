# Research and Token Efficiency Rules

- Use RTK for supported terminal commands.
- Use a single agent. Do not spawn subagents.
- Prefer deterministic scripts over repeated LLM operations.
- Search abstracts before downloading full-text papers.
- Deduplicate papers using DOI.
- Cache all retrieved metadata and papers.
- Read only relevant sections of full-text papers.
- Do not print raw API responses or entire papers into context.
- Avoid repeating completed searches.
- Maintain concise findings in findings.md.
- Verify citations, DOIs and dataset identifiers.
- Mark inaccessible papers separately in papers.csv.
- Do not expand the research scope autonomously.
- Do not begin implementation or model training.
- Stop when the defined research budget is exhausted.
- Keep responses concise and evidence-based.