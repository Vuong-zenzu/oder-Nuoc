ACCEPTANCE REVIEW – OFFLINE WATER ORDER APP

STATUS: ❌ NOT ACCEPTED

1. AUDIO
Required:
- App startup: SILENT
- Create order: "Ting"
- Remind (Hối): Two-tone beep

Current plan:
- Uses alert.wav / remind.wav
- Startup silence NOT explicitly guaranteed
→ FAIL (needs clarification & enforcement)

2. COLOR LOGIC (CRITICAL)
Required (TIME-BASED):
- <5 minutes: GREEN
- >=5 minutes: YELLOW + auto remind sound
- >=7 minutes: RED

Current plan:
- Red = new
- Yellow = doing
- Green = done
→ FAIL (status-based, not time-based)

3. FUNCTIONAL REQUIREMENTS
- Offline (SQLite): PASS
- No login: PASS
- Single screen: PASS
- Data persistence: PASS

FINAL VERDICT:
❌ REJECTED
Fix required:
- Replace status-based colors with strict time-based logic
- Enforce exact audio behavior per spec
