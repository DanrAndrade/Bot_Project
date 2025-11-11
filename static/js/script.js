document.addEventListener('DOMContentLoaded', function() {

    // ==================================================================
    // SUA LÓGICA ORIGINAL (PRIORIDADE MÁXIMA)
    // ==================================================================

    const header = document.getElementById('main-header');
    if (header) {
        window.addEventListener('scroll', () => {
            header.classList.toggle('scrolled', window.scrollY > 20);
        });
    }

    const hamburger = document.getElementById('hamburger-menu');
    const navMenu = document.getElementById('main-nav');
    const body = document.getElementById('page-body');
    if (hamburger && navMenu && body) {
        hamburger.addEventListener('click', () => {
            const isOpened = hamburger.classList.toggle('active');
            navMenu.classList.toggle('menu-active');
            body.classList.toggle('menu-open');
            hamburger.setAttribute('aria-expanded', isOpened);
        });
    }
    
    const darkModeToggle = document.getElementById('dark-mode-toggle');
    const mainBody = document.getElementById('page-body');

    if(darkModeToggle && mainBody) {
        const icon = darkModeToggle.querySelector('i');

        const enableLightMode = () => {
            mainBody.classList.add('light-mode');
            if (icon) { icon.classList.remove('fa-sun'); icon.classList.add('fa-moon'); }
            localStorage.setItem('theme', 'light');
        };

        const enableDarkMode = () => {
            mainBody.classList.remove('light-mode');
            if (icon) { icon.classList.remove('fa-moon'); icon.classList.add('fa-sun'); }
            localStorage.setItem('theme', 'dark');
        };

        if (localStorage.getItem('theme') === 'light') {
            enableLightMode();
        } else {
            enableDarkMode();
        }

        darkModeToggle.addEventListener('click', () => {
            if (mainBody.classList.contains('light-mode')) {
                enableDarkMode();
            } else {
                enableLightMode();
            }
        });
    }

    // ==================================================================
    // ANIMAÇÕES E EFEITOS (ISOLADOS PARA NÃO CAUSAR CONFLITO)
    // ==================================================================
    
    try {
        gsap.registerPlugin(ScrollTrigger);

        if (document.querySelector('.hero-title')) {
            const tl = gsap.timeline({ defaults: { ease: 'expo.out', duration: 1.5 } });
            tl.from('.hero-title .word', { y: '110%', stagger: 0.1, duration: 1.2 })
              .from('.hero-subtitle', { opacity: 0, y: 20 }, "-=1")
              .from('.hero-3d-viewer', { opacity: 0, scale: 0.9 }, "-=1");
        }

        const scrollElements = document.querySelectorAll(
            '.section-tag, .section-title, .project-description, .cta-title, .cta-button, .contact-text, .placar-header, .placar-pane'
        );
        scrollElements.forEach(el => {
            gsap.from(el, {
                scrollTrigger: { trigger: el, start: 'top 85%', toggleActions: 'play none none none' },
                opacity: 0, y: 50, duration: 1, ease: 'expo.out'
            });
        });

        const spotlightPanes = document.querySelectorAll('.glass-pane:not(.tab-pane)');
        spotlightPanes.forEach(pane => {
            pane.addEventListener('mousemove', (e) => {
                const rect = pane.getBoundingClientRect();
                const x = e.clientX - rect.left;
                const y = e.clientY - rect.top;
                pane.style.setProperty('--mouse-x', `${x}px`);
                pane.style.setProperty('--mouse-y', `${y}px`);
            });
            pane.addEventListener('mouseenter', () => { pane.style.setProperty('--spotlight-opacity', 1); });
            pane.addEventListener('mouseleave', () => { pane.style.setProperty('--spotlight-opacity', 0); });
        });

        const featureItems = document.querySelectorAll('.feature-item');
        const descriptionText = document.getElementById('feature-description-text');
        if (featureItems.length > 0 && descriptionText) {
             const updateFeatureDisplay = (item) => {
                if (!item || item.classList.contains('active')) return;
                featureItems.forEach(el => el.classList.remove('active'));
                item.classList.add('active');
                const newText = item.getAttribute('data-text');
                gsap.to(descriptionText, {
                    opacity: 0, duration: 0.2,
                    onComplete: () => {
                        descriptionText.innerText = newText;
                        gsap.to(descriptionText, { opacity: 1, duration: 0.2 });
                    }
                });
            };
            if(featureItems[0]) {
                featureItems[0].classList.add('active');
                descriptionText.innerText = featureItems[0].getAttribute('data-text');
            }
            featureItems.forEach(item => {
                item.addEventListener('mouseenter', () => updateFeatureDisplay(item));
            });
        }

    } catch (error) {
        console.error("Ocorreu um erro ao inicializar as animações, mas as funcionalidades principais foram preservadas.", error);
    }
});