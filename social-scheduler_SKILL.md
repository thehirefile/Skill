---
name: social-scheduler
description: >-
  End-to-end social media content creation and post scheduling orchestrator.
  Use when the user asks to plan, draft, polish, or schedule social media posts
  (Reels, Carousels, Stories, Feed posts) using the local instagram-agent-skill
  suite and publish/schedule them through the user's local personal app or
  Meta Business Suite.
---

# Social Media Scheduler Skill

Orchestrates your existing content skills (`ig-*`) from draft to scheduled post,
then hands off the approved post to your **local personal app** (running on
your laptop) for scheduling.

> **Security & Cookie Boundary:** Never ask for, paste, read, or store raw
> passwords, 2FA codes, or browser cookie files in this skill or in chat.
> Account authentication and session cookies stay exclusively inside your
> local personal app's own environment/storage on your laptop.

---

## 1. Context & Workspace Check

Before creating or scheduling any post, read:
1. Account voice & rules: `e:\account's\listuptips\voice.md` (or `templates/voice.md` if setting up a new account)
2. Existing schedule log: `e:\account's\listuptips\schedule_log.md`
3. Pending media queue: `e:\account's\listuptips\ready_to_upload\`
4. Local app config (if configured): [resources/app_config.example.json](./resources/app_config.example.json) (copy to `app_config.json` when ready)

---

## 2. Full Content-to-Schedule Pipeline (Using All Skills)

Run only the stages needed for the user's request, in this order:

### Stage A — Strategy & Research
- **Weekly calendar & pillars:** Follow `e:\.agent\instagram-agent-skill\skills\ig-plan\SKILL.md`
- **Niche outlier research:** Follow `e:\.agent\instagram-agent-skill\skills\ig-viral\SKILL.md` (and `swipe.py`)
- **Past performance audit:** Follow `e:\.agent\instagram-agent-skill\skills\ig-audit\SKILL.md`
- **Repurpose existing media:** Follow `e:\.agent\instagram-agent-skill\skills\ig-repurpose\SKILL.md`

### Stage B — Draft the Post
- **Reels:** Follow `e:\.agent\instagram-agent-skill\skills\ig-reel\SKILL.md`
  - Score hooks with `hookscore.py`
  - Time the script with `beats.py --target <seconds>`
- **Carousels:** Follow `e:\.agent\instagram-agent-skill\skills\ig-carousel\SKILL.md`
- **Stories:** Follow `e:\.agent\instagram-agent-skill\skills\ig-story\SKILL.md`

### Stage C — Caption & Humanizer Gate
1. **Write & lint caption:** Follow `e:\.agent\instagram-agent-skill\skills\ig-caption\SKILL.md` and run `caption.py` to check the 125-character feed preview and keyword placement.
2. **Humanize copy:** Follow `e:\.agent\instagram-agent-skill\skills\ig-human\SKILL.md` and run `detect.py` / `humanize.py` to remove AI-sounding phrasing, em dashes, and slop vocabulary.

### Stage D — Mandatory User Approval Gate
**Never schedule or publish anything without explicit user confirmation.**
Present a concise summary to the user:
- **Platform(s):** e.g. Instagram (`@listuptips`), Facebook (`List Up`), etc.
- **Media file(s):** exact path(s) to `.mp4` / images and optional `-thumbnail.png`
- **Final caption & hashtags** (showing the 125-char feed cutoff)
- **Scheduled date & time** (with timezone, e.g. `2026-12-30T18:00:00+05:00`)

Wait for the user to approve before moving to Stage E.

---

## 3. Scheduling via Your Local Personal App

Once the user approves:

### Option 1: Local Personal App API (Recommended)
If your unpublished personal app exposes a local HTTP endpoint on your laptop
(configured in `app_config.json`), run a dry-run first, then execute:

```bash
python "e:\.agent\skills\social-scheduler\scripts\schedule_post.py" ^
  --media "e:\account's\listuptips\ready_to_upload\example.mp4" ^
  --thumbnail "e:\account's\listuptips\ready_to_upload\example-thumbnail.png" ^
  --caption-file "e:\account's\listuptips\ready_to_upload\example.txt" ^
  --platforms instagram facebook ^
  --schedule-at "2026-12-30T18:00:00+05:00" ^
  --dry-run
```

Remove `--dry-run` (and pass `--execute`) only after verifying the payload and
receiving user approval. Your local app handles its own authenticated session
and cookies internally.

### Option 2: Browser UI Fallback (Personal App Web UI or Meta Business Suite)
If your personal app has a local web UI (e.g. `http://localhost:3000`) or you
are using Meta Business Suite (`https://business.facebook.com/`):
1. Open the URL in the browser.
2. If the session is signed out, **pause and ask the user to sign in directly**
   in the browser pane.
3. Upload the approved media, paste the approved caption, set the schedule
   date/time, and confirm.

---

## 4. Post-Scheduling Cleanup & Logging

After the app or browser confirms the post is scheduled:
1. Move the uploaded `.mp4`, `-thumbnail.png`, and `.txt` from
   `ready_to_upload/` to `scheduled/`.
2. Append a new entry to `schedule_log.md` with:
   - Filename
   - Platform(s)
   - Scheduled date & time
   - Caption / CTA summary
   - Status (`Scheduled`)
3. Optionally, if the user asks for engagement follow-up later, use:
   - `ig-reply/SKILL.md` for comment replies
   - `ig-dm/SKILL.md` for keyword DM funnels
   - `ig-comment/SKILL.md` for outbound comments
