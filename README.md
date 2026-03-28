# Prediction of Machine Failure in Industrial Systems

This project is a complete end-to-end web application integrating mathematics algorithms (Moments, Covariance, Markov Chains, Cross-Correlation, Transfer Function) for machine failure analysis.

## 🛠️ Step 1: Environment Setup

1. Open your terminal or command prompt.
2. Navigate to the project directory:
   ```cmd
   cd "D:\Desktop\monish maths\Prediction_Machine_Failure"
   ```
3. (Optional but recommended) Create a virtual environment to keep dependencies clean:
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   ```
4. Install all the required Python libraries using the generated `requirements.txt`:
   ```cmd
   pip install -r requirements.txt
   ```

## 🚀 Step 2: Start the Server

1. Run the Flask application using Python:
   ```cmd
   python app.py
   ```
2. You will see output similar to this:
   ```
   * Serving Flask app 'app'
   * Debug mode: on
   * Running on http://127.0.0.1:5000
   ```
3. Open your web browser and go to **[http://127.0.0.1:5000](http://127.0.0.1:5000)** to view the dashboard.

## 📊 Step 3: How to Use Each Module

Once you open the web application, you'll see a beautiful glass-themed dashboard. Use the sidebar on the left to navigate through the mathematical modules.

### 1. Final Prediction System (Dashboard)
- **Action**: Click `Run Complete Diagnostics`.
- **Function**: Consolidates simple aggregated metrics to determine overall risk level.
- **Output**: Returns a `Safe`, `Moderate Risk`, or `High Failure Risk` status with corresponding maintenance recommendations.

### 2. Moments Analysis
- **Action**: Click `Analyze Dataset`.
- **Function**: Reads the `failure_times.csv` dataset to perform statistical computing (Mean, Variance, Skewness, Kurtosis).
- **Output**: Numerical values and an auto-generated Matplotlib histogram to view machine stability distributions. High variance dynamically triggers a warning UI state.

### 3. Covariance Analysis
- **Action**: Click `Compute Covariance Matrix`.
- **Function**: Correlates different sensors (temperature, pressure, vibration) from `sensor_data.csv`. 
- **Output**: Displays a visual heatmap that helps engineers identify if sensor values trend positively together.

### 4. Markov Chain Model
- **Action**: Enter total prediction steps `N` and click `Simulate State Transitions`.
- **Function**: Uses defined finite state transition probabilities.
- **Output**: Interactive **Chart.js** Line graph simulating the transition of states (Healthy to Failure probability) over time steps.

### 5. Cross-Correlation Analysis
- **Action**: Click `Analyze Signal Delay`.
- **Function**: Reads `signal_data.csv` to compute correlation lags using SciPy, simulating delays in machine fault propagation.
- **Output**: Graph rendering lag vs correlation, highlighting the precise maximum lag point.

### 6. Transfer Function Analysis
- **Action**: Input comma-separated numerator/denominator coefficients and click `Check Stability`.
- **Function**: Computes system roots (Poles and Zeros) using the Python Control Systems library.
- **Output**: Prints out the exact complex root values, checks if the system is stable natively (Poles < 0 real part), and provides a system step-response plot.

Enjoy your interactive and highly mathematical Industrial System Predictor!
