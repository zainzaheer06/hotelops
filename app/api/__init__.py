from flask import Blueprint

bp = Blueprint('api', __name__)

from app.api import auth, guest, housekeeping, supervisor, front_office, maintenance, common, staff

