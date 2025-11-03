from flask import Flask, render_template, request
import pickle
import pandas as pd

app = Flask(__name__)

# Load your trained model
MODEL_PATH = r"C:\Users\seglu\OneDrive\Desktop\Genexa_warfirin\model.pkl"

# Correct path for Linux
# MODEL_PATH = "/home/ec2-user/Genexa_warfirin/model.pkl"

try:
    with open(MODEL_PATH, 'rb') as f:
        model = pickle.load(f)
        print(f" Model loaded successfully from {MODEL_PATH}")
except FileNotFoundError:
    raise FileNotFoundError(f" {MODEL_PATH} not found. Make sure the file exists and is named correctly.")

# Input columns
INPUT_COLUMNS = [
    'CYP2C9', 'VKORC1', 'CYP4F2', 'Age', 'Sex', 'Weight_kg', 'Height_cm',
    'Ethnicity', 'Hypertension', 'Diabetes', 'Chronic_Kidney_Disease',
    'Heart_Failure', 'Amiodarone', 'Antibiotics', 'Aspirin', 'Statins',
    'Alcohol_Intake', 'Smoking_Status', 'Diet_VitK_Intake'
]

NUMERIC_COLUMNS = ['Age', 'Weight_kg', 'Height_cm']
YES_NO_COLUMNS = [
    'Hypertension', 'Diabetes', 'Chronic_Kidney_Disease',
    'Heart_Failure', 'Amiodarone', 'Antibiotics', 'Aspirin', 'Statins'
]

DROPDOWN_OPTIONS = {
    'CYP2C9': ['*1/*1', '*1/*2', '*1/*3', '*2/*2', '*2/*3', '*3/*3'],
    'VKORC1': ['AA', 'AG', 'GG'],
    'CYP4F2': ['CC', 'CT', 'TT'],
    'Sex': ['Male', 'Female'],
    'Ethnicity': ['Caucasian', 'Asian', 'African', 'Hispanic', 'Other'],
    'Hypertension': ['Yes', 'No'],
    'Diabetes': ['Yes', 'No'],
    'Chronic_Kidney_Disease': ['Yes', 'No'],
    'Heart_Failure': ['Yes', 'No'],
    'Amiodarone': ['Yes', 'No'],
    'Antibiotics': ['Yes', 'No'],
    'Aspirin': ['Yes', 'No'],
    'Statins': ['Yes', 'No'],
    'Alcohol_Intake': ['None', 'Occasional', 'Moderate', 'High'],
    'Smoking_Status': ['Never', 'Former', 'Current'],
    'Diet_VitK_Intake': ['Low', 'Medium', 'High']
}

@app.route('/', methods=['GET', 'POST'])
def index():
    predicted_dose = None
    error_message = None

    if request.method == 'POST':
        try:
            data = {}
            for col in INPUT_COLUMNS:
                value = request.form.get(col)
                if col in NUMERIC_COLUMNS:
                    try:
                        data[col] = [float(value)]
                    except (ValueError, TypeError):
                        data[col] = [0.0]
                elif col in YES_NO_COLUMNS:
                    data[col] = [1 if value == 'Yes' else 0]
                else:
                    data[col] = [value if value else "Unknown"]

            df_input = pd.DataFrame(data)

            # Add missing columns expected by the model
            if hasattr(model, "feature_names_in_"):
                for col in model.feature_names_in_:
                    if col not in df_input.columns:
                        df_input[col] = 0

            # Predict and round to 2 decimals
            predicted_dose = model.predict(df_input)[0]
            predicted_dose = round(float(predicted_dose), 2)

        except Exception as e:
            error_message = f"Error: {e}"
            print(error_message)
            predicted_dose = None

    return render_template(
        'index.html',
        columns=INPUT_COLUMNS,
        dropdown_options=DROPDOWN_OPTIONS,
        company_name="Genexa Health",
        predicted_dose=predicted_dose,
        error_message=error_message
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)




