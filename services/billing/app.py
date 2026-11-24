# Service rules: SQL only on this service's own tables; parameterized SQL only (cursor.execute(sql, params)); conn.commit() after every INSERT/UPDATE; JSON everywhere; money rounded to 2 decimals; service calls use timeout=3 and return 503 if down.
"""Billing service skeleton."""
from flask import Flask
from common import ApiError, register_common
import config

app = Flask(__name__)
register_common(app)
@app.route("/api/billing/plans/<string:plan_code>", methods=["GET"])
def stub_0():
    """GET /api/billing/plans/<string:plan_code>; body: none; success 200; errors: 404 NOT_FOUND."""
    raise ApiError(501,"NOT_IMPLEMENTED","TODO")


if __name__ == "__main__": app.run(host="0.0.0.0", port=config.PORT)
