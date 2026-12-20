# Skill discovery and predictive reports

Skill discovery scans only explicitly supplied roots. It does not crawl home directories or assume parent directories belong to the workspace. Ranking is token overlap, not a quality or correctness score.

Record each skill's path, matched terms, and relevance evidence. Identify missing capabilities by comparing the required capability list with discovered skill metadata.

Predictive reports are heuristics based on visible repository evidence. Include candidate paths, evidence, confidence, risks, and suggested tests. Never claim tests passed or code works unless independently verified. At close, compare forecasts with actual changes and test results.
