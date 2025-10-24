# -*- coding: utf-8 -*-
# -------------------------------------------------------------------------
# This is a sample controller
# this file is released under public domain and you can use without limitations
# -------------------------------------------------------------------------

# ---- example index page ----
#hksdvfbckljbdsvCSbvkjcsbv;bv;bjvkfhs;bvnk
#SDVBJgaclBG VNDJLGKKKKKKKKKBVHN FLJS CNVJKLF CNSVKJS
def index():
    #response.flash = T("Hello World")
    return dict(message=T('Welcome to web2py!'))

def add_animal():
    grid = SQLFORM.grid(db.zoo , create=True , deletable=True , editable=True , user_signature = False )
    return dict(grid=grid)


@auth.requires_login()
def information():
    form = FORM(
        SELECT('India' , 'USA' , 'China' , 'Japan' , _name='country'),

        INPUT(_type = 'submit')
    )

    places = []
    if form.process().accepted:
        place = form.vars.country

        places = db((db.zoo.animal_country == place)).select()

    return dict(form = form ,places=places)

def zoo_home():
    form = FORM(
        LABEL("NUMBER OF ADULTS"),
        INPUT(_name='Adults',_type ='number' , requires=IS_NOT_EMPTY()),
        LABEL("NUMBER OF CHILDREN"),
        INPUT(_name='Child', _type = 'number' ,  requires=IS_NOT_EMPTY()),
        INPUT(_type="submit"),
    )
    adult_num = 0
    child_num = 0
    if (form.process().accepted):
        adult_num = (form.vars.Adults)
        child_num = (form.vars.Child)
        db.booking.insert(adult_num=adult_num, child_num=child_num)

    print(adult_num)
    print(child_num)
    
    #form1= FORM(
    #        INPUT(type="checkbox" , id="10-12" ,  _name="ten" ),
    #        LABEL("10 am to 12 pm"),
    #        INPUT(type="checkbox" , id="12-2" ,  _name="tew" , _value="yes"),
    #        LABEL("12 am to 2 pm"),
    #        INPUT(type="checkbox" , id="2-4" ,  _name="tow" , _value="yes"),
    #        LABEL("2 am to 4 pm"),
    #        INPUT(type="checkbox" , id="4-6" ,  _name="four" , _value="yes"),
    #        LABEL("4 am to 6 pm"),

    #)

    #if form1.process().accepted:
     #   print(form1.process().accepted)
     #   a = form.vars.ten
        #print(a)
    # total_num = (int(adult_num[0])*100)+(int(child_num[0])*50)
    return dict(form=form, child_num=child_num, adult_num=adult_num )

def payment():
    # Always access table through db()
    record = db(db.booking).select().last()
    print(record)
    if not record:
        return dict(message="No records found")

    adult_no = record.adult_num
    child_no = record.child_num
    total_price = (adult_no * 100) + (child_no * 50)

    form = FORM(
        LABEL('Enter your First name : '),
        INPUT(_name='first_name',_type='text' , requires=IS_NOT_EMPTY()),
        LABEL('Enter your Last name : '),
        INPUT(_name='last_name', requires=IS_NOT_EMPTY()),
        LABEL('Enter your email : '),
        INPUT(_name='email', _type = 'email' ,  requires=IS_NOT_EMPTY()),
        LABEL('Enter your card number : '),
        INPUT(_name='card_number', _type = 'number',  requires=IS_NOT_EMPTY()),
        INPUT(_type="submit"),
    )
    

    #card_number=0
    if form.process().accepted:
        card_number = form.vars.card_number
        print(card_number)
        print(len(card_number))
        if len(card_number)==16:
            print("inside the loop")
            response.flash = f"Payment successful! Total: Rs{total_price}"
            redirect(URL('thank_you'))
        else :
            response.flash = f"invalid card number"
    

    return dict(form=form, total_price=total_price)

def thank_you():

    record = db(db.booking).select().last()
    print(record)
    if not record:
        return dict(message="No records found")

    adult_no = record.adult_num
    child_no = record.child_num
    total_price = (adult_no * 100) + (child_no * 50)
    
    print("page load kyu nahi horaha hai")
    return dict(total_price = total_price)



# ---- API (example) -----
@auth.requires_login()
def api_get_user_email():
    if not request.env.request_method == 'GET': raise HTTP(403)
    return response.json({'status':'success', 'email':auth.user.email})

# ---- Smart Grid (example) -----
@auth.requires_membership('admin') # can only be accessed by members of admin groupd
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
