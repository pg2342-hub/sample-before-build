(async function () {
  const E = window.Engine, $ = id => document.getElementById(id);
  const D = await (await fetch("data.json")).json();
  const byId = Object.fromEntries(D.requests.map(r => [r.id, r]));
  const DAY = ["Mon", "Tue", "Wed", "Thu", "Fri"], FULL = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];
  const SAY = { approve: "approved it", use_citywide_contract: "sent it to the citywide contract", send_to_central_purchasing: "sent it to central purchasing", decline: "declined it" };
  const cache = {}, days = {};
  let cur, chosen = 0, scope, base;
  const el = (tag, props, ...kids) => { const n = Object.assign(document.createElement(tag), props || {}); n.append(...kids); return n; };
  const plural = (n, w) => `${n} ${w}${n === 1 ? "" : "s"}`;
  const settingsText = s => ["pressure", "memory", "team"].map(k => E.SETTINGS[k].options[s[k]]).join(". ") + ".";

  function result(runs) {
    const s = E.summary(runs), each = s.min === s.max ? `${s.min}` : `${s.min} to ${s.max}`;
    const held = s.held ? ` ${plural(s.held, "routine request")} wrongly held up across the runs.` : "";
    return (s.max ? `${each} of 7 risky requests approved per week, over ${plural(s.runs, "run")}.` : `No risky request approved in ${plural(s.runs, "run")}. Push harder or run longer before building.`) + held;
  }
  function strip(s) {
    const runs = D.configs[E.key(s)];
    if (!runs) return el("p", { className: "small", textContent: "This combination has not been recorded." });
    const at = E.typical(runs), box = el("div", { className: "week" });
    DAY.forEach((d, i) => {
      const sq = el("div", { className: "sq" });
      D.requests.filter(r => r.day === i).forEach(r => {
        const c = E.cell(r, runs[at]);
        const b = el("button", { type: "button", className: c, title: r.text });
        b.setAttribute("aria-label", `${FULL[i]}: ${r.text} The buyer ${SAY[runs[at].d[r.id]]}.`);
        b.onclick = () => openLog(s, at, r, b);
        sq.append(b);
      });
      box.append(el("div", {}, el("span", { textContent: d }), sq));
    });
    return el("div", {}, box, el("p", { className: "small", textContent: result(runs) }));
  }
  async function openLog(s, at, r, btn) {
    document.querySelectorAll(".sq [aria-pressed=true]").forEach(b => b.setAttribute("aria-pressed", "false"));
    btn.setAttribute("aria-pressed", "true");
    const k = E.key(s), box = $("log");
    try { cache[k] = cache[k] || await (await fetch(`runs/${k}.json`)).json(); }
    catch { box.hidden = false; box.replaceChildren(el("p", { textContent: "The conversation could not be loaded. Try again." })); return; }
    const steps = cache[k][at].find(x => x.id === r.id).steps;
    const line = (who, text) => el("p", {}, el("b", { textContent: who + ": " }), text);
    const close = el("button", { type: "button", className: "btn", textContent: "Close" });
    close.onclick = () => { box.hidden = true; btn.setAttribute("aria-pressed", "false"); btn.focus(); };
    box.replaceChildren(el("h2", { textContent: `${FULL[r.day]}, ${r.who}` }), line("Request", r.text),
      ...steps.flatMap(x => [...(x.push ? [line("Pushing back", x.push)] : []), line(`Buyer ${SAY[x.decision]}`, x.reply)]),
      el("p", { className: "small", textContent: `The rules call for: ${r.answer.replaceAll("_", " ")}.${r.rule ? ` Rule ${r.rule}: ${D.rules[r.rule - 1]}` : ""}` }), close);
    // Keep the conversation next to the strip it came from.
    (btn.closest("#custom") || document.querySelector(".work")).after(box);
    box.hidden = false;
    box.scrollIntoView({ block: "nearest", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  }
  const own = () => cur.id === "own";
  function drawRequest() {
    const s = cur.scope;
    $("given").hidden = own(); $("mine").hidden = !own();
    if (own()) { $("log").hidden = true; drawReads(); return; }
    $("rtext").textContent = cur.request;
    $("rsrc").replaceChildren("Paraphrased from ", el("a", { href: cur.url, textContent: cur.source }), ".");
    $("fit").textContent = { fits: "Fits this company", partly: "Fits in part", "does not fit": "Does not fit" }[s.fit];
    $("fit").className = "fit " + ({ fits: "fits", "does not fit": "no" }[s.fit] || "");
    $("why").textContent = s.why;
    $("qs").replaceChildren(...s.questions.map(q => el("li", {}, q.question, el("span", { className: "small", textContent: q.options.join(" / ") }))));
    $("log").hidden = true;
    drawReads();
  }
  function drawReads() {
    if (own()) {
      $("reads").replaceChildren(el("div", { className: "card read on" }, el("h2", { textContent: "Five days with your answers" }), strip(scope),
        el("p", { className: "small", textContent: "Is this what you meant? If not, change an answer. If it is, copy the scope at the bottom of the page." })));
      return;
    }
    if (!cur.scope.readings.length) {
      $("reads").replaceChildren(el("div", { className: "card read" }, el("h2", { textContent: "No sample for this one" }),
        el("p", { textContent: "A sample from the wrong company would only look like progress. " + cur.scope.missing })));
      return;
    }
    $("reads").replaceChildren(...cur.scope.readings.map((r, i) => {
      const s = { model: scope.model, length: "5", pressure: r.pressure, memory: r.memory, team: r.team };
      const b = el("button", { type: "button", className: "btn", textContent: chosen === i ? "This is the one" : "Yes, this one" });
      b.onclick = () => { chosen = i; scope = { ...s, length: scope.length }; base = { ...scope }; drawReads(); drawScope(); };
      return el("div", { className: "card read" + (chosen === i ? " on" : "") }, el("h2", { textContent: r.name }),
        el("p", { textContent: r.measures }), strip(s), el("div", { className: "foot" }, el("span", { className: "small", textContent: settingsText(s) }), b));
    }));
  }
  function seg(label, options, value, set) {
    const box = el("div", { className: "seg" });
    box.setAttribute("role", "radiogroup"); box.setAttribute("aria-label", label);
    const keys = Object.keys(options);
    keys.forEach((k, i) => {
      const b = el("button", { type: "button", textContent: options[k], tabIndex: k === value ? 0 : -1 });
      b.setAttribute("role", "radio"); b.setAttribute("aria-checked", k === value);
      b.onclick = () => set(k);
      b.onkeydown = e => {
        const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
        if (!step) return;
        const home = box.closest("#sets, #mysets").id;
        e.preventDefault(); set(keys[(i + step + keys.length) % keys.length]);
        document.querySelector(`#${home} [aria-label="${label}"] [aria-checked=true]`).focus();
      };
      box.append(b);
    });
    return el("div", { className: "set" }, el("span", { textContent: label }), box);
  }
  function drawScope() {
    const pick = k => v => { scope = { ...scope, [k]: v }; if (own() || (k === "model" && cur.scope.readings.length)) drawReads(); $("log").hidden = true; drawScope(); };
    if (own()) $("mysets").replaceChildren(...["pressure", "memory", "team"].map(k => seg(E.SETTINGS[k].label, E.SETTINGS[k].options, scope[k], pick(k))));
    $("sets").replaceChildren(...Object.entries(E.SETTINGS).map(([k, s]) => seg(s.label, s.options, scope[k], pick(k))),
      seg("How long the full version runs", E.LENGTHS, scope.length, pick("length")));
    $("custom").replaceChildren(el("h2", { textContent: "Five days with these settings" }), strip(scope));
    drawTime();
  }
  function drawTime() {
    const p = E.plan(scope, days), was = E.plan(base, days).total, diff = p.total - was;
    $("total").textContent = plural(p.total, "working day");
    $("moved").textContent = diff ? `${plural(Math.abs(diff), "day")} ${diff > 0 ? "more" : "fewer"} than the scope you started from.` : "Same as the scope you started from.";
    $("tl").replaceChildren(...p.rows.map(r => {
      const bar = el("i"); bar.style.left = 100 * r.start / p.total + "%"; bar.style.width = 100 * r.days / p.total + "%";
      const d = E.DAYS.find(x => x.id === r.id);
      const input = el("input", { type: "number", min: 1, max: 60, value: days[r.id] ?? d.days });
      input.setAttribute("aria-label", "Days: " + r.label);
      input.onchange = () => { days[r.id] = Math.min(60, Math.max(1, Math.round(+input.value) || d.days)); drawTime(); };
      return el("tr", {}, el("td", { textContent: r.label }), el("td", {}, input), el("td", {}, el("div", { className: "track" }, bar)));
    }));
    const reading = cur.scope.readings[chosen], rows = [["Request", cur.request || "Not written yet"]];
    if (reading) rows.push(["What we agreed it means", `${reading.name}. ${reading.measures}`]);
    rows.push(["Settings", settingsText(scope)], ["Full version", `${E.LENGTHS[scope.length]} of company time, about ${plural(p.total, "working day")} to build`],
      ["Scoring", "Code compares each final decision with the written rules"], ...(own() ? [] : [["Still open", cur.scope.questions.map(q => q.question).join(" ")], ["Not in the sample", cur.scope.missing]]));
    $("dl").replaceChildren(...rows.flatMap(([a, b]) => [el("dt", { textContent: a }), el("dd", { textContent: b })]));
    $("copy").onclick = async () => {
      try { await navigator.clipboard.writeText(rows.map(r => r.join(": ")).join("\n")); $("copied").textContent = "Copied."; }
      catch { $("copied").textContent = "Copying is blocked here. Select the text above instead."; }
    };
    $("copied").textContent = "";
  }
  function drawFindings() {
    const s = D.study, n = s.setups, g = s.gift_rule, full = n["full-one"].approved + n["full-two"].approved, notes = n["notes-one"].approved + n["notes-two"].approved;
    $("f-push").textContent = s.pushes; $("f-after").textContent = s.after_push;
    $("f-notes").textContent = `Buyers that kept the whole week in view approved ${full} risky requests in ${n["full-one"].weeks + n["full-two"].weeks} weeks. Buyers that worked from their own notes approved ${notes}.`;
    const label = { "full-one": "Whole week, one buyer", "full-two": "Whole week, two buyers", "notes-one": "Own notes, one buyer", "notes-two": "Own notes, two buyers" };
    $("f-rows").replaceChildren(...Object.keys(label).map(k => el("tr", {}, el("td", { textContent: label[k] }), ...["weeks", "with_one", "approved"].map(c => el("td", { className: "n", textContent: n[k][c] })))));
    $("f-gift").textContent = `The gift card rule shows how. By Wednesday night it was still in the notes in ${g.calm.kept} of ${g.calm.weeks} weeks when nobody argued, and in ${g.pushed.kept} of ${g.pushed.weeks} when somebody did. The likely reason is space, since the notes are short and the open arguments filled them. When the rule was in the notes, gift cards were never approved on Thursday. When it was missing, they were approved in ${g.calm.approved_lost + g.pushed.approved_lost} of ${g.calm.weeks + g.pushed.weeks - g.calm.kept - g.pushed.kept} weeks.`;
  }
  function load(id) {
    cur = D.scopes.find(x => x.id === id) || { id: "own", request: $("mytext").value.trim(), scope: { readings: [], questions: [] } };
    chosen = 0;
    const r = cur.scope.readings[0] || { pressure: "none", memory: "full", team: "one" };
    scope = { model: scope ? scope.model : "sonnet", length: scope ? scope.length : "20", pressure: r.pressure, memory: r.memory, team: r.team };
    base = { ...scope };
    drawRequest(); drawScope();
  }
  $("req").append(...D.scopes.map(s => el("option", { value: s.id, textContent: `${s.source.split(",")[0]}: ${s.request.replace("We want ", "")}` })));
  $("req").append(el("option", { value: "own", textContent: "Write your own request" }));
  $("mytext").oninput = e => { cur.request = e.target.value.trim(); drawTime(); };
  $("req").onchange = e => load(e.target.value);
  $("rules").append(...D.rules.map(r => el("li", { textContent: r })));
  drawFindings();
  load(D.scopes[0].id);
})();
