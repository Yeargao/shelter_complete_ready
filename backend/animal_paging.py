"""Read-only catalog paging. Select ids before reading any photo payloads."""
from datetime import date
from PIL import Image

PAGE_MAX=24
SORTS=('', 'stay', 'intake', 'health')
FIELDS=('id','name','species','breed','age_months','health_status','vaccinated',
        'sterilized','dewormed','intake_date','stay_days','photo_url')
HEALTH_ORDER="CASE health_status WHEN 'serious' THEN 0 WHEN 'injured' THEN 1 WHEN 'sick' THEN 2 WHEN 'needs_review' THEN 3 WHEN 'unknown' THEN 4 WHEN 'healthy' THEN 5 ELSE -1 END"


def catalog_page(db, *, q='', species='', health='', stay=0, sort='', offset=0,
                 limit=12, allowed_ids=None, today=None, render):
    """Apply all filters and stable ordering before reading a bounded page.

    The caller owns authentication, the optional task rule, and the read snapshot.
    Only one full row (including any embedded image) is loaded at a time.
    """
    if not 1<=limit<=PAGE_MAX or offset<0 or stay<0 or sort not in SORTS:
        raise ValueError('Invalid catalog pagination')
    today=(today or date.today()).isoformat()
    stay_expr='MAX(0, CAST(julianday(?) - julianday(intake_date) AS INTEGER))'
    where="is_active=1 AND (name LIKE ? OR CAST(id AS TEXT) LIKE ? OR description LIKE ?) AND (?='' OR species=?) AND (?='' OR health_status=?)"
    args=['%'+q+'%']*3+[species,species,health,health]
    if stay:
        where+=' AND '+stay_expr+'>=?';args.extend((today,stay))
    order={'':'id','stay':stay_expr+' DESC, id','intake':'intake_date DESC, id','health':HEALTH_ORDER+', id'}[sort]
    order_args=[today] if sort=='stay' else []
    if allowed_ids is None:
        total=db.execute('SELECT COUNT(*) FROM animals WHERE '+where,args).fetchone()[0]
        offset=offset if offset<total else (((total-1)//limit)*limit if total else 0)
        ids=[r[0] for r in db.execute('SELECT id FROM animals WHERE '+where+' ORDER BY '+order+' LIMIT ? OFFSET ?',args+order_args+[limit,offset])]
    else:
        # Task rules are evaluated against photo-free metadata in the caller.
        # Keep IDs only, not complete animal rows or Base64 strings.
        ids=[r[0] for r in db.execute('SELECT id FROM animals WHERE '+where+' ORDER BY '+order,args+order_args) if r[0] in allowed_ids]
        total=len(ids)
        offset=offset if offset<total else (((total-1)//limit)*limit if total else 0)
        ids=ids[offset:offset+limit]
    items=[]
    for aid in ids:
        r=db.execute('SELECT * FROM animals WHERE id=? AND is_active=1',(aid,)).fetchone()
        if r is None:raise RuntimeError('Catalog changed during page read')
        items.append(render(r))
    return {'items':items,'total':total,'offset':offset,'limit':limit}


def display_item(row, decode, preview):
    """Do not send the original embedded image to the list.

    Keep existing URL-based photos (no backend fetch). Invalid or unsupported
    legacy embedded images remain available in detail; report unavailable rather
    than forwarding an unbounded original or fabricating a preview.
    """
    item={k:row.get(k) for k in FIELDS}
    photo=item['photo_url']
    item['photo_preview_unavailable']=False
    if photo and photo.lower().startswith('data:'):
        try:item['photo_url']=preview(decode(photo))
        except (ValueError,OSError,Image.DecompressionBombError):
            item['photo_url']=None
            item['photo_preview_unavailable']=True
    return item
