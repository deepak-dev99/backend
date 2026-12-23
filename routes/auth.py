from base import *
from models import User
from models import Customer
from common.email_service import send_email



router = APIRouter()




@router.post("/login", status_code=200)
def login_user(request: Request,credentials: User.LoginRequest):
    
    print("auth_login called",request,credentials)
    
    
    email = credentials.email
    m_passw = credentials.password
    
    sql_q = f"select * from users where email=%s AND password=%s;"
    data = request.app.state.db.get_data_as_json(sql_q,(email,m_passw))
    
    print(data)
    if(len(data) > 0):
        userInfo = data[0]
        del userInfo["password"]
        userInfo["userType"]="admin_team"
        
        userData = {
            "userInfo":userInfo,
            "token":caa.create_access_token(data=userInfo)
        }
        
        return JSONResponse(status_code=200, content={"status": True, "message":"Login Successfully","data": userData})
    else:
        return JSONResponse(status_code=401, content={"status": True, "message":"Not authorized","data": {}})




@router.post("/customer_login", status_code=200)
def customer_login(request: Request,credentials: User.LoginRequest):

    print("customer_login called",request,credentials)


    email = credentials.email
    m_passw = credentials.password

    sql_q = f"select id,uuid,name,email,phone,address,city,state,country,password,gst,pan,company_name,business_type,approval_status,description,documents,customer_image from customers where email=%s;"
    data = request.app.state.db.get_data_as_json(sql_q,(email,))

    print(data)



    if(not data or len(data) == 0 or not caa.verify_password(m_passw, data[0]['password'])):
        return JSONResponse(status_code=401, content={"status": True, "message":"Not authorized","data": {}})

    userInfo = data[0]

    approval_status = userInfo.get("approval_status") or "approved"

    if(approval_status == "pending"):
        return JSONResponse(status_code=401, content={"status": True, "message":"Your registration is still pending admin approval.","data": {}})

    if(approval_status == "rejected"):
        return JSONResponse(status_code=401, content={"status": True, "message":"Your registration request was rejected. Please contact support.","data": {}})

    del userInfo['password']
    userInfo["userType"]="customer"

    userData = {
        "userInfo":userInfo,
        "token":caa.create_access_token(data=userInfo)
    }

    return JSONResponse(status_code=200, content={"status": True, "message":"Login Successfully","data": userData})





@router.post("/customer_register", status_code=200)
def customer_register(request: Request, registration: Customer.CustomerRegistrationModel):

    print("customer_register called", registration)

    existing_sql = "select id from customers where email=%s OR phone=%s;"
    existing = request.app.state.db.get_data_as_json(
        existing_sql,
        (registration.email, registration.mobile)
    )

    if(existing and len(existing) > 0):
        return JSONResponse(status_code=400, content={"status": False, "message": "An account with this email or mobile number already exists.", "data": {}})

    # Stored as entered (matching how admin-created customers already work
    # in routes/customer.py) so admins can see a self-registered customer's
    # real password in the Customers list once approved.
    sql_q = """
        INSERT INTO customers (
            name, company_name, business_type, phone, email, address, gst, password, status, approval_status
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, FALSE, 'pending')
    """

    data = request.app.state.db.save_data(
        sql_q,
        (
            registration.name,
            registration.company_name,
            registration.business_type,
            registration.mobile,
            registration.email,
            registration.address,
            registration.gst_number,
            registration.password,
        )
    )

    if(data["success"]):

        send_email(
            registration.email,
            "Your MEBA Dealer Portal registration has been received",
            f"Dear {registration.name},\n\n"
            "Thank you for registering on the MEBA Dealer Portal.\n"
            "Your registration is now pending review by our admin team. "
            "You will receive another email once it has been approved.\n\n"
            "Thank you for choosing MEBA India."
        )

        return JSONResponse(status_code=200, content={"status": True, "message": "Registration submitted successfully. It is now pending admin approval.", "data": {"customer_id": data.get("new_id")}})

    return JSONResponse(status_code=400, content={"status": False, "message": "Something went wrong while submitting your registration.", "data": {}})


