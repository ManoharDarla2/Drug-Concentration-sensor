// Simple Drug Concentration Analysis System - JavaScript

document.addEventListener('DOMContentLoaded', function() {
    setupFileUpload();
    setupCharts();
});

// File Upload Functionality
function setupFileUpload() {
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('file-input');
    
    if (!uploadArea || !fileInput) return;
    
    // Click to upload
    uploadArea.addEventListener('click', () => {
        fileInput.click();
    });
    
    // Drag and drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = '#007bff';
        uploadArea.style.backgroundColor = 'rgba(0, 123, 255, 0.05)';
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.style.borderColor = '#dee2e6';
        uploadArea.style.backgroundColor = '#f8f9fa';
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = '#dee2e6';
        uploadArea.style.backgroundColor = '#f8f9fa';
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            // Trigger HTMX form submission
            htmx.trigger(uploadArea.closest('form'), 'submit');
        }
    });
    
    // File selection feedback
    fileInput.addEventListener('change', (e) => {
        const fileName = e.target.files[0]?.name;
        if (fileName) {
            const uploadContent = uploadArea.querySelector('.upload-content p');
            if (uploadContent) {
                uploadContent.textContent = `Selected: ${fileName}`;
            }
        }
    });
}

// Chart Management
function setupCharts() {
    window.loadCharts = function() {
        fetch('/chart-data')
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    console.log('No chart data available');
                    return;
                }
                
                createCurrentChart(data.current_vs_time);
                createVoltageChart(data.voltage_vs_time);
                createConcentrationChart(data.concentration_vs_time);
            })
            .catch(error => {
                console.error('Error loading chart data:', error);
            });
    };
}

function createCurrentChart(data) {
    const trace = {
        x: data.x,
        y: data.y,
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Current',
        line: {
            color: '#dc3545',
            width: 2
        },
        marker: {
            size: 4,
            color: '#dc3545'
        }
    };
    
    const layout = {
        title: 'Current vs Time',
        xaxis: { title: 'Time (s)' },
        yaxis: { title: 'Current (mA)' },
        font: { family: 'Inter, sans-serif' },
        margin: { t: 50, r: 30, b: 60, l: 60 }
    };
    
    const config = {
        responsive: true,
        displayModeBar: false
    };
    
    Plotly.newPlot('current-plot', [trace], layout, config);
}

function createVoltageChart(data) {
    const trace = {
        x: data.x,
        y: data.y,
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Voltage',
        line: {
            color: '#007bff',
            width: 2
        },
        marker: {
            size: 4,
            color: '#007bff'
        }
    };
    
    const layout = {
        title: 'Voltage vs Time',
        xaxis: { title: 'Time (s)' },
        yaxis: { title: 'Voltage (V)' },
        font: { family: 'Inter, sans-serif' },
        margin: { t: 50, r: 30, b: 60, l: 60 }
    };
    
    const config = {
        responsive: true,
        displayModeBar: false
    };
    
    Plotly.newPlot('voltage-plot', [trace], layout, config);
}

function createConcentrationChart(data) {
    const trace = {
        x: data.x,
        y: data.y,
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Concentration',
        line: {
            color: '#28a745',
            width: 2
        },
        marker: {
            size: 4,
            color: '#28a745'
        }
    };
    
    const layout = {
        title: 'Concentration vs Time',
        xaxis: { title: 'Time (s)' },
        yaxis: { title: 'Concentration (M)' },
        font: { family: 'Inter, sans-serif' },
        margin: { t: 50, r: 30, b: 60, l: 60 }
    };
    
    const config = {
        responsive: true,
        displayModeBar: false
    };
    
    Plotly.newPlot('concentration-plot', [trace], layout, config);
}

// Export functionality
function downloadCSV() {
    window.location.href = '/export-csv';
}

// Error handling
window.addEventListener('error', function(e) {
    console.error('Application error:', e.error);
});

// Responsive chart handling
window.addEventListener('resize', function() {
    clearTimeout(this.resizeTimeout);
    this.resizeTimeout = setTimeout(function() {
        if (document.getElementById('current-plot')) {
            Plotly.Plots.resize('current-plot');
        }
        if (document.getElementById('voltage-plot')) {
            Plotly.Plots.resize('voltage-plot');
        }
        if (document.getElementById('concentration-plot')) {
            Plotly.Plots.resize('concentration-plot');
        }
    }, 250);
});
