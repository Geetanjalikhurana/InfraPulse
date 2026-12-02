"use strict";
// Every value shown here comes from the backend API. If a source is
// unavailable or stale, the page says so instead of showing a healthy value.

const PAGES = [
  { id: "overview", title: "Dashboard overview" },
  { id: "monitoring", title: "Server monitoring" },
  { id: "infrastructure", title: "Infrastructure" },
  { id: "deployments", title: "Deployments" },
  { id: "configuration", title: "Configuration management" },
  { id: "alerts", title: "Alerts and notifications" },
  { id: "logs", title: "System logs" },
  { id: "settings", title: "Settings" },
];

const $ = (sel) => document.querySelector(sel);

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") node.className = v; else node.setAttribute(k, v);
  }
  for (const c of children.flat()) {
    if (c === null || c === undefined) continue;
    node.append(c.nodeType ? c : document.createTextNode(String(c)));
  }
  return node;
}

const fmtTime = (epoch) => (epoch ? new Date(epoch * 1000).toLocaleString() : "n/a");
const badge = (state) => el("span", { class: `badge s-${String(state).toLowerCase()}` }, state);

async function api(path) {
  try {
    const res = await fetch(`/api/${path}`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    return { available: false, reason: `Backend unreachable (${err.message})`, source: "InfraPulse API" };
  }
}

function sourceLine(data, extra = "") {
  const parts = [`Source: ${data.source || "unknown"}`];
  if (data.file_updated) parts.push(`data updated ${fmtTime(data.file_updated)}`);
  if (extra) parts.push(extra);
  return el("div", { class: "meta" }, parts.join(" | "));
}

function banner(data) {
  if (data.available === false)
    return el("div", { class: "notice error" }, `Unavailable: ${data.reason || "no data"}`);
  if (data.stale)
    return el("div", { class: "notice" }, "Data may be stale: the monitoring file has not been updated in over 5 minutes.");
  return null;
}

function table(headers, rows) {
  if (!rows.length) return el("div", { class: "empty" }, "Nothing to show.");
  return el("table", {},
    el("thead", {}, el("tr", {}, headers.map((h) => el("th", {}, h)))),
    el("tbody", {}, rows.map((r) => el("tr", {}, r.map((c) => el("td", {}, c))))));
}

const panel = (title, ...kids) => el("section", { class: "panel" }, el("h2", {}, title), ...kids);
const card = (label, value) => el("div", { class: "card" }, el("div", { class: "label" }, label), el("div", { class: "value" }, value));

const views = {
  async overview() {
    const s = await api("status");
    const root = el("div");
    root.append(banner(s));
    if (s.available) {
      const hostsUp = s.hosts.filter((h) => h.state === "UP").length;
      const bad = s.services.filter((x) => x.state !== "OK").length;
      root.append(el("div", { class: "cards" },
        card("Hosts up", `${hostsUp} / ${s.hosts.length}`),
        card("Services not OK", bad),
        card("Services monitored", s.services.length)));
      root.append(panel("Hosts", sourceLine(s),
        table(["Host", "State", "Output", "Last check"],
          s.hosts.map((h) => [h.host, badge(h.state), h.output, fmtTime(h.last_check)]))));
    }
    return root;
  },

  async monitoring() {
    const s = await api("status");
    const root = el("div");
    root.append(banner(s));
    if (s.available)
      root.append(panel("Services", sourceLine(s),
        table(["Host", "Service", "State", "Output", "Last check", "Last state change"],
          s.services.map((x) => [x.host, x.service, badge(x.state), x.output, fmtTime(x.last_check), fmtTime(x.last_state_change)]))));
    return root;
  },

  async infrastructure() {
    const d = await api("infrastructure");
    const root = el("div");
    root.append(banner(d));
    if (d.available)
      root.append(panel("Virtual machines", sourceLine(d, "Declared configuration, not live state"),
        table(["Name", "Role", "IP address", "Memory (MB)", "CPUs"],
          Object.entries(d.nodes).map(([n, v]) => [n, v.role, v.ip, v.memory, v.cpus]))));
    return root;
  },

  async deployments() {
    const d = await api("deployments");
    const root = el("div");
    root.append(banner(d));
    if (d.deployments)
      root.append(panel("Deployment history", sourceLine(d),
        table(["When", "Version", "Target", "Status", "Note"],
          d.deployments.map((x) => [fmtTime(x.deployed_at), x.version, x.target, badge(x.status), x.note]))));
    return root;
  },

  async configuration() {
    const d = await api("configuration");
    const root = el("div");
    root.append(banner(d));
    if (d.available)
      root.append(panel("Last Ansible run", sourceLine(d),
        table(["Playbook", "Finished", "Ansible version", "Managed nodes", "App version"],
          [[d.playbook, fmtTime(d.finished_at), d.ansible_version, d.managed_nodes, d.app_version]])));
    return root;
  },

  async alerts() {
    const d = await api("alerts");
    const root = el("div");
    root.append(banner(d));
    if (d.available)
      root.append(panel("Active alerts", sourceLine(d),
        d.alerts.length
          ? table(["Host", "Service", "State", "Output", "Since"],
              d.alerts.map((a) => [a.host, a.service || "(host)", badge(a.state), a.output, fmtTime(a.last_state_change)]))
          : el("div", { class: "empty" }, "No active alerts reported by Nagios.")));
    return root;
  },

  async logs() {
    const d = await api("logs");
    const root = el("div");
    root.append(banner(d));
    if (d.available) root.append(panel("Nagios log (last 100 lines)", sourceLine(d), el("pre", {}, d.lines.join("\n"))));
    return root;
  },

  async settings() {
    const h = await api("health");
    return panel("Settings",
      el("p", {}, "The dashboard is read-only. Deployment records are written by the Ansible deploy playbook using an API token."),
      el("p", {}, `Backend health: ${h.status || "unreachable"}`));
  },
};

async function render() {
  const id = (location.hash || "#overview").slice(1);
  const page = PAGES.find((p) => p.id === id) || PAGES[0];
  $("#page-title").textContent = page.title;
  document.title = `${page.title} - InfraPulse`;
  document.querySelectorAll("#nav a").forEach((a) =>
    a.classList.toggle("active", a.dataset.id === page.id));
  const content = $("#content");
  content.replaceChildren(el("div", { class: "empty" }, "Loading..."));
  content.replaceChildren(await views[page.id]());
  $("#last-refresh").textContent = `Refreshed ${new Date().toLocaleTimeString()}`;
}

function init() {
  $("#nav").append(...PAGES.map((p) => el("a", { href: `#${p.id}`, "data-id": p.id }, p.title)));
  $("#refresh-btn").addEventListener("click", render);
  window.addEventListener("hashchange", render);
  render();
  setInterval(render, 30000);
}
init();
