/* ============================================
   AI FARMING ASSISTANT - JAVASCRIPT
   Interactive Features & Navigation
   ============================================ */

// Screen Navigation
function showScreen(screenId) {
    // Hide all screens
    const screens = document.querySelectorAll('.screen');
    screens.forEach(screen => {
        screen.classList.remove('active');
    });

    // Show selected screen
    const selectedScreen = document.getElementById(screenId);
    if (selectedScreen) {
        selectedScreen.classList.add('active');
    }

    // Update button active state
    const buttons = document.querySelectorAll('.screenBtn');
    buttons.forEach(btn => {
        btn.classList.remove('active');
    });
    
    event.target.classList.add('active');

    // Scroll to top of screen
    setTimeout(() => {
        const phoneContent = selectedScreen.querySelector('.phoneContent');
        if (phoneContent) {
            phoneContent.scrollTop = 0;
        }
    }, 100);
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    console.log('🌾 AI Farming Assistant UI loaded successfully!');
    
    // Set first screen as active
    const firstScreen = document.getElementById('login');
    if (firstScreen) {
        firstScreen.classList.add('active');
    }

    // Initialize expandable cards
    initializeExpandableCards();
    
    // Initialize interactive buttons
    initializeButtons();
    
    // Draw charts
    drawProfitChart();
    
    // Add smooth scrolling
    initializeSmoothScroll();
});

// Expandable Cards Toggle
function initializeExpandableCards() {
    const expandBtns = document.querySelectorAll('.expandBtn');
    expandBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            const card = btn.closest('.expandableCard');
            if (card) {
                card.classList.toggle('expanded');
            }
        });
    });
}

// Interactive Buttons
function initializeButtons() {
    // Primary buttons
    const primaryBtns = document.querySelectorAll('.btnPrimary');
    primaryBtns.forEach(btn => {
        btn.addEventListener('click', handleButtonClick);
        btn.addEventListener('mousedown', addPressEffect);
        btn.addEventListener('mouseup', removePressEffect);
    });

    // Secondary buttons
    const secondaryBtns = document.querySelectorAll('.btnSecondary');
    secondaryBtns.forEach(btn => {
        btn.addEventListener('click', handleButtonClick);
    });

    // Action buttons
    const actionBtns = document.querySelectorAll('.actionBtn');
    actionBtns.forEach(btn => {
        btn.addEventListener('click', handleActionBtn);
    });

    // Alert action buttons
    const alertActions = document.querySelectorAll('.alertAction');
    alertActions.forEach(btn => {
        btn.addEventListener('click', handleAlertAction);
    });

    // Crop plant buttons
    const cropPlantBtns = document.querySelectorAll('.cropActions');
    cropPlantBtns.forEach(section => {
        const plantBtn = section.querySelector('.btnPrimary');
        if (plantBtn) {
            plantBtn.addEventListener('click', () => {
                showNotification('Crop planted! 🌱');
            });
        }
    });
}

function handleButtonClick(e) {
    e.preventDefault();
    const text = this.textContent.trim();
    
    // Show contextual messages
    if (text.includes('Login')) {
        showNotification('Logging in... 🔓');
        setTimeout(() => showScreen('dashboard'), 1000);
    } else if (text.includes('Register')) {
        showNotification('Account created! 🎉');
    } else if (text.includes('Start Farming')) {
        showNotification('Farming plan started! 🌾');
    } else if (text.includes('Schedule Irrigation')) {
        showNotification('Irrigation scheduled! 💧');
    } else if (text.includes('Get Detailed Treatment')) {
        showNotification('Treatment plan generated! 🌿');
    } else if (text.includes('Crop Recommendations')) {
        showNotification('Loading recommendations... 🤖');
    }
}

function handleActionBtn(e) {
    const action = this.querySelector('span').textContent.trim();
    showNotification(`${action} activated! ✓`);
}

function handleAlertAction(e) {
    const action = this.textContent.trim();
    showNotification(`Alert action: ${action} ✓`);
}

function addPressEffect(e) {
    this.style.transform = 'scale(0.98)';
}

function removePressEffect(e) {
    this.style.transform = 'scale(1)';
}

