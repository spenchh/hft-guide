"""Generate the checked-in static pages. Standard library only."""
from pathlib import Path
from datetime import date,timedelta
import json,html,os

ROOT=Path(__file__).resolve().parents[1]
PLAN=json.loads((ROOT/"data/plan.json").read_text(encoding="utf8"))
WEEKS=PLAN["weeks"]
def esc(s): return html.escape(str(s),quote=True)
def rel(path,target):
    return os.path.relpath(ROOT/target,(ROOT/path).parent).replace("\\","/")
def a(path,target,label): return f'<a href="{esc(rel(path,target))}">{esc(label)}</a>'
def ext(url,label): return f'<a href="{esc(url)}">{esc(label)}</a>'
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
    doc=f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="color-scheme" content="only light">
  <meta name="theme-color" content="#ffffff">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{esc(lede)}">
  <title>{esc(title)} · FPGA Field Guide</title>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,600;1,400&amp;family=Source+Code+Pro:wght@400;600&amp;display=swap">
  <link rel="stylesheet" href="{esc(rel(path,'assets/style.css'))}">
  <script defer src="{esc(rel(path,'assets/app.js'))}"></script>
</head>
<body data-page="{esc('roadmap' if path=='index.html' else path)}">
  <a class="skip" href="#main">Skip to content</a>
  <header><nav aria-label="Main">{''.join(nav)}</nav></header>
  <main id="main"><section>{crumb}<h1>{esc(title)}</h1><p class="lede">{esc(lede)}</p>{body}</section></main>
  <footer>{ext('https://github.com/spenchh/hft-guide','Source')}</footer>
