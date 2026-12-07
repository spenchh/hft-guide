"""Generate the checked-in static pages. Standard library only."""
from pathlib import Path
from datetime import date,timedelta
import json,html,os,re,hashlib

ROOT=Path(__file__).resolve().parents[1]
CSS_VERSION=hashlib.sha256((ROOT/"assets/style.css").read_bytes()).hexdigest()[:12]
ICON_VERSION=hashlib.sha256((ROOT/"assets/icon.svg").read_bytes()).hexdigest()[:12]
PLAN=json.loads((ROOT/"data/plan.json").read_text(encoding="utf8"))
WEEKS=PLAN["weeks"]
def esc(s): return html.escape(str(s).rstrip().rstrip("."),quote=True)
def rel(path,target):
    return os.path.relpath(ROOT/target,(ROOT/path).parent).replace("\\","/")
def a(path,target,label): return f'<a href="{esc(rel(path,target))}">{esc(label)}</a>'
def ext(url,label): return f'<a href="{esc(url)}">{esc(label)}</a>'
MATERIALS={
    "learncpp":("https://www.learncpp.com/","LearnCpp"),
    "primer":("https://www.informit.com/store/c-plus-plus-primer-9780321714114","C++ Primer · 5e"),
    "ppp":("https://www.stroustrup.com/PPP3.html","Principles & Practice · 3e"),
    "cppref":("https://en.cppreference.com/w/cpp/container","C++ reference"),
    "leetcode":("https://leetcode.com/","LeetCode"),
    "mit6006":("https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/","MIT 6.006"),
    "clrs":("https://mitpress.mit.edu/9780262033848/introduction-to-algorithms/","CLRS · 3e"),
    "eth":("https://www.youtube.com/watch?v=7I-JOd51ctA&list=PL5Q2soXY2Zi8tTLVb-9CUHcfKXLWESjOD","ETH lectures"),
    "caqa":("https://shop.elsevier.com/books/computer-architecture/hennessy/978-0-443-15406-5","Quantitative Approach · 7e"),
    "ostep":("https://pages.cs.wisc.edu/~remzi/OSTEP/","OSTEP"),
    "hdlbits":("https://hdlbits.01xz.net/wiki/Main_Page","HDLBits"),
    "logicode":("https://logi-code.com/challenge/sync-fifo/","Logicode"),
    "ddca":("https://pages.hmc.edu/harris/ddca/ddcarv.html","Harris & Harris · RISC-V"),
    "rtl":("https://sutherland-hdl.com/books","RTL Modeling with SystemVerilog"),
    "gotchas":("https://link.springer.com/book/10.1007/978-0-387-71715-9","SV Gotchas"),
    "sva":("https://link.springer.com/book/10.1007/978-3-319-30539-4","SVA + Functional Coverage · 2e"),
    "itch":("https://www.nasdaqtrader.com/content/technicalsupport/specifications/dataproducts/NQTVITCHspecification.pdf","ITCH 5.0"),
    "mold":("https://www.nasdaqtrader.com/content/technicalsupport/specifications/dataproducts/moldudp64.pdf","MoldUDP64"),
    "obi":("https://arxiv.org/abs/1512.03492","OBI paper"),
    "obi-example":("https://questdb.com/blog/order-book-imbalance-analysis/","OBI example"),
    "cocotb":("https://docs.cocotb.org/en/stable/timing_model.html","cocotb"),
    "verilator":("https://verilator.org/guide/latest/overview.html","Verilator")
}
def materials(*keys): return ''.join(ext(*MATERIALS[key]) for key in keys)
def checkbox(key,label):
    return f'<button type="button" class="check" role="checkbox" aria-checked="false" aria-label="{esc(label)}" data-check="{esc(key)}">[ ]</button>'
def row(path,key,target,label,description=""):
    return f'<li><div class="check-row">{checkbox(key,label)}<div class="item">{a(path,target,label)}'+(f'<p>{esc(description)}</p>' if description else '')+'</div></div></li>'
def checks(items,prefix):
    return '<ul class="checklist">'+''.join(f'<li><div class="check-row">{checkbox(prefix+"-"+str(i),label)}<div class="item">{esc(label)}</div></div></li>' for i,label in enumerate(items))+'</ul>'
