# Service rules: SQL only on this service's own tables; parameterized SQL only (cursor.execute(sql, params)); conn.commit() after every INSERT/UPDATE; JSON everywhere; money rounded to 2 decimals; service calls use timeout=3 and return 503 if down.
"""Billing service skeleton."""
from flask import Flask, jsonify
from common import ApiError, get_db, money, register_common
import config

app = Flask(__name__)
register_common(app)
@app.route("/api/billing/plans/<string:plan_code>", methods=["GET"])
def get_plan(plan_code):
    """Return one insurance plan by its code."""
    connection = get_db()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT plan_code, plan_name, coverage_percent, max_coverage "
            "FROM insurance_plans WHERE plan_code = %s",
            (plan_code,),
        )
        plan = cursor.fetchone()
        if plan is None:
            raise ApiError(404, "NOT_FOUND", f"Insurance plan {plan_code} was not found")

        return jsonify(
            plan_code=plan["plan_code"],
            plan_name=plan["plan_name"],
            coverage_percent=money(plan["coverage_percent"]),
            max_coverage=money(plan["max_coverage"]),
        ), 200
    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__": app.run(host="0.0.0.0", port=config.PORT)
