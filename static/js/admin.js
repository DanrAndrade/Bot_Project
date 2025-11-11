document.addEventListener('DOMContentLoaded', () => {
    const contentFrame = document.getElementById('content-frame');
    const navLinks = document.querySelectorAll('.sidebar-nav .nav-link');
    const mobileMenuToggle = document.getElementById('mobile-menu-toggle');
    const adminLayout = document.getElementById('admin-layout');
    const mobileHeaderTitle = document.querySelector('.mobile-header-title');
    const mainThemeToggle = document.getElementById('dark-mode-toggle');

    const loadContent = (linkElement) => {
        if (!linkElement) return;
        const url = linkElement.getAttribute('href');
        if (contentFrame.contentWindow.location.href.endsWith(url)) return;
        contentFrame.src = url;
        if (mobileHeaderTitle) {
            mobileHeaderTitle.textContent = linkElement.textContent.trim();
        }
    };

    navLinks.forEach(link => {
        link.addEventListener('click', (event) => {
            event.preventDefault();
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');
            loadContent(link);
            if (window.innerWidth <= 992 && adminLayout) {
                adminLayout.classList.remove('sidebar-open');
                if (mobileMenuToggle) mobileMenuToggle.classList.remove('active');
            }
        });
    });

    if (mobileMenuToggle) {
        mobileMenuToggle.addEventListener('click', () => {
            if(adminLayout) adminLayout.classList.toggle('sidebar-open');
            mobileMenuToggle.classList.toggle('active');
        });
    }

    const syncThemeWithIframe = () => {
        try {
            const iframeDoc = contentFrame.contentDocument || contentFrame.contentWindow.document;
            if (document.body.classList.contains('light-mode')) {
                iframeDoc.body.classList.add('light-mode');
            } else {
                iframeDoc.body.classList.remove('light-mode');
            }
        } catch (e) {
            // Silencia erros
        }
    };

    contentFrame.addEventListener('load', syncThemeWithIframe);

    if (mainThemeToggle) {
        mainThemeToggle.addEventListener('click', () => {
            setTimeout(syncThemeWithIframe, 50);
        });
    }
    
    const initialActiveLink = document.querySelector('.sidebar-nav .nav-link.active');
    if (initialActiveLink) {
       contentFrame.addEventListener('load', syncThemeWithIframe, { once: true });
    }
});