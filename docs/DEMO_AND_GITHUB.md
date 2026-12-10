# Demo video and GitHub steps

Written for someone who has never used GitHub. Follow in order.

## Part 1: Record a 2 minute demo video

Before you start

1. Start the app and create the admin account (see README), then make one normal user. Open http://localhost:8080 in Chrome.
2. Close other tabs and apps. Turn off notifications.
3. Make the browser window full screen.
4. Keep a lab report photo and a prescription photo ready on the desktop. A photo from your phone is fine.
5. Pick the Dark Glass theme at the top right. It looks best on video.

Start recording

- Windows: press the Windows key + Alt + R. A small bar appears. Press the same keys to stop.
- Mac: press Command + Shift + 5, then choose Record Entire Screen.

What to show (about 2 minutes)

1. 0:00 to 0:10. Say your name and the project: "This is MEDILENS, an offline patient safety dashboard."
2. 0:10 to 0:25. Overview page. Point at the Safety Score and read the reason under it. Point at the three organ bars.
2b. Before this step, show the Sign in page and click Try the demo account. Say that every other account starts empty and only sees its own data.
3. 0:25 to 0:45. My Medicines. Show two brands with the same salt and the duplicate warning. Press Prescription photo, choose the prescription photo, and press Use this on one result. Point at the confidence line.
4. 0:45 to 1:10. Lab Reports. Upload the lab report photo. Say that a value marked Please confirm is checked by the user. Press Save results. Switch the language to Urdu, then Roman Urdu. Show the chart of high and low values.
5. 1:10 to 1:25. Scroll to Lab and medicine warnings. Open the one for Voltaren and high creatinine. Read the reason and the confidence.
6. 1:25 to 1:40. Organ Stress Meter. Add a medicine on the same page and watch the bars move.
7. 1:40 to 1:55. Check Before You Buy. Type Brufen. Show the red answer, the reasons and how the score and organ load change.
7b. If time allows, open Health Assistant and ask "can I drink grapefruit juice with my tablets". Point at the source and the confidence. Switch the language to Urdu and ask again. Then type "I have chest pain" to show the emergency banner. Show the saved chat list on the left. Sign in as admin and show Admin Panel, Activity.
8. 1:55 to 2:00. Say: "Everything runs on this laptop, with no internet." Optionally turn off Wi-Fi and refresh to prove it.

If you have extra time, show the Family page: switch profile, tick a dose as taken and turn on Ramadan mode.

Find the video

- Windows: Videos folder, then Captures.
- Mac: Desktop.

Tips

- Do one practice run first. Keep the mouse slow.
- If a step goes wrong, stop and record again. A second take is normal.
- The video must stay under 100 MB if you want it inside the project folder. Otherwise upload it to Google Drive or YouTube (unlisted).

## Part 2: Put the project on GitHub

One time setup

1. Go to github.com and create a free account.
2. Download and install GitHub Desktop from desktop.github.com. Sign in with your account.

Upload the project

1. In GitHub Desktop, click File, then Add local repository.
2. Choose the medilens folder. If it says "this directory does not appear to be a Git repository", click "create a repository" in that message and click Create repository.
3. On the left you will see the list of files. At the bottom left, type a summary: Final version.
4. Click Commit to main.
5. Click Publish repository at the top.
6. Keep the name medilens. Untick "Keep this code private" only if you want it public. Click Publish repository.
7. Click Repository, then View on GitHub to open the page and copy the link.

Add the demo video link

1. Upload the video to Google Drive or YouTube (unlisted) and copy the link.
2. Open README.md in VS Code. Under the first heading add a line: `Demo video: https://...` and save.
3. In GitHub Desktop, write a summary like Add demo video link, click Commit to main, then click Push origin.

Add the test results

- The file docs/RESULTS.md is already in the project. GitHub shows it as a page. Mention it in your report.

For updates

- After any change: open GitHub Desktop, write a short summary, click Commit to main, then Push origin.

## Before you submit: checklist

- The app starts with `docker compose up --build` on a clean computer.
- The demo video link works when you are logged out.
- README.md has your name, the video link and the run steps.
- docs/RESULTS.md is up to date. To refresh it, run `python -m evaluation.run` inside the backend folder.
- You mention honestly in the report: the pill model must be trained, the drug data is a starter set, and the app is a safety helper and not medical advice.
