# Service rules: SQL only on this service's own tables; parameterized SQL only (cursor.execute(sql, params)); conn.commit() after every INSERT/UPDATE; JSON everywhere; money rounded to 2 decimals; service calls use timeout=3 and return 503 if down.
"""Doctor service skeleton."""
from flask import Flask
from common import ApiError, register_common
import config

app = Flask(__name__)
register_common(app)
@app.route("/api/doctors", methods=["GET"])
def stub_0():
    """GET /api/doctors; body: query specialty optional; success 200; errors: none."""
    raise ApiError(501,"NOT_IMPLEMENTED","TODO")

@app.route("/api/doctors/<int:id>", methods=["GET"])
def stub_195():
    """GET /api/doctors/<int:id>; body: none; success 200; errors: 404 NOT_FOUND."""
    raise ApiError(501,"NOT_IMPLEMENTED","TODO")

@app.route("/api/doctors/<int:id>/slots", methods=["GET"])
def stub_399():
    """GET /api/doctors/<int:id>/slots; body: query date optional; available sorted; success 200; errors: 404 NOT_FOUND."""
    raise ApiError(501,"NOT_IMPLEMENTED","TODO")

@app.route("/api/slots/<int:id>", methods=["GET"])
def stub_648():
    """GET /api/slots/<int:id>; body: none; success 200; errors: 404 NOT_FOUND."""
    raise ApiError(501,"NOT_IMPLEMENTED","TODO")

@app.route("/api/slots/<int:id>/reserve", methods=["PUT"])
def stub_848():
    """PUT /api/slots/<int:id>/reserve; body: none; success 200; errors: 404 NOT_FOUND; 409 SLOT_NOT_AVAILABLE."""
    raise ApiError(501,"NOT_IMPLEMENTED","TODO")

@app.route("/api/slots/<int:id>/release", methods=["PUT"])
def stub_1088():
    """PUT /api/slots/<int:id>/release; body: none; success 200; errors: 404 NOT_FOUND; 409 INVALID_STATUS."""
    raise ApiError(501,"NOT_IMPLEMENTED","TODO")


if __name__ == "__main__": app.run(host="0.0.0.0", port=config.PORT)
