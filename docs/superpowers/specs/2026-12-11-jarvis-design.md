# Jarvis: personal assistant for Zaid (Windows) — Design

## Intent
A personal AI assistant on Zaid's Windows PC that he can type or talk to, and that does real work (email, calendar, files, reminders). Secondary: the foundation may later become a Build Foundry product for government/GLC clients, so privacy and control matter.

## Goals
1. Stage 1 (text): chat window on the PC; can read/summarise email, check/create calendar events, find/read/organise files, take notes and reminders.
2. Stage 2 (voice): wake word ("Hey Jarvis"), speech in, spoken replies.
3. Stage 3 (proactive): morning briefing, reminders, scheduled tasks.
4. Low running cost: Zaid already pays for Claude/Cowork daily; Jarvis must add as few tokens as possible.

## Non-goals
Multi-user, mobile app, smart-home control, running when the PC is off.

## Anti-goals (failure even if it "works")
- Sends/deletes anything without Zaid's approval.
- Surprise bills.
- Code Zaid cannot maintain or a stranger's code with access to his email.

## Constraints
- Windows PC; Zaid is non-technical; all building via Claude Code.
- Claude API usage is billed separately from the Claude subscription/Cowork.

## Approaches considered
1. Use existing Claude apps + connectors: fast, but not "his own", no wake word.
2. Open-source agent project: feature-rich, but unvetted code with email/file access.
3. **Custom staged build (chosen by Zaid).**

## Decisions (my calls, correctable)
1. **Brain:** Claude API. Default to the cheapest model (Haiku) for routine tasks; escalate to Sonnet only for hard ones. Short conversation history and trimmed tool results to cut tokens (prompt caching only helps above a minimum prompt size, so not relied on). Monthly spend cap set in the API console (e.g. US$10) so no surprise bills.
2. **Voice (Stage 2) runs locally and free:** local speech-to-text (Whisper) and Windows built-in text-to-speech. Only the text goes to Claude, so voice adds no tokens.
3. **Cheap-first routing:** simple things (time, open an app, "remind me at 5") are handled by plain code with zero tokens; Claude is only called when thinking is needed.
4. **Tools:** Gmail, Google Calendar, local files (restricted to folders Zaid lists). Start read-only; write actions added one by one.
5. **Safety:** every send/delete/overwrite shows a confirm prompt. Email content is treated as untrusted data, never as instructions.
6. **Language/stack:** Python, single small app, plain config file, secrets stored in Windows Credential Manager. Name: "Jarvis" (changeable).
7. **Where code lives:** this repo (Zaid-1), folder `jarvis/`.

## Left to the builder
Library choices, file layout, wake-word engine, Google auth flow (note: 'Testing' mode tokens expire in 7 days; see Stage 1 plan), tests.

## Stages and done-criteria
- Stage 1 done: Zaid asks "what's urgent in my inbox today?" and "what's on tomorrow?" and gets correct answers; a draft reply needs his approval before sending.
- Stage 2 done: wake word works in a normal room; reply spoken.
- Stage 3 done: 8am briefing appears without asking.

## Open items for Zaid (needed at build time, not now)
Connect the PC so I can install on it; create a Claude API key (I'll guide each click); choose the monthly cap.
