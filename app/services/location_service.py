from app.repositories.location_repo import LocationRepository
from app.models.domain import Location
from app.extensions import db


class LocationService:
    @staticmethod
    def list_locations():
        return LocationRepository.get_all()

    @staticmethod
    def get_location(location_id):
        location = LocationRepository.get_by_id(location_id)
        if not location:
            raise ValueError("Location not found")
        return location

    @staticmethod
    def create_location(data):
        location = Location(
            library_name=data.get('library_name'),
            floor=data.get('floor'),
            section=data.get('section'),
            aisle=data.get('aisle'),
            shelf=data.get('shelf'),
            position=data.get('position'),
        )
        LocationRepository.create(location)
        db.session.commit()
        return location

    @staticmethod
    def update_location(location_id, data):
        location = LocationRepository.get_by_id(location_id)
        if not location:
            raise ValueError("Location not found")
        location.library_name = data.get('library_name', location.library_name)
        location.floor = data.get('floor', location.floor)
        location.section = data.get('section', location.section)
        location.aisle = data.get('aisle', location.aisle)
        location.shelf = data.get('shelf', location.shelf)
        location.position = data.get('position', location.position)
        db.session.commit()
        return location

    @staticmethod
    def delete_location(location_id):
        location = LocationRepository.get_by_id(location_id)
        if not location:
            raise ValueError("Location not found")
        LocationRepository.delete(location)
        db.session.commit()
