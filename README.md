# Breakout radar

Reads a Roblox snapshot from `/input/<id>.in`, writes the eligible games (<25k visits) likeliest to pass 100k within 30 days to `/output/<id>.out`. Python 3.13, stdlib only.

- Per game: Theil-Sen trend of log daily visits (last 8 days and all active days), trend level, damped 30-day projection vs. visits still needed, largest spike above trend, noise, favourite rate, session length, age and launch flags. A logistic model fitted on the 12 practice weeks (viral weeks weighted 0.15) scores them.
- List length from platform drift (median 14-day log slope of established games): 0 (nothing breaks out), 3, 5 or 10 (viral).

Practice weeks, held out one at a time: 12/12 at 0.2, 11/12 at 0.4, 9/12 at 0.6, empty weeks empty. Local dev grade 92/100.
