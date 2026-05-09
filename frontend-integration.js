// SecureCommute AI - Frontend Backend Integration
// This script connects the frontend UI to the FastAPI backend

const API_BASE_URL = 'http://localhost:8000';

// Get form elements
const sourceInput = document.querySelector('input[placeholder*="Current Location"]');
const destinationInput = document.querySelector('input[placeholder*="Indiranagar"]');
const timeInput = document.querySelector('input[value="Leave Now"]');
const prioritySelect = document.querySelector('select');
const submitButton = document.querySelector('button[type="button"]');

// Map frontend priority to backend priority
const priorityMap = {
    'Safety': 'safety',
    'Speed': 'time',
    'Eco-Friendly': 'shortest_distance',
    'Cost': 'budget',
    'Comfort': 'comfort'
};

// Function to call backend API
async function getRecommendation() {
    const source = sourceInput.value || 'Whitefield';
    const destination = destinationInput.value || 'Indiranagar Hub';
    const time = timeInput.value || '8:30 AM';
    const priority = priorityMap[prioritySelect.value] || 'safety';

    const requestBody = {
        source: source,
        destination: destination,
        time: time,
        priority: priority
    };

    try {
        // Show loading state
        submitButton.disabled = true;
        submitButton.innerHTML = '<span class="material-symbols-outlined animate-spin">progress_activity</span> Analyzing...';

        const response = await fetch(`${API_BASE_URL}/recommend`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestBody)
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        
        // Update UI with recommendation
        updateUI(data);
        
        // Reset button
        submitButton.disabled = false;
        submitButton.innerHTML = '<span class="material-symbols-outlined">auto_awesome</span> Get Smart Route';
        
    } catch (error) {
        console.error('Error fetching recommendation:', error);
        alert('Failed to get recommendation. Please ensure the backend server is running at ' + API_BASE_URL);
        
        // Reset button
        submitButton.disabled = false;
        submitButton.innerHTML = '<span class="material-symbols-outlined">auto_awesome</span> Get Smart Route';
    }
}

// Function to update UI with backend response
function updateUI(data) {
    const recommendedRoute = data.recommended_route;
    
    // Update main recommendation card
    updateMainCard(recommendedRoute, data);
    
    // Update risk intelligence
    updateRiskIntelligence(data);
    
    // Update confidence score
    updateConfidenceScore(data.confidence_score);
    
    // Show success notification
    showNotification('Route recommendation updated!', 'success');
}

// Update main recommendation card
function updateMainCard(route, data) {
    // Update transport mode icon
    const icon = getTransportIcon(route.transport_mode);
    document.querySelector('.w-16.h-16 .material-symbols-outlined').textContent = icon;
    
    // Update route title
    document.querySelector('.font-headline-md.text-headline-md.text-primary').textContent = route.transport_mode;
    
    // Update route description
    document.querySelector('.font-headline-md.text-headline-md.text-primary').nextElementSibling.textContent = route.route;
    
    // Update ETA
    document.querySelector('.text-7xl.font-display-lg.text-primary').textContent = route.eta_minutes;
    
    // Update safety status
    const safetyElement = document.querySelector('.text-headline-md.text-secondary.font-bold');
    if (safetyElement) {
        safetyElement.textContent = data.safety_status.toUpperCase();
    }
    
    // Update additional info
    updateAdditionalInfo(route, data);
}

// Update additional route information
function updateAdditionalInfo(route, data) {
    // You can add more detailed updates here
    console.log('Route Details:', {
        cost: `₹${route.estimated_cost}`,
        distance: `${route.estimated_distance_km} km`,
        comfort: route.comfort_level,
        transfers: route.transfers,
        wait_time: `${route.estimated_wait_time_minutes} min`
    });
}

// Update risk intelligence panel
function updateRiskIntelligence(data) {
    const riskLevel = data.risk_level;
    const riskColors = {
        'Low': 'primary-container',
        'Medium': 'secondary',
        'High': 'error'
    };
    
    // Update risk bars (you can customize this based on your needs)
    console.log('Risk Level:', riskLevel);
    console.log('Traffic:', data.traffic);
    console.log('Weather:', data.weather);
}

// Update confidence score
function updateConfidenceScore(score) {
    const confidenceElement = document.querySelector('.text-3xl.font-display-lg.text-primary');
    if (confidenceElement) {
        confidenceElement.textContent = score;
    }
}

// Get appropriate icon for transport mode
function getTransportIcon(transportMode) {
    if (transportMode.includes('Metro')) return 'subway';
    if (transportMode.includes('Cab')) return 'local_taxi';
    if (transportMode.includes('BMTC')) return 'directions_bus';
    return 'directions';
}

// Show notification
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `fixed top-24 right-6 z-50 glass-panel p-4 rounded-xl border-2 ${
        type === 'success' ? 'border-primary-container' : 'border-error'
    } animate-slide-in`;
    notification.innerHTML = `
        <div class="flex items-center gap-3">
            <span class="material-symbols-outlined text-${type === 'success' ? 'primary-container' : 'error'}">
                ${type === 'success' ? 'check_circle' : 'error'}
            </span>
            <span class="text-on-background">${message}</span>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    // Remove after 3 seconds
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Add event listener to submit button
if (submitButton) {
    submitButton.addEventListener('click', getRecommendation);
}

// Test backend connection on page load
async function testBackendConnection() {
    try {
        const response = await fetch(`${API_BASE_URL}/`);
        if (response.ok) {
            console.log('✓ Backend connected successfully');
            showNotification('Backend connected', 'success');
        }
    } catch (error) {
        console.error('✗ Backend connection failed:', error);
        showNotification('Backend offline - using demo mode', 'info');
    }
}

// Test connection when page loads
window.addEventListener('load', testBackendConnection);

console.log('SecureCommute AI Frontend Integration Loaded');
console.log('Backend URL:', API_BASE_URL);
