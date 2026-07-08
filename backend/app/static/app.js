const api = {
  dashboard: "/api/dashboard",
  meetings: "/api/meetings",
  upload: "/api/meetings/upload",
  search: "/api/search",
};

const demoTranscript = `Speaker 1: Shrawani will deploy Docker containers by Friday.
Speaker 2: We decided to use AWS EC2 and Nginx for the first production release.
Speaker 1: Rahul should review PostgreSQL backup by tomorrow.
Speaker 3: The main risk is delayed API testing because Redis caching is not ready.
Speaker 2: Can we finish Google Calendar integration next week?
Speaker 1: We agreed that email reminders will be sent every morning.`;

document.getElementById("loadDemo").addEventListener("click", () => {
  document.getElementById("title").value = "AWS Deployment Planning";
  document.getElementById("transcript").value = demoTranscript;
});

document.getElementById("meetingForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const title = document.getElementById("title").value || "Untitled Meeting";
  const transcript = document.getElementById("transcript").value;
  const audio = document.getElementById("audio").files[0];

  let meeting;
  if (audio) {
    const body = new FormData();
    body.append("title", title);
    body.append("audio", audio);
    if (transcript) body.append("transcript", transcript);
    meeting = await request(api.upload, { method: "POST", body });
  } else {
    meeting = await request(api.meetings, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, transcript }),
    });
  }

  renderAnalysis(meeting);
  await loadDashboard();
});

document.getElementById("searchButton").addEventListener("click", async () => {
  const q = document.getElementById("searchInput").value;
  if (q.trim().length < 3) return;
  const results = await request(`${api.search}?q=${encodeURIComponent(q)}`);
  renderSearch(results);
});

async function loadDashboard() {
  const dashboard = await request(api.dashboard);
  document.getElementById("meetings").textContent = dashboard.meetings;
  document.getElementById("pending").textContent = dashboard.pending_tasks;
  document.getElementById("completed").textContent = dashboard.completed_tasks;
  document.getElementById("overdue").textContent = dashboard.overdue_tasks;
  document.getElementById("score").textContent = `${dashboard.productivity_score}%`;
  document.getElementById("scoreBar").style.width = `${dashboard.productivity_score}%`;

  const taskList = document.getElementById("taskList");
  taskList.innerHTML = dashboard.recent_tasks.length
    ? dashboard.recent_tasks.map(taskTemplate).join("")
    : `<div class="task"><small>No tasks yet.</small></div>`;
}

function renderAnalysis(meeting) {
  const insight = meeting.insight;
  document.getElementById("analysis").className = "analysis-grid";
  document.getElementById("analysis").innerHTML = [
    card("Action Items", insight.action_items.map((task) => `${task.title}${task.assigned_to ? ` - ${task.assigned_to}` : ""}${task.deadline ? ` by ${task.deadline}` : ""}`)),
    card("Decisions Made", insight.decisions),
    card("Risks", insight.risks),
    card("Questions Raised", insight.questions),
    card("Important Discussion Points", insight.discussion_points),
    card("Suggestions", insight.suggestions),
  ].join("");
}

function renderSearch(results) {
  const target = document.getElementById("searchResults");
  target.innerHTML = results.length
    ? results.map((result) => `<article class="result"><strong>${escapeHtml(result.title)}</strong><p>${escapeHtml(result.answer)}</p></article>`).join("")
    : `<article class="result"><p>No matching meeting found.</p></article>`;
}

function card(title, items) {
  const content = items.length
    ? `<ul>${items.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>`
    : `<small>No items found.</small>`;
  return `<article class="analysis-card"><strong>${title}</strong>${content}</article>`;
}

function taskTemplate(task) {
  return `<article class="task">
    <strong>${escapeHtml(task.title)}</strong>
    <small>${escapeHtml(task.assigned_to || "Unassigned")}${task.deadline ? ` - ${escapeHtml(task.deadline)}` : ""}</small>
    <span class="status ${task.status}">${task.status}</span>
  </article>`;
}

async function request(url, options = {}) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || "Request failed");
  }
  return response.json();
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

loadDashboard();
