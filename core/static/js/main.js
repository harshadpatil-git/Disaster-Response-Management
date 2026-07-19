// CSRF helper for Django POST requests
function getCsrfToken() {
    let name = 'csrftoken';
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Fetch wrapper for POST/GET requests with CSRF header
async function fetchAPI(url, options = {}) {
    options.headers = options.headers || {};
    const csrf = getCsrfToken();
    if (csrf) {
        options.headers['X-CSRFToken'] = csrf;
    }
    const response = await fetch(url, options);
    if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
    }
    return response.json();
}

// Toast notification trigger
function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const bgClass = {
        'success': 'bg-success text-white',
        'danger': 'bg-danger text-white',
        'warning': 'bg-warning text-dark',
        'info': 'bg-info text-white'
    }[type] || 'bg-secondary text-white';

    const toastHtml = `
        <div class="toast align-items-center ${bgClass} border-0 shadow-lg" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="d-flex">
                <div class="toast-body">
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
        </div>
    `;
    
    const wrapper = document.createElement('div');
    wrapper.innerHTML = toastHtml;
    const toastElement = wrapper.firstElementChild;
    container.appendChild(toastElement);
    
    const bsToast = new bootstrap.Toast(toastElement, { delay: 5000 });
    bsToast.show();
    
    toastElement.addEventListener('hidden.bs.toast', () => {
        toastElement.remove();
    });
}

// Get user's geolocation via browser API
function getUserLocation() {
    return new Promise((resolve, reject) => {
        if (!navigator.geolocation) {
            reject(new Error("Geolocation is not supported by your browser"));
            return;
        }
        navigator.geolocation.getCurrentPosition(
            (position) => {
                resolve({
                    lat: position.coords.latitude,
                    lng: position.coords.longitude
                });
            },
            (error) => {
                reject(error);
            },
            { enableHighAccuracy: true, timeout: 10000 }
        );
    });
}

// Dynamic polling wrapper
const activePolls = new Map();

function startPolling(url, callback, intervalMs = 8000) {
    if (activePolls.has(url)) {
        clearInterval(activePolls.get(url));
    }
    
    const run = async () => {
        try {
            const data = await fetchAPI(url);
            callback(data);
        } catch (err) {
            console.error('Polling error:', err);
        }
    };
    
    run(); // Run initially
    const intervalId = setInterval(run, intervalMs);
    activePolls.set(url, intervalId);
    return url;
}

function stopPolling(pollId) {
    if (activePolls.has(pollId)) {
        clearInterval(activePolls.get(pollId));
        activePolls.delete(pollId);
    }
}
