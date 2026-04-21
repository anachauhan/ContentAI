/**
 * script.js — AI Content Generator Frontend Logic
 * Handles input, API call, loading state, result rendering, and copy buttons.
 */

// ── DOM REFERENCES ────────────────────────────────────────
const topicInput    = document.getElementById('topic-input');
const generateBtn   = document.getElementById('generate-btn');
const errorBanner   = document.getElementById('error-banner');
const errorText     = document.getElementById('error-text');

const loadingSection  = document.getElementById('loading-section');
const resultsSection  = document.getElementById('results-section');
const resultsTopic    = document.getElementById('results-topic');

const blogContent     = document.getElementById('blog-content');
const linkedinContent = document.getElementById('linkedin-content');
const summaryContent  = document.getElementById('summary-content');

const copyBlogBtn     = document.getElementById('copy-blog');
const copyLinkedinBtn = document.getElementById('copy-linkedin');
const copySummaryBtn  = document.getElementById('copy-summary');
const regenerateBtn   = document.getElementById('regenerate-btn');

// Loading step elements
const stepBlog     = document.getElementById('step-blog');
const stepLinkedin = document.getElementById('step-linkedin');
const stepSummary  = document.getElementById('step-summary');

// Raw text for copy operations
let rawContent = { blog: '', linkedin_post: '', summary: '' };


// ── HELPERS ──────────────────────────────────────────────

/** Show an error banner message */
function showError(msg) {
  errorText.textContent = msg;
  errorBanner.classList.remove('hidden');
}

/** Hide the error banner */
function hideError() {
  errorBanner.classList.add('hidden');
}

/** Show / hide sections */
function showSection(el)  { el.classList.remove('hidden'); }
function hideSection(el)  { el.classList.add('hidden'); }

/** Set generate button to loading / ready state */
function setButtonLoading(loading) {
  generateBtn.disabled = loading;
  const btnText = generateBtn.querySelector('.btn-text');
  const btnIcon = generateBtn.querySelector('.btn-icon');
  if (loading) {
    btnText.textContent = 'Generating…';
    btnIcon.textContent = '⏳';
  } else {
    btnText.textContent = 'Generate Content';
    btnIcon.textContent = '→';
  }
}

/** Animate through loading steps sequentially */
function animateLoadingSteps() {
  const steps = [stepBlog, stepLinkedin, stepSummary];

  // Reset
  steps.forEach(s => { s.classList.remove('active', 'done'); });

  let i = 0;
  function next() {
    if (i > 0) steps[i - 1].classList.replace('active', 'done');
    if (i < steps.length) {
      steps[i].classList.add('active');
      i++;
      // Stagger timing: blog ~3s, linkedin ~2s, summary ~1.5s
      const delays = [2800, 2200, 1800];
      setTimeout(next, delays[i - 1] ?? 2000);
    }
  }
  next();
}


// ── MARKDOWN-LITE BLOG RENDERER ───────────────────────────
/**
 * Converts simple markdown headings (# ## ###) and double-newline paragraphs
 * into HTML, keeping everything inside the blog content div.
 */
function renderBlog(text) {
  const lines = text.split('\n');
  let html = '';
  let inParagraph = false;

  for (const raw of lines) {
    const line = raw.trimEnd();

    if (line.startsWith('# ')) {
      if (inParagraph) { html += '</p>'; inParagraph = false; }
      html += `<h2 class="blog-h1">${escapeHtml(line.slice(2))}</h2>`;

    } else if (line.startsWith('## ')) {
      if (inParagraph) { html += '</p>'; inParagraph = false; }
      html += `<h3 class="blog-h2">${escapeHtml(line.slice(3))}</h3>`;

    } else if (line.startsWith('### ')) {
      if (inParagraph) { html += '</p>'; inParagraph = false; }
      html += `<h4 class="blog-h2">${escapeHtml(line.slice(4))}</h4>`;

    } else if (line === '') {
      if (inParagraph) { html += '</p>'; inParagraph = false; }

    } else {
      if (!inParagraph) { html += '<p>'; inParagraph = true; }
      else html += ' ';
      html += escapeHtml(line);
    }
  }
  if (inParagraph) html += '</p>';
  return html;
}


// ── LINKEDIN RENDERER ─────────────────────────────────────
/**
 * Renders LinkedIn text with line breaks preserved, and colours hashtag lines.
 */
function renderLinkedIn(text) {
  const segments = text.split('\n');
  let html = '';
  for (const seg of segments) {
    const trimmed = seg.trim();
    if (trimmed.startsWith('#') && trimmed.split(' ').every(w => w.startsWith('#'))) {
      // Pure hashtag line
      html += `<span class="hashtags">${escapeHtml(trimmed)}</span>`;
    } else {
      html += escapeHtml(seg) + '<br>';
    }
  }
  return html;
}


