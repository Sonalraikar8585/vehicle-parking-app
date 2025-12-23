# backend/routes/export.py

@app.route('/export_csv', methods=['POST'])
@jwt_required()
def export_csv():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    export_parking_csv.delay(user.email, user.id)
    return jsonify({"message": "Export started. You will receive an email shortly."})
