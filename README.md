# FPGA Field Guide

[Open the guide ↗](https://spenchh.github.io/hft-guide/)

Roadmap, Project and Reading are separate static pages. Month, week and topic links open their own detail pages. The overview stays brief; budgets and pass conditions live one level deeper.

Checkmarks are saved in the current browser. The site stays light and runs without a build step or account. Open `index.html` locally, or serve the repository with any static HTTP server.

## Update the plan

Edit `data/plan.json` for weekly tasks and budgets, and `tools/build.py` for the page content. Regenerate the checked-in HTML:

    python tools/build.py
    python tools/check.py
    node --check assets/app.js

The June 5, 2027 readiness target uses a May 23 demo/report release, a bounded one-symbol trading loop and 309 reserved hours. Board and Ethernet evidence depend on physical access and the stated gates.
