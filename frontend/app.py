from fastapi import FastAPI
from fastapi.responses import HTMLResponse


app = FastAPI(title="AI Resume Screening System")


@app.get("/", response_class=HTMLResponse)
def home():
    return """
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>AI Resume Screening System</title>
    <style>
      :root {
        --bg: #f5f7fb;
        --panel: #ffffff;
        --line: #dce3ee;
        --text: #172033;
        --muted: #61708a;
        --accent: #1f7a5f;
        --accent-strong: #146047;
        --warn: #9a5b00;
        --bad: #b42318;
      }
      * { box-sizing: border-box; }
      body {
        margin: 0;
        font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        color: var(--text);
        background: var(--bg);
      }
      header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        padding: 18px 24px;
        border-bottom: 1px solid var(--line);
        background: var(--panel);
        position: sticky;
        top: 0;
        z-index: 10;
      }
      h1 { font-size: 20px; margin: 0; letter-spacing: 0; }
      h2 { font-size: 17px; margin: 0 0 14px; letter-spacing: 0; }
      p { color: var(--muted); line-height: 1.5; }
      main {
        display: grid;
        grid-template-columns: minmax(280px, 380px) minmax(0, 1fr);
        gap: 18px;
        padding: 18px;
        max-width: 1360px;
        margin: 0 auto;
      }
      section {
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: 18px;
      }
      .stack { display: grid; gap: 18px; align-content: start; }
      label {
        display: block;
        font-size: 13px;
        font-weight: 650;
        color: #334155;
        margin-bottom: 7px;
      }
      input, textarea, select {
        width: 100%;
        border: 1px solid #c8d2e0;
        border-radius: 6px;
        padding: 10px 11px;
        font: inherit;
        background: #fff;
        color: var(--text);
      }
      textarea { resize: vertical; min-height: 160px; }
      button {
        border: 1px solid transparent;
        border-radius: 6px;
        padding: 10px 13px;
        font: inherit;
        font-weight: 700;
        cursor: pointer;
        background: var(--accent);
        color: white;
      }
      button.secondary {
        background: #fff;
        border-color: #c8d2e0;
        color: #26364c;
      }
      button:disabled { opacity: .55; cursor: not-allowed; }
      .row { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
      .metrics {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 10px;
        margin-bottom: 16px;
      }
      .metric {
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: 12px;
        background: #fbfcfe;
      }
      .metric span { display: block; color: var(--muted); font-size: 12px; }
      .metric strong { display: block; font-size: 22px; margin-top: 4px; }
      .notice {
        min-height: 20px;
        color: var(--muted);
        font-size: 13px;
      }
      .notice.error { color: var(--bad); }
      .notice.ok { color: var(--accent-strong); }
      table {
        width: 100%;
        border-collapse: collapse;
        overflow: hidden;
        border-radius: 8px;
      }
      th, td {
        text-align: left;
        padding: 11px 10px;
        border-bottom: 1px solid var(--line);
        vertical-align: top;
        font-size: 14px;
      }
      th {
        color: #334155;
        background: #f1f4f9;
        font-size: 12px;
        text-transform: uppercase;
      }
      tr:hover td { background: #f8fafc; }
      .pill {
        display: inline-block;
        padding: 4px 8px;
        border-radius: 999px;
        background: #e7f4ef;
        color: var(--accent-strong);
        font-size: 12px;
        font-weight: 700;
        margin: 2px 4px 2px 0;
      }
      .pill.missing { background: #fff4e5; color: var(--warn); }
      .details {
        margin-top: 18px;
        display: none;
      }
      .details.open { display: block; }
      pre {
        white-space: pre-wrap;
        max-height: 280px;
        overflow: auto;
        background: #101828;
        color: #eef2f7;
        border-radius: 8px;
        padding: 14px;
      }
      @media (max-width: 900px) {
        main { grid-template-columns: 1fr; padding: 12px; }
        header { align-items: flex-start; flex-direction: column; }
        .metrics { grid-template-columns: 1fr; }
      }
    </style>
  </head>
  <body>
    <header>
      <h1>AI Resume Screening System</h1>
      <div class="row">
        <button class="secondary" id="refreshBtn">Refresh</button>
        <button class="secondary" id="csvBtn">Download CSV</button>
      </div>
    </header>
    <main>
      <div class="stack">
        <section>
          <h2>Job Description</h2>
          <label for="jobTitle">Job title</label>
          <input id="jobTitle" value="Machine Learning Engineer">
          <label for="jobDescription" style="margin-top:12px">Description</label>
          <textarea id="jobDescription" placeholder="Paste role details, responsibilities, and required skills."></textarea>
          <div class="row" style="margin-top:12px">
            <button id="saveJobBtn">Save Job</button>
            <span class="notice" id="jobNotice"></span>
          </div>
        </section>
        <section>
          <h2>Resume Upload</h2>
          <label for="resumeFiles">PDF, DOCX, or TXT files</label>
          <input id="resumeFiles" type="file" multiple accept=".pdf,.docx,.txt">
          <div class="row" style="margin-top:12px">
            <button id="uploadBtn">Analyze Resumes</button>
            <span class="notice" id="uploadNotice"></span>
          </div>
        </section>
      </div>
      <section>
        <div class="metrics">
          <div class="metric"><span>Active job</span><strong id="jobMetric">No</strong></div>
          <div class="metric"><span>Candidates</span><strong id="candidateMetric">0</strong></div>
          <div class="metric"><span>Top score</span><strong id="scoreMetric">0.0</strong></div>
        </div>
        <h2>Ranking Dashboard</h2>
        <div style="overflow:auto">
          <table>
            <thead>
              <tr>
                <th>Rank</th>
                <th>Candidate</th>
                <th>Score</th>
                <th>Matched Skills</th>
                <th>Missing Skills</th>
                <th>Recommendation</th>
              </tr>
            </thead>
            <tbody id="rankingBody">
              <tr><td colspan="6">No candidates uploaded yet.</td></tr>
            </tbody>
          </table>
        </div>
        <div class="details" id="detailsPanel">
          <h2 id="detailName">Candidate Details</h2>
          <p id="detailSummary"></p>
          <div class="metrics">
            <div class="metric"><span>Final score</span><strong id="detailFinal">0.0</strong></div>
            <div class="metric"><span>Text similarity</span><strong id="detailSimilarity">0.0</strong></div>
            <div class="metric"><span>Skill score</span><strong id="detailSkill">0.0</strong></div>
          </div>
          <pre id="detailResume"></pre>
        </div>
      </section>
    </main>
    <script>
      const API = "/_/backend";
      const state = { candidates: [] };

      async function request(path, options = {}) {
        const response = await fetch(API + path, options);
        if (response.ok) {
          const contentType = response.headers.get("content-type") || "";
          return contentType.includes("application/json") ? response.json() : response.blob();
        }
        let message = response.statusText;
        try {
          const body = await response.json();
          message = body.detail || message;
        } catch (_) {}
        throw new Error(message);
      }

      function setNotice(id, message, type = "") {
        const el = document.getElementById(id);
        el.textContent = message;
        el.className = "notice " + type;
      }

      function pills(values, mode) {
        if (!values || values.length === 0) return "";
        return values.map(value => `<span class="pill ${mode || ""}">${value}</span>`).join("");
      }

      async function loadData() {
        let job = null;
        try {
          job = await request("/job-description");
          document.getElementById("jobTitle").value = job.title || "";
          document.getElementById("jobDescription").value = job.description || "";
        } catch (_) {}

        const candidates = await request("/rankings").catch(() => []);
        state.candidates = candidates;
        document.getElementById("jobMetric").textContent = job ? "Yes" : "No";
        document.getElementById("candidateMetric").textContent = candidates.length;
        document.getElementById("scoreMetric").textContent = Math.max(0, ...candidates.map(c => c.match_score || 0)).toFixed(1);
        renderRankings();
      }

      function renderRankings() {
        const body = document.getElementById("rankingBody");
        if (!state.candidates.length) {
          body.innerHTML = '<tr><td colspan="6">No candidates uploaded yet.</td></tr>';
          return;
        }
        body.innerHTML = state.candidates.map(candidate => `
          <tr data-id="${candidate.id}">
            <td>${candidate.ranking_position || ""}</td>
            <td><button class="secondary" data-detail="${candidate.id}">${candidate.candidate_name}</button><br><small>${candidate.file_name}</small></td>
            <td>${Number(candidate.match_score || 0).toFixed(1)}</td>
            <td>${pills(candidate.matched_skills)}</td>
            <td>${pills(candidate.missing_skills, "missing")}</td>
            <td>${candidate.recommendation || ""}</td>
          </tr>
        `).join("");
      }

      async function saveJob() {
        const title = document.getElementById("jobTitle").value.trim() || "Untitled Job";
        const description = document.getElementById("jobDescription").value.trim();
        if (description.length < 20) {
          setNotice("jobNotice", "Enter a meaningful job description.", "error");
          return;
        }
        document.getElementById("saveJobBtn").disabled = true;
        setNotice("jobNotice", "Saving...");
        try {
          await request("/job-description", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title, description })
          });
          setNotice("jobNotice", "Saved and rankings refreshed.", "ok");
          await loadData();
        } catch (error) {
          setNotice("jobNotice", error.message, "error");
        } finally {
          document.getElementById("saveJobBtn").disabled = false;
        }
      }

      async function uploadResumes() {
        const files = document.getElementById("resumeFiles").files;
        if (!files.length) {
          setNotice("uploadNotice", "Select at least one resume.", "error");
          return;
        }
        const form = new FormData();
        Array.from(files).forEach(file => form.append("files", file));
        document.getElementById("uploadBtn").disabled = true;
        setNotice("uploadNotice", "Uploading and analyzing...");
        try {
          const result = await request("/upload-resumes", { method: "POST", body: form });
          setNotice("uploadNotice", `Analyzed ${result.uploaded_count} resume(s).`, "ok");
          await loadData();
        } catch (error) {
          setNotice("uploadNotice", error.message, "error");
        } finally {
          document.getElementById("uploadBtn").disabled = false;
        }
      }

      async function showCandidate(id) {
        const detail = await request(`/candidates/${id}`);
        document.getElementById("detailsPanel").classList.add("open");
        document.getElementById("detailName").textContent = `${detail.candidate_name} - ${detail.file_name}`;
        document.getElementById("detailSummary").textContent = detail.summary || "";
        document.getElementById("detailFinal").textContent = Number(detail.final_score || 0).toFixed(1);
        document.getElementById("detailSimilarity").textContent = Number(detail.similarity_score || 0).toFixed(1);
        document.getElementById("detailSkill").textContent = Number(detail.skill_score || 0).toFixed(1);
        document.getElementById("detailResume").textContent = detail.resume_text || "";
      }

      async function downloadCsv() {
        const blob = await request("/export-csv");
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = "resume_rankings.csv";
        link.click();
        URL.revokeObjectURL(url);
      }

      document.getElementById("saveJobBtn").addEventListener("click", saveJob);
      document.getElementById("uploadBtn").addEventListener("click", uploadResumes);
      document.getElementById("refreshBtn").addEventListener("click", loadData);
      document.getElementById("csvBtn").addEventListener("click", downloadCsv);
      document.getElementById("rankingBody").addEventListener("click", event => {
        const id = event.target.getAttribute("data-detail");
        if (id) showCandidate(id);
      });
      loadData();
    </script>
  </body>
</html>
"""
