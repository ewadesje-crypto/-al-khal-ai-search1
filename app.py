import os
import requests
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder=".")

TRUECALLER_API_URL = os.getenv("TRUECALLER_API_URL", "https://truecalleranshapi.vercel.app")
TRUECALLER_ENDPOINT = "/truecaller"
API_TIMEOUT = int(os.getenv("API_TIMEOUT_SECONDS", "20"))


@app.route("/")
def home():
    return send_from_directory(".", "index.html")


@app.route("/api/search", methods=["GET"])
def search_number():
    phone = (
        request.args.get("number")
        or request.args.get("q")
        or request.args.get("phone")
        or ""
    ).strip()

    if not phone:
        return jsonify({"error": "يرجى إدخال رقم الهاتف أولاً."}), 400

    url = f"{TRUECALLER_API_URL.rstrip('/')}{TRUECALLER_ENDPOINT}"
    params = {"number": phone, "q": phone, "phone": phone}

    try:
        resp = requests.get(url, params=params, timeout=API_TIMEOUT)
        if resp.status_code == 200:
            try:
                return jsonify(resp.json()), 200
            except ValueError:
                return jsonify({"result": resp.text}), 200
        return jsonify({"error": f"خطأ من الخادم (كود: {resp.status_code})"}), resp.status_code
    except requests.exceptions.Timeout:
        return jsonify({"error": "انتهت مهلة الاتصال بالخادم، حاول مجدداً."}), 504
    except Exception as e:
        return jsonify({"error": f"تعذر الاتصال بخدمة البحث: {str(e)}"}), 502


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
