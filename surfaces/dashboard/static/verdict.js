/* Master-verdict hero — follows the selected run and renders server wording. */
(function () {
  "use strict";

  var $ = function (id) { return document.getElementById(id); };
  var TARGETS = {
    pending_flags: ["trading", "flagbody"],
    degraded_feeds: ["trading", "stage-provider"],
    acceptance_warning: ["trading", "gate"],
    deploy_behind: ["infra", "infracards"],
    deploy_unverified: ["infra", "infracards"],
    bus_unverified: ["infra", "infracards"],
    bus_unreachable: ["infra", "infracards"],
    untracked_spend: ["infra", "infracards"]
  };

  function render(data) {
    var hero = $("verdict-hero");
    var light = data.light === "GREEN" ? "green" : "red";
    hero.dataset.light = light;
    hero.setAttribute("aria-label", data.light + ". " + data.summary);
    $("master-light-label").textContent = data.light;
    $("verdict-summary").textContent = data.summary;
    var day = String(data.run_id || "").match(/\d{4}-\d{2}-\d{2}/);
    $("verdict-run-day").textContent = day ? day[0] : (data.run_id || "—");
    $("verdict-next-fire").textContent = (data.next_fire
      ? (window.tsShort ? window.tsShort(data.next_fire) : data.next_fire)
      : "unavailable") + readinessSuffix(data.readiness);
    renderFleetAlert(data.readiness, data.hold_actions);

    var warnings = data.warnings || [];
    var detail = $("warning-detail");
    detail.classList.toggle("no-warnings", warnings.length === 0);
    detail.open = false;
    $("warning-badge").textContent = warnings.length +
      (warnings.length === 1 ? " warning" : " warnings");
    var rows = $("warning-rows");
    rows.replaceChildren();
    warnings.forEach(function (warning) {
      var item = document.createElement("li");
      var target = TARGETS[warning.code];
      if (target) {
        var button = document.createElement("button");
        button.className = "warning-link";
        button.type = "button";
        button.textContent = warning.message;
        button.addEventListener("click", function () { jump(target[0], target[1]); });
        item.appendChild(button);
      } else {
        item.textContent = warning.message;
      }
      rows.appendChild(item);
    });
  }

  function readinessSuffix(readiness) {
    if (!readiness) return "";
    if (readiness.state !== "degraded") return " — will be held";
    return readiness.buys_held === false ? " — trades as usual" : " — no new buys";
  }

  /* The fleet check describes tonight's run, so it is a page banner, not the run verdict. */
  function renderFleetAlert(readiness, panel) {
    var alert = $("fleet-alert");
    alert.hidden = !readiness;
    if (!readiness) return;
    $("fleet-alert-headline").textContent = readiness.headline;
    var list = $("fleet-alert-problems");
    list.replaceChildren();
    (readiness.problems || []).forEach(function (line) {
      var item = document.createElement("li");
      item.textContent = line;
      list.appendChild(item);
    });
    var when = window.tsShort || function (value) { return value; };
    var next = readiness.next_check
      ? "next check " + when(readiness.next_check) + ", when the master wakes"
      : "the master re-checks about every hour";
    $("fleet-alert-meta").textContent = readiness.checked_at
      ? "Last checked " + when(readiness.checked_at) + " · " + next
      : "";
    renderHoldActions($("fleet-alert-actions"), panel);
  }

  function renderHoldActions(actions, panel) {
    actions.replaceChildren();
    if (!panel || !panel.actions) return;
    panel.actions.forEach(function (action) {
      var button = document.createElement("button");
      button.type = "button";
      button.textContent = action.label;
      button.addEventListener("click", function () {
        fetch("/api/hold/answer", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ run_id: panel.run_id, answer: action.answer })
        }).then(function (response) {
          if (response.ok) actions.replaceChildren();
        });
      });
      actions.appendChild(button);
    });
  }

  function jump(view, targetId) {
    ["infra", "fleet", "trading"].forEach(function (id) {
      $(id).classList.toggle("active", id === view);
      document.querySelector(".railbtn[data-view='" + id + "']")
        .setAttribute("aria-current", id === view ? "true" : "false");
    });
    var target = $(targetId) || $(view);
    target.scrollIntoView({ behavior: "smooth", block: "center" });
    target.classList.remove("target-flash");
    window.setTimeout(function () { target.classList.add("target-flash"); }, 0);
  }

  function unavailable() {
    render({
      light: "RED",
      summary: "The run verdict is unavailable.",
      next_fire: "unavailable",
      warnings: []
    });
  }

  window.addEventListener("dashboard:run-selected", function (event) {
    var runId = event.detail.runId;
    fetch("/api/verdict?run=" + encodeURIComponent(runId))
      .then(function (response) {
        if (!response.ok) throw new Error("verdict unavailable");
        return response.json();
      })
      .then(render)
      .catch(unavailable);
  });
})();
