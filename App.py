import os
from flask import Flask, render_template, request, redirect, url_for, session
import joblib
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Define absolute paths to your model files
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
rf_model_path = os.path.join(BASE_DIR, 'random_forest_model.joblib')
gb_model_path = os.path.join(BASE_DIR, 'gradient_boosting_model.joblib')

# Load models safely
try:
    rf_model = joblib.load(rf_model_path)
    print("✅ Random Forest model loaded.")
except Exception as e:
    print("❌ Failed to load Random Forest model:", e)
    rf_model = None

try:
    gb_model = joblib.load(gb_model_path)
    print("✅ Gradient Boosting model loaded.")
except Exception as e:
    print("❌ Failed to load Gradient Boosting model:", e)
    gb_model = None

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == 'Laazim' and password == '7815':
            session['user'] = username
            return redirect(url_for('predict_form'))
        else:
            return render_template('login.html', error='Invalid credentials')
    return render_template('login.html')

@app.route('/predict_form')
def predict_form():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if 'user' not in session:
        return redirect(url_for('login'))

    try:
        # Get form data (date expected as 'DD/MM/YYYY', e.g. '29/7/2025')
        tempmax = float(request.form['tempmax'])
        tempmin = float(request.form['tempmin'])
        humidity = float(request.form['humidity'])
        precip = float(request.form['precip'])
        windgust = float(request.form['windgust'])
        windspeed = float(request.form['windspeed'])
        cloudcover = float(request.form['cloudcover'])
        date_str = request.form['date']

        # Parse date with day/month/year format
        date_obj = datetime.strptime(date_str, '%d/%m/%Y')
        year = date_obj.year
        month = date_obj.month
        day = date_obj.day
        dayofweek = date_obj.weekday()

        # Assemble features in order your model expects
        features = [[
            tempmax, tempmin, humidity, precip,
            windgust, windspeed, cloudcover,
            year, month, day, dayofweek
        ]]

        # Predict
        rf_result = rf_model.predict(features)[0] if rf_model else None
        gb_result = gb_model.predict(features)[0] if gb_model else None

        return render_template(
            'index.html',
            rf_result=f'{rf_result:.2f}' if rf_result is not None else 'Error',
            gb_result=f'{gb_result:.2f}' if gb_result is not None else 'Error',
            tempmax=tempmax,
            tempmin=tempmin,
            humidity=humidity,
            precip=precip,
            windgust=windgust,
            windspeed=windspeed,
            cloudcover=cloudcover,
            date=date_str
        )

    except Exception as e:
        print("❌ Error:", e)
        return render_template('index.html', error=str(e))

if __name__ == '__main__':
    print("✅ Flask app is starting...")
    app.run(debug=True)
