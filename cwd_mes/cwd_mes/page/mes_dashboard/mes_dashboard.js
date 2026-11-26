frappe.pages['mes-dashboard'].on_page_load = function(wrapper) {
    let page = frappe.ui.make_app_page({
        parent: wrapper,
        title: __('Manufacturing Execution System'),
        single_column: true
    });

    frappe.breadcrumbs.add('Manufacturing');

    // Quick ERPNext DocType navigation directly inside native Frappe page actions
    page.add_inner_button(__('Machine Master'), function() {
        frappe.set_route('List', 'Machine Master');
    });
    page.add_inner_button(__('Production Logs'), function() {
        frappe.set_route('List', 'Machine Production Log');
    });
    page.add_inner_button(__('Data Logs'), function() {
        frappe.set_route('List', 'Machine Data Log');
    });

    page.set_primary_action(__('Fullscreen View'), function() {
        window.open('/mes_dashboard', '_blank');
    });

    page.set_secondary_action(__('Reload'), function() {
        const iframe = page.main.find('iframe')[0];
        if (iframe && iframe.contentWindow) {
            iframe.contentWindow.location.reload();
        }
    });

    function syncThemeToFrame() {
        const currentTheme = (frappe.ui.get_current_theme && frappe.ui.get_current_theme()) ||
                             document.documentElement.getAttribute('data-theme') ||
                             'light';
        const iframe = document.getElementById('mes-frame');
        if (iframe && iframe.contentWindow) {
            try {
                iframe.contentWindow.postMessage({ type: 'FRAPPE_THEME_CHANGE', theme: currentTheme }, '*');
                if (iframe.contentDocument && iframe.contentDocument.documentElement) {
                    iframe.contentDocument.documentElement.setAttribute('data-theme', currentTheme);
                    if (currentTheme === 'dark') {
                        iframe.contentDocument.documentElement.classList.add('dark');
                    } else {
                        iframe.contentDocument.documentElement.classList.remove('dark');
                    }
                }
            } catch (e) {
                console.debug('[MES] Theme sync:', e);
            }
        }
    }

    // Flush, seamless edge-to-edge Frappe container without foreign card shadow or outer page scroll
    $(wrapper).find('.layout-main-section-wrapper').css({
        marginBottom: '0'
    });
    $(wrapper).find('.layout-main-section').css({
        padding: '0',
        border: 'none',
        boxShadow: 'none',
        background: 'transparent'
    });
    $(wrapper).find('.page-body').css({
        paddingBottom: '0',
        marginBottom: '0'
    });

    $(page.main).html(`
        <div style="height: calc(100dvh - var(--navbar-height, 48px) - var(--page-head-height, 64px) - 8px); width: 100%; border: none; background: var(--bg-color);">
            <iframe id="mes-frame" title="Manufacturing Execution System Workspace" src="/mes_dashboard" style="width: 100%; height: 100%; border: none; display: block; background: var(--bg-color);"></iframe>
        </div>
    `);

    const frameEl = document.getElementById('mes-frame');
    if (frameEl) {
        frameEl.addEventListener('load', syncThemeToFrame);
    }

    if (window.MutationObserver) {
        const observer = new MutationObserver(function() {
            syncThemeToFrame();
        });
        observer.observe(document.documentElement, {
            attributes: true,
            attributeFilter: ['data-theme', 'data-theme-mode']
        });
    }
};

frappe.pages['mes-dashboard'].on_page_show = function() {
    frappe.breadcrumbs.add('Manufacturing');
    const currentTheme = (frappe.ui.get_current_theme && frappe.ui.get_current_theme()) ||
                         document.documentElement.getAttribute('data-theme') ||
                         'light';
    const iframe = document.getElementById('mes-frame');
    if (iframe && iframe.contentWindow) {
        try {
            iframe.contentWindow.postMessage({ type: 'FRAPPE_THEME_CHANGE', theme: currentTheme }, '*');
            if (iframe.contentDocument && iframe.contentDocument.documentElement) {
                iframe.contentDocument.documentElement.setAttribute('data-theme', currentTheme);
                if (currentTheme === 'dark') {
                    iframe.contentDocument.documentElement.classList.add('dark');
                } else {
                    iframe.contentDocument.documentElement.classList.remove('dark');
                }
            }
        } catch (e) {}
    }
};
