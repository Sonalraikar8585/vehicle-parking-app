# routes/test_routes.py
from flask import Blueprint, jsonify

test_bp = Blueprint('test_bp', __name__)

@test_bp.route('/test/monthly-report', methods=['GET'])
def trigger_monthly_report():
    from tasks.tasks import send_monthly_activity_reports  # 🧠 moved here to avoid circular import
    send_monthly_activity_reports.delay()
    return jsonify({"message": "📊 Monthly report task triggered!"})
