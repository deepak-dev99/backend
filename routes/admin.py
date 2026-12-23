from base import *
from models import Admin
from common.email_service import send_email



router = APIRouter()


def _require_admin(request: Request):
    user_details = getattr(request.state, "user_details", None) or {}
    if(user_details.get("userType") != "admin_team"):
        raise HTTPException(status_code=403, detail="Admin access required")


@router.get("/customer_registrations_list", status_code=200)
async def customer_registrations_list(request: Request):

    _require_admin(request)

    sql_q = """
        SELECT
            uuid as id,
            name,
            company_name,
            business_type,
            phone as mobile,
            email,
            gst as gst_number,
            address,
            approval_status
        FROM customers
        WHERE approval_status = 'pending'
        ORDER BY id DESC;
    """

    data = request.app.state.db.get_data_as_json(sql_q, ())

    return JSONResponse(status_code=200, content={"status": True, "message": "Registration requests fetched successfully", "data": data})


@router.patch("/approve-customer-registration/{customer_id}", status_code=200)
async def approve_customer_registration(customer_id: str, request: Request):

    _require_admin(request)

    # Looked up before the update so we still have the customer's name/email
    # even though the row's approval_status changes right after.
    lookup_sql = "SELECT name, email FROM customers WHERE uuid = %s AND approval_status = 'pending'"
    lookup = request.app.state.db.get_data_as_json(lookup_sql, (customer_id,))

    sql_q = """
        UPDATE customers
        SET approval_status = 'approved', status = TRUE
        WHERE uuid = %s AND approval_status = 'pending'
    """

    result = request.app.state.db.execute_update_query(sql_q, (customer_id,))

    if(result["success"] and result["rows_affected"] > 0):

        if(lookup and len(lookup) > 0):
            customer_name = lookup[0].get("name") or "Customer"
            customer_email = lookup[0].get("email")

            # send_email never raises, so a broken/unconfigured mail server
            # can never fail this approval request.
            send_email(
                customer_email,
                "Your MEBA Dealer Portal registration has been approved",
                f"Dear {customer_name},\n\n"
                "Your registration request for the MEBA Dealer Portal has been approved.\n"
                "You can now log in using the email and password you registered with.\n\n"
                "Thank you for choosing MEBA India."
            )

        return JSONResponse(status_code=200, content={"status": True, "message": "Customer approved successfully"})

    return JSONResponse(status_code=400, content={"status": False, "message": "This registration was already processed or does not exist."})


@router.patch("/reject-customer-registration/{customer_id}", status_code=200)
async def reject_customer_registration(customer_id: str, request: Request):

    _require_admin(request)

    lookup_sql = "SELECT name, email FROM customers WHERE uuid = %s AND approval_status = 'pending'"
    lookup = request.app.state.db.get_data_as_json(lookup_sql, (customer_id,))

    sql_q = """
        UPDATE customers
        SET approval_status = 'rejected'
        WHERE uuid = %s AND approval_status = 'pending'
    """

    result = request.app.state.db.execute_update_query(sql_q, (customer_id,))

    if(result["success"] and result["rows_affected"] > 0):

        if(lookup and len(lookup) > 0):
            customer_name = lookup[0].get("name") or "Customer"
            customer_email = lookup[0].get("email")

            send_email(
                customer_email,
                "Update on your MEBA Dealer Portal registration",
                f"Dear {customer_name},\n\n"
                "We're sorry to inform you that your registration request for the "
                "MEBA Dealer Portal was not approved.\n"
                "If you believe this is a mistake, please contact our support team.\n\n"
                "Thank you for your interest in MEBA India."
            )

        return JSONResponse(status_code=200, content={"status": True, "message": "Customer rejected successfully"})

    return JSONResponse(status_code=400, content={"status": False, "message": "This registration was already processed or does not exist."})


@router.get("/get_salesman_list", status_code=200)
async def get_salesman_list(request: Request):
    
    # sql_q = f"""SELECT 
    #     s.name,
    #     s.email,
    #     sc.uuid,
    #     sc.party_id,
    #     sc.party_name,
    #     sc.party_address,
    #     sc.checkin_image,
    #     sc.checkout_image,
    #     sc.discussion,
    #     sc.remarks,
    #     sc.purpose,
    #     sc.salesman_id,
    # TO_CHAR(sc.checkin_time::timestamp, 'YYYY-MM-DD HH24:MI:SS') AS checkin_time,
    # TO_CHAR(sc.checkout_time::timestamp, 'YYYY-MM-DD HH24:MI:SS') AS checkout_time
    # FROM salesman_checkin as sc
    # JOIN salesmen as s
    # ON s.uuid = sc.salesman_id;
    # """
#     sql_q = f"""
#     SELECT 
#     slstart.lat AS StartLat,
#     slstart.lng AS StartLng,

#     slend.lat AS EndLat,
#     slend.lng AS EndLng,

#     s.name,
#     s.email,

#     sc.uuid,
#     sc.party_id,
#     sc.party_name,
#     sc.party_address,

#     sc.checkin_image,
#     sc.checkout_image,

#     sc.discussion,
#     sc.remarks,
#     sc.purpose,

#     sc.salesman_id,

#     TO_CHAR(sc.checkin_time::timestamp, 'YYYY-MM-DD HH24:MI:SS') AS checkin_time,

