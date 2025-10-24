# -*- coding: utf-8 -*-
# -------------------------------------------------------------------------
# This is a sample controller
# this file is released under public domain and you can use without limitations
# -------------------------------------------------------------------------
import qrcode ,base64, re
import io
from gluon.contenttype import contenttype

# ---- example index page ----

def select_seat():
    bus_id = request.vars.get('bus_id')
    if not bus_id:
        redirect(URL('index'))

    try:
        bus_id = int(bus_id)
    except:
        redirect(URL('index'))

    bus = db.bus(bus_id)
    if not bus:
        return "Bus not found"

    # ------------------------
    # Ensure 20 seats exist for this bus
    existing_seats = db(db.seat.bus_id == bus_id).count()
    if existing_seats < 20:
        for i in range(1, 21):
            if not db((db.seat.bus_id == bus_id) & (db.seat.seat_number == i)).select().first():
                db.seat.insert(bus_id=bus_id, seat_number=i, is_booked=False)
    # ------------------------

    # Fetch all seats
    seats = db(db.seat.bus_id == bus_id).select(orderby=db.seat.seat_number)

    if 'seats' in request.post_vars:
        selected_seats = [int(s) for s in request.post_vars.getlist('seats')]
        if not selected_seats:
            response.flash = "Please select at least one seat!"
        else:
            session.selected_seats = selected_seats
            session.bus_id = bus_id
            redirect(URL('confirm_booking'))

    return dict(bus=bus, seats=seats)



def confirm_booking():
    bus_id = session.get('bus_id')
    selected_seats = session.get('selected_seats', [])

    if not bus_id or not selected_seats:
        redirect(URL('index'))

    bus = db.bus(bus_id)
    if not bus:
        return "Bus not found"

    # Calculate total price
    try:
        total_price = int(bus.price) * len(selected_seats)
    except:
        total_price = 0

    # Convert seat IDs to seat numbers
    seat_numbers = [str(db.seat(s).seat_number) for s in selected_seats if db.seat(s)]
    seat_list = ", ".join(seat_numbers)

    # Return data to view
    return dict(bus=bus, selected_seats=seat_list, total_price=total_price)


def payment():
    bus_id = session.get('bus_id')
    selected_seats = session.get('selected_seats', [])

    if not bus_id or not selected_seats:
        redirect(URL('index'))

    bus = db.bus(bus_id)
    if not bus:
        return "Bus not found"

    # Clean price: remove any non-digit characters
    import re
    price_str = re.sub(r'\D', '', str(bus.price))  # keeps only digits
    total_price = int(price_str) * len(selected_seats)

    # Convert seat IDs to seat numbers (as strings)
    seat_numbers = [str(db.seat(s).seat_number) for s in selected_seats if db.seat(s)]
    seat_list = ", ".join(seat_numbers)

    # Generate QR Code
    qr_data = f"Bus {bus.bus_number} | Route: {bus.rsource} → {bus.destination} | Seats: {seat_list} | Total: ₹{total_price} | User: {auth.user.email if auth.user else 'Guest'}"
    import qrcode, io, base64
    qr = qrcode.make(qr_data)
    stream = io.BytesIO()
    qr.save(stream, format="PNG")
    qr_image = stream.getvalue()

    qr_base64 = base64.b64encode(qr_image).decode('utf-8')

    return dict(bus=bus, selected_seats=seat_list, total_price=total_price, qr_base64=qr_base64)

def add_bus():
    grid = SQLFORM.grid(db.bus , create =True, deletable=True, editable=True ,user_signature=True)
    return dict(grid=grid)


@auth.requires_login()
def index():
    form = FORM(
    SELECT('Ghansoli', 'Vashi', 'Kharghar', 'Panvel', _name='source'),
    SELECT('Ghansoli', 'Vashi', 'Kharghar', 'Panvel', _name='destination'),

    INPUT(_type='submit')
    )

    buses = []
    if form.process().accepted:
        source = form.vars.source
        destination = form.vars.destination

        buses = db((db.bus.rsource == source ) & (db.bus.destination == destination)).select()

        for bus in buses:
            now = datetime.now()
            # Calculate time left in minutes
            minutes_left = int((bus.departure_time - now).total_seconds() / 60)
            if minutes_left < 0:
                minutes_left = 0  # Already departed
            bus.arrival_minutes = minutes_left

    return dict(form=form, buses=buses)


# ---- API (example) -----
@auth.requires_login()
def api_get_user_email():
    if not request.env.request_method == 'GET': raise HTTP(403)
    return response.json({'status':'success', 'email':auth.user.email})

# ---- Smart Grid (example) -----
#@auth.requires_membership('admin') # can only be accessed by members of admin groupd
#def grid():
#    response.view = 'generic.html' # use a generic view
#    tablename = request.args(0)
#    if not tablename in db.tables: raise HTTP(403)
#    grid = SQLFORM.smartgrid(db[tablename], args=[tablename], deletable=False, editable=False)
#    return dict(grid=grid)

# ---- Embedded wiki (example) ----
def wiki():
    auth.wikimenu() # add the wiki to the menu
    return auth.wiki()

# ---- Action for login/register/etc (required for auth) -----
def user():
    """
    exposes:
    http://..../[app]/default/user/login
    http://..../[app]/default/user/logout
    http://..../[app]/default/user/register
    http://..../[app]/default/user/profile
    http://..../[app]/default/user/retrieve_password
    http://..../[app]/default/user/change_password
    http://..../[app]/default/user/bulk_register
    use @auth.requires_login()
        @auth.requires_membership('group name')
        @auth.requires_permission('read','table name',record_id)
    to decorate functions that need access control
    also notice there is http://..../[app]/appadmin/manage/auth to allow administrator to manage users
    """
    return dict(form=auth())

# ---- action to server uploaded static content (required) ---
@cache.action()
def download():
    """
    allows downloading of uploaded files
    http://..../[app]/default/download/[filename]
    """
    return response.download(request, db)