def table(headers,rows):
    return '<div class="table-wrap"><table><thead><tr>'+''.join('<th scope="col">'+esc(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table></div>'
def page(path,title,section,lede,body,parent=None):
    nav=[]
    for label,target,key in [("Roadmap","index.html","roadmap"),("Project","project/index.html","project"),("Reading","reading/index.html","reading")]:
        current = ' aria-current="page"' if path==target else (' aria-current="location"' if key==section else '')
        nav.append(f'<a href="{esc(rel(path,target))}"{current}>{label}</a>')
    crumb=f'<p class="breadcrumb">{a(path,parent[0],parent[1])}</p>' if parent else ''
    lede_html=f'<p class="lede">{esc(lede)}</p>' if lede else ''
    doc=f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="color-scheme" content="only light">
  <meta name="theme-color" content="#ffffff">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{esc(lede)}">
  <title>{esc(title)} · FPGA Field Guide</title>
  <link rel="icon" href="{esc(rel(path,'favicon.ico'))}?v={ICON_VERSION}" sizes="16x16 32x32 48x48 64x64">
  <link rel="icon" type="image/svg+xml" href="{esc(rel(path,'assets/icon.svg'))}?v={ICON_VERSION}" sizes="any">
  <link rel="apple-touch-icon" href="{esc(rel(path,'assets/apple-touch-icon.png'))}?v={ICON_VERSION}">
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,600;1,400&amp;family=Source+Code+Pro:wght@400;600&amp;display=swap">
  <link rel="stylesheet" href="{esc(rel(path,'assets/style.css'))}?v={CSS_VERSION}">
  <script defer src="{esc(rel(path,'assets/app.js'))}"></script>
</head>
<body data-page="{esc('roadmap' if path=='index.html' else path)}">
  <a class="skip" href="#main">Skip to content</a>
  <header><nav aria-label="Main">{''.join(nav)}</nav></header>
  <main id="main" class="{'home' if path=='index.html' else ''}"><section>{crumb}<h1>{esc(title)}</h1>{lede_html}{body}</section></main>
  <footer>{ext('https://github.com/spenchh/hft-guide','Source')}</footer>
</body>
</html>
'''
    doc=re.sub(r"\.(?=</(?:p|li|h[1-6]|td|th|span|div|output)>)", "", doc)
    dest=ROOT/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(doc,encoding="utf8")

MONTHS=[
  [
    "december",
    "Dec ’26",
    "December",
    "C++ + DDCA",
    [
      0,
      1,
      2,
      3,
      4
    ],
    [
      "Baseline tests",
      "C++ book + ITCH parser",
      "Software trading loop"
    ],
    "Software + simulation"
  ],
  [
    "january",
    "Jan",
    "January",
    "Golden model · Jan 18",
    [
      5,
      6,
      7,
      8
    ],
    [
      "Golden model · Jan 18",
      "Trace occupancy + capacities",
      "Bounded model + streaming parser"
    ],
    "Confirm board access for later"
  ],
  [
    "february",
    "Feb",
    "February",
    "Parser + order book",
    [
      9,
      10,
      11,
      12
    ],
    [
      "Parser/book · Feb 14",
      "Gaps, capacity, same-price updates",
      "OBI + decision"
    ],
    "A/E/X/D first · F/C/U later"
  ],
  [
    "march",
    "Mar",
    "March",
    "Strategy + orders",
    [
      13,
      14,
      15,
      16,
      17
    ],
    [
      "NEW/FILL/CANCEL loop",
      "Simulation baseline before finals",
      "Routed integration over break"
    ],
    "Finals · Mar 15–20 · break sprint · Mar 22–28"
  ],
  [
    "april",
    "Apr",
    "April",
    "VCU118 + Ethernet",
    [
      18,
      19,
      20,
      21
    ],
    [
      "Golden trace on board",
      "Ethernet gate · Apr 11",
      "Acceptance · Apr 25"
    ],
    "BRAM/UART replay if Ethernet slips · board access still needed"
  ],
  [
    "may",
    "May",
    "May",
    "End-to-end · May 25",
    [
      22,
      23,
      24,
      25,
      26
    ],
    [
      "One measured optimization",
      "End-to-end + on-board · May 25",
      "Resume + clean rebuild"
    ],
    "35–45 ns wire-to-wire at 10G · stretch target"
  ],
  [
    "june",
    "Jun",
    "June",
    "Recruiting",
    [
      26
    ],
    [
      "Final checks · Jun 5",
      "Two-minute project walkthrough",
      "Keep finals clear"
    ],
    "Same May 31 closeout week · no extra hours"
  ]
]
month_for_week={w["n"]:m for m in MONTHS for w in WEEKS if w["n"] in m[4] and m[0]!="june"}
path="index.html"
home='<ol class="steps">'
home+='<li><h3>'+a(path,"reading/cpp.html","[ C++ ↗ ]")+'</h3><p>Data structures and algorithms</p><div class="links">'+a(path,"reading/cpp-roadmap.html","C++ roadmap")+materials("learncpp","primer","ppp","cppref","leetcode","mit6006","clrs")+a(path,"reading/algorithms.html","DSA")+'</div></li>'
home+='<li><h3>'+a(path,"reading/architecture.html","[ Computer architecture ↗ ]")+'</h3><p>CPUs, GPUs, caches, memory</p><div class="links">'+materials("eth","caqa","ostep")+a(path,"reading/index.html","Textbooks")+'</div></li>'
home+='<li><h3>'+a(path,"reading/digital-design.html","[ Digital design + SV ↗ ]")+'</h3><p>Logic, registers, and RTL</p><div class="links">'+materials("hdlbits","logicode","ddca")+a(path,"reading/fpga.html","FPGA Resources")+materials("rtl","gotchas","sva")+'</div></li>'
home+='<li><h3>'+a(path,"project/index.html","[ Trading pipeline ↗ ]")+'</h3><p>Build the RTL and reduce latency</p><div class="links">'+a(path,"project/index.html","Project steps")+materials("itch","mold","obi","obi-example","cocotb","verilator")+'</div></li>'
home+='</ol><div class="links more">'+a(path,"roadmap/index.html","Monthly roadmap")+a(path,"roadmap/weeks.html","Weekly plan")+'</div>'
page(path,"FPGA study plan","roadmap","",home)
path="roadmap/index.html"
timeline='<ol class="timeline" aria-label="Monthly milestones">'
for slug,label,title,summary,nums,done,note in MONTHS:
    timeline+=f'<li><span class="month">{esc(label)}</span><div class="bubble"><div class="check-row">{checkbox("milestone-"+slug,title)}<div class="item">{a(path,"roadmap/"+slug+".html",summary)}</div></div></div></li>'
timeline+='</ol><div class="links">'+a(path,"roadmap/budget.html","Time plan")+a(path,"roadmap/weeks.html","Weekly plan")+'</div>'
page(path,"Roadmap","roadmap","December 2026 — June 2027",timeline)
for slug,label,title,summary,nums,done,note in MONTHS:
    path="roadmap/"+slug+".html"
    body="<h2>Milestones</h2>"+checks(done,"month-"+slug)+"<p class=\"note\">"+esc(note)+"</p><h2>Hours</h2>"
    body+=table(["Week","Focus","P","F","I","B","Total"],[[a(path,f"roadmap/week-{w['n']:02d}.html",w["dates"]),esc(w["title"]),w["p"],w["f"],w["i"],w["b"],w["total"]] for w in WEEKS if w["n"] in nums])
    body+='<p class="small">Hours: P project · F focused foundations · I interviews/report · B unassigned contingency.</p>'
    body+="<div class='links'>"+a(path,"roadmap/budget.html","Time plan")+a(path,"project/index.html","Project stages")+a(path,"reading/index.html","Reading")+"</div>"
    page(path,title,"roadmap",summary,body,("roadmap/index.html","Roadmap"))
for w in WEEKS:
    path=f"roadmap/week-{w['n']:02d}.html"
    parent=month_for_week[w["n"]]
    body=table(["Project","Foundations","Interview/report","Buffer","Total"],[[f"{w['p']} h",f"{w['f']} h",f"{w['i']} h",f"{w['b']} h",f"{w['total']} h"]])
    body+="<h2>Build</h2><p>"+esc(w["build"])+"</p><h2>Learn</h2><p>"+esc(w["learn"])+"</p><h2>Check</h2><p>"+esc(w["pass"])+"</p><p class='note'>"+esc(w["note"])+"</p>"
    body+=checks(["Complete the pass condition and save its evidence."],f"week-{w['n']}")
    links=[]
    if w["n"]>0:links.append(a(path,f"roadmap/week-{w['n']-1:02d}.html","Previous week"))
    if w["n"]<26:links.append(a(path,f"roadmap/week-{w['n']+1:02d}.html","Next week"))
    links.append(a(path,"roadmap/weeks.html","All weeks"))
    body+="<div class='links'>"+"".join(links)+"</div>"
    page(path,w["title"],"roadmap",f"Week {w['n']} · {w['dates']}",body,("roadmap/"+parent[0]+".html",parent[2]))
path="roadmap/weeks.html"
body=table(["Week","Focus","Hours"],[[a(path,f"roadmap/week-{w['n']:02d}.html",f"{w['n']:02d} · {w['dates']}"),esc(w["title"]),w["total"]] for w in WEEKS])
body+='<div class="links">'+a(path,"roadmap/budget.html","Time plan")+"</div>"
page(path,"Weekly plan","roadmap","December — June",body,("roadmap/index.html","Roadmap"))
path="roadmap/budget.html"
body=table(["Track","Hours"],[["Project",160],["Foundations",81],["Interviews + report",37],["Buffer",31],["Total",309]])
body+="<p class='note'>Golden model · Jan 18<br>End-to-end project · May 25<br>Recruiting ready · Jun 5</p>"
body+="<h2>School week</h2>"+table(["Track","Hours"],[["Project + meeting",7],["Foundations",3],["Recruiting/report",1],["Buffer",1],["Total",12]])
body+="<p>Early weeks: 6 project + 4 foundations<br>Break: 20–22 h<br>Midterm week: 8 h<br>Finals: 3 optional hours</p>"
body+="<h2>Foundations</h2>"+table(["Track","Hours"],[["C++",18],["DSA",20],["DDCA / SV",22],["STA / CDC",9],["Networking / OS / architecture",12],["Total",81]])
body+="<p class='note'>Count reading, meetings and debugging once<br>Daily exercises fit inside these hours</p><div class='links'>"+a(path,"roadmap/weeks.html","Weekly plan")+a(path,"reading/index.html","Reading")+"</div>"
page(path,"Time plan","roadmap","School, breaks, finals",body,("roadmap/index.html","Roadmap"))

PROJECTS=[
  [
    "golden-model",
    "C++ golden model",
    "Reference outputs before RTL",
    [
      [
        "Build",
        "STL book, ITCH parser, OBI, orders, simulator"
      ],
      [
        "Check",
        "Hand-worked trace + independent vector book"
      ],
      [
        "Hours",
        "Weeks 2–6 · 36 project hours shared across the software loop"
      ],
      [
        "Target",
        "Jan 18 · C++ golden model done · replay + occupancy numbers"
      ]
    ],
    [
      "Book state matches after every update",
      "Partial fills + cancels match",
      "Capacities and sequence rules written down"
    ]
  ],
  [
    "feed",
    "Market data",
    "ITCH replay and message decoding",
    [
      [
        "Input",
        "Historical ITCH or generated data · start from a known book"
      ],
      [
        "Messages",
        "C++: A/F/E/C/X/D/U · RTL first: A/E/X/D"
      ],
      [
        "Framing",
        "Offline file → MoldUDP64 packets → 64-bit stream"
      ],
      [
        "Check",
        "Byte order, alignment, lengths, gaps, duplicates"
      ],
      [
        "Time",
        "December software · late January RTL"
      ]
    ],
    [
      "Fields match the fixture",
      "Bad lengths cannot change the book",
      "Unsupported state-changing messages stop the run"
    ]
  ],
  [
    "order-book",
    "Order book",
    "Adds, cancels, executions",
    [
      [
        "C++",
        "Order ID → resting order · price → level quantity"
      ],
      [
        "RTL",
        "Start with 128 orders + 32 levels per side"
      ],
      [
        "Cases",
        "Partial fills, deletes, replaces, best-price removal"
      ],
      [
        "Memory",
        "Same-address updates, collisions, slot reuse, full tables"
      ],
      [
        "Target",
        "Feb 14 · parser + book match the reference"
      ]
    ],
    [
      "State matches after every committed update",
      "Deleting the best level finds the next one",
      "Unknown IDs, gaps and overflow have a fault path"
    ]
  ],
  [
    "signal",
    "OBI + decision",
    "Book imbalance and buy/sell decisions",
    [
      [
        "Signal",
        "OBI = (Qbid − Qask) / (Qbid + Qask)"
      ],
      [
        "First rule",
        "One threshold · ±1/4 · buy, sell, hold"
      ],
      [
        "RTL",
        "Compare 4 × (Qbid − Qask) with ±(Qbid + Qask)"
      ],
      [
        "Widths",
        "Widen first · zero depth and missing sides handled"
      ],
      [
        "Check",
        "Later test window · next midprice move · simple baseline"
      ],
      [
        "Scope",
        "Prediction check only · fills and profitability need a different model"
      ]
    ],
    [
      "C++ and RTL match at the thresholds",
      "Maximum quantities do not overflow",
      "Invalid books cannot trigger orders"
    ]
  ],
  [
    "orders",
    "Orders",
    "New, cancel, fills",
    [
      [
        "Loop",
        "NEW → ACK → partial FILL → CANCEL → CANCELED"
      ],
      [
        "State",
        "One active order · IDs · position · outstanding exposure"
      ],
      [
        "Races",
        "Fill while cancel is pending · duplicate replies · unknown send result"
      ],
      [
        "Transport",
        "Lab messages over UDP · OUCH/Soup/TCP later"
      ],
      [
        "Target",
        "March · full loop in simulation"
      ]
    ],
    [
      "Position and remaining quantity match",
      "Cancel-pending fills handled",
      "Unknown outcomes keep exposure reserved"
    ]
  ],
  [
    "implementation",
    "RTL + latency",
    "VCU118, timing closure, optimization",
    [
      [
        "First",
        "Vivado build + clocks/reset + counter/ILA"
      ],
      [
        "Board",
        "Golden trace from BRAM/UART first · final May 25 run over 10G"
      ],
      [
        "Ethernet",
        "Known frames first · Apr 11 link gate"
      ],
      [
        "RX",
        "PG210 has no ready input · buffer or fault on overflow"
      ],
      [
        "Measure",
        "Endpoints, cycles, clock, rate, drops, slack, resources"
      ],
      [
        "Optimize",
        "One bottleneck · same trace · before/after numbers"
      ],
      [
        "Target",
        "May 25 · end-to-end C++ + RTL + on-board verification + latency optimization"
      ],
      [
        "Latency",
        "35–45 ns wire-to-wire at 10G · stretch target · pin the endpoints and measure on board"
      ]
    ],
    [
      "Core matches the golden trace",
      "Routed setup and hold pass",
      "One measured change with identical outputs",
      "Physical 10G RX → book → decision → TX verified on board",
      "Wire latency measured at the declared endpoints"
    ]
  ]
]
path="project/index.html"
body='<ul class="checklist">'+''.join(row(path,"project-"+slug,"project/"+slug+".html",title) for slug,title,lede,parts,done in PROJECTS)+'</ul>'
page(path,"Trading pipeline","project","",body)
for slug,title,lede,parts,done in PROJECTS:
    path="project/"+slug+".html"
    body="".join("<h2>"+esc(h)+"</h2><p>"+esc(t)+"</p>" for h,t in parts)
    body+="<h2>Checks</h2>"+checks(done,"project-check-"+slug)
    body+="<div class='links'>"+a(path,"roadmap/weeks.html","Weekly allocations")+a(path,"reading/index.html","Reading")
    if slug=="feed":
        body+=ext("https://www.nasdaqtrader.com/content/technicalsupport/specifications/dataproducts/NQTVITCHspecification.pdf","ITCH 5.0")+ext("https://www.nasdaqtrader.com/content/technicalsupport/specifications/dataproducts/moldudp64.pdf","MoldUDP64")+ext("https://emi.nasdaq.com/ITCH/Nasdaq%20ITCH/","Sample data")
    if slug=="signal":
        body+=ext("https://arxiv.org/abs/1512.03492","Gould & Bonart")+ext("https://questdb.com/blog/order-book-imbalance-analysis/","OBI example")
    if slug=="implementation":
        body+=a(path,"project/latency.html","Latency calculator")+a(path,"reading/fpga.html","FPGA references")
    body+="</div>"
    page(path,title,"project",lede,body,("project/index.html","Project"))
path="project/latency.html"
body='''<div class="calculator"><label>Clock (MHz)<input id="clock" type="number" value="156.25" min="0.01" step="0.01"></label><label>Pipeline cycles<input id="cycles" type="number" value="6" min="1" step="1"></label><label>Wait cycles<input id="wait" type="number" value="0" min="0" step="1"></label></div><output id="latency" for="clock cycles wait" aria-live="polite"></output><p class="note">Cycles × clock period<br>Fabric calculation only · name the measured endpoints</p>'''
body+="<h2>Wire target</h2><p>35–45 ns at 10G · stretch target</p><p>First bit of the trigger frame at RX → first bit of the order frame at TX · board connectors · include MAC, PCS, GT and any module delay inside that boundary</p>"
body+="<h2>Shell budget</h2><p>PG210 v5.1 lists 54.4 ns RX + TX for its 32-bit 10G MAC/PCS configuration, before the transceiver and trading core</p><p>Hitting 35–45 ns needs a faster MAC/PCS path and cut-through processing · measure the shell first</p><div class='links'>"+ext("https://docs.amd.com/r/en-US/pg210-25g-ethernet/Latency","PG210 latency")+"</div>"
page(path,"Latency calculator","project","Cycles, clock period and explicit wait time.",body,("project/implementation.html","FPGA and optimization"))

READING=[
  [
    "cpp",
    "C++",
    "Compile, debug, model and replay",
    "18 focused hours + project practice",
    [
      [
        "Basics",
        "Functions, structs, fixed-width integers, file I/O"
      ],
      [
        "Memory",
        "References, const, lifetime, ownership"
      ],
      [
        "STL",
        "vector, map, unordered_map · costs and invalidation"
      ],
      [
        "Practice",
        "Build the reference model · debug a broken fixture"
      ]
    ],
    [
      [
        "https://www.learncpp.com/",
        "LearnCpp"
      ],
      [
        "https://en.cppreference.com/w/cpp/container",
        "C++ reference"
      ]
    ],
    [
      "Compile and debug a small replay",
      "Explain lifetime + container costs"
    ]
  ],
  [
    "algorithms",
    "Data structures and algorithms",
    "Arrays, hashes, trees, heaps",
    "20 focused hours + book-model practice",
    [
      [
        "First",
        "Big-O, logarithms, recursion, invariants, induction · 3 h"
      ],
      [
        "Core",
        "Arrays/queues/search · 3 h · hashing · 4 h · trees/balance · 4 h"
      ],
      [
        "Then",
        "Heaps · 2 h · BFS/DFS · 2 h · amortization/review · 2 h"
      ],
      [
        "MIT 6.006",
        "Spring 2020 · lectures 1–4, 6–8 · 9–10 later"
      ],
      [
        "CLRS",
        "Third edition · Ch 2–3, 6, 10–13, §17.4"
      ],
      [
        "Practice",
        "Growing array · fixed hash table · heap · AVL rotation trace"
      ],
      [
        "Later",
        "Full red-black deletion · MIT 6.046"
      ]
    ],
    [
      [
        "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/",
        "MIT 6.006"
      ],
      [
        "https://leetcode.com/",
        "LeetCode"
      ],
      [
        "https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/",
        "MIT 6.046"
      ]
    ],
    [
      "Explain the structures used by the book",
      "Solve a changed version + give the complexity"
    ]
  ],
  [
    "digital-design",
    "Digital design + SV",
    "Logic, registers, and RTL",
    "22 focused hours + RTL practice",
    [
      [
        "DDCA",
        "RISC-V edition · full book"
      ],
      [
        "Ch 1–2",
        "Numbers + combinational logic · 5 h"
      ],
      [
        "Ch 3",
        "Registers, FSMs, setup/hold, skew, synchronizers · 6 h"
      ],
      [
        "Ch 4",
        "HDL, widths, assignments, testbenches · 5 h"
      ],
      [
        "Ch 5",
        "Arithmetic, fixed point, counters, memory, FPGA logic · 4 h"
      ],
      [
        "Ch 8",
        "Memory hierarchy + cache basics · 2 h"
      ],
      [
        "Practice",
        "FIFO · round-robin arbiter · waveform + resource estimates"
      ],
      [
        "References",
        "Sutherland RTL modeling · Gotchas for bugs · Mehta for assertions"
      ]
    ],
    [
      [
        "https://pages.hmc.edu/harris/ddca/ddcarv.html",
        "Harris & Harris"
      ],
      [
        "https://hdlbits.01xz.net/wiki/Main_Page",
        "HDLBits"
      ],
      [
        "https://logi-code.com/challenge/sync-fifo/",
        "Logicode"
      ],
      [
        "https://docs.cocotb.org/en/stable/timing_model.html",
        "cocotb timing"
      ]
    ],
    [
      "Draw the circuit and waveform from RTL",
      "Write a checker that samples settled outputs"
    ]
  ],
  [
    "timing",
    "Timing + CDC",
    "Setup, hold, clocks, crossings",
    "9 focused hours + interview review",
    [
      [
        "Basics",
        "Setup/hold, skew, uncertainty · 2 h"
      ],
      [
        "Constraints",
        "Clocks, I/O delays, clock relationships · 2 h"
      ],
      [
        "Crossings",
        "CDC + reset · 2 h"
      ],
      [
        "Reports",
        "Routed critical path · 2 h"
      ],
      [
        "Exceptions",
        "False/multicycle paths + coverage · 1 h"
      ],
      [
        "Practice",
        "One relevant STA problem each week · daily sheets are optional"
      ]
    ],
    [
      [
        "https://docs.amd.com/r/en-US/ug903-vivado-using-constraints",
        "UG903"
      ],
      [
        "https://docs.amd.com/r/en-US/ug906-vivado-design-analysis",
        "UG906"
      ]
    ],
    [
      "Explain a setup failure and a hold failure",
      "Explain a level, pulse and multi-bit crossing",
      "Justify the endpoints of an exception"
    ]
  ],
  [
    "systems",
    "OS + networking",
    "Processes, memory, packets",
    "9 focused hours · OS 4 + networking 5",
    [
      [
        "Networking",
        "Ethernet/IP/UDP/TCP · lengths · checksums · sequencing"
      ],
      [
        "Feed",
        "Offline framing vs MoldUDP64 · gaps + reseeding"
      ],
      [
        "OS",
        "OSTEP Ch 4–5, 13–14, 18, 26–28 · selected parts"
      ],
      [
        "Practice",
        "Stack/heap · page fault · data race · packet walkthrough"
      ],
      [
        "Host",
        "Single-threaded replay first"
      ]
    ],
    [
      [
        "https://pages.cs.wisc.edu/~remzi/OSTEP/",
        "OSTEP"
      ]
    ],
    [
      "Walk a packet from host bytes to RTL",
      "Explain lifetime, a page fault and a data race"
    ]
  ]
]
path="reading/index.html"
items=[("cpp","C++"),("algorithms","Data structures and algorithms"),("digital-design","Digital design + SystemVerilog"),("fpga","FPGA Resources"),("timing","Timing + CDC"),("architecture","Computer architecture"),("systems","OS + networking")]
body='<ul class="checklist">'+''.join(row(path,"reading-"+slug,"reading/"+slug+".html",title) for slug,title in items)+'</ul>'
page(path,"Reading","reading","",body)
for slug,title,lede,budget,parts,links,done in READING:
    path="reading/"+slug+".html"
    extras={"cpp":["primer","ppp"],"algorithms":["clrs"],"digital-design":["rtl","gotchas","sva"]}
    links=links+[MATERIALS[key] for key in extras.get(slug,[])]
    body="<p class='note'>"+esc(budget)+"</p>"+"".join("<h2>"+esc(h)+"</h2><p>"+esc(t)+"</p>" for h,t in parts)
    if slug=="cpp":
        body+="<h2>Pick one</h2><p>LearnCpp or Principles & Practice for the first pass · C++ Primer as a reference</p>"
    body+="<h2>Checks</h2>"+checks(done,"reading-check-"+slug)
    body+="<div class='links'>"+''.join(ext(url,label) for url,label in links)+(a(path,"reading/cpp-roadmap.html","C++ roadmap") if slug=="cpp" else "")+a(path,"roadmap/weeks.html","Weekly plan")+"</div>"
    page(path,title,"reading",lede,body,("reading/index.html","Reading"))

path="reading/cpp-roadmap.html"
cpp_plan=json.loads((ROOT/"data/cpp-roadmap.json").read_text(encoding="utf8"))
def cpp_tasks(prefix,items):
    if not items: return ''
    return '<ul class="resource-list">'+''.join('<li class="check-row">'+checkbox(prefix+'-'+key,label)+'<div class="item">'+content+'</div></li>' for key,label,content in items)+'</ul>'
def cpp_plain_tasks(prefix,items):
    return cpp_tasks(prefix,[(str(i),label[:1].upper()+label[1:],esc(label[:1].upper()+label[1:])) for i,label in enumerate(items)])
body="<p class='note'>Jan 18 · checked C++ golden model + a first pass through the DSA it uses</p>"
body+="<div class='links'>"+materials("learncpp","clrs","primer","mit6006")+"</div>"
body+="<p>LearnCpp for the language · CLRS third edition for DSA · Primer fifth edition as a reference · LeetCode for practice</p>"
body+="<p class='small'>CLRS + Primer section numbers refer to your copies · checkmarks save in this browser</p>"
body+="<h2>[ MIT · optional ]</h2><ul class='plain'><li>Try CLRS + an exercise first</li><li>If you cannot trace it or explain why it works, use the matching lecture, then retry</li><li>Choose the video or notes · it replaces that day’s DSA reading</li><li>Keep implementation, exercises and LeetCode time</li></ul>"
body+="<h2>[ Daily template ]</h2>"+table(["Weeks","C++","DSA + LeetCode","Project"],[["1–2","75 min","45 min","60 min"],["3–6","45 min","45 min","90 min"]])
body+="<ul class='plain'><li>Six days of new work · seventh day for review + unfinished tasks</li><li>Project work counts as C++ practice</li></ul>"
body+="<p class='note'>Three hours/day = 18 h before review · use this template during breaks<br>School weeks stay inside the main 10–12 h budget across all tracks · these hours are not extra</p>"
body+="<div class='links'>"+a(path,"roadmap/budget.html","Time plan")+''.join(a(path,"reading/cpp-roadmap.html#week-"+str(w["n"]),"Week "+str(w["n"])) for w in cpp_plan["weeks"])+"</div>"
for w in cpp_plan["weeks"]:
    prefix=f'cpp-w{w["n"]}'
    body+=f'<div class="cpp-week"><h2 id="week-{w["n"]}">[ Week {w["n"]} · {esc(w["title"])} ]</h2><p class="small">{esc(w["dates"])}</p>'
    body+='<h3>[ LearnCpp ]</h3>'+cpp_tasks(prefix+'-learncpp',[(item['section'],item['section']+' · '+item['label'],ext(item['url'],item['section']+' · '+item['label'])) for item in w['learncpp']])
    if w['primer']:
        body+='<h3>[ C++ Primer · 5e ]</h3>'+cpp_plain_tasks(prefix+'-primer',['§'+section+' · '+label for section,label in w['primer']])
    body+='<h3>[ MIT 6.006 · optional ]</h3>'
    if w['mit']:
        body+=cpp_tasks(prefix+'-mit',[(str(item['n']),'Lecture '+str(item['n'])+' · '+item['label'],ext(item['video'],'Lecture '+str(item['n'])+' · '+item['label'])+' · '+ext(item['notes'],'Notes')) for item in w['mit']])
    else:
        body+=cpp_tasks(prefix+'-mit',[('review','Revisit a weak topic',ext('https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/video_galleries/lecture-videos/','Revisit a weak topic')+' · '+ext('https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/pages/lecture-notes/','Notes'))])
    body+='<h3>[ CLRS · 3e ]</h3>'+cpp_plain_tasks(prefix+'-clrs',w['clrs'].split(' · '))
    if w['n']==4: body+='<p class="small">Full custom red-black deletion can wait</p>'
    body+='<h3>[ LeetCode ]</h3>'+cpp_tasks(prefix+'-leetcode',[(slug,label,ext('https://leetcode.com/problems/'+slug+'/',label)) for label,slug in w['problems']])
    practice=w['practice'].split(' · ')
    practice=[item for item in practice if not item.endswith('can wait')]
    if w['n']==5:
        body+=cpp_plain_tasks(prefix+'-leetcode-review',[practice.pop()])
    if w['n']==6:
        body+=cpp_plain_tasks(prefix+'-leetcode-review',practice[:2])
        practice=practice[2:]
    body+='<h3>[ Goal for the week ]</h3>'
    body+=cpp_plain_tasks(prefix+'-practice',practice)
    body+=cpp_plain_tasks(prefix+'-build',w['build'].split(' · '))
    body+=cpp_plain_tasks(prefix+'-pass',['Done when · '+item for item in w['pass'].split(' · ')])+'</div>'
body+="<h2>[ Jan 18 · release ]</h2>"+cpp_plain_tasks('cpp-release',['Run the final regression','Tag the golden-model release','Save the source revision, occupancy results and instructions'])
body+="<h2>[ After Jan 18 ]</h2><p>Broader interview DSA alongside RTL · one introductory pass + practice each week · carry difficult topics forward</p>"
for i,w in enumerate(cpp_plan['after']):
    prefix=f'cpp-after-{i}'
    body+='<div class="cpp-week"><h2>[ '+esc(w['dates'])+' · '+esc(w['focus'])+' ]</h2>'
    body+='<h3>[ CLRS · 3e ]</h3>'+cpp_plain_tasks(prefix+'-clrs',w['clrs'].split(' · '))
    if w['problems']:
        body+='<h3>[ LeetCode ]</h3>'+cpp_tasks(prefix+'-leetcode',[(slug,label,ext('https://leetcode.com/problems/'+slug+'/',label)) for label,slug in w['problems']])
    body+='<h3>[ Goal for the week ]</h3>'+cpp_plain_tasks(prefix+'-goal',w['result'].split(' · '))+'</div>'
body+="<h2>[ Know it when ]</h2>"+cpp_plain_tasks('cpp-know',['Trace it','Implement the basic operations','Explain the costs','Handle a changed problem without copying an example'])
body+="<h2>[ If the week slips ]</h2><ul class='plain'><li>Use the review day</li><li>Reduce new LeetCode problems</li><li>Defer the custom heap</li><li>Protect independent correctness checks + the reproducible release</li></ul>"
body+="<div class='links'>"+a(path,"project/golden-model.html","Golden model")+a(path,"reading/algorithms.html","DSA")+a(path,"roadmap/weeks.html","Weekly plan")+"</div>"
page(path,"C++ roadmap","reading","Dec 7, 2026 — Jan 18, 2027",body,("reading/cpp.html","C++"))

path="reading/architecture.html"
body="<p class='note'>3 focused hours + class/project practice</p>"
body+="<h2>Computer Architecture: A Quantitative Approach</h2><p>Seventh edition · 1.9–1.10 performance · Appendix B caches · C.1–C.3 pipeline hazards</p>"
body+="<h2>Topics</h2>"+checks(["Latency vs throughput","Pipelines + hazards","Caches + locality","Speedup limits"],"architecture")
body+="<p class='note'>DDCA first · GPUs and deeper architecture after the baseline</p><div class='links'>"+materials("caqa","eth","ostep")+a(path,"reading/digital-design.html","DDCA")+a(path,"reading/systems.html","OS + networking")+"</div>"
page(path,"Computer architecture","reading","CPUs, GPUs, caches, memory",body,("reading/index.html","Reading"))
path="reading/fpga.html"
manuals=[
("DS890","Architecture overview","Device family, VU9P resources and the difference between resource counts and implemented performance.","https://docs.amd.com/v/u/en-US/ds890-ultrascale-overview"),
("DS923","Device characteristics","Actual speed grade and applicable device limits. Routed timing establishes the design's achieved result.","https://docs.amd.com/r/en-US/ds923-virtex-ultrascale-plus"),
("ITCH 5.0","Market-data specification","Data types, directory/readiness, add and modify messages. Pin revision/fixtures; the supplied local copy is dated 03/06/2015.","https://www.nasdaqtrader.com/content/technicalsupport/specifications/dataproducts/NQTVITCHspecification.pdf"),
("PG065","Clocking Wizard","Only the selected clock, reset and lock interface when a derived fabric clock is needed.","https://docs.amd.com/r/en-US/pg065-clk-wiz"),
("PG182","Transceiver Wizard","Generated reset and user-clocking helpers when the chosen shell needs them.","https://docs.amd.com/r/en-US/pg182-gtwizard-ultrascale"),
("PG210","10G/25G Ethernet","Licensing, RX/TX interface, final frame status, clock/reset and example design.","https://docs.amd.com/r/en-US/pg210-25g-ethernet"),
("UG572","Clocking resources","Buffers, regions, MMCM/PLL and relationships used by the shell.","https://docs.amd.com/r/en-US/ug572-ultrascale-clocking"),
("UG573","Memory resources","Synchronous reads, output registers, write modes, same-port versus cross-port collisions.","https://docs.amd.com/r/en-US/ug573-ultrascale-memory-resources"),
("UG574","Configurable logic blocks","LUTs, storage, muxes, carry logic and inference.","https://docs.amd.com/r/en-US/ug574-ultrascale-clb"),
("UG578","GTY transceivers","Clock/reset/initialization and loopback only when resolving a real link issue.","https://docs.amd.com/v/u/en-US/ug578-ultrascale-gty-transceivers"),
("UG900","Logic simulation","Behavioral simulation, testbenches, waveforms and regression evidence.","https://docs.amd.com/r/en-US/ug900-vivado-logic-simulation"),
("UG901","Synthesis","RAM HDL coding, arithmetic/reset inference and actual mapped cells.","https://docs.amd.com/r/en-US/ug901-vivado-synthesis"),
("UG903","Constraints","Clocks, I/O delays, relationships, endpoint coverage and justified exceptions.","https://docs.amd.com/r/en-US/ug903-vivado-using-constraints"),
("UG904","Implementation","Placement/routing, checkpoints and reproducible settings.","https://docs.amd.com/r/en-US/ug904-vivado-implementation"),
("UG906","Analysis and timing closure","Timing reports, critical paths, clock interaction and CDC.","https://docs.amd.com/r/en-US/ug906-vivado-design-analysis"),
("UG908","Programming and debugging","Hardware Manager, ILA and bitstream/debug identity.","https://docs.amd.com/r/en-US/ug908-vivado-programming-debugging"),
("UG949","Design methodology","Initial design checks and root-cause timing closure.","https://docs.amd.com/r/en-US/ug949-vivado-design-methodology"),
("UG974","Primitive library","Look up RAMB36E2 and clock/reset primitives actually used.","https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries"),
("UG1224","VCU118 board guide","Actual part/revision, JTAG, QSFP lane and reference-clock connections.","https://docs.amd.com/api/khub/documents/Uoc4S9pQd1uve6kiGiG2kA/content"),
("UG1085","Zynq reference manual","The file titled Xilinx Ultrascale +.pdf is a Zynq TRM. Its Arm processing-system material is outside this VCU118 baseline.","https://docs.amd.com/r/en-US/ug1085-zynq-ultrascale-trm")
]
body="<p>Read the section for the current task · match the installed Vivado/IP version</p>"
body+=table(["Document","Read for this result"],[[(ext(url,ident) if url else esc(ident))+"<br>"+esc(label),esc(use)] for ident,label,use,url in manuals])
body+="<h2>Use the hardware reports</h2>"+checks(["Estimate LUT/FF/RAM/cycles before synthesis, then compare.","Explain the chosen RAM read latency and collision behavior.","Keep source, clocks, constraints and report identity together."],"fpga-reference")
body+="<div class='links'>"+ext("https://docs.amd.com/","AMD documentation")+a(path,"project/implementation.html","FPGA implementation")+a(path,"reading/timing.html","Timing + CDC")+"</div>"
page(path,"FPGA Resources","reading","Read the section that resolves the current task.",body,("reading/index.html","Reading"))
print(f"Generated {len(list(ROOT.rglob('*.html')))} HTML pages.")
