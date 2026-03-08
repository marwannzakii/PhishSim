/**
 * PhishSim — Dashboard JavaScript
 */

document.addEventListener('DOMContentLoaded', function() {
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });
    
    // Add loading state to forms
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function() {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn && !submitBtn.classList.contains('btn-danger')) {
                submitBtn.disabled = true;
                submitBtn.style.opacity = '0.6';
            }
        });
    });
    
    // Animate stat values on scroll
    const statValues = document.querySelectorAll('.stat-value');
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const target = entry.target;
                const value = parseInt(target.textContent);
                if (!isNaN(value) && value > 0) {
                    animateCounter(target, 0, value, 800);
                }
                observer.unobserve(target);
            }
        });
    });
    
    statValues.forEach(val => observer.observe(val));
});


/**
 * Animate a counter from start to end value.
 */
function animateCounter(element, start, end, duration) {
    const startTime = performance.now();
    
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
        const current = Math.round(start + (end - start) * eased);
        element.textContent = current;
        
        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }
    
    requestAnimationFrame(update);
}


/**
 * Refresh campaign stats via API (for auto-refresh on results page).
 */
function refreshCampaignStats(campaignId) {
    fetch(`/api/campaigns/${campaignId}/stats`)
        .then(res => res.json())
        .then(data => {
            console.log('Stats refreshed:', data);
        })
        .catch(err => console.error('Failed to refresh stats:', err));
}
