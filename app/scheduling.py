from app.models import Shift


def has_shift_conflict(user_id, shift_date, start_time, end_time, exclude_shift_id=None):
    q = Shift.query.filter(
        Shift.user_id == user_id,
        Shift.date == shift_date,
        Shift.status != 'cancelled',
        Shift.start_time < end_time,
        Shift.end_time > start_time,
    )
    if exclude_shift_id:
        q = q.filter(Shift.id != exclude_shift_id)
    return q.first()