@router.post("/salesman_login", status_code=200)
def salesman_login(request: Request,credentials: User.LoginRequest):
    
    print("salesman_login called",request,credentials)
    
    
    email = credentials.email
    m_passw = credentials.password
    
    
    print(email,"email")
    
    sql_q = f"select id,uuid,name,email,code,phone,address,password,salesman_image from salesmen where email=%s;"
    data = request.app.state.db.get_data_as_json(sql_q,(email,))
    
    print(data)
    
    if(data and len(data) > 0 and data[0]['password'] == m_passw):
        userInfo = data[0]
        del userInfo['password']
        userInfo["userType"]="salesman"
        
        userData = {
            "userInfo":userInfo,
            "token":caa.create_access_token(data=userInfo)
        }
        
        return JSONResponse(status_code=200, content={"status": True, "message":"Login Successfully","data": userData})
    else:
        return JSONResponse(status_code=401, content={"status": True, "message":"Not authorized","data": {}})




    
    


@router.get("/users", status_code=200)
def users_list(request: Request):
    
    
    print(request.app)
    sql_q = f"select name,username,email,mobile_number from users where status = TRUE"
    sql_q = f"select name,username,email,mobile_number from users where status = TRUE"
    data = request.app.state.db.get_data_as_json(sql_q,())
    return JSONResponse(status_code=200, content={"status": True, "message":"User Fetched Successfully","data": data})
    

@router.post("/user", status_code=200)
def users_list(request: Request,json_data: User.UserModel):

    
    sql_q = f"INSERT INTO users (name,username,email,mobile_number,password, status) VALUES (%s, %s, %s, %s,%s, True)"
    data = request.app.state.db.save_data(sql_q,(json_data.name,json_data.username,json_data.email,json_data.mobile_number,json_data.password))
    
    if(data["success"]):
        return JSONResponse(status_code=200, content={"status": True, "message":"User created Successfully","data": data})
    
    else:    
        return JSONResponse(status_code=400, content={"status": False, "message":"Something went wrong"})
    





@router.get("/refresh_token", status_code=200)
def refresh_token(request: Request):
    
    
    
    
    auth_header = request.headers.get("authorization")
    print(auth_header,"requestrequestrequestrequest")
    
    if(auth_header is None):
        return JSONResponse(status_code=401, content={"status": True, "message":"Not authorized in token in header","data": {}})
    token = auth_header.split(" ")[1]
    print(token,"sdfghjkjhgfdsdfghj")
    user_details = caa.decode_access_token(token, False)
    
    
    email = user_details.get("email")
    
    
    
    
    sql_q = f"select id,uuid,name,email,code,phone,address,salesman_image from salesmen where email=%s;"
    data = request.app.state.db.get_data_as_json(sql_q,(email,))
    
    print(data)
    
    if(data and len(data) > 0):
        userInfo = data[0]
        userInfo["userType"]="salesman"
        
        userData = {
            "userInfo":userInfo,
            "token":caa.create_access_token(data=userInfo)
        }
        
        return JSONResponse(status_code=200, content={"status": True, "message":"Login Successfully","data": userData})
    else:
        return JSONResponse(status_code=401, content={"status": True, "message":"Not authorized","data": {}})

    
    # sql_q = f"INSERT INTO users (name,username,email,mobile_number,password, status) VALUES (%s, %s, %s, %s,%s, True)"
    # data = request.app.state.db.save_data(sql_q,(json_data.name,json_data.username,json_data.email,json_data.mobile_number,json_data.password))
    
    # if(data["success"]):
    #     return JSONResponse(status_code=200, content={"status": True, "message":"User created Successfully","data": data})
    
    # else:    
    #     return JSONResponse(status_code=400, content={"status": False, "message":"Something went wrong"})
    

# ================================nwwwwww

@router.put("/user", status_code=200)
def users_list(request: Request,json_data: User.UserModel):

    
    sql_q = f"INSERT INTO users (name,username,email,mobile_number,password, status) VALUES (%s, %s, %s, %s,%s, True)"
    data = request.app.state.db.save_data(sql_q,(json_data.name,json_data.username,json_data.email,json_data.mobile_number,json_data.password))
    
    if(data["success"]):
        return JSONResponse(status_code=200, content={"status": True, "message":"User created Successfully","data": data})
    
    else:    
        return JSONResponse(status_code=400, content={"status": False, "message":"Something went wrong"})
    

    

