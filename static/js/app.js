// Resume Screener AI - Main JavaScript
document.addEventListener('DOMContentLoaded', function () {
    initApp();
});

function initApp() {
    loadJobRoles();
    setupFileUpload();
    setupFormSubmission();
    setupTabs();
}

// Load available job roles
async function loadJobRoles() {
    try {
        const response = await fetch('/job-roles');
        const roles = await response.json();
        const select = document.getElementById('jobRole');

        roles.forEach(role => {
            const option = document.createElement('option');
            option.value = role;
            option.textContent = role;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading job roles:', error);
        showToast('Failed to load job roles', 'error');
    }
}

// File Upload Handling
function setupFileUpload() {
    const uploadZone = document.getElementById('uploadZone');
    const fileInput = document.getElementById('resumeFile');
    const fileSelected = document.getElementById('fileSelected');
    const fileName = document.getElementById('fileName');
    const clearFile = document.getElementById('clearFile');
    const uploadContent = document.querySelector('.upload-content');

    // Click to upload
    uploadZone.addEventListener('click', () => fileInput.click());

    // Drag and drop
    uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadZone.classList.add('dragover');
    });

    uploadZone.addEventListener('dragleave', () => {
        uploadZone.classList.remove('dragover');
    });

    uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadZone.classList.remove('dragover');

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            handleFileSelect(files[0]);
        }
    });

    // File input change
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });

    // Clear file
    clearFile.addEventListener('click', (e) => {
        e.stopPropagation();
        fileInput.value = '';
        fileSelected.classList.remove('show');
        uploadContent.style.display = 'block';
    });

    function handleFileSelect(file) {
        const validTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'application/msword', 'text/plain'];
        const validExtensions = ['.pdf', '.docx', '.doc', '.txt'];

        const fileExt = '.' + file.name.split('.').pop().toLowerCase();

        if (!validExtensions.includes(fileExt)) {
            showToast('Please upload a PDF, DOCX, DOC, or TXT file', 'error');
            return;
        }

        fileName.textContent = file.name;
        fileSelected.classList.add('show');
        uploadContent.style.display = 'none';
        showToast('Resume uploaded successfully!', 'success');
    }
}

// Form Submission
function setupFormSubmission() {
    const form = document.getElementById('resumeForm');
    const analyzeBtn = document.getElementById('analyzeBtn');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const fileInput = document.getElementById('resumeFile');
        const jobRole = document.getElementById('jobRole');
        const jobDescription = document.getElementById('jobDescription');

        // Validation
        if (!fileInput.files.length) {
            showToast('Please upload a resume first', 'error');
            return;
        }

        if (!jobRole.value) {
            showToast('Please select a job role', 'error');
            return;
        }

        // Show loading state
        analyzeBtn.classList.add('loading');
        analyzeBtn.disabled = true;

        try {
            const formData = new FormData();
            formData.append('resume', fileInput.files[0]);
            formData.append('job_role', jobRole.value);
            formData.append('job_description', jobDescription.value);

            const response = await fetch('/analyze', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (result.error) {
                throw new Error(result.error);
            }

            displayResults(result);
            showToast('Analysis complete!', 'success');

        } catch (error) {
            console.error('Error analyzing resume:', error);
            showToast(error.message || 'Failed to analyze resume', 'error');
        } finally {
            analyzeBtn.classList.remove('loading');
            analyzeBtn.disabled = false;
        }
    });
}

