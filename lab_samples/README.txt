MEDILENS - SAMPLE PAKISTANI LAB REPORTS (10 reports)

IMPORTANT
All labs, patients, doctors and numbers are FICTIONAL. Every page is marked
"SAMPLE REPORT FOR SOFTWARE TESTING ONLY". They are not real medical records.
They are made only to test the Labs page.

FOLDERS
pdf/                     10 clean PDF reports (easiest)
scans/                   10 flat scanned pages (PNG)
phone_photos_good_light/ 10 photo-style images (slight tilt, shadow)
phone_photos_poor_light/ 10 harder photo-style images (dim, blurry)
expected_results.csv     the right answer for every test on every report

HOW TO TEST (about 15 minutes)
1. Start MEDILENS and log in.
2. Open Labs and choose a patient.
3. Upload one file at a time, starting with the pdf folder.
4. Open expected_results.csv and compare each value with what MEDILENS read.
5. Any row marked "Please confirm": fix it by hand, then save.
6. Write down: which files read fully, which values were wrong, which were missed.
7. Repeat with scans, then good light photos, then poor light photos.

NOTE
MEDILENS now reads 48 different tests, so most rows on these reports are picked up.
Some rows are never read on purpose: eAG, urine sugar, urine ketones, dengue and
typhoid antibody results (they are Positive/Negative, not numbers).
Rows added late in expected_results.csv have an empty should_show_as column.

WHAT TO EXPECT (my own run, 78 values per folder, 48 supported tests)
pdf                 78 correct
scans               72 correct, 3 wrong (all marked "Please confirm"), 3 missed
phone good light    76 correct, 0 wrong, 2 missed
phone poor light    56 correct, 8 wrong (all marked "Please confirm"), 14 missed
No wrong value is shown without the "Please confirm" mark in my run.
A photo takes about 5 to 7 seconds to read. Dim and blurry photos are the hardest.
Use these numbers as honest evidence in your report. Your own run may differ a little.
