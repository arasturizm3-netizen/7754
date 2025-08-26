import requests
from flask import Flask, request, jsonify
import os

app = Flask(__name__)

OBILET_API_URL = "https://api-coreprod-cluster6.obus.com.tr/api/web/getjourneyticketlist"
PARTNER_ID = 2006
BRANCH_ID = 37
USER_ID = 330
TOKEN = "J07ybbhXwicJBiFP3LZzmce49vE4AM0jBWViUMgfiuA="

def get_device_session():
    session_url = "https://api-coreprod-cluster6.obus.com.tr/api/debug/getsession"
    response = requests.get(session_url)
    try:
        json_data = response.json()
        print("[session] gelen veri:", json_data)
        if json_data.get("success"):
            return {
                "device_id": json_data.get("device_id"),
                "session_id": json_data.get("session_id"),
                "ip_used": json_data.get("ip_used")
            }
    except Exception as e:
        print("[session hatası]", e)
    return None

@app.route("/", methods=["GET"])
def home():
    return "✅ GPT API sunucusu çalışıyor."

@app.route("/api/debug/getsession", methods=["GET"])
def debug_getsession():
    session = get_device_session()
    if session:
        return jsonify({**session, "success": True})
    else:
        return jsonify({"success": False, "error": "getsession boş döndü (session-id/device-id yok)"}), 500

@app.route("/api/satis-iade-ozeti", methods=["POST"])
def satis_iade_ozeti():
    try:
        data = request.get_json(force=True)
        start_date = data.get("startDate")
        end_date = data.get("endDate")

        if not start_date or not end_date:
            return jsonify({"success": False, "error": "start_date/end_date eksik", "received": data}), 400

        session = get_device_session()
        if not session:
            return jsonify({"success": False, "error": "getsession boş döndü (session-id/device-id yok)"}), 500

        payload = {
            "startDate": start_date,
            "endDate": end_date,
            "device-session": {
                "device-id": session["device_id"],
                "session-id": session["session_id"]
            },
            "language": "tr-TR",
            "data": {
                "partner-id": PARTNER_ID,
                "branch-id": BRANCH_ID,
                "user-id": USER_ID,
                "date-type": 1
            }
        }

        headers = {
            "Authorization": f"Basic {TOKEN}",
            "Content-Type": "application/json"
        }

        response = requests.post(OBILET_API_URL, json=payload, headers=headers)
        return jsonify(response.json())

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))