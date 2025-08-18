
from flask import Blueprint

bp = Blueprint('web', __name__)

from app.web import auth
from app.web import supervisor
from app.web import front_office
from app.web import maintenance