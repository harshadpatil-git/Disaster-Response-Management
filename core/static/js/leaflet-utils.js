// Priority-based colors
const PRIORITY_COLORS = {
    'high': '#dc3545',    // Red
    'medium': '#ffc107',  // Orange/Yellow
    'low': '#198754'      // Green
};

// Initialize Leaflet map centered on default coordinates (Mumbai)
function initMap(containerId, options = {}) {
    const lat = options.lat || 19.0760;
    const lng = options.lng || 72.8777;
    const zoom = options.zoom || 11;
    
    const map = L.map(containerId).setView([lat, lng], zoom);
    
    // Add OpenStreetMap tiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        maxZoom: 19
    }).addTo(map);
    
    return map;
}

// Create a colored circle marker representing priority
function createPriorityMarker(map, lat, lng, priorityLevel, popupHtml) {
    const color = PRIORITY_COLORS[priorityLevel] || '#6c757d';
    
    const marker = L.circleMarker([lat, lng], {
        radius: 12,
        fillColor: color,
        color: '#ffffff',
        weight: 2,
        opacity: 1,
        fillOpacity: 0.8
    }).addTo(map);
    
    if (popupHtml) {
        marker.bindPopup(popupHtml);
    }
    
    return marker;
}

// Enable clicking on map to pick coordinates and populate fields
function enableLocationPicker(map, latInputId, lngInputId, addressInputId = null, existingMarker = null) {
    let pickerMarker = existingMarker;
    
    const latInput = document.getElementById(latInputId);
    const lngInput = document.getElementById(lngInputId);
    const addressInput = addressInputId ? document.getElementById(addressInputId) : null;
    
    function updateMarker(lat, lng) {
        if (pickerMarker) {
            pickerMarker.setLatLng([lat, lng]);
        } else {
            pickerMarker = L.marker([lat, lng], { draggable: true }).addTo(map);
            pickerMarker.on('dragend', function(event) {
                const position = pickerMarker.getLatLng();
                updateInputs(position.lat, position.lng);
            });
        }
        map.panTo([lat, lng]);
    }
    
    function updateInputs(lat, lng) {
        if (latInput) latInput.value = lat.toFixed(6);
        if (lngInput) lngInput.value = lng.toFixed(6);
        
        // Reverse geocoding (optional, using Nominatim free endpoint)
        if (addressInput) {
            fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lng}`)
                .then(res => res.json())
                .then(data => {
                    if (data && data.display_name) {
                        addressInput.value = data.display_name;
                    }
                })
                .catch(err => console.error("Reverse geocoding error:", err));
        }
    }
    
    // Set initial position if inputs have values
    if (latInput && latInput.value && lngInput && lngInput.value) {
        const initLat = parseFloat(latInput.value);
        const initLng = parseFloat(lngInput.value);
        if (!isNaN(initLat) && !isNaN(initLng)) {
            updateMarker(initLat, initLng);
        }
    }
    
    map.on('click', function(e) {
        updateMarker(e.latlng.lat, e.latlng.lng);
        updateInputs(e.latlng.lat, e.latlng.lng);
    });
    
    return function setLocation(lat, lng) {
        updateMarker(lat, lng);
        updateInputs(lat, lng);
    };
}

// Adjust map bounds to cover all markers
function fitMapToMarkers(map, markersList) {
    if (!markersList || markersList.length === 0) return;
    const group = new L.featureGroup(markersList);
    map.fitBounds(group.getBounds().pad(0.1));
}
