from flask import Flask, request, jsonify, make_response
from flask_cors import CORS
import os
import tempfile
from analysis import process_credit_data

app = Flask(__name__)

# Standard CORS configuration
CORS(app, resources={r"/*": {"origins": "*"}})

@app.route('/upload', methods=['POST', 'OPTIONS'])
def upload_file():
    if request.method == 'OPTIONS':
        response = make_response()
        response.headers.add("Access-Control-Allow-Origin", "*")
        response.headers.add("Access-Control-Allow-Headers", "*")
        response.headers.add("Access-Control-Allow-Methods", "*")
        return response, 200

    print("🚀 Request received! Processing file...")
    
    if 'dataset' not in request.files:
        return jsonify({'status': 'error', 'message': 'No file part'}), 400
    
    file = request.files['dataset']
    if file.filename == '':
        return jsonify({'status': 'error', 'message': 'No selected file'}), 400

    try:
        # CRITICAL FIX: Save the file to the computer's Temp folder
        # This prevents VS Code Live Server from detecting a file change and refreshing the page
        temp_dir = tempfile.gettempdir()
        filepath = os.path.join(temp_dir, file.filename)
        
        file.save(filepath)
        print(f"📂 File saved stealthily to: {filepath}")
        
        # Call your analysis logic
        result = process_credit_data(filepath)
        
        print("✅ Analysis Successful!")
        return jsonify({'status': 'success', 'data': result})
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    print("--- SERVER STARTING ON PORT 5001 ---")
    app.run(host='0.0.0.0', port=5001, debug=True)