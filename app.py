import os
import io
import base64
import numpy as np
import pandas as pd
from scipy.stats import skew, kurtosis, pearsonr
from scipy import signal as scipy_signal
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from flask import Flask, render_template, request, jsonify
import control as ct

app = Flask(__name__)
DATASET_DIR = os.path.join(os.path.dirname(os.path.abspath(__name__)), "dataset")

def load_csv(filename):
    filepath = os.path.join(DATASET_DIR, filename)
    if os.path.exists(filepath):
        return pd.read_csv(filepath)
    return None

def fig_to_base64(fig):
    img = io.BytesIO()
    fig.savefig(img, format='png', bbox_inches='tight')
    img.seek(0)
    return base64.b64encode(img.getvalue()).decode('utf-8')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/moments', methods=['GET', 'POST'])
def moments_analysis():
    data = load_csv("failure_times.csv")
    if data is None or 'failure_time' not in data.columns:
        return jsonify({"error": "Dataset missing or invalid."}), 400
    
    times = data['failure_time'].values
    mean_val = float(np.mean(times))
    var_val = float(np.var(times, ddof=1))
    skew_val = float(skew(times))
    kurt_val = float(kurtosis(times))
    
    fig, ax = plt.subplots(figsize=(5,3))
    ax.hist(times, bins='auto', color='royalblue', alpha=0.7, rwidth=0.85)
    ax.set_title("Failure Time Histogram")
    ax.set_xlabel("Time")
    ax.set_ylabel("Frequency")
    hist_b64 = fig_to_base64(fig)
    plt.close(fig)
    
    interp = "Unstable machine" if var_val > 5 else "Stable machine"
    
    return jsonify({
        "mean": round(mean_val, 4),
        "variance": round(var_val, 4),
        "skewness": round(skew_val, 4),
        "kurtosis": round(kurt_val, 4),
        "interpretation": interp,
        "histogram": hist_b64
    })

@app.route('/api/covariance', methods=['GET', 'POST'])
def covariance_analysis():
    data = load_csv("sensor_data.csv")
    if data is None:
        return jsonify({"error": "Dataset missing or invalid."}), 400
    
    cov_matrix = data.cov().values.tolist()
    labels = data.columns.tolist()
    
    fig, ax = plt.subplots(figsize=(5,4))
    cax = ax.matshow(data.cov(), cmap='coolwarm')
    fig.colorbar(cax)
    ax.set_xticks(range(len(labels)))
    ax.set_yticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=45)
    ax.set_yticklabels(labels)
    ax.set_title("Covariance Heatmap", pad=20)
    heatmap_b64 = fig_to_base64(fig)
    plt.close(fig)
    
    return jsonify({
        "matrix": np.round(cov_matrix, 4).tolist(),
        "labels": labels,
        "heatmap": heatmap_b64,
        "interpretation": "High positive covariance means sensors trend together."
    })

@app.route('/api/markov', methods=['POST'])
def markov_model():
    req = request.json
    steps = int(req.get('steps', 5))
    
    # Healthy, Warning, Critical, Failure
    P = np.array([
        [0.7, 0.2, 0.1, 0.0],
        [0.0, 0.5, 0.3, 0.2],
        [0.0, 0.0, 0.4, 0.6],
        [0.0, 0.0, 0.0, 1.0]
    ])
    
    initial_state = np.array([1, 0, 0, 0])
    history = [initial_state.tolist()]
    
    current_state = initial_state
    for _ in range(steps):
        current_state = np.dot(current_state, P)
        history.append(current_state.tolist())
        
    final_prob = current_state[3]
    
    return jsonify({
        "history": np.round(history, 4).tolist(),
        "final_failure_prob": round(float(final_prob), 4),
        "labels": ["Healthy", "Warning", "Critical", "Failure"],
        "steps": list(range(steps + 1))
    })

@app.route('/api/cross_correlation', methods=['GET', 'POST'])
def cross_correlation():
    data = load_csv("signal_data.csv")
    if data is None or 'signal1' not in data.columns or 'signal2' not in data.columns:
        return jsonify({"error": "Dataset missing or invalid."}), 400
        
    sig1 = data['signal1'].values
    sig2 = data['signal2'].values
    
    correlation = scipy_signal.correlate(sig1, sig2, mode='full')
    lags = scipy_signal.correlation_lags(len(sig1), len(sig2), mode='full')
    
    max_corr_idx = np.argmax(correlation)
    max_lag = int(lags[max_corr_idx])
    
    fig, ax = plt.subplots(figsize=(6,3))
    ax.plot(lags, correlation, marker='o', linestyle='-')
    ax.plot(max_lag, correlation[max_corr_idx], 'ro', label=f'Max Lag: {max_lag}')
    ax.set_title("Cross-Correlation Function")
    ax.set_xlabel("Lag")
    ax.set_ylabel("Correlation")
    ax.legend()
    plot_b64 = fig_to_base64(fig)
    plt.close(fig)
    
    return jsonify({
        "max_lag": max_lag,
        "plot": plot_b64,
        "interpretation": f"Fault delay indicated by lag of {max_lag} time units."
    })

@app.route('/api/transfer_function', methods=['POST'])
def transfer_function():
    req = request.json
    num = req.get('num', [1])
    den = req.get('den', [1, 2, 1])
    
    sys = ct.tf(num, den)
    poles = ct.poles(sys).tolist()
    zeros = ct.zeros(sys).tolist()
    
    is_stable = all(np.real(p) < 0 for p in poles)
    
    t, y = ct.step_response(sys)
    
    fig, ax = plt.subplots(figsize=(6,3))
    ax.plot(t, y)
    ax.set_title("Step Response")
    ax.set_xlabel("Time")
    ax.set_ylabel("Amplitude")
    ax.grid(True)
    plot_b64 = fig_to_base64(fig)
    plt.close(fig)
    
    return jsonify({
        "poles": [{"real": p.real, "imag": p.imag} for p in poles],
        "zeros": [{"real": z.real, "imag": z.imag} for z in zeros],
        "stable": bool(is_stable),
        "plot": plot_b64
    })

@app.route('/api/predict', methods=['GET'])
def predict():
    # A dummy combined prediction logic for the demo
    data = load_csv("sensor_data.csv")
    risk_level = "High Failure Risk"
    recommendation = "Maintenance Required Immediately!"
    if data is not None:
        if data['vibration'].mean() < 1.5:
            risk_level = "Safe"
            recommendation = "No action needed."
        elif data['vibration'].mean() < 2.0:
            risk_level = "Moderate Risk"
            recommendation = "Schedule inspection soon."
            
    return jsonify({
        "risk_level": risk_level,
        "recommendation": recommendation
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
