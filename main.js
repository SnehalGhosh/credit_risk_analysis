console.log("App Initialized. Listening for events...");

// Helper function to render the graphs received from Python
function renderGraph(graphData, altText) {
    if (!graphData) return `<div class="p-4 text-red-500 text-center">Graph failed to generate.</div>`;
    
    if (graphData.startsWith("ERR:")) {
        return `<div class="p-4 text-rose-700 font-mono text-sm border border-rose-200 rounded bg-rose-50 w-full">
                    <strong>Error:</strong> ${graphData.replace('ERR: ', '')}
                </div>`;
    }
    
    const cleanData = graphData.trim();
    return `<img src="data:image/png;base64,${cleanData}" class="w-full max-w-sm rounded mx-auto shadow-sm border border-slate-200" alt="${altText}" />`;
}

// 1. GLOBAL EVENT LISTENER
document.addEventListener('click', async (e) => {
    
    // --- NAVIGATION LOGIC ---
    const navButton = e.target.closest('.nav-btn'); 
    if (navButton) {
        e.preventDefault(); 
        const pageName = navButton.getAttribute('data-page'); 
        if (pageName) {
            await loadPage(pageName);
        }
        return; 
    }

    // --- DASHBOARD / ANALYSIS LOGIC ---
    const btn = e.target.closest('#analyzeBtn');
    if (btn) {
        e.preventDefault(); 
        
        const fileInput = document.getElementById('datasetFile');
        const statusDiv = document.getElementById('uploadStatus');
        const resultsArea = document.getElementById('resultsArea');

        if (!fileInput || fileInput.files.length === 0) {
            statusDiv.innerHTML = '<span class="text-red-500 font-bold">❌ Please select a file first.</span>';
            return;
        }

        const file = fileInput.files[0];
        
        btn.disabled = true;
        btn.classList.add('opacity-50', 'cursor-not-allowed');
        statusDiv.innerHTML = '<span class="text-blue-600 font-bold animate-pulse">⚙️ Processing data and generating visualizations...</span>';
        resultsArea.innerHTML = '';

        const formData = new FormData();
        formData.append('dataset', file);

        try {
            const response = await fetch('http://127.0.0.1:5001/upload', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (result.status === 'success') {
                statusDiv.innerHTML = '<span class="text-green-600 font-bold">✅ Analysis Complete!</span>';
                const data = result.data;
                
                let rows = data.model_comparison.map(m => `
                    <tr class="border-b border-slate-100">
                        <td class="p-4 font-semibold text-slate-700">${m.model}</td>
                        <td class="p-4 text-center">${(m.accuracy * 100).toFixed(1)}%</td>
                        <td class="p-4 text-center">${(m.recall * 100).toFixed(1)}%</td>
                        <td class="p-4 text-center text-blue-600 font-bold">${m.auc.toFixed(3)}</td>
                    </tr>
                `).join('');

                resultsArea.innerHTML = `
                    <div class="bg-slate-50 p-6 rounded-2xl border border-slate-200 mt-6 fade-in shadow-inner">
                        <div class="flex justify-between items-center mb-6 border-b border-slate-200 pb-4">
                            <h3 class="text-2xl font-bold text-slate-800">Pipeline Intelligence Report</h3>
                            <span class="bg-blue-100 px-4 py-1.5 rounded-full text-blue-800 font-bold text-sm shadow-sm">Target: "${data.target_identified}"</span>
                        </div>
                        
                        <div class="mb-10">
                            <table class="w-full text-left bg-white rounded-xl shadow-sm overflow-hidden border border-slate-200">
                                <thead class="bg-slate-100 text-slate-600 text-sm uppercase tracking-wider">
                                    <tr><th class="p-4 font-bold">Model Algorithm</th><th class="p-4 font-bold text-center">Accuracy</th><th class="p-4 font-bold text-center">Risk Recall</th><th class="p-4 font-bold text-center">ROC-AUC</th></tr>
                                </thead>
                                <tbody>${rows}</tbody>
                            </table>
                        </div>

                        <h3 class="text-xl font-bold text-slate-800 mb-6 border-b border-slate-200 pb-2">Model Explainability & Performance</h3>
                        
                        <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                            <div class="bg-white p-6 rounded-xl shadow-sm border border-slate-200 flex flex-col items-center">
                                ${renderGraph(data.graphs.confusion, "Confusion Matrix")}
                                <p class="text-sm text-slate-500 mt-4 text-center font-medium">Shows True Positives vs False Negatives.</p>
                            </div>

                            <div class="bg-white p-6 rounded-xl shadow-sm border border-slate-200 flex flex-col items-center">
                                ${renderGraph(data.graphs.roc, "ROC Curve")}
                                <p class="text-sm text-slate-500 mt-4 text-center font-medium">Measures ability to separate risk classes.</p>
                            </div>
                        </div>

                        <div class="bg-white p-6 rounded-xl shadow-sm border border-slate-200 flex flex-col items-center">
                            <h4 class="font-bold text-slate-800 mb-4 text-lg">SHAP Feature Importance Analysis</h4>
                            ${renderGraph(data.graphs.shap, "SHAP Explainability")}
                            <p class="text-sm text-slate-600 mt-4 text-center font-medium bg-slate-50 w-full py-3 rounded-lg">Variables that drove the XGBoost model's decisions the most.</p>
                        </div>
                    </div>
                `;
            } else {
                statusDiv.innerHTML = `<span class="text-red-600 font-bold">Backend Error: ${result.message}</span>`;
            }
        } catch (error) {
            console.error("Fetch error:", error);
            statusDiv.innerHTML = '<span class="text-red-600 font-bold">❌ Connection Error. Is Python running on Port 5001?</span>';
        } finally {
            btn.disabled = false;
            btn.classList.remove('opacity-50', 'cursor-not-allowed');
        }
    }
});

// 2. UI UPDATES
document.addEventListener('change', function(e) {
    if (e.target && e.target.id === 'datasetFile') {
        const file = e.target.files[0];
        if (file) {
            document.getElementById('fileNameDisplay').innerText = "✅ " + file.name;
            document.getElementById('uploadIcon').innerText = "📄";
        }
    }
});

// 3. ROUTING & CHART RENDERING LOGIC
async function loadComponent(elementId, filePath) {
    try {
        const response = await fetch(filePath);
        const html = await response.text();
        document.getElementById(elementId).innerHTML = html;
    } catch (e) { 
        console.error(`Error loading component from ${filePath}:`, e); 
    }
}

// Draw the illustrative charts for the Modeling page
function renderModelingCharts() {
    if (typeof Chart === 'undefined') return; // Exit if Chart.js isn't loaded yet

    // Destroy old charts to prevent overlapping hover glitches
    if(window.chart1) window.chart1.destroy();
    if(window.chart2) window.chart2.destroy();
    if(window.chart3) window.chart3.destroy();

    const ctx1 = document.getElementById('beforeSmoteChart');
    const ctx2 = document.getElementById('afterSmoteChart');
    const ctx3 = document.getElementById('aucChart');

    if (ctx1) {
        window.chart1 = new Chart(ctx1, {
            type: 'pie',
            data: {
                labels: ['Majority Class (Paid)', 'Minority Class (Default)'],
                datasets: [{ data: [80, 20], backgroundColor: ['#3b82f6', '#ef4444'] }]
            },
            options: { responsive: true, maintainAspectRatio: false }
        });
    }

    if (ctx2) {
        window.chart2 = new Chart(ctx2, {
            type: 'pie',
            data: {
                labels: ['Majority Class', 'Synthetic Minority (SMOTE)'],
                datasets: [{ data: [50, 50], backgroundColor: ['#3b82f6', '#10b981'] }]
            },
            options: { responsive: true, maintainAspectRatio: false }
        });
    }

    if (ctx3) {
        window.chart3 = new Chart(ctx3, {
            type: 'bar',
            data: {
                labels: ['Logistic Regression', 'Random Forest', 'XGBoost'],
                datasets: [{
                    label: 'Expected ROC-AUC Score',
                    data: [0.72, 0.85, 0.89],
                    backgroundColor: ['#94a3b8', '#64748b', '#3b82f6']
                }]
            },
            options: { responsive: true, maintainAspectRatio: false, scales: { y: { beginAtZero: true, max: 1 } } }
        });
    }
}

async function loadPage(pageName) {
    await loadComponent('main-content', `pages/${pageName}.html`);
    
    // If the user clicks the "modeling" page, wait 100ms for HTML to load, then draw the graphs!
    if (pageName === 'modeling') {
        setTimeout(renderModelingCharts, 100); 
    }
}

document.addEventListener('DOMContentLoaded', async () => {
    await loadComponent('navbar-container', 'components/navbar.html');
    await loadComponent('nav-buttons', 'components/buttons.html');
    loadPage('upload');
});