// ── SUMMARY RENDERER ─────────────────────────────────────
/**
 * Renders bullet/dash lines as numbered card bullets, others as plain text.
 */
function renderSummary(text) {
  const lines = text.split('\n').filter(l => l.trim() !== '');
  let html = '';
  let count = 0;

  for (const line of lines) {
    const trimmed = line.trim();
    // Match lines starting with •, -, *, or a digit.
    const isBullet = /^[•\-\*]|^\d+[\.\)]/.test(trimmed);

    if (isBullet) {
      count++;
      // Strip leading bullet characters
      const content = trimmed.replace(/^[•\-\*]\s*/, '').replace(/^\d+[\.\)]\s*/, '');
      html += `
        <div class="summary-bullet">
          <span class="bullet-marker">${count}</span>
          <span>${escapeHtml(content)}</span>
        </div>`;
    } else {
      html += `<p>${escapeHtml(trimmed)}</p>`;
    }
  }
  return html;
}


// ── SECURITY HELPER ───────────────────────────────────────
function escapeHtml(str) {
  return str
    .replace(/&/g,  '&amp;')
    .replace(/</g,  '&lt;')
    .replace(/>/g,  '&gt;')
    .replace(/"/g,  '&quot;')
    .replace(/'/g,  '&#39;');
}


// ── COPY TO CLIPBOARD ─────────────────────────────────────
function setupCopyButton(btn, getText) {
  btn.addEventListener('click', async () => {
    const text = getText();
    if (!text) return;

    try {
      await navigator.clipboard.writeText(text);
      btn.classList.add('copied');
      const original = btn.innerHTML;
      btn.innerHTML = '<span class="copy-icon">✓</span> Copied!';
      setTimeout(() => {
        btn.classList.remove('copied');
        btn.innerHTML = original;
      }, 2200);
    } catch {
      // Fallback for older browsers
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity  = '0';
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      document.body.removeChild(ta);
    }
  });
}

setupCopyButton(copyBlogBtn,     () => rawContent.blog);
setupCopyButton(copyLinkedinBtn, () => rawContent.linkedin_post);
setupCopyButton(copySummaryBtn,  () => rawContent.summary);


// ── REGENERATE ────────────────────────────────────────────
regenerateBtn.addEventListener('click', () => {
  hideSection(resultsSection);
  topicInput.value = '';
  topicInput.focus();
  window.scrollTo({ top: 0, behavior: 'smooth' });
});


// ── MAIN GENERATE HANDLER ─────────────────────────────────
async function handleGenerate() {
  const topic = topicInput.value.trim();

  // Validation
  if (!topic) {
    showError('Please enter a topic before generating.');
    topicInput.focus();
    return;
  }
  if (topic.length < 3) {
    showError('Your topic seems too short. Try something more descriptive.');
    topicInput.focus();
    return;
  }

  // Reset UI
  hideError();
  hideSection(resultsSection);
  showSection(loadingSection);
  setButtonLoading(true);
  animateLoadingSteps();

  // Scroll to loading indicator
  loadingSection.scrollIntoView({ behavior: 'smooth', block: 'center' });

  try {
    const response = await fetch('/generate', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ topic }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || `Server error (${response.status})`);
    }

    // Store raw text for copy
    rawContent = {
      blog:         data.blog         || '',
      linkedin_post: data.linkedin_post || '',
      summary:      data.summary       || '',
    };

    // Render content
    blogContent.innerHTML     = renderBlog(rawContent.blog);
    linkedinContent.innerHTML = renderLinkedIn(rawContent.linkedin_post);
    summaryContent.innerHTML  = renderSummary(rawContent.summary);
    resultsTopic.textContent  = topic;

    // Show results
    hideSection(loadingSection);
    showSection(resultsSection);

    // Smooth scroll to results
    setTimeout(() => {
      resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 100);

  } catch (err) {
    hideSection(loadingSection);
    showError(err.message || 'Something went wrong. Please try again.');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  } finally {
    setButtonLoading(false);
  }
}

// ── EVENT LISTENERS ───────────────────────────────────────
generateBtn.addEventListener('click', handleGenerate);

// Allow Enter key to submit
topicInput.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !generateBtn.disabled) {
    handleGenerate();
  }
});

// Hide error banner when user starts typing again
topicInput.addEventListener('input', hideError);

// Auto-focus input on load
window.addEventListener('DOMContentLoaded', () => {
  topicInput.focus();
});
