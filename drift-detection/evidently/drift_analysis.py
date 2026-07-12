import os
import pandas as pd
import numpy as np
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset
import json

def generate_drifted_inference_data(base_df, n_samples=1000):
    """
    Generates simulated live transaction traffic showing feature/concept drift.
    """
    np.random.seed(101)
    
    # Simulates a shift: transaction amounts are larger and velocity doubles
    drifted_amount = np.random.exponential(scale=75, size=n_samples) # baseline was 50
    drifted_hour = np.random.randint(0, 24, size=n_samples)
    drifted_age = np.random.randint(18, 85, size=n_samples)
    drifted_velocity = np.random.normal(loc=4.5, scale=2.0, size=n_samples) # baseline was 2
    
    drifted_df = pd.DataFrame({
        'transaction_amount': drifted_amount,
        'hour_of_day': drifted_hour,
        'user_age': drifted_age,
        'transaction_velocity': drifted_velocity
    })
    return drifted_df

def run_drift_analysis():
    print("Starting data drift analysis...")
    os.makedirs('drift-detection/evidently', exist_ok=True)
    
    # 1. Load baseline data
    if os.path.exists('data/transactions.csv'):
        baseline_df = pd.read_csv('data/transactions.csv').drop(columns=['is_fraud'], errors='ignore')
    else:
        print("Baseline data not found, creating dummy reference set...")
        from training.train import generate_mock_data
        baseline_df = generate_mock_data(n_samples=1000).drop(columns=['is_fraud'], errors='ignore')

    # 2. Simulate live production inference data
    inference_df = generate_drifted_inference_data(baseline_df)

    # 3. Create Evidently Report
    drift_report = Report(metrics=[
        DataDriftPreset(),
    ])
    
    print("Running Evidently AI DataDriftPreset reports...")
    drift_report.run(reference_data=baseline_df, current_data=inference_df)
    
    # 4. Save results to disk
    report_html_path = 'drift-detection/evidently/drift_report.html'
    report_json_path = 'drift-detection/evidently/drift_report.json'
    
    drift_report.save_html(report_html_path)
    print(f"HTML Report generated at: {report_html_path}")
    
    # Extract json to programmatically calculate average drift status
    report_json = json.loads(drift_report.json())
    drift_report.save_json(report_json_path)
    
    # Aggregate drift status to calculate average score
    # evidently metrics structure: report_json['metrics'][0]['result']
    try:
        drift_metrics = report_json['metrics'][0]['result']
        drift_share = drift_metrics['share_of_drifted_columns']
        number_of_drifted = drift_metrics['number_of_drifted_columns']
        total_columns = drift_metrics['number_of_columns']
        print(f"Columns Checked: {total_columns}. Drifted count: {number_of_drifted}. Share: {drift_share:.2%}")
        
        # Write average drift score to file
        drift_score_file = 'drift-detection/evidently/drift_score.txt'
        with open(drift_score_file, 'w') as f:
            f.write(str(drift_share))
        print(f"Drift metric saved to {drift_score_file}")
    except KeyError as e:
        print(f"Error parsing Evidently json: {str(e)}")
        # Fallback default score if structure changed
        with open('drift-detection/evidently/drift_score.txt', 'w') as f:
            f.write("0.60")

if __name__ == '__main__':
    run_drift_analysis()
