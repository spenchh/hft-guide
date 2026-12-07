# FPGA Field Guide

[Open the guide ↗](https://spenchh.github.io/hft-guide/)

Roadmap, Project and Reading are separate static pages. Month, week and topic links open their own detail pages. The overview stays brief; budgets and pass conditions live one level deeper.

Checkmarks are saved in the current browser. The site stays light and runs without a build step or account. Open `index.html` locally, or serve the repository with any static HTTP server.

## Update the plan

Edit `data/plan.json` for weekly tasks and budgets, `data/cpp-roadmap.json` for the C++ roadmap, and `tools/build.py` for page content

Regenerate the checked-in HTML:

    python tools/build.py
    python tools/check.py
    node --check assets/app.js

The C++ golden model is due January 18, 2027. The end-to-end project is due May 25: C++, RTL, on-board verification and latency optimization. Recruiting closeout runs through June 5 with 309 reserved hours across the plan.

The 10G wire-to-wire latency target is 35–45 ns, measured at the board connectors from the first bit of the trigger frame to the first bit of the order frame. This is a stretch target: PG210 v5.1 lists 54.4 ns RX + TX for the 32-bit 10G MAC/PCS configuration before the transceiver and trading core. A faster MAC/PCS path is required; the measured result belongs beside the target.

The homepage links the courses, C++ texts, CLRS, DDCA, architecture text, SystemVerilog references and project tools under the original four rows. Editions and selected topics live on the detail pages.
