from datetime import datetime
from dao import session_tracker
from dao.i_rider_service import IRiderService
from dao.database_context import DatabaseContext
from dao.row_mappers import RIDER_SELECT, build_rider
from entity.rider import Rider
from util.db_connection import DBConnection
class RiderService(IRiderService):
    connection = None
    def __init__(self, context=None):
        if context is None:
            RiderService.connection = DBConnection.get_connection()
            context = DatabaseContext(RiderService.connection)
        self.context = context
    def track(self, rider):
        if rider.status == Rider.AVAILABLE:
            rider.available_since = session_tracker.idle_since.setdefault(rider.rider_id, datetime.now())
        else:
            session_tracker.idle_since.pop(rider.rider_id, None)
            rider.available_since = None
        return rider
    def get_rider_by_id(self, rider_id):
        row = self.context.fetch_one(RIDER_SELECT + " WHERE RiderID = ?", (rider_id,))
        return self.track(build_rider(row)) if row else None
    def get_all_riders(self):
        return [self.track(build_rider(r)) for r in self.context.fetch_all(RIDER_SELECT + " ORDER BY RiderID")]
    def add_rider(self, rider_data):
        r = Rider.from_dict(rider_data)
        sql = "INSERT INTO Rider (FirstName, LastName, VehicleType, Status) OUTPUT INSERTED.RiderID VALUES (?, ?, ?, ?)"
        new_id = self.context.run_in_transaction(lambda x: x.insert(sql, (r.first_name, r.last_name, r.vehicle_type, r.status)))
        r.rider_id = new_id
        self.track(r)
        return new_id
    def update_rider(self, rider_data):
        old = self.get_rider_by_id(rider_data["rider_id"])
        if old is None:
            return False
        r = Rider.from_dict({**old.to_dict(), **rider_data})
        sql = "UPDATE Rider SET FirstName = ?, LastName = ?, VehicleType = ?, Status = ? WHERE RiderID = ?"
        done = self.context.run_in_transaction(lambda x: x.execute(sql, (r.first_name, r.last_name, r.vehicle_type, r.status, r.rider_id))) > 0
        if done and r.status != old.status:
            session_tracker.idle_since.pop(r.rider_id, None)
            self.track(r)
        return done
    def delete_rider(self, rider_id):
        done = self.context.run_in_transaction(lambda x: x.execute("DELETE FROM Rider WHERE RiderID = ?", (rider_id,))) > 0
        session_tracker.idle_since.pop(rider_id, None)
        return done
    def get_available_riders(self):
        return [self.track(build_rider(r)) for r in self.context.fetch_all(RIDER_SELECT + " WHERE Status = 'Available' ORDER BY RiderID")]
    def update_status(self, rider_id, status):
        rider = self.get_rider_by_id(rider_id)
        if rider is None:
            return False
        old = rider.status
        rider.status = status
        done = self.context.run_in_transaction(lambda x: x.execute("UPDATE Rider SET Status = ? WHERE RiderID = ?", (rider.status, rider_id))) > 0
        if done and rider.status != old:
            session_tracker.idle_since.pop(rider_id, None)
            self.track(rider)
        return done
