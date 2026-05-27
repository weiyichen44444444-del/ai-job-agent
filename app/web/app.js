const resumeText = document.querySelector("#resumeText");
const jobText = document.querySelector("#jobText");
const analyzeButton = document.querySelector("#analyzeButton");
const statusBox = document.querySelector("#status");
const resultPanel = document.querySelector("#result");
const emptyState = document.querySelector("#emptyState");

function setStatus(message, isError = false) {
  statusBox.textContent = message;
  statusBox.className = isError ? "status error" : "status";
}

function renderList(id, items) {
  const target = document.querySelector(id);
  target.innerHTML = "";

  if (!items || items.length === 0) {
    const item = document.createElement("li");
    item.textContent = "暂无";
    target.appendChild(item);
    return;
  }

  for (const text of items) {
    const item = document.createElement("li");
    item.textContent = text;
    target.appendChild(item);
  }
}

function renderTags(id, items) {
  const target = document.querySelector(id);
  target.innerHTML = "";

  if (!items || items.length === 0) {
    const tag = document.createElement("span");
    tag.className = "tag";
    tag.textContent = "暂无";
    target.appendChild(tag);
    return;
  }

  for (const text of items) {
    const tag = document.createElement("span");
    tag.className = "tag";
    tag.textContent = text;
    target.appendChild(tag);
  }
}

function renderRecommendedRoles(items) {
  const target = document.querySelector("#recommendedRoles");
  target.innerHTML = "";

  if (!items || items.length === 0) {
    const card = document.createElement("div");
    card.className = "role-card";
    card.textContent = "暂无推荐岗位";
    target.appendChild(card);
    return;
  }

  for (const role of items) {
    const card = document.createElement("div");
    card.className = "role-card";

    const title = document.createElement("h4");
    title.textContent = role.role || "推荐岗位";
    card.appendChild(title);

    const reason = document.createElement("p");
    reason.textContent = role.fit_reason || "暂无推荐理由";
    card.appendChild(reason);

    const missingTitle = document.createElement("strong");
    missingTitle.textContent = "需要补强";
    card.appendChild(missingTitle);
    const missingList = document.createElement("ul");
    for (const item of role.missing_for_role || ["暂无"]) {
      const li = document.createElement("li");
      li.textContent = item;
      missingList.appendChild(li);
    }
    card.appendChild(missingList);

    const nextTitle = document.createElement("strong");
    nextTitle.textContent = "下一步";
    card.appendChild(nextTitle);
    const nextList = document.createElement("ul");
    for (const item of role.next_steps || ["暂无"]) {
      const li = document.createElement("li");
      li.textContent = item;
      nextList.appendChild(li);
    }
    card.appendChild(nextList);

    target.appendChild(card);
  }
}

function renderResult(data) {
  document.querySelector("#score").textContent = data.match_score ?? "--";
  document.querySelector("#matchLevel").textContent = data.match_level || "待判断";
  document.querySelector("#targetRole").textContent = data.target_role || "目标岗位";
  document.querySelector("#summary").textContent = data.summary || "暂无总结";
  document.querySelector("#candidateProfile").textContent = data.candidate_profile || "暂无候选人画像";

  const sourceBadge = document.querySelector("#sourceBadge");
  sourceBadge.textContent = data.used_fallback ? "规则兜底" : "DeepSeek Agent";
  sourceBadge.className = data.used_fallback ? "source-badge fallback" : "source-badge";

  renderTags("#matchedSkills", data.matched_skills);
  renderTags("#missingSkills", data.missing_skills);
  renderList("#strengths", data.strengths);
  renderList("#gaps", data.gaps);
  renderList("#resumeTips", data.resume_rewrite_tips);
  renderList("#interviewFocus", data.interview_focus);
  renderList("#actionPlan", data.action_plan);
  renderRecommendedRoles(data.recommended_roles);
  renderList("#careerTransitionPlan", data.career_transition_plan);

  resultPanel.classList.add("visible");
  emptyState.style.display = "none";
}

async function analyze() {
  const resume = resumeText.value.trim();
  const job = jobText.value.trim();

  if (!resume || !job) {
    setStatus("请先填写简历内容和岗位 JD。", true);
    return;
  }

  analyzeButton.disabled = true;
  setStatus("正在分析，请稍等...");

  try {
    const response = await fetch("/agent/analyze", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        resume_text: resume,
        job_description: job,
      }),
    });

    if (!response.ok) {
      const text = await response.text();
      throw new Error(text || `请求失败：${response.status}`);
    }

    const data = await response.json();
    renderResult(data);
    setStatus("分析完成。");
  } catch (error) {
    setStatus(`分析失败：${error.message}`, true);
  } finally {
    analyzeButton.disabled = false;
  }
}

analyzeButton.addEventListener("click", analyze);
