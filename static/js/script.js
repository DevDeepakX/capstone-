document.addEventListener("DOMContentLoaded", () => {
    const navLinks = document.querySelectorAll(".nav-links li");
    const sections = document.querySelectorAll(".module-section");

    // Navigation logic
    navLinks.forEach(link => {
        link.addEventListener("click", () => {
            const target = link.getAttribute("data-target");

            // Update active link
            navLinks.forEach(l => l.classList.remove("active"));
            link.classList.add("active");

            // Update active section
            sections.forEach(sec => sec.classList.add("hidden"));
            document.getElementById(target).classList.remove("hidden");
        });
    });
});

async function fetchMoments() {
    const res = await fetch('/api/moments');
    const data = await res.json();
    
    if (data.error) {
        alert(data.error);
        return;
    }

    document.getElementById("m_mean").textContent = data.mean;
    document.getElementById("m_var").textContent = data.variance;
    document.getElementById("m_skew").textContent = data.skewness;
    document.getElementById("m_kurt").textContent = data.kurtosis;
    
    const interp = document.getElementById("m_interp");
    interp.textContent = data.interpretation;
    if(data.variance > 5) {
        interp.className = "alert danger";
    } else {
        interp.className = "alert success";
    }

    document.getElementById("m_histogram").src = `data:image/png;base64,${data.histogram}`;
    document.getElementById("momentsResults").classList.remove("hidden");
}

async function fetchCovariance() {
    const res = await fetch('/api/covariance');
    const data = await res.json();
    
    if (data.error) {
        alert(data.error);
        return;
    }

    document.getElementById("cov_heatmap").src = `data:image/png;base64,${data.heatmap}`;
    document.getElementById("cov_interp").textContent = data.interpretation;
    document.getElementById("covResults").classList.remove("hidden");
}

let markovChartInst = null;
async function fetchMarkov() {
    const steps = document.getElementById("markovSteps").value;
    
    const res = await fetch('/api/markov', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ steps: parseInt(steps) })
    });
    const data = await res.json();
    
    if (data.error) { return alert(data.error); }

    document.getElementById("m_final_prob").textContent = (data.final_failure_prob * 100).toFixed(2) + "%";
    
    const ctx = document.getElementById('markovChart').getContext('2d');
    if (markovChartInst) markovChartInst.destroy();
    
    const datasets = data.labels.map((label, idx) => {
        const colors = ['#10b981', '#f59e0b', '#f97316', '#ef4444'];
        return {
            label: label,
            data: data.history.map(h => h[idx]),
            borderColor: colors[idx],
            fill: false,
            tension: 0.1
        };
    });

    markovChartInst = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.steps,
            datasets: datasets
        },
        options: {
            responsive: true,
            plugins: {
                legend: { labels: { color: '#f8fafc' } },
                title: { display: true, text: 'State Probabilities Over Time', color: '#f8fafc' }
            },
            scales: {
                x: { ticks: { color: '#f8fafc' }, title: { display: true, text: 'Steps', color: '#f8fafc'} },
                y: { ticks: { color: '#f8fafc' }, title: { display: true, text: 'Probability', color: '#f8fafc'}, min: 0, max: 1 }
            }
        }
    });

    document.getElementById("markovResults").classList.remove("hidden");
}

async function fetchCrossCorr() {
    const res = await fetch('/api/cross_correlation');
    const data = await res.json();
    if (data.error) return alert(data.error);

    document.getElementById("corr_plot").src = `data:image/png;base64,${data.plot}`;
    document.getElementById("corr_interp").textContent = data.interpretation;
    document.getElementById("corrResults").classList.remove("hidden");
}

async function fetchTransferFunc() {
    const num = document.getElementById("tfNum").value.split(',').map(Number);
    const den = document.getElementById("tfDen").value.split(',').map(Number);

    const res = await fetch('/api/transfer_function', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ num, den })
    });
    const data = await res.json();
    if (data.error) return alert(data.error);

    document.getElementById("tf_poles").innerHTML = data.poles.map(p => `${p.real.toFixed(2)} + ${p.imag.toFixed(2)}j`).join('<br>');
    document.getElementById("tf_zeros").innerHTML = data.zeros.map(z => `${z.real.toFixed(2)} + ${z.imag.toFixed(2)}j`).join('<br>');
    
    const stableDiv = document.getElementById("tf_stable");
    if (data.stable) {
        stableDiv.className = "alert success";
        stableDiv.textContent = "System is STABLE (all poles in LHS).";
    } else {
        stableDiv.className = "alert danger";
        stableDiv.textContent = "System is UNSTABLE (poles in RHS).";
    }

    document.getElementById("tf_plot").src = `data:image/png;base64,${data.plot}`;
    document.getElementById("tfResults").classList.remove("hidden");
}

async function runPrediction() {
    const badge = document.getElementById("riskBadge");
    const text = document.getElementById("recommendationText");
    
    document.getElementById("predictionResult").classList.remove("hidden");
    badge.textContent = "Evaluating...";
    badge.className = "risk-badge";
    text.textContent = "Analyzing all system components...";

    const res = await fetch('/api/predict');
    const data = await res.json();

    setTimeout(() => {
        badge.textContent = data.risk_level;
        if (data.risk_level === "Safe") badge.className = "risk-badge risk-safe";
        else if (data.risk_level === "Moderate Risk") badge.className = "risk-badge risk-mod";
        else badge.className = "risk-badge risk-high";

        text.textContent = data.recommendation;
    }, 1000);
}