// Display Results
function displayResults(data) {
    const resultsSection = document.getElementById('resultsSection');
    resultsSection.style.display = 'block';

    // Scroll to results
    setTimeout(() => {
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 100);

    // Update score display
    updateScoreDisplay(data);

    // Update skills
    updateSkillsDisplay(data);

    // Update recommendations
    updateRecommendations(data.recommendations);

    // Update ATS tips
    updateATSTips(data.ats_tips);
}

function updateScoreDisplay(data) {
    const { scores, rating, rating_color } = data;

    // Overall score with animation
    const scoreElement = document.getElementById('overallScore');
    const scoreProgress = document.getElementById('scoreProgress');

    animateNumber(scoreElement, 0, Math.round(scores.overall), 1500);

    // SVG circle animation
    const circumference = 2 * Math.PI * 45;
    const offset = circumference - (scores.overall / 100) * circumference;

    setTimeout(() => {
        scoreProgress.style.strokeDashoffset = offset;
        scoreProgress.style.stroke = getScoreColor(scores.overall);
    }, 100);

    // Rating badge
    const ratingBadge = document.getElementById('ratingBadge');
    const ratingText = document.getElementById('ratingText');
    ratingBadge.className = 'rating-badge ' + rating_color;
    ratingText.textContent = rating;

    // Progress bars
    setTimeout(() => {
        document.getElementById('similarityBar').style.width = scores.similarity + '%';
        document.getElementById('similarityScore').textContent = scores.similarity.toFixed(1) + '%';

        document.getElementById('skillMatchBar').style.width = scores.skill_match + '%';
        document.getElementById('skillMatchScore').textContent = scores.skill_match.toFixed(1) + '%';

        const expScore = Math.min(scores.experience_years * 10, 100);
        document.getElementById('experienceBar').style.width = expScore + '%';
        document.getElementById('experienceYears').textContent = scores.experience_years + ' yrs';
    }, 300);
}

function getScoreColor(score) {
    if (score >= 80) return '#10b981';
    if (score >= 60) return '#3b82f6';
    if (score >= 40) return '#f59e0b';
    return '#ef4444';
}

function animateNumber(element, start, end, duration) {
    const startTime = performance.now();

    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);

        const easeProgress = 1 - Math.pow(1 - progress, 3);
        const current = Math.round(start + (end - start) * easeProgress);

        element.textContent = current;

        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }

    requestAnimationFrame(update);
}

function updateSkillsDisplay(data) {
    const { found_skills, skill_gaps } = data;

    // Found skills
    renderSkills('foundTechnical', found_skills.technical, false);
    renderSkills('foundSoft', found_skills.soft, false);
    renderSkills('foundTools', found_skills.tools, false);

    // Skill gaps
    renderSkills('gapTechnical', skill_gaps.technical, true);
    renderSkills('gapSoft', skill_gaps.soft, true);
    renderSkills('gapTools', skill_gaps.tools, true);
}

function renderSkills(containerId, skills, isGap) {
    const container = document.getElementById(containerId);
    container.innerHTML = '';

    if (!skills || skills.length === 0) {
        container.innerHTML = '<span class="no-skills">None found</span>';
        return;
    }

    skills.forEach(skill => {
        const tag = document.createElement('span');
        tag.className = 'skill-tag' + (isGap ? ' gap' : '');
        tag.textContent = skill;
        container.appendChild(tag);
    });
}

function updateRecommendations(recommendations) {
    const container = document.getElementById('recommendationsList');
    container.innerHTML = '';

    recommendations.forEach(rec => {
        const item = document.createElement('div');
        item.className = 'recommendation-item ' + rec.priority;
        item.innerHTML = `
            <h4>${getPriorityIcon(rec.priority)} ${rec.title}</h4>
            <p>${rec.description}</p>
            <p class="action">💡 ${rec.action}</p>
        `;
        container.appendChild(item);
    });
}

function getPriorityIcon(priority) {
    switch (priority) {
        case 'high': return '🔴';
        case 'medium': return '🟡';
        case 'low': return '🟢';
        default: return '⚪';
    }
}

function updateATSTips(tips) {
    const container = document.getElementById('tipsList');
    container.innerHTML = '';

    tips.forEach(tip => {
        const item = document.createElement('div');
        item.className = 'tip-item';
        item.innerHTML = `
            <h4>✨ ${tip.tip}</h4>
            <p>${tip.description}</p>
        `;
        container.appendChild(item);
    });
}

// Tab switching
function setupTabs() {
    const tabBtns = document.querySelectorAll('.tab-btn');

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetTab = btn.dataset.tab;

            // Update buttons
            tabBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            // Update content
            document.getElementById('foundTab').style.display = targetTab === 'found' ? 'block' : 'none';
            document.getElementById('foundTab').classList.toggle('active', targetTab === 'found');
            document.getElementById('gapsTab').style.display = targetTab === 'gaps' ? 'block' : 'none';
            document.getElementById('gapsTab').classList.toggle('active', targetTab === 'gaps');
        });
    });
}

// Toast notifications
function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    toast.querySelector('.toast-message').textContent = message;
    toast.className = 'toast ' + type + ' show';

    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}
