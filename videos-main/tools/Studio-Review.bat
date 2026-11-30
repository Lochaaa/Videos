@echo off
rem Double-click to start the Studio Review app (inside WSL Ubuntu) and open it in your browser.
rem Copy this file to your Desktop if you like. Keep this window open (minimise it): closing it stops the app,
rem because WSL stops background programs when its last window closes.
title Studio Review (keep open)
wsl.exe -e bash -lc "cd ~/Videos/videos-main && tools/studio.sh && echo && echo 'Studio Review is running. Minimise this window; close it to stop.' && tail -n 0 -f ~/.studio/sync.log"
pause
