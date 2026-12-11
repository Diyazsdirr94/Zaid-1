# Jarvis Setup Guide (Task 1) — for Zaid, Windows

Menu names on websites change. If a button is named slightly differently, tell Claude what you see.
Never paste keys or passwords into chat. They go only into the boxes named below.

## Part A: Connect your PC to Claude (needed once)
1. Install the Claude desktop app for Windows if you don't have it (claude.ai/download).
2. Open it: Settings > Claude Code > Remote Control. Add a folder, e.g. `C:\Jarvis` (create the empty folder first).
3. Keep the app open and the PC awake. Tell Claude "PC is ready".

## Part B: Anthropic API account (Jarvis's brain)
1. Go to console.anthropic.com and sign in. This is separate from your normal Claude login/subscription. Check on the billing page that it says so before adding a card.
2. Add a small prepaid credit (suggest US$10 to start).
3. Create a workspace named **Jarvis**, then set its **Monthly limit** (API keys page > "Change limit"). Suggest US$10.
4. Create an API key inside the Jarvis workspace. Copy it once. Do not share it. Claude will give you a one-line prompt to store it securely on your PC.

## Part C: Google access (Gmail + Calendar, read-only)
1. Go to console.cloud.google.com, sign in with the Google account you want Jarvis to read.
2. Create a project named Jarvis.
3. APIs & Services > Library: enable **Gmail API** and **Google Calendar API**.
4. OAuth consent screen: User type External. App name Jarvis. Add yourself as test user.
5. Add scopes: gmail.readonly and calendar.readonly only.
6. Credentials > Create OAuth client ID > Desktop app. Download the JSON file into `C:\Jarvis\secrets` (never into git).
7. Publishing status: leave as Testing for now. Expect to sign in again about every 7 days. We will decide later whether to move to "In production" after checking Google's current rules.

## Part D: Python
Claude will install Python 3.12 on your PC once Part A is done. You only click "Allow" when Windows asks.

## Done when
- PC connected, API key stored, Google JSON file in place, and a test call returns "hello".
