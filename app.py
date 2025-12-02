from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
from generator import create_certificate
import requests
import os

app = Flask(__name__)
CORS(app)

IPFS_UPLOAD_URL = "https://ipfs-mze2.onrender.com/upload"

@app.route("/")
def home():
    return {"message": "Certificate Generator API Running 🚀"}

@app.route("/generate-certificate", methods=["POST"])
def generate_certificate_api():
    try:
        data = request.json

        # Required fields
        required = [
            "name", "mother_name", "father_name", "dob",
            "registration", "trade", "sector", "training_from",
            "training_to", "percentage", "place", "issue_date",
            "qr_link"
        ]

        for field in required:
            if field not in data:
                return {"error": f"Missing field: {field}"}, 400

        # Step 1: Generate Certificate
        pdf_path = create_certificate(data)

        # -------------------------------
        # Step 2: Upload PDF to IPFS
        # -------------------------------
        with open(pdf_path, "rb") as f:
            files = {"file": (os.path.basename(pdf_path), f)}  # ✔ dynamic filename
            ipfs_res = requests.post(IPFS_UPLOAD_URL, files=files)

        if ipfs_res.status_code != 200:
            return {"error": "Failed to upload to IPFS", "details": ipfs_res.text}, 500

        ipfs_json = ipfs_res.json()
        cid = ipfs_json.get("cid")
        url = ipfs_json.get("url")

        # Step 3: Send response
        return jsonify({
            "message": "Certificate generated and uploaded successfully",
            "pdf_file": os.path.basename(pdf_path),
            "ipfs_cid": cid,
            "ipfs_url": url
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