</body>
</html>
'''
    dest=ROOT/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(doc,encoding="utf8")

MONTHS=[
("december","Dec ’26","December","Build the software foundation.",[0,1,2,3,4],
["Verify the starting decoder and capture testbench.","Learn enough C++ to replay a tiny book trace.","Close a synthetic book → signal → order loop."],"Software and simulation only. Use the first weeks to learn and hand-check the behavior before copying it into RTL."),
("january","Jan","January","Freeze the reference. Shape the hardware.",[5,6,7,8],
["Release the golden model by January 17.","Measure the trace's order and price-level occupancy.","Define the bounded model and verify the streaming parser."],"Pin capacities, interfaces and exceptional behavior. Confirm a future board-access route by January 17; prepare the design in Vivado while access is unavailable."),
("february","Feb","February","Verify the parser and order book.",[9,10,11,12],
["Match the RTL book after every committed update by February 14.","Test gaps, capacity, unknown IDs and same-price updates.","Match OBI and decision boundary cases."],"Keep the first hardware profile small. Add F/C/U messages only after A/E/X/D and the bounded book are dependable."),
("march","Mar","March","Close the simulated trading loop.",[13,14,15,16,17],
["Verify NEW, ACK, partial fill, CANCEL and CANCELED.","Freeze the simulated loop before winter finals.","Build the integrated routed baseline during spring break."],"Winter exams are March 15–20. Use the March 22–28 break for integration. Spring begins March 30 with a Monday schedule."),
("april","Apr","April","Run the board baseline.",[18,19,20,21],
["Run the golden trace on the VCU118 when access is available.","Pass the Ethernet link gate by April 11 or use board replay.","Freeze the acceptance baseline by April 25."],"A BRAM/UART replay is the fallback when Ethernet integration slips. If there is no physical board access, record on-board validation as unfinished."),
("may","May","May","Measure, optimize, release.",[22,23,24,25,26],
["Keep one measured optimization with identical results.","Finish the demo and report by May 23.","Prepare the recruiting package and clean rebuild."],"Use the same workload for the comparison. Keep the final two weeks for release blockers, interview practice and coursework."),
("june","Jun","June","Rehearse and apply.",[26],
["Check the release and source links by June 5.","Explain one trace, one bug and one measured tradeoff.","Keep the June 7 exam period protected."],"This is the June 1–5 portion of the May 31 closeout week. Its hours are already included in that week, not an additional budget.")
]
month_for_week={w["n"]:m for m in MONTHS for w in WEEKS if w["n"] in m[4] and m[0]!="june"}
path="index.html"
timeline='<ol class="timeline" aria-label="Monthly milestones">'
for slug,label,title,summary,nums,done,note in MONTHS:
    timeline+=f'<li><span class="month">{esc(label)}</span><div class="bubble"><div class="check-row">{checkbox("milestone-"+slug,title)}<div class="item">{a(path,"roadmap/"+slug+".html",summary)}</div></div></div></li>'
timeline+='</ol><div class="links">'+a(path,"roadmap/budget.html","Time plan")+a(path,"roadmap/weeks.html","Weekly plan")+'</div>'
page(path,"Roadmap","roadmap","December 2026 — June 2027",timeline)
for slug,label,title,summary,nums,done,note in MONTHS:
    path="roadmap/"+slug+".html"
    body="<h2>Milestones</h2>"+checks(done,"month-"+slug)+"<p class=\"note\">"+esc(note)+"</p><h2>Week budgets</h2>"
    body+=table(["Week","Focus","P","F","I","B","Total"],[[a(path,f"roadmap/week-{w['n']:02d}.html",w["dates"]),esc(w["title"]),w["p"],w["f"],w["i"],w["b"],w["total"]] for w in WEEKS if w["n"] in nums])
    body+='<p class="small">Hours: P project · F focused foundations · I interviews/report · B unassigned contingency.</p>'
    body+="<h2>Done when</h2><p>"+esc(" ".join(done))+"</p><div class='links'>"+a(path,"roadmap/budget.html","Time plan")+a(path,"project/index.html","Project stages")+a(path,"reading/index.html","Reading")+"</div>"
    page(path,title,"roadmap",summary,body,("index.html","Roadmap"))
for w in WEEKS:
    path=f"roadmap/week-{w['n']:02d}.html"
    parent=month_for_week[w["n"]]
    body=table(["Project","Foundations","Interview/report","Buffer","Total"],[[f"{w['p']} h",f"{w['f']} h",f"{w['i']} h",f"{w['b']} h",f"{w['total']} h"]])
    body+="<h2>Build</h2><p>"+esc(w["build"])+"</p><h2>Learn</h2><p>"+esc(w["learn"])+"</p><h2>Pass condition</h2><p>"+esc(w["pass"])+"</p><p class='note'>"+esc(w["note"])+"</p>"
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
page(path,"Weekly plan","roadmap","One concrete result each week.",body,("index.html","Roadmap"))
path="roadmap/budget.html"
body=table(["Track","Hours"],[["Project engineering",160],["Focused foundations",81],["Interviews, report and recruiting",37],["Unassigned contingency",31],["Total reserved",309]])
body+="<p>The 309-hour reserve includes 278 hours of named work and 31 hours of buffer. It starts with the December 5–6 kickoff and runs through June 5. The demo and report target is May 23.</p>"
body+="<h2>A normal school week</h2>"+table(["Track","Hours"],[["Project, including a useful project meeting",7],["Focused foundations",3],["Recruiting/report",1],["Contingency",1],["Total",12]])
body+="<p>Early weeks move one project hour into foundations. Break weeks reserve 20–22 hours. Midterm weeks use 8; winter finals use at most 3 optional maintenance hours. Follow each week's exact split.</p><h2>Learning allocation</h2>"+table(["Track","Hours"],[["C++",18],["DSA",20],["DDCA / SystemVerilog",22],["STA / CDC",9],["Networking / OS / architecture",12],["Total focused study",81]])
body+="<p>These are guided-study hours. The project adds substantial practice. Reading, meetings and debugging are counted once. Daily exercises replace part of these blocks rather than creating a second workload.</p><p class='note'>Confirm exam deadlines and future class times each week. If two weeks slip, cut an extension or revise the remaining estimates instead of borrowing from the next quarter.</p><div class='links'>"+a(path,"roadmap/weeks.html","Every week")+a(path,"reading/index.html","Reading")+"</div>"
page(path,"Time plan","roadmap","A sustainable cap, with room for overruns.",body,("index.html","Roadmap"))

PROJECTS=[
("golden-model","C++ reference model","Define the correct output before RTL.",[
("Build","Use standard containers first: order ID → order, price → aggregate quantity, and vectors for fixtures. Add a tiny independent vector ledger. Keep integer fields, checked arithmetic, event order and startup state explicit."),
("Verify","A known trace produces exact fields, public-book state, OBI, order requests and simulator responses. Compare after every event, not just the final best quote."),
("Budget and timing","Weeks 2–6 carry 36 project hours across the software-loop work and baseline verification. Guided C++/DSA study is separate in the same weekly cap. Target the golden release for January 17."),
("Keep","A one-command replay, hand-checked fixtures, a reproducible log and peak-occupancy measurements.")],
["A manual trace matches the STL model and the independent ledger.","A partial fill followed by cancellation ends with the right remaining quantity and position.","The next expected sequence and all capacity assumptions are recorded."]),
("feed","Market-data decoding","Historical or simulated ITCH, with a declared profile.",[
("Input","Read offline ITCH from a known state and preserve actual message bytes when repacketizing. A random middle-of-day excerpt is not self-initializing. MoldUDP64 and offline-file framing are separate layers."),
("Profile","Software handles A/F/E/C/X/D/U and required readiness/directory state. Start RTL with A/E/X/D. Add F/C/U only after the base is verified. Stop on unsupported state-changing events rather than silently dropping them."),
("Verify","Hand-decoded bytes, every alignment in a 64-bit word, multiple messages per datagram, partial final beats, malformed lengths, gaps, duplicates and wrong session."),
("Budget and timing","Software parsing begins in December; streaming RTL begins in late January. Use the exact weekly allocations rather than treating this as another independent hour budget.")],
["Every decoded field matches a hand-checked fixture.","Malformed framing cannot update the book.","The feed profile, sequence policy and startup/reseed procedure are written down."]),
("order-book","Internal order book","Maintain state after every accepted event.",[
("Software","Track resting public orders by ID and aggregate quantity by price and side. Test partial execution, partial cancel, delete, replace and removal of the best quote."),
("Hardware","Start with a controlled capacity such as 128 orders and 32 occupied levels per side. A bounded serialized lookup is a valid first implementation. Measure the trace before promising historical-day coverage."),
("Hazards","Back-to-back updates to the same order or price, lookup collisions, slot reuse, arithmetic underflow, full capacity and memory read/write semantics need explicit tests."),
("Budget and timing","January defines the bounded model. February implements and verifies lookup, levels and best quotes. The parser/book gate is February 14.")],
["C++ and RTL state agree after every committed update.","Removing the best level exposes the correct next level.","Overflow, unknown references and gaps have a defined fault result."]),
("signal","OBI and decision","One small signal, with exact arithmetic.",[
("Signal","At the best level, OBI = (Qbid − Qask) / (Qbid + Qask) when the sum is positive. Begin with one threshold such as ±1/4 and define buy, sell, hold and equality behavior."),
("Hardware","A threshold comparison can use 4 × (Qbid − Qask) against ±(Qbid + Qask). Widen signed operands before subtraction or shifting. Define zero depth, missing side, invalid book and stale data."),
("Evaluation","Use a later time window to test the fixed rule against the next distinct midprice move. Report sample count, class balance, the no-signal fraction and a simple baseline. A prediction result is not a realistic execution or profitability result."),
("Budget and timing","The C++ rule is fixed before RTL. February adds the integer signal and risk-aware decision. Deeper OBI, order-flow imbalance and microprice are extensions.")],
["C++ and RTL match at both threshold boundaries.","Maximum values cannot overflow into the wrong decision.","An invalid or missing-sided book cannot trigger a new order."]),
("orders","Orders and responses","Close the loop with an external simulator.",[
("Baseline","Use a small documented lab NEW/CANCEL protocol and ACK/REJECT/FILL/CANCELED responses. Keep one active own order, unique IDs, private position and outstanding exposure."),
("Lifecycle","Reserve risk before a NEW leaves the core. Handle partial fills, cancellation pending, a fill while cancellation is pending, duplicate/stale responses and an unknown send outcome."),
("Transport","Carry the lab messages over UDP after Ethernet is ready. The lab protocol is not Nasdaq OUCH. Exact OUCH payloads and SoupBinTCP/TCP are separate later milestones."),
("Budget and timing","The software loop appears over winter break; March closes the RTL feedback loop. Target a bit-exact simulation before winter finals.")],
["NEW → ACK → partial FILL → CANCEL → CANCELED reconciles exactly.","Cancel-pending fills update remaining quantity and position correctly.","Unknown outcomes inhibit new requests and retain uncertain exposure."]),
("implementation","FPGA and optimization","Measure a correct routed design, then improve it.",[
("Board","Prepare and implement in Vivado while physical access is unavailable. First verify clock/reset, a counter/ILA trace and the generated example. Reuse the MAC/PCS/PMA and its supported helpers."),
("Integration","Run the golden trace from BRAM/UART on the board, then use physical Ethernet if its April 11 gate passes. PG210 RX has no ready input: buffers and a declared overflow policy must adapt to that boundary."),
("Evidence","Keep simulation, post-route timing and physical board measurements separate. Record named latency endpoints, cycles, clock, throughput, drops, queue occupancy, setup/hold slack and resource use."),
("Optimization","Choose one measured bottleneck: lookup, best-price scan, arithmetic width, BRAM registration or pipeline placement. Re-run the same workload and compare the full tradeoff."),
("Budget and timing","March break integrates the routed baseline. April runs acceptance. May measures one optimization and finishes the release by May 23.")],
["The complete bounded loop matches the golden trace.","The routed design meets its meaningful setup and hold constraints.","One before/after comparison preserves outputs and records cycles, ns, throughput and resources."])
]
path="project/index.html"
body='<ul class="checklist">'+''.join(row(path,"project-"+slug,"project/"+slug+".html",title) for slug,title,lede,parts,done in PROJECTS)+'</ul>'
page(path,"Trading pipeline","project","One symbol. One signal. A verified loop.",body)
for slug,title,lede,parts,done in PROJECTS:
    path="project/"+slug+".html"
    body="".join("<h2>"+esc(h)+"</h2><p>"+esc(t)+"</p>" for h,t in parts)
    body+="<h2>Pass conditions</h2>"+checks(done,"project-check-"+slug)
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
body='''<div class="calculator"><label>Clock (MHz)<input id="clock" type="number" value="156.25" min="0.01" step="0.01"></label><label>Pipeline cycles<input id="cycles" type="number" value="6" min="1" step="1"></label><label>Wait cycles<input id="wait" type="number" value="0" min="0" step="1"></label></div><output id="latency" for="clock cycles wait" aria-live="polite"></output><p class="note">This calculates cycles × clock period. It does not measure a routed implementation or include unmodeled MAC, PHY, network or host delay. State the two endpoints beside every measured number.</p>'''
page(path,"Latency calculator","project","Cycles, clock period and explicit wait time.",body,("project/implementation.html","FPGA and optimization"))

READING=[
("cpp","C++","Compile, debug, model and replay.","18 focused hours, plus project practice.",[
("Start","Compile/run/debug; variables, functions, structs and fixed-width integers. Then references, const, lifetime, ownership and file I/O."),
("Use","Learn vector, map and unordered_map well enough to explain their operations, costs and invalidation rules. Build the dependable reference using the standard library."),
("Practice","Hand-check byte order, inspect a broken fixture, follow a pointer/reference lifetime and reproduce an invalid input. Use the software model for repeated practice.")],
[("https://www.learncpp.com/","LearnCpp"),("https://en.cppreference.com/w/cpp/container","Container reference")],
["Compile and debug a small replay program without a generated solution.","Explain a reference's lifetime and a container operation's cost."]),
("algorithms","Data structures and algorithms","Choose structures and explain their cost.","20 focused hours, reinforced by the book model.",[
("Prerequisites","Use 3 hours for logarithms, Big-O, recursion, an invariant and a simple induction proof. MIT 6.006 expects programming and discrete math; use its diagnostic rather than rushing every lecture."),
("Sequence","MIT 6.006 Spring 2020: L1 introduction; L2 dynamic arrays; L3 sorting; L4 hashing; L6 binary trees; L7 AVL; L8 heaps. L9–10 BFS/DFS are later interview coverage."),
("Practice","Allocate 3 hours to arrays/queues/search, 4 to hashing, 4 to BSTs/balance, 2 to heaps, 2 to graph traversal and 2 to amortization/review. These add to the 3 prerequisite hours."),
("Books","Use CLRS third edition Ch. 2–3, 6, 10–13 and §17.4 selectively. Trace rotations and use std::map for the dependable reference. Full custom red-black deletion and MIT 6.046 come after the baseline."),
("Exercises","Build a toy growing integer array, a collision-handling fixed hash table and a heap. Explain arbitrary cancellation with an index or lazy deletion. Solve or revisit about one C++ problem per normal week inside the existing study/interview time.")],
[("https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/pages/lecture-notes/","MIT 6.006"),("https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/pages/syllabus/","Prerequisites"),("https://leetcode.com/","Practice"),("https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/","Later: MIT 6.046")],
["Explain why the order-ID and price-level lookups use different structures.","Solve a changed version of an earlier problem and justify complexity."]),
("digital-design","Digital design + SystemVerilog","Turn the specification into a circuit.","22 focused hours, plus the RTL project.",[
("DDCA sequence","Use the full Harris & Harris RISC-V edition. Ch. 1 number representation: 2 h; Ch. 2 combinational logic: 3 h; Ch. 3 sequential design and timing: 6 h; Ch. 4 HDL: 5 h; Ch. 5 building blocks: 4 h; Ch. 8 memory systems: 2 h."),
("Important sections","3.2–3.4 registers/FSMs; 3.5 setup/hold/skew/metastability; 4.1–4.9 modeling and tests; 5.2 arithmetic; 5.3.1 fixed point; 5.4 counters; 5.5 memory; 5.6 logic arrays; 8.1–8.3 hierarchy/cache basics."),
("References","Sutherland's RTL Modeling with SystemVerilog is for the current modeling topic. Common_Gotchas is a bug reference. Mehta's SystemVerilog Assertions and Functional Coverage is for selected invariants, not a separate full verification course."),
("Practice","Draw a waveform before running simulation. Build a synchronous FIFO and a round-robin arbiter, estimate their hardware and inspect synthesis. Use an asynchronous FIFO after the CDC fundamentals."),
("Scope","Chapters 6–7 and a full CPU implementation are optional references after the basic datapath is understood. A file containing only the DDCA implementation appendix is not the full textbook.")],
[("https://pages.hmc.edu/harris/ddca/ddcarv.html","Harris & Harris"),("https://hdlbits.01xz.net/wiki/Main_Page","HDLBits"),("https://logi-code.com/challenge/sync-fifo/","FIFO exercise"),("https://docs.cocotb.org/en/stable/timing_model.html","cocotb timing")],
["Explain the registers, combinational logic and critical path implied by your RTL.","Write a self-checking test that observes settled outputs."]),
("timing","Timing + CDC","Constrain real behavior and explain the failing path.","9 focused hours, with short interview revision later.",[
("Allocation","Setup/hold/skew/uncertainty: 2 h. Clocks and I/O constraints: 2 h. CDC/reset: 2 h. Routed path interpretation: 2 h. Exceptions and coverage: 1 h."),
("Practice","Use one relevant STA exercise a week. Start with setup/hold and clock skew; then clocks, I/O delays, reset, pulse transfer and asynchronous FIFO pointers. Daily generated exercises are a library, not a backlog."),
("Reports","Inspect intended clock objects, endpoint coverage, setup and hold edge pairs, clock interactions, CDC and methodology findings. Green setup alone does not establish a correct set of assumptions."),
("Exceptions","A false path or multicycle path needs a real functional contract. Check the exact endpoint collections and hold behavior rather than broadly relaxing constraints.")],
[("https://docs.amd.com/r/en-US/ug903-vivado-using-constraints","UG903"),("https://docs.amd.com/r/en-US/ug906-vivado-design-analysis","UG906")],
["Diagnose a setup and a hold failure from their launch/capture edges.","Explain how the design safely transfers a level, a pulse and a multi-bit value."]),
("systems","Architecture + OS + networking","Learn the system around the datapath.","12 focused hours: networking 5, OS 4, architecture 3.",[
("Networking","Ethernet/IP/UDP/TCP responsibilities; lengths/checksums; offline versus Mold framing; sequencing and gap recovery; static isolated lab addressing; MAC RX/TX behavior. Draw the packet and clock-domain boundaries."),
("Operating systems","Use OSTEP Ch. 4–5 processes/API, 13–14 address spaces/memory API, 18 paging and 26–28 threads/locks selectively. Explain stack/heap, lifetime, a page fault and a data race. Start the replay tool single-threaded."),
("Architecture","CAQA seventh edition: 1.9–1.10 performance and quantitative principles, selected Appendix B cache basics, and Appendix C.1–C.3 pipeline hazards."),
("Lectures","Use ETH architecture or the supplied OS lecture series to clarify the same topic being studied. They replace reading time rather than adding full parallel courses. DDCA foundations come first.")],
[("https://pages.cs.wisc.edu/~remzi/OSTEP/","OSTEP"),("https://www.youtube.com/watch?v=7I-JOd51ctA&list=PL5Q2soXY2Zi8tTLVb-9CUHcfKXLWESjOD","ETH lectures")],
["Explain latency versus throughput, locality and a speedup limit.","Walk a market message from a host byte buffer through Ethernet to the FPGA."])
]
path="reading/index.html"
items=[("cpp","C++"),("algorithms","Data structures and algorithms"),("digital-design","Digital design + SystemVerilog"),("fpga","FPGA resources"),("timing","Timing + CDC"),("systems","Architecture + OS + networking")]
body='<ul class="checklist">'+''.join(row(path,"reading-"+slug,"reading/"+slug+".html",title) for slug,title in items)+'</ul>'
page(path,"Reading","reading","Read for the block you are building.",body)
for slug,title,lede,budget,parts,links,done in READING:
    path="reading/"+slug+".html"
    body="<p class='note'>"+esc(budget)+"</p>"+"".join("<h2>"+esc(h)+"</h2><p>"+esc(t)+"</p>" for h,t in parts)
    body+="<h2>Check your understanding</h2>"+checks(done,"reading-check-"+slug)
    body+="<div class='links'>"+''.join(ext(url,label) for url,label in links)+a(path,"roadmap/weeks.html","Weekly plan")+"</div>"
    page(path,title,"reading",lede,body,("reading/index.html","Reading"))
path="reading/fpga.html"
manuals=[
("DS890","Architecture overview","Device family, VU9P resources and the difference between resource counts and implemented performance.",None),
("DS923","Device characteristics","Actual speed grade and applicable device limits. Routed timing establishes the design's achieved result.",None),
("ITCH 5.0","Market-data specification","Data types, directory/readiness, add and modify messages. Pin revision/fixtures; the supplied local copy is dated 03/06/2015.","https://www.nasdaqtrader.com/content/technicalsupport/specifications/dataproducts/NQTVITCHspecification.pdf"),
("PG065","Clocking Wizard","Only the selected clock, reset and lock interface when a derived fabric clock is needed.",None),
("PG182","Transceiver Wizard","Generated reset and user-clocking helpers when the chosen shell needs them.",None),
("PG210","10G/25G Ethernet","Licensing, RX/TX interface, final frame status, clock/reset and example design.","https://docs.amd.com/r/en-US/pg210-25g-ethernet"),
("UG572","Clocking resources","Buffers, regions, MMCM/PLL and relationships used by the shell.",None),
("UG573","Memory resources","Synchronous reads, output registers, write modes, same-port versus cross-port collisions.","https://docs.amd.com/r/en-US/ug573-ultrascale-memory-resources"),
("UG574","Configurable logic blocks","LUTs, storage, muxes, carry logic and inference.","https://docs.amd.com/r/en-US/ug574-ultrascale-clb"),
("UG578","GTY transceivers","Clock/reset/initialization and loopback only when resolving a real link issue.",None),
("UG900","Logic simulation","Behavioral simulation, testbenches, waveforms and regression evidence.",None),
("UG901","Synthesis","RAM HDL coding, arithmetic/reset inference and actual mapped cells.","https://docs.amd.com/r/en-US/ug901-vivado-synthesis"),
("UG903","Constraints","Clocks, I/O delays, relationships, endpoint coverage and justified exceptions.","https://docs.amd.com/r/en-US/ug903-vivado-using-constraints"),
("UG904","Implementation","Placement/routing, checkpoints and reproducible settings.",None),
("UG906","Analysis and timing closure","Timing reports, critical paths, clock interaction and CDC.","https://docs.amd.com/r/en-US/ug906-vivado-design-analysis"),
("UG908","Programming and debugging","Hardware Manager, ILA and bitstream/debug identity.",None),
("UG949","Design methodology","Initial design checks and root-cause timing closure.",None),
("UG974","Primitive library","Look up RAMB36E2 and clock/reset primitives actually used.",None),
("UG1224","VCU118 board guide","Actual part/revision, JTAG, QSFP lane and reference-clock connections.",None),
("UG1085","Zynq reference manual","The file titled Xilinx Ultrascale +.pdf is a Zynq TRM. Its Arm processing-system material is outside this VCU118 baseline.",None)
]
body="<p>Read the relevant section during its engineering task. These 20 documents are a reference map, not 20 cover-to-cover assignments. Match each guide to the installed Vivado/IP version; online guides can point to newer releases.</p>"
body+=table(["Document","Read for this result"],[[(ext(url,ident) if url else esc(ident))+"<br>"+esc(label),esc(use)] for ident,label,use,url in manuals])
body+="<h2>Use the hardware reports</h2>"+checks(["Estimate LUT/FF/RAM/cycles before synthesis, then compare.","Explain the chosen RAM read latency and collision behavior.","Keep source, clocks, constraints and report identity together."],"fpga-reference")
body+="<div class='links'>"+ext("https://docs.amd.com/","AMD documentation")+a(path,"project/implementation.html","FPGA implementation")+a(path,"reading/timing.html","Timing + CDC")+"</div>"
page(path,"FPGA resources","reading","Read the section that resolves the current task.",body,("reading/index.html","Reading"))
print(f"Generated {len(list(ROOT.rglob('*.html')))} HTML pages.")
