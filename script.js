// ===== DETECTIVE PORTFOLIO - GAME LOGIC =====

document.addEventListener('DOMContentLoaded', function() {
    // State
    let cluesFound = 0;
    const totalClues = 5;
    const foundClues = new Set();

    // Elements
    const introScreen = document.getElementById('intro-screen');
    const gameScreen = document.getElementById('game-screen');
    const resumeScreen = document.getElementById('resume-screen');
    const startBtn = document.getElementById('start-btn');
    const introText = document.getElementById('intro-text');
    const clueCountEl = document.getElementById('clue-count');
    const clueModal = document.getElementById('clue-modal');
    const modalTitle = document.getElementById('modal-title');
    const modalBody = document.getElementById('modal-body');
    const closeModalBtn = document.getElementById('close-modal');
    const modalCloseBtn = document.getElementById('modal-close-btn');
    const solveSection = document.getElementById('solve-section');
    const solveBtn = document.getElementById('solve-btn');
    const replayBtn = document.getElementById('replay-btn');

    // Clue Data
    const clueData = {
        education: {
            title: '📚 CLUE #1: EDUCATION',
            content: `
                <div class="clue-detail">
                    <strong>🎓 B.Tech in Electronics & Communication Engineering</strong>
                    <p>ABES Engineering College (2025–2029, Expected)</p>
                </div>
                <div class="clue-detail">
                    <strong>📖 Class 12 (CBSE)</strong>
                    <p>Score: 83%</p>
                </div>
                <div class="clue-detail">
                    <strong>📖 Class 10 (CBSE)</strong>
                    <p>Score: 87%</p>
                </div>
                <p style="margin-top:15px; color: #06d6a0;">✓ The suspect is a bright student with strong academics!</p>
            `
        },
        experience: {
            title: '📝 CLUE #2: EXPERIENCE',
            content: `
                <div class="clue-detail">
                    <strong>💼 Personal Projects Experience</strong>
                    <p>Developed two web development projects to strengthen frontend development and problem-solving skills.</p>
                    <p>Gained practical experience in building responsive websites and user-friendly interfaces.</p>
                </div>
                <p style="margin-top:15px; color: #06d6a0;">✓ The suspect has hands-on web development experience!</p>
            `
        },
        projects: {
            title: '💻 CLUE #3: PROJECTS',
            content: `
                <div class="clue-detail">
                    <strong>🛒 E-Commerce Website</strong>
                    <p>Built a responsive e-commerce website featuring product listings, shopping cart functionality, and a clean, modern interface.</p>
                    <p><em>Tech: HTML, CSS, JavaScript</em></p>
                </div>
                <div class="clue-detail">
                    <strong>💼 Personal Portfolio Website</strong>
                    <p>Designed and developed a responsive personal portfolio to showcase projects, skills, and contact information.</p>
                    <p><em>Tech: HTML, CSS, JavaScript</em></p>
                </div>
                <p style="margin-top:15px; color: #06d6a0;">✓ The suspect builds real-world web projects!</p>
            `
        },
        skills: {
            title: '🧰 CLUE #4: SKILLS',
            content: `
                <div class="clue-detail">
                    <strong>💻 Programming</strong>
                    <p>Python, JavaScript</p>
                </div>
                <div class="clue-detail">
                    <strong>🌐 Frontend</strong>
                    <p>HTML, CSS, JavaScript</p>
                </div>
                <div class="clue-detail">
                    <strong>🔧 Tools</strong>
                    <p>Git, GitHub, VS Code</p>
                </div>
                <div class="clue-detail">
                    <strong>🤝 Soft Skills</strong>
                    <p>Communication, Teamwork, Problem Solving</p>
                </div>
                <p style="margin-top:15px; color: #06d6a0;">✓ The suspect has a diverse technical toolkit!</p>
            `
        },
        certificates: {
            title: '🏆 CLUE #5: CERTIFICATES',
            content: `
                <div class="clue-detail">
                    <strong>🏅 JavaScript Essentials for Modern Web Development</strong>
                    <p>Infosys Springboard — Completed June 2, 2026</p>
                </div>
                <div class="clue-detail">
                    <strong>🏅 Foundations in Generative AI</strong>
                    <p>IBM SkillsBuild</p>
                </div>
                <p style="margin-top:15px; color: #06d6a0;">✓ The suspect has earned industry certifications!</p>
            `
        }
    };

    // ===== INTRO TYPEWRITER EFFECT =====
    const introMessage = `> INCOMING TRANSMISSION...\n\n> A mysterious developer has been spotted in Ghaziabad.\n> Codename: "SHIVANI"\n> Status: UNKNOWN\n\n> Your mission: Investigate the detective room.\n> Find all 5 clues to solve the case.\n\n> Good luck, Detective...`;

    let charIndex = 0;
    let typewriterInterval;

    function startTypewriter() {
        typewriterInterval = setInterval(() => {
            if (charIndex < introMessage.length) {
                introText.textContent += introMessage[charIndex];
                charIndex++;
            } else {
                clearInterval(typewriterInterval);
                startBtn.style.display = 'inline-block';
                startBtn.classList.add('fade-in-btn');
            }
        }, 35);
    }

    // Start typewriter after a brief delay
    setTimeout(startTypewriter, 500);

    // ===== START GAME =====
    startBtn.addEventListener('click', function() {
        introScreen.classList.remove('active');
        gameScreen.classList.add('active');
        createParticles();
    });

    // ===== HOTSPOT CLICKS =====
    const hotspots = document.querySelectorAll('.hotspot');
    hotspots.forEach(hotspot => {
        hotspot.addEventListener('click', function() {
            const clueType = this.dataset.clue;
            if (foundClues.has(clueType)) return;

            // Mark as found
            foundClues.add(clueType);
            this.classList.add('found');
            cluesFound++;
            clueCountEl.textContent = cluesFound;

            // Show modal
            const clue = clueData[clueType];
            modalTitle.textContent = clue.title;
            modalBody.innerHTML = clue.content;
            clueModal.classList.remove('hidden');

            // Play discovery sound effect (visual feedback)
            flashScreen();

            // Check if all clues found
            if (cluesFound === totalClues) {
                setTimeout(() => {
                    solveSection.classList.remove('hidden');
                }, 500);
            }
        });
    });

    // ===== CLOSE MODAL =====
    closeModalBtn.addEventListener('click', closeModal);
    modalCloseBtn.addEventListener('click', closeModal);

    clueModal.addEventListener('click', function(e) {
        if (e.target === clueModal) {
            closeModal();
        }
    });

    function closeModal() {
        clueModal.classList.add('hidden');
    }

    // ===== SOLVE CASE =====
    solveBtn.addEventListener('click', function() {
        gameScreen.classList.remove('active');
        resumeScreen.classList.add('active');

        // Animate resume sections
        setTimeout(() => {
            const sections = document.querySelectorAll('.resume-section');
            sections.forEach((section, index) => {
                setTimeout(() => {
                    section.classList.add('visible');
                }, index * 200);
            });
        }, 300);
    });

    // ===== REPLAY =====
    replayBtn.addEventListener('click', function() {
        // Reset state
        cluesFound = 0;
        foundClues.clear();
        clueCountEl.textContent = '0';
        charIndex = 0;
        introText.textContent = '';
        startBtn.style.display = 'none';
        solveSection.classList.add('hidden');

        // Reset hotspots
        hotspots.forEach(h => h.classList.remove('found'));

        // Reset resume sections
        document.querySelectorAll('.resume-section').forEach(s => s.classList.remove('visible'));

        // Switch screens
        resumeScreen.classList.remove('active');
        introScreen.classList.add('active');

        // Restart typewriter
        setTimeout(startTypewriter, 500);
    });

    // ===== VISUAL EFFECTS =====
    function flashScreen() {
        const flash = document.createElement('div');
        flash.style.cssText = `
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            background: rgba(6, 214, 160, 0.15);
            z-index: 999;
            pointer-events: none;
            animation: flashAnim 0.4s ease-out forwards;
        `;
        document.body.appendChild(flash);
        setTimeout(() => flash.remove(), 400);
    }

    // Add flash animation
    const style = document.createElement('style');
    style.textContent = `
        @keyframes flashAnim {
            0% { opacity: 1; }
            100% { opacity: 0; }
        }
        .fade-in-btn {
            animation: fadeInBtn 0.5s ease forwards;
        }
        @keyframes fadeInBtn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
    `;
    document.head.appendChild(style);

    // ===== FLOATING PARTICLES =====
    function createParticles() {
        const colors = ['#f4a261', '#e76f51', '#2a9d8f', '#e9c46a', '#06d6a0', '#ff6b9d'];
        for (let i = 0; i < 15; i++) {
            const particle = document.createElement('div');
            particle.classList.add('particle');
            particle.style.left = Math.random() * 100 + '%';
            particle.style.top = Math.random() * 100 + '%';
            particle.style.background = colors[Math.floor(Math.random() * colors.length)];
            particle.style.animationDelay = Math.random() * 4 + 's';
            particle.style.animationDuration = (4 + Math.random() * 4) + 's';
            particle.style.width = (2 + Math.random() * 4) + 'px';
            particle.style.height = particle.style.width;
            document.body.appendChild(particle);
        }
    }

    // ===== KEYBOARD SUPPORT =====
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            closeModal();
        }
        if (e.key === 'Enter' && startBtn.style.display !== 'none' && introScreen.classList.contains('active')) {
            startBtn.click();
        }
    });
});