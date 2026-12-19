document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('analyze-form');
    const pdfUpload = document.getElementById('pdf-upload');
    const uploadLabel = document.getElementById('upload-label');
    const jdInput = document.getElementById('jd-input');
    const submitBtn = document.getElementById('analyze-btn');
    const btnText = submitBtn.querySelector('.btn-text');
    const btnSpinner = submitBtn.querySelector('.spinner');
    
    const loadingOverlay = document.getElementById('loading-overlay');
    const resultsSection = document.getElementById('results-section');
    
    // UI Elements for output
    const scoreText = document.getElementById('score-text');
    const scoreGauge = document.getElementById('score-gauge');
    const scoreLabel = document.getElementById('score-label');
    
    const predictedRole = document.getElementById('predicted-role');
    const confidenceScore = document.getElementById('confidence-score');
    
    const missingSkillsList = document.getElementById('missing-skills-list');
    const suggestionsList = document.getElementById('suggestions-list');
    const summaryText = document.getElementById('summary-text');
    const recommendedPath = document.getElementById('recommended-path');

    // Mock recommendation database for dynamically generating roles based on predicted role
    const jobDatabase = {
        "INFORMATION-TECHNOLOGY": [
            { title: "Senior Software Engineer", company: "TechNova", salary: "$130k - $160k", link: "https://www.linkedin.com/jobs/search/?keywords=Senior%20Software%20Engineer" },
            { title: "Full Stack Developer", company: "CodeBase Inc.", salary: "$110k - $140k", link: "https://www.linkedin.com/jobs/search/?keywords=Full%20Stack%20Developer" },
            { title: "Systems Architect", company: "CloudSphere", salary: "$140k - $180k", link: "https://www.linkedin.com/jobs/search/?keywords=Systems%20Architect" }
        ],
        "FINANCE": [
            { title: "Financial Analyst", company: "Capital Group", salary: "$80k - $110k", link: "https://www.linkedin.com/jobs/search/?keywords=Financial%20Analyst" },
            { title: "Investment Banker", company: "Global Finance", salary: "$120k - $200k", link: "https://www.linkedin.com/jobs/search/?keywords=Investment%20Banker" },
            { title: "Risk Manager", company: "SecureBank", salary: "$100k - $135k", link: "https://www.linkedin.com/jobs/search/?keywords=Risk%20Manager" }
        ],
        "HR": [
            { title: "HR Business Partner", company: "PeopleFirst Corp", salary: "$90k - $120k", link: "https://www.linkedin.com/jobs/search/?keywords=HR%20Business%20Partner" },
            { title: "Talent Acquisition", company: "RecruitIt", salary: "$85k - $115k", link: "https://www.linkedin.com/jobs/search/?keywords=Talent%20Acquisition" },
            { title: "Compensation Analyst", company: "Global Talent", salary: "$80k - $105k", link: "https://www.linkedin.com/jobs/search/?keywords=Compensation%20Analyst" }
        ],
        "SALES": [
            { title: "Enterprise Account Exec", company: "SalesForce Pro", salary: "$100k - $200k+", link: "https://www.linkedin.com/jobs/search/?keywords=Enterprise%20Account%20Executive" },
            { title: "Sales Manager", company: "GrowthDynamics", salary: "$90k - $140k", link: "https://www.linkedin.com/jobs/search/?keywords=Sales%20Manager" },
            { title: "SDR Team Lead", company: "TechLeads", salary: "$70k - $100k", link: "https://www.linkedin.com/jobs/search/?keywords=SDR%20Team%20Lead" }
        ],
        "DEFAULT": [
            { title: "Senior Specialist", company: "Industry Leader Corp", salary: "Competitive", link: "https://www.linkedin.com/jobs/search/?keywords=Specialist" },
            { title: "Team Lead", company: "Innovate Global", salary: "Competitive", link: "https://www.linkedin.com/jobs/search/?keywords=Team%20Lead" },
            { title: "Consultant", company: "Advisory Partners", salary: "Competitive", link: "https://www.linkedin.com/jobs/search/?keywords=Consultant" }
        ]
    };

    // Map roles to align with job database keys
    const ROLE_MAP = {
        "ACCOUNTANT": "FINANCE", "BANKING": "FINANCE", "FINANCE": "FINANCE",
        "ENGINEERING": "INFORMATION-TECHNOLOGY", "INFORMATION-TECHNOLOGY": "INFORMATION-TECHNOLOGY",
        "HR": "HR", "SALES": "SALES", "BUSINESS-DEVELOPMENT": "SALES",
        "DESIGNER": "DEFAULT", "PUBLIC-RELATIONS": "SALES", "TEACHER": "DEFAULT",
        "HEALTHCARE": "DEFAULT", "ARTS": "DEFAULT", "AVIATION": "DEFAULT",
        "AUTOMOBILE": "DEFAULT", "AGRICULTURE": "DEFAULT", "CHEF": "DEFAULT",
        "CONSTRUCTION": "DEFAULT", "CONSULTANT": "DEFAULT", "APPAREL": "DEFAULT",
        "ADVOCATE": "DEFAULT", "BPO": "DEFAULT", "FITNESS": "DEFAULT", "DIGITAL-MEDIA": "DEFAULT"
    };

    pdfUpload.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            uploadLabel.textContent = e.target.files[0].name;
            uploadLabel.style.color = "var(--accent)";
        } else {
            uploadLabel.textContent = "Click to select or drag PDF here";
            uploadLabel.style.color = "var(--text-muted)";
        }
    });

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const jd = jdInput.value.trim();
        const file = pdfUpload.files[0];

        if (!file || !jd) {
            alert('Please select a PDF resume and provide a job description.');
            return;
        }

        // 1. Loading State
        submitBtn.disabled = true;
        btnText.textContent = 'Extracting PDF...';
        btnSpinner.classList.remove('hidden');
        loadingOverlay.classList.remove('hidden');
        resultsSection.classList.add('hidden');
        document.querySelector('.loading-overlay p').textContent = 'Extracting text from PDF...';

        try {
            // Step 1: Extract PDF
            const formData = new FormData();
            formData.append('file', file);
            
            const extractRes = await fetch('http://127.0.0.1:8000/extract-pdf', {
                method: 'POST',
                body: formData
            });

            if (!extractRes.ok) {
                throw new Error(`PDF extraction failed: ${extractRes.status}`);
            }

            const extractData = await extractRes.json();
            const resumeText = extractData.text;

            if (!resumeText || resumeText.trim() === "") {
                throw new Error("Could not extract readable text from this PDF.");
            }

            // Step 2: Analyze
            btnText.textContent = 'Analyzing Match...';
            document.querySelector('.loading-overlay p').textContent = 'AI is analyzing the profile against the JD...';

            const analyzeRes = await fetch('http://127.0.0.1:8000/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    resume: resumeText,
                    job_description: jd
                })
            });

            if (!analyzeRes.ok) {
                throw new Error(`Analyze API failed: ${analyzeRes.status}`);
            }

            const data = await analyzeRes.json();
            
            // Artificial delay for smooth UX transition
            setTimeout(() => {
                displayResults(data);
            }, 600);

        } catch (error) {
            console.error('Error analyzing resume:', error);
            alert(`Failed to analyze resume: ${error.message}\nPlease ensure the backend is running at http://127.0.0.1:8000.`);
            resetForm();
        }
    });

    function displayResults(data) {
        // Reset state
        loadingOverlay.classList.add('hidden');
        resultsSection.classList.remove('hidden');
        
        resetFormStatus();

        // 3. Render Match Score
        const score = Math.round(data.match_score || 0);
        
        // Reset for animation
        scoreGauge.style.strokeDashoffset = '251.2';
        scoreGauge.style.stroke = 'var(--text-muted)';
        scoreText.textContent = '0%';
        scoreLabel.className = 'score-label badge';

        // Animate counter
        let currentScore = 0;
        const interval = setInterval(() => {
            currentScore += 2;
            if (currentScore >= score) {
                currentScore = score;
                clearInterval(interval);
            }
            scoreText.textContent = `${currentScore}%`;
        }, 20);

        setTimeout(() => {
            const offset = 251.2 - (251.2 * score) / 100;
            scoreGauge.style.strokeDashoffset = offset;
            
            // Assign color based on threshold
            let colorVar, badgeClass, badgeText;
            if (score >= 70) {
                colorVar = 'var(--green)';
                badgeClass = 'green';
                badgeText = 'Strong Match';
            } else if (score >= 40) {
                colorVar = 'var(--yellow)';
                badgeClass = 'yellow';
                badgeText = 'Moderate Match';
            } else {
                colorVar = 'var(--red)';
                badgeClass = 'red';
                badgeText = 'Low Match';
            }

            scoreGauge.style.stroke = colorVar;
            scoreText.style.color = colorVar;
            scoreLabel.className = `score-label badge ${badgeClass}`;
            scoreLabel.textContent = badgeText;
            
        }, 100);

        // 4. Render Role & Confidence
        predictedRole.textContent = data.predicted_role || 'Unknown';
        const confidence = data.confidence ? Math.round(data.confidence * 100) : 0;
        
        // Animate confidence visually and textually
        let curConf = 0;
        const confInterval = setInterval(() => {
            curConf += 2;
            if (curConf >= confidence) {
                curConf = confidence;
                clearInterval(confInterval);
            }
            confidenceScore.textContent = `${curConf}%`;
        }, 20);

        // Render Section Analysis
        const sectionGrid = document.getElementById('section-analysis-grid');
        const sectionAnalysisContainer = document.querySelector('.section-analysis');
        if (sectionGrid && data.sections) {
            sectionGrid.innerHTML = '';
            for (const [sectionName, statusText] of Object.entries(data.sections)) {
                let colorVar = 'var(--text-muted)';
                let bgColor = 'rgba(255, 255, 255, 0.05)';
                let borderColor = 'rgba(255, 255, 255, 0.1)';
                
                const lowerStatus = statusText.toLowerCase();
                if (lowerStatus.includes('excellent')) {
                    colorVar = 'var(--green)';
                    bgColor = 'rgba(34, 197, 94, 0.1)';
                    borderColor = 'rgba(34, 197, 94, 0.3)';
                } else if (lowerStatus.includes('good')) {
                    colorVar = '#86efac'; // Light Green
                    bgColor = 'rgba(134, 239, 172, 0.1)';
                    borderColor = 'rgba(134, 239, 172, 0.3)';
                } else if (lowerStatus.includes('weak')) {
                    colorVar = 'var(--yellow)';
                    bgColor = 'rgba(245, 158, 11, 0.1)';
                    borderColor = 'rgba(245, 158, 11, 0.3)';
                } else if (lowerStatus.includes('missing')) {
                    colorVar = 'var(--red)';
                    bgColor = 'rgba(239, 68, 68, 0.1)';
                    borderColor = 'rgba(239, 68, 68, 0.3)';
                }

                const card = document.createElement('div');
                card.className = 'section-card';
                card.style.background = bgColor;
                card.style.borderColor = borderColor;
                
                card.innerHTML = `
                    <div class="section-name">${sectionName}</div>
                    <div class="section-status" style="color: ${colorVar}">${statusText}</div>
                `;
                sectionGrid.appendChild(card);
            }
            if (sectionAnalysisContainer) sectionAnalysisContainer.style.display = 'block';
        } else if (sectionAnalysisContainer) {
            sectionAnalysisContainer.style.display = 'none';
        }

        // 5. Render Missing Skills
        const analysis = data.analysis || {};
        const missingSkills = analysis.missing_skills || [];
        
        missingSkillsList.innerHTML = '';
        if (missingSkills.length === 0) {
            missingSkillsList.innerHTML = '<span class="skill-tag" style="background: rgba(34, 197, 94, 0.15); color: var(--green); border-color: rgba(34, 197, 94, 0.3);">✅ Zero critical skills missing!</span>';
        } else {
            missingSkills.forEach(skill => {
                const li = document.createElement('div');
                li.className = 'skill-tag';
                li.innerHTML = `
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line>
                    </svg>
                    ${skill}
                `;
                missingSkillsList.appendChild(li);
            });
        }

        // 6. Render Suggestions
        const suggestions = analysis.suggestions || [];
        suggestionsList.innerHTML = '';
        
        if (suggestions.length === 0) {
            suggestionsList.innerHTML = '<li>Profile seems thoroughly matched to the provided description.</li>';
        } else {
            suggestions.forEach(sug => {
                const li = document.createElement('li');
                li.textContent = sug;
                suggestionsList.appendChild(li);
            });
        }

        // 7. Render Summary
        summaryText.textContent = data.summary || 'Analysis complete.';

        // 8. Render Recommended Jobs
        recommendedPath.innerHTML = '';
        const mappedRole = ROLE_MAP[data.predicted_role] || "DEFAULT";
        const paths = jobDatabase[mappedRole] || jobDatabase["DEFAULT"];
        
        paths.forEach(job => {
            const card = document.createElement('a');
            card.className = 'path-card glass-card';
            card.href = job.link;
            card.target = '_blank';
            card.innerHTML = `
                <div class="path-title" style="color: var(--text-main); font-weight: 600; font-size: 1.1rem; margin-bottom: 0.5rem; text-decoration: none;">${job.title} <span style="font-size: 0.9em; float:right;">↗</span></div>
                <div class="path-company" style="color: var(--text-muted); font-size: 0.9rem; margin-bottom: 0.5rem;">🏢 ${job.company}</div>
                <div class="path-salary" style="color: var(--green); font-size: 0.9rem;">💰 ${job.salary}</div>
            `;
            // Add some hover styling dynamically since path-card isn't in style.css directly yet
            card.style.display = 'block';
            card.style.textDecoration = 'none';
            card.style.padding = '1.25rem';
            card.style.transition = 'all 0.3s ease';
            card.style.background = 'rgba(255, 255, 255, 0.03)';
            
            card.addEventListener('mouseover', () => {
                card.style.transform = 'translateY(-5px)';
                card.style.borderColor = 'var(--accent)';
                card.style.background = 'rgba(59, 130, 246, 0.05)';
            });
            card.addEventListener('mouseout', () => {
                card.style.transform = 'translateY(0)';
                card.style.borderColor = 'var(--glass-border)';
                card.style.background = 'rgba(255, 255, 255, 0.03)';
            });

            recommendedPath.appendChild(card);
        });

        // Scroll to results smoothly
        setTimeout(() => {
            resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 100);
    }

    function resetFormStatus() {
        submitBtn.disabled = false;
        btnText.textContent = 'Analyze Resume';
        btnSpinner.classList.add('hidden');
    }

    function resetForm() {
        resetFormStatus();
        loadingOverlay.classList.add('hidden');
    }
});
