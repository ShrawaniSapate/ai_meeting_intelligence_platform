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

document.querySelectorAll(".nav-item").forEach((button) => {
  button.addEventListener("click", () => showView(button.dataset.view));
});

document.getElementById("loadDemo").addEventListener("click", () => {
  document.getElementById("title").value = "AWS Deployment Planning";
  document.getElementById("transcript").value = demoTranscript;
  showView("meetings");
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
  await loadProjectData();
  showView("overview");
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

async function loadProjectData() {
  const meetings = await request(api.meetings);
  const dashboard = await request(api.dashboard);
  const tasks = meetings.flatMap((meeting) =>
    meeting.insight.action_items.map((task) => ({ ...task, meetingTitle: meeting.title }))
  );

  renderMeetings(meetings);
  renderTaskBoard(tasks);
  renderReports(meetings, tasks, dashboard);
}

function showView(viewId) {
  document.querySelectorAll(".view").forEach((view) => view.classList.toggle("active", view.id === viewId));
  document.querySelectorAll(".nav-item").forEach((button) => button.classList.toggle("active", button.dataset.view === viewId));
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

function renderMeetings(meetings) {
  const target = document.getElementById("meetingHistory");
  target.innerHTML = meetings.length
    ? meetings
        .slice()
        .reverse()
        .map(
          (meeting) => `<article class="history-item">
            <strong>${escapeHtml(meeting.title)}</strong>
            <small>${new Date(meeting.created_at).toLocaleString()} - ${meeting.insight.action_items.length} tasks - ${meeting.insight.productivity_score}% score</small>
          </article>`
        )
        .join("")
    : `<article class="history-item"><small>No meetings analyzed yet.</small></article>`;
}

function renderTaskBoard(tasks) {
  renderTaskColumn("pendingTasks", tasks.filter((task) => task.status === "pending"));
  renderTaskColumn("completedTasks", tasks.filter((task) => task.status === "completed"));
  renderTaskColumn("overdueTasks", tasks.filter((task) => task.status === "overdue"));
}

function renderTaskColumn(id, tasks) {
  const target = document.getElementById(id);
  target.innerHTML = tasks.length
    ? tasks.map((task) => taskTemplate(task)).join("")
    : `<article class="task"><small>No tasks here.</small></article>`;
}

function renderReports(meetings, tasks, dashboard) {
  document.getElementById("reportScore").textContent = `${dashboard.productivity_score}%`;
  document.getElementById("reportTasks").textContent = tasks.length;
  document.getElementById("reportMeetings").textContent = meetings.length;

  const latest = meetings[meetings.length - 1];
  document.getElementById("reportSummary").innerHTML = latest
    ? `<strong>Latest meeting summary</strong>
       <p>${escapeHtml(latest.title)} generated ${latest.insight.action_items.length} tasks, ${latest.insight.decisions.length} decisions, and ${latest.insight.risks.length} risks.</p>`
    : `<p>No report data yet. Analyze a meeting to generate a weekly summary.</p>`;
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
loadProjectData();
