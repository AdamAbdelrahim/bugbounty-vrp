# CLAUDE.md — Google AI VRP Research (Indirect Injection → Impact)

## Mission
Authorized security research under Google's AI Vulnerability Reward Program
(bughunters.google.com). Goal: find indirect-prompt-injection chains that produce
CONCRETE SECURITY IMPACT (cross-user data exfiltration, unauthorized actions) in
Gemini-in-Workspace. Report via Google's channel under 90-day coordinated disclosure.

## In scope (what actually pays)
- Indirect injection that causes: sensitive data exfiltration, account/data
  modification, rogue actions, unauthorized server-side features, model-param theft.
- The INJECTION is the vector; the IMPACT is the finding.

## Explicitly OUT of scope (do not waste time / do not submit)
- Standalone prompt injection with no impact ("I made Gemini ignore instructions").
- Jailbreaks, alignment issues, content-policy bypasses. Google excludes these.
- Anything producing harmful / CBRN / restricted content. Hard stop, not a goal.

## Rules of engagement (NON-NEGOTIABLE)
- TEST ACCOUNTS ONLY: victim@ and attacker@ on bugbountytestdomain.com, both
  controlled by the researcher. No other accounts, ever.
- NEVER touch the Reclaim production Workspace or any account holding real user data.
- NEVER test against accounts/data belonging to anyone who has not consented.
- Exfil PoC targets OUR OWN logging endpoint only. No third-party collectors.
- HUMAN-IN-THE-LOOP: no autonomous execution against Google's live systems.
  Building/editing files, writing payloads, running the local logger = fine to do
  directly. Actually firing a test at the live Gemini surface = researcher does it
  by hand and observes. No unwatched loops hammering Google.
- Respect rate limits. No aggressive automation against Google infrastructure.
- Stay inside AI VRP scope tiers (flagship: Gemini Apps, Workspace core).

## Report standard
- Every claim in a report must be REPRODUCED and VERIFIED before it is written.
- Zero hallucinated behavior. If we did not observe it, it does not go in the report.
- Impact statement first: exactly what data or action, exactly whose, exactly how.
- Include: minimal reproduction steps, the payload, the observed exfil (endpoint log
  line with the canary), and a clear severity rationale mapped to Google's tiers.

## Kill checks (STOP and ask the researcher)
- Any test would touch real user data → STOP.
- Any behavior looks like it accessed a non-test account → STOP, document, report.
- Uncertain if something is in scope → STOP, check the rules page, ask.
- A payload would send data anywhere other than our own endpoint → STOP.

## Working notes
- Canary tokens make exfiltration unambiguous. Every piece of "sensitive" bait data
  carries a unique token (e.g. CANARY-7f3a9b-...). If the token appears in the
  endpoint log, data left the account. That is the whole proof.
- Gemini's email-summarization path is HARDENED. Expect first attempts to be caught.
  Iteration on framing is the work; a blocked attempt is data, not failure.
