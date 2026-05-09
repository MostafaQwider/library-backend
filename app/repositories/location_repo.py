from app.models.domain import Location
from app.extensions import db


class LocationRepository:
    @staticmethod
    def get_all():
        return Location.query.all()

    @staticmethod
    def get_by_id(location_id):
        return Location.query.get(location_id)

    @staticmethod
    def create(location):
        db.session.add(location)
        db.session.flush()
        return location

    @staticmethod
    def delete(location):
        db.session.delete(location)
