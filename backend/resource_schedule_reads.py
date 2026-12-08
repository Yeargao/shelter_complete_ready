"""Explicit photo-free read paths for non-display scheduling operations.

No schema, mutation, solver policy or revision change. The caller still owns
its transaction, role checks and catalog, and presentation retains its photos.
"""


def population_animals(db):
    # Exactly the fields used by legacy.build_tasks and population rules.
    return [dict(r) for r in db.execute(
        'SELECT id,name,health_status,intake_date,dewormed,sterilized FROM animals WHERE is_active=1')]


def overview_animals(db):
    # resource_totals uses only these nullable per-animal overrides and count.
    return [dict(r) for r in db.execute(
        'SELECT food_grams_per_day,routine_care_hours_per_day FROM animals WHERE is_active=1')]


def schedule_tasks(db, days, catalog, *, include_photo=True, staff_id=None):
    marks=','.join('?' for _ in catalog)
    photo='a.photo_url' if include_photo else 'NULL AS photo_url'
    sql=f"""SELECT t.*, a.name AS animal_name, a.is_active, a.species, a.breed,
                                  a.age_months, a.health_status, {photo}, a.intake_date
            FROM weekly_tasks t JOIN animals a ON a.id=t.animal_id
            WHERE t.label IN ({marks}) AND (t.day BETWEEN ? AND ? OR
                (t.day IS NULL AND t.earliest<=?))"""
    params=(*catalog,days[0],days[-1],days[-1])
    if staff_id is not None:
        sql+=' AND t.staff_id=?'
        params=(*params,staff_id)
    sql+=' ORDER BY t.priority,t.task_id'
    tasks=[dict(r) for r in db.execute(sql,params)]
    for task in tasks:
        if task['label']=='基礎驅蟲':
            task['priority']=3
    return sorted(tasks,key=lambda task:(task['priority'],task['task_id']))