// Notification System
function showNotification(message) {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = 'notification';
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 80px;
        left: 50%;
        transform: translateX(-50%);
        background: linear-gradient(135deg, #2E7D32 0%, #1E5A1A 100%);
        color: white;
        padding: 12px 24px;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
        font-size: 13px;
        font-weight: 600;
        z-index: 10000;
        animation: slideDown 0.3s ease;
    `;

    document.body.appendChild(notification);

    // Auto-remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideUp 0.3s ease';
        setTimeout(() => {
            notification.remove();
        }, 300);
    }, 3000);
}

// Add animations for notifications
const style = document.createElement('style');
style.textContent = `
    @keyframes slideDown {
        from {
            transform: translateX(-50%) translateY(-20px);
            opacity: 0;
        }
        to {
            transform: translateX(-50%) translateY(0);
            opacity: 1;
        }
    }
    @keyframes slideUp {
        from {
            transform: translateX(-50%) translateY(0);
            opacity: 1;
        }
        to {
            transform: translateX(-50%) translateY(-20px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Chart Drawing Function
function drawProfitChart() {
    const canvas = document.getElementById('profitChart');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const centerX = canvas.width / 2;
    const centerY = canvas.height / 2;
    const radius = 40;

    // Calculate angles
    const profitPercentage = 0.64; // 45k / 70k
    const costPercentage = 0.36;  // 25k / 70k

    // Draw profit arc
    ctx.fillStyle = '#2E7D32';
    ctx.beginPath();
    ctx.moveTo(centerX, centerY);
    ctx.arc(centerX, centerY, radius, -Math.PI / 2, -Math.PI / 2 + (profitPercentage * 2 * Math.PI));
    ctx.closePath();
    ctx.fill();

    // Draw cost arc
    ctx.fillStyle = '#F9A825';
    ctx.beginPath();
    ctx.moveTo(centerX, centerY);
    ctx.arc(centerX, centerY, radius, -Math.PI / 2 + (profitPercentage * 2 * Math.PI), -Math.PI / 2 + 2 * Math.PI);
    ctx.closePath();
    ctx.fill();

    // Draw center circle (donut effect)
    ctx.fillStyle = '#F5F3F0';
    ctx.beginPath();
    ctx.arc(centerX, centerY, radius * 0.6, 0, 2 * Math.PI);
    ctx.fill();
}

// Smooth Scrolling
function initializeSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });
}

// Carousel functionality (for crop recommendations)
document.addEventListener('DOMContentLoaded', () => {
    const carousel = document.querySelector('.cropCarousel');
    if (carousel) {
        carousel.addEventListener('scroll', updateCarouselDots);
    }
});

function updateCarouselDots() {
    const carousel = document.querySelector('.cropCarousel');
    const dots = document.querySelectorAll('.carouselDots .dot');
    const items = document.querySelectorAll('.cropCard');
    
    if (!carousel || !dots.length) return;

    const scrollPosition = carousel.scrollLeft;
    const itemWidth = carousel.offsetWidth - 24; // Account for padding
    const currentIndex = Math.round(scrollPosition / itemWidth);

    dots.forEach((dot, index) => {
        if (index === currentIndex) {
            dot.classList.add('active');
        } else {
            dot.classList.remove('active');
        }
    });
}

// Add touch/swipe support for mobile
let touchStartX = 0;
let touchEndX = 0;

function handleGesture() {
    if (touchEndX < touchStartX - 50) {
        // Swiped left
        console.log('Swiped left');
    }
    if (touchEndX > touchStartX + 50) {
        // Swiped right
        console.log('Swiped right');
    }
}

document.addEventListener('touchstart', e => {
    touchStartX = e.changedTouches[0].screenX;
}, false);

document.addEventListener('touchend', e => {
    touchEndX = e.changedTouches[0].screenX;
    handleGesture();
}, false);

// Performance: Lazy loading for images
document.addEventListener('DOMContentLoaded', () => {
    const images = document.querySelectorAll('img');
    
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src || img.src;
                    observer.unobserve(img);
                }
            });
        });
        
        images.forEach(img => imageObserver.observe(img));
    }
});

// Keyboard shortcuts for screen navigation
document.addEventListener('keydown', (e) => {
    // Number keys 1-0 navigate to screens
    const screenMap = {
        '1': 'login',
        '2': 'register',
        '3': 'dashboard',
        '4': 'fieldOverview',
        '5': 'cropRecommendation',
        '6': 'cropDetail',
        '7': 'irrigation',
        '8': 'growthTimeline',
        '9': 'diseaseDetection',
        '0': 'analytics'
    };

    if (screenMap[e.key]) {
        const screenId = screenMap[e.key];
        const btn = Array.from(document.querySelectorAll('.screenBtn')).find(
            b => b.onclick && b.onclick.toString().includes(screenId)
        );
        if (btn) {
            btn.click();
        }
    }

    // Arrow keys for carousel navigation
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
        const carousel = document.querySelector('.cropCarousel');
        if (carousel) {
            const scrollAmount = 300;
            if (e.key === 'ArrowLeft') {
                carousel.scrollBy({ left: -scrollAmount, behavior: 'smooth' });
            } else {
                carousel.scrollBy({ left: scrollAmount, behavior: 'smooth' });
            }
        }
    }
});

// Add accessibility features
document.addEventListener('DOMContentLoaded', () => {
    // Add ARIA labels where needed
    const buttons = document.querySelectorAll('button');
    buttons.forEach(btn => {
        if (!btn.getAttribute('aria-label')) {
            btn.setAttribute('aria-label', btn.textContent || 'Button');
        }
    });

    // Add role attributes
    const cards = document.querySelectorAll('.card');
    cards.forEach(card => {
        card.setAttribute('role', 'article');
    });
});

// Analytics tracking (if needed)
function trackEvent(eventName, eventData = {}) {
    console.log(`📊 Event: ${eventName}`, eventData);
    
    // In production, send to analytics service
    // Example: gtag('event', eventName, eventData);
}

// System performance monitoring
if (window.performance) {
    window.addEventListener('load', () => {
        const perfData = window.performance.timing;
        const pageLoadTime = perfData.loadEventEnd - perfData.navigationStart;
        console.log(`⚡ Page load time: ${pageLoadTime}ms`);
    });
}

// Export functions for testing
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        showScreen,
        showNotification,
        drawProfitChart,
        trackEvent
    };
}

console.log(`
╔════════════════════════════════════════╗
║  🌾 AI FARMING ASSISTANT               ║
║  Complete UI Design System             ║
║  11 Interactive Screens                ║
║  Modern • Responsive • Production-Ready║
╚════════════════════════════════════════╝
`);
