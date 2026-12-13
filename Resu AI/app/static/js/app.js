function setMessage(element, message, isError = false) {
  if (!element) return;
  element.textContent = message;
  element.classList.toggle("message-error", isError);
}

async function requestJson(url, options = {}) {
  const response = await fetch(url, options);
  const payload = await response.json();
  if (!response.ok) {
    throw new Error(payload.error || payload.detail || "The request could not be completed.");
  }
  return payload;
}

document.querySelectorAll("[data-auth-form]").forEach((form) => {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = form.querySelector('[type="submit"]');
    const message = form.querySelector("[data-form-message]");
    button.disabled = true;
    setMessage(message, "");
    try {
      await requestJson(form.action, {
        method: "POST",
        body: new FormData(form),
      });
      window.location.assign("/dashboard");
    } catch (error) {
      setMessage(message, error.message, true);
    } finally {
      button.disabled = false;
    }
  });
});

document.querySelector("[data-logout]")?.addEventListener("click", async () => {
  try {
    await requestJson("/auth/logout", { method: "POST" });
    window.location.assign("/");
  } catch (error) {
    window.alert(error.message);
  }
});

function appendChip(parent, label, missing = false) {
  const chip = document.createElement("span");
  chip.className = missing ? "chip chip-missing" : "chip";
  chip.textContent = label;
  parent.append(chip);
}

function appendScore(parent, label, score) {
  const item = document.createElement("div");
  const heading = document.createElement("strong");
  heading.textContent = `${label} ${(score * 100).toFixed(0)}%`;
  const meter = document.createElement("div");
  meter.className = "meter";
  const fill = document.createElement("span");
  fill.style.width = `${Math.max(0, Math.min(100, score * 100))}%`;
  meter.append(fill);
  item.append(heading, meter);
  parent.append(item);
}

function renderResults(payload) {
  const section = document.querySelector("[data-results-section]");
  const list = document.querySelector("[data-result-list]");
  const count = document.querySelector("[data-result-count]");
  if (!section || !list || !count) return;

  list.replaceChildren();
  count.textContent = `${payload.candidates.length} candidate(s)`;
  for (const candidate of payload.candidates) {
    const card = document.createElement("article");
    card.className = "result-card";

    const header = document.createElement("div");
    header.className = "result-header";
    const name = document.createElement("h3");
    name.textContent = `#${candidate.rank} · ${candidate.candidate_name}`;
    const score = document.createElement("span");
    score.className = "result-score";
    score.textContent = `${(candidate.composite_score * 100).toFixed(1)}%`;
    header.append(name, score);

    const breakdown = document.createElement("div");
    breakdown.className = "result-breakdown";
    appendScore(breakdown, "Semantic", candidate.semantic_score);
    appendScore(breakdown, "Skills", candidate.skills_score);
    appendScore(breakdown, "Experience", candidate.experience_score);
    appendScore(breakdown, "Education", candidate.education_score);

    const tags = document.createElement("div");
    tags.className = "result-tags";
    for (const skill of candidate.matched_skills) appendChip(tags, `Matched · ${skill}`);
    for (const skill of candidate.missing_skills) appendChip(tags, `Missing · ${skill}`, true);

    const explanation = document.createElement("p");
    explanation.className = "explanation";
    explanation.textContent = candidate.explanation;
    const source = document.createElement("span");
    source.className = "explanation-source";
    source.textContent = `${candidate.explanation_source} explanation`;

    card.append(header, breakdown, tags, explanation, source);
    list.append(card);
  }
  section.hidden = false;
  section.scrollIntoView({ behavior: "smooth", block: "start" });
}

async function loadRanking(jobId, message) {
  setMessage(message, "Calculating scores and explanations...");
  const payload = await requestJson(`/match/${jobId}`);
  renderResults(payload);
  setMessage(message, `Ranking complete for job #${jobId}.`);
}

document.querySelectorAll("[data-rerun-job]").forEach((button) => {
  button.addEventListener("click", async () => {
    const message = document.querySelector("[data-ranking-message]");
    button.disabled = true;
    try {
      await loadRanking(button.dataset.rerunJob, message);
    } catch (error) {
      setMessage(message, error.message, true);
    } finally {
      button.disabled = false;
    }
  });
});

document.querySelector("[data-ranking-form]")?.addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.currentTarget;
  const button = form.querySelector("[data-submit-button]");
  const message = form.querySelector("[data-ranking-message]");
  const resumeFiles = form.querySelector('[name="resumes"]').files;
  const jobText = form.querySelector('[name="raw_text"]').value.trim();
  const jobFile = form.querySelector('[name="file"]').files[0];
  if (!jobText && !jobFile) {
    setMessage(message, "Paste a job description or choose a job file.", true);
    return;
  }
  if (!resumeFiles.length) {
    setMessage(message, "Choose at least one resume to rank.", true);
    return;
  }

  button.disabled = true;
  try {
    setMessage(message, "Creating the job description...");
    const jobForm = new FormData();
    if (jobText) jobForm.append("raw_text", jobText);
    if (jobFile) jobForm.append("file", jobFile);
    const job = await requestJson("/jobs", { method: "POST", body: jobForm });

    for (let index = 0; index < resumeFiles.length; index += 1) {
      setMessage(message, `Parsing resume ${index + 1} of ${resumeFiles.length}...`);
      const resumeForm = new FormData();
      resumeForm.append("file", resumeFiles[index]);
      await requestJson("/resumes", { method: "POST", body: resumeForm });
    }
    await loadRanking(job.job_id, message);
  } catch (error) {
    setMessage(message, error.message, true);
  } finally {
    button.disabled = false;
  }
});

document.querySelector("[data-candidate-resume-form]")?.addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.currentTarget;
  const button = form.querySelector("[data-submit-button]");
  const message = form.querySelector("[data-candidate-message]");
  const file = form.querySelector('[name="file"]').files[0];
  if (!file) {
    setMessage(message, "Choose a resume file first.", true);
    return;
  }

  button.disabled = true;
  setMessage(message, "Parsing your resume...");
  try {
    const formData = new FormData();
    formData.append("file", file);
    const profile = await requestJson("/resumes", { method: "POST", body: formData });
    document.querySelector("[data-profile-name]").textContent = profile.candidate_name;
    document.querySelector("[data-profile-experience]").textContent = profile.experience_years;
    document.querySelector("[data-profile-education]").textContent =
      profile.education.degree || "Not detected";

    const skillList = document.querySelector("[data-profile-skills]");
    skillList.replaceChildren();
    for (const skill of profile.skills) appendChip(skillList, skill);
    if (!profile.skills.length) appendChip(skillList, "No known skills detected", true);
    document.querySelector("[data-profile-result]").hidden = false;
    setMessage(message, "Resume parsed. This profile is available in the matching demo.");
  } catch (error) {
    setMessage(message, error.message, true);
  } finally {
    button.disabled = false;
  }
});
