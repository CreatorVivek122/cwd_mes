// ==========================================================================
// CWD MES — ERPNext Desk Navigation Integration
// ==========================================================================

frappe.provide('cwd_mes');

// Ensure any navbar shortcut button is removed so MES is ONLY on the desk dashboard
function removeMesDeskButton() {
    $('.mes-desk-shortcut').remove();
}

// Clean target="_blank" from CWD MES desktop icon so it stays in the SAME TAB
function stripTargetBlankFromCwdMesIcon() {
    try {
        const $icons = $('a.desktop-icon[data-id="CWD MES"], [data-id="CWD MES"]');
        if ($icons.length) {
            $icons.each(function() {
                const $el = $(this);
                if ($el.attr('target') === '_blank') {
                    $el.removeAttr('target');
                }
                $el.attr('target', '_self');
                // Ensure href points directly to internal desk route
                $el.attr('href', '/desk/mes-dashboard');
            });
        }
    } catch (err) {
        console.error('[CWD MES] Error patching desktop icon:', err);
    }
}

// Function to navigate inside the same tab
function openMesInSameTab(e) {
    if (e.ctrlKey || e.metaKey || e.button === 1) {
        // User intentionally wants a new tab via middle-click or Ctrl+click
        return;
    }

    e.preventDefault();
    e.stopPropagation();
    if (typeof e.stopImmediatePropagation === 'function') {
        e.stopImmediatePropagation();
    }

    if (window.frappe && typeof window.frappe.set_route === 'function') {
        window.frappe.set_route('mes-dashboard');
    } else {
        window.location.href = '/desk/mes-dashboard';
    }

    return false;
}

// 1. Capture-phase listener on window (fires before any other element or script)
window.addEventListener('click', function(e) {
    const target = e.target.closest('a.desktop-icon[data-id="CWD MES"], [data-id="CWD MES"]');
    if (target) {
        openMesInSameTab(e);
    }
}, true);

// 2. Remove target on pointerdown / mousedown so browser never sees target="_blank"
window.addEventListener('pointerdown', function(e) {
    const target = e.target.closest('a.desktop-icon[data-id="CWD MES"], [data-id="CWD MES"]');
    if (target) {
        target.removeAttribute('target');
        target.setAttribute('target', '_self');
    }
}, true);

// 3. jQuery delegated fallback listener
$(document).on('click', 'a.desktop-icon[data-id="CWD MES"], [data-id="CWD MES"]', function(e) {
    return openMesInSameTab(e);
});

// 4. Setup desktop icon observer to strip target="_blank" immediately as soon as desktop renders
let deskObserver = null;
function setupDesktopIconObserver() {
    removeMesDeskButton();
    stripTargetBlankFromCwdMesIcon();

    if (window.MutationObserver && !deskObserver) {
        deskObserver = new MutationObserver(function() {
            removeMesDeskButton();
            stripTargetBlankFromCwdMesIcon();
        });
        if (document.body) {
            deskObserver.observe(document.body, { childList: true, subtree: true });
        }
    }
}

// 5. Frappe lifecycle events
$(document).on('app_ready toolbar_setup page_change ajaxComplete', function() {
    removeMesDeskButton();
    setupDesktopIconObserver();
});

// Initial trigger on load
$(function() {
    removeMesDeskButton();
    setupDesktopIconObserver();
});