#     TO_CHAR(sc.checkout_time::timestamp, 'YYYY-MM-DD HH24:MI:SS') AS checkout_time

# FROM salesman_checkin sc

# JOIN salesmen s
#     ON s.uuid = sc.salesman_id

# LEFT JOIN (
#     SELECT *,
#            ROW_NUMBER() OVER (
#                PARTITION BY salesman_uuid
#                ORDER BY recorded_at ASC
#            ) AS rn
#     FROM salesman_location
# ) slstart
#     ON slstart.salesman_uuid = sc.uuid
#    AND slstart.rn = 1

# LEFT JOIN (
#     SELECT *,
#            ROW_NUMBER() OVER (
#                PARTITION BY salesman_uuid
#                ORDER BY recorded_at DESC
#            ) AS rn
#     FROM salesman_location
# ) slend
#     ON slend.salesman_uuid = sc.uuid
#    AND slend.rn = 1;
#     """
#     data = request.app.state.db.get_data_as_json(sql_q,())
    sql_q = f"""
     SELECT 
    s.name,
    s.email,

    sc.uuid,
    sc.party_id,
    sc.party_name,
    sc.party_address,

    sc.checkin_image,
    sc.checkout_image,

    sc.discussion,
    sc.remarks,
    sc.purpose,

    sc.salesman_id,

    TO_CHAR(sc.checkin_time::timestamp, 'YYYY-MM-DD HH24:MI:SS') AS checkin_time,
    TO_CHAR(sc.checkout_time::timestamp, 'YYYY-MM-DD HH24:MI:SS') AS checkout_time,

    ARRAY_AGG(ARRAY[slstart.lat, slstart.lng]) AS locations

FROM salesman_checkin sc

JOIN salesmen s
    ON s.uuid = sc.salesman_id

LEFT JOIN salesman_location slstart
    ON slstart.salesman_uuid = sc.uuid

GROUP BY 
    s.name,
    s.email,
    sc.uuid,
    sc.party_id,
    sc.party_name,
    sc.party_address,
    sc.checkin_image,
    sc.checkout_image,
    sc.discussion,
    sc.remarks,
    sc.purpose,
    sc.salesman_id,
    sc.checkin_time,
    sc.checkout_time;
    """
    data = request.app.state.db.get_data_as_json(sql_q,())
    
    
    # print(data,"datadatadata")
    return JSONResponse(status_code=200, content={"status": True, "message":"Customer Fetched Successfully","data": data})
    


    

@router.get("/salesman_one_visit_history/{one_uuid}", status_code=200)
async def salesman_one_visit_history(request: Request, one_uuid: str):
    
    
    
    print(one_uuid,"one_uuidone_uuidone_uuid")
    
    
    
    sql_q = f"""
        SELECT 
            sc.party_id,
            sc.party_name,
            sc.uuid,
            sc.purpose,
            sc.discussion,
            sc.party_address,
            sc.checkin_image,
            sc.checkout_image,
            TO_CHAR(sc.checkin_time::timestamp, 'YYYY-MM-DD HH24:MI:SS') AS checkin_time,
            TO_CHAR(sc.checkout_time::timestamp, 'YYYY-MM-DD HH24:MI:SS') AS checkout_time,
            (
                SELECT json_agg(
                    jsonb_build_array(
                        ci.lat,
                        ci.lng
                    )
                )
                FROM salesman_location ci
                WHERE ci.salesman_uuid = sc.uuid
            ) AS items_array
        FROM salesman_checkin sc
        WHERE sc.uuid = %s;
    """
    data = request.app.state.db.get_data_as_json(sql_q,(one_uuid,))
    
    
    if(len(data) > 0):
        return JSONResponse(status_code=200, content={"status": True, "message":"Customer Fetched Successfully","data": data[0]})
    else:
        return JSONResponse(status_code=200, content={"status": True, "message":"Customer Fetched Successfully","data": {}})
    
    
    
    

@router.get("/temp_parties_list", status_code=200)
async def get_temp_parties_list(request: Request):
    
    
    sql_q = f"""SELECT parties.party_name, parties.uuid AS id, parties.owner_name, parties.mobile, parties.gst, parties.address,parties.status, salesmen.name as salesman_name from parties left JOIN salesmen on salesmen.uuid = parties.salesman_id;"""
    data = request.app.state.db.get_data_as_json(sql_q,())
    
    return JSONResponse(status_code=200, content={"status": True, "message":"Parties List Fetched Successfully","data": data})
    
    
    

@router.patch("/approve-party-request/{one_uuid}", status_code=200)
def update_approve_party_request(request: Request, one_uuid:str):
    
    
    
    sql_q = f"update parties set status = 'Approved' where uuid = %s;"
    data = request.app.state.db.save_data(sql_q,(one_uuid,))
    
    
    return JSONResponse(status_code=200, content={"status": True, "message":"Parties List Fetched Successfully","data": data})
    
    
    


@router.patch("/reject-party-request/{one_uuid}", status_code=200)
def update_reject_party_request(request: Request, one_uuid:str):
    
    
    
    sql_q = f"update parties set status = 'Rejected' where uuid = %s;"
    data = request.app.state.db.save_data(sql_q,(one_uuid,))
    
    
    return JSONResponse(status_code=200, content={"status": True, "message":"Parties List Fetched Successfully","data": data})
    