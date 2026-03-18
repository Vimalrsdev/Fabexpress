
from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv
load_dotenv()
from sqlalchemy import text
import openpyxl
import atexit
import requests
import os
import json
import random
from flask import current_app
from fabric import db

from fabric.generic.loggers import error_logger, info_logger
from fabric.settings.project_settings import CURRENT_ENV


def expire_old_records(app):
    """Expire records older than 2 days"""
    with app.app_context():
        try:
            from fabric import db
            db.session.execute(text("""
                UPDATE RazorpayPayments
                SET IsExpired = 1
                WHERE IsExpired = 0
                  AND RecordCreatedDate < DATEADD(Hours, -2, GETDATE())
            """))
            db.session.commit()
            info_logger("Route: /scheduler/expire_old_records").info(
                json.dumps({"scheduler": "expire_old_records ran"})
            )
        except Exception as e:
            error_logger("Route: /scheduler/expire_old_records").exception(str(e))





def heartbeat(app):
    """Heartbeat to confirm scheduler is alive"""
    with app.app_context():
        info_logger("Route: /scheduler/heartbeat").info("✅ Scheduler heartbeat OK")
# def send_mail_job(app):
#     with app.app_context():
#         try:
#             send_mail()
#         except Exception as e:
#             import traceback
#             error_logger("Route: /scheduler/send_mail").error(
#                 json.dumps({
#                     "error": "Send mail job failed",
#                     "exception": str(e),
#                     "traceback": traceback.format_exc()
#                 })
#             )

def send_mail_job(app, report_type):
    with app.app_context():
        try:
            send_mail(report_type)
        except Exception as e:
            import traceback
            error_logger("Route: /scheduler/send_mail").error(
                json.dumps({
                    "error": "Send mail job failed",
                    "exception": str(e),
                    "traceback": traceback.format_exc()
                })
            )




def init_scheduler(app):
    """Initialize APScheduler with Flask app"""
    scheduler = BackgroundScheduler()

    scheduler.add_job(
        expire_old_records, "interval", minutes=15, args=[app],
        id="expire_old_records", replace_existing=True
    )
    scheduler.add_job(
        qr_code_settlement, "interval", minutes=1, args=[app],
        id="qr_code_settlement", replace_existing=True
    )
    scheduler.add_job(
        heartbeat, "interval", seconds=30, args=[app],
        id="heartbeat", replace_existing=True
    )
    scheduler.add_job(send_mail_job, "cron", hour=11, minute=30, args=[app, '12amto11'], id="send_mail_11", replace_existing=True)
    scheduler.add_job(send_mail_job, "cron", hour=14, minute=30, args=[app, '12amto2'], id="send_mail_14", replace_existing=True)
    scheduler.add_job(send_mail_job, "cron", hour=15, minute=30, args=[app, '12amto5'], id="send_mail_17", replace_existing=True)
    scheduler.add_job(send_mail_job, "cron", hour=22, minute=30, args=[app, '12amto10'], id="send_mail_22", replace_existing=True)
  
   #  scheduler.add_job(
   #  send_mail_job,
   #  "cron",
   #  hour=19,
   #  minute=10,
   #  args=[app],
   #  id="send_mail",
   #  replace_existing=True
   # )


    scheduler.start()
    atexit.register(lambda: scheduler.shutdown(wait=False))

    # Log startup
    with app.app_context():
        info_logger("Route: /scheduler/init_scheduler").info(
            json.dumps({"scheduler": "APScheduler started"})
        )


# def qr_code_settlement(app):
#     """Check Razorpay QR settlements and trigger payment API"""
#     with app.app_context():
#         from fabric import db
#         try:
#             query = db.session.execute(text("""
#                 SELECT TRNNo, Amount, QrCode, EGRN, CouponCode, UserId
#                 FROM RazorpayPayments 
#                 WHERE IsExpired = 0 AND IsDeleted = 0 AND IsSettled = 0
#             """))
#             try:
#                 # For SQLAlchemy 1.4+ (Result object)
#                 PendingSettlement = [dict(row) for row in query.mappings().all()]
#             except AttributeError:
#                 # For older SQLAlchemy (ResultProxy)
#                 PendingSettlement = [dict(row) for row in query.fetchall()]
#             info_logger("Route: /qr_code_settlement (scheduler)").info(
#                 json.dumps({"PendingSettlement": PendingSettlement})
#             )

#             if not PendingSettlement:
#                 return

#             for row in PendingSettlement:
#                 try:
#                     QrId = row['QrCode']
#                     Amount = row['Amount']
#                     CouponCode = row['CouponCode']
#                     UserId = row['UserId']
#                     TRNNo = row['TRNNo']

#                     if not QrId:
#                         continue

#                     api_url = f'https://api.razorpay.com/v1/payments/qr_codes/{QrId}'
#                     auth = (
#                         os.getenv('RazorPayLiveUserName'),
#                         os.getenv('RazorPayLivePassword')
#                     )
#                     headers = {'Content-Type': 'application/json'}

#                     response = requests.get(api_url, headers=headers, auth=auth, timeout=20)
#                     response_data = response.json()

#                     if response_data.get('payment_amount') == response_data.get('payments_amount_received'):
#                         # Close QR
#                         close_url = f"https://api.razorpay.com/v1/payments/qr_codes/{QrId}/close"
#                         close_res = requests.post(close_url, headers=headers, auth=auth, timeout=20)
#                         info_logger("Route: /qr_code_settlement (scheduler)").info(
#                             json.dumps({"close_response": close_res.json()})
#                         )

#                         # Dev-only debug flow
#                         if CURRENT_ENV == 'development':
#                             debug_url = f"https://api.razorpay.com/v1/payments/qr_codes/{QrId}/payments?count=2"
#                             payments = requests.get(debug_url, headers=headers, auth=auth, timeout=20).json()
#                             info_logger("Route: /qr_code_settlement (scheduler)").info(
#                                 json.dumps({"payments": payments})
#                             )

#                             paymentid = payments.get('items', [])[0].get('id') if payments.get('items') else None
#                             if paymentid:
#                                 refund_url = f"https://api.razorpay.com/v1/payments/{paymentid}/refund"
#                                 refund_amount = Amount*100
#                                 requestbody = {
#                                     "amount": refund_amount,
#                                     "receipt": f"receipt{random.randint(0, 9999)}",
#                                     "notes": {"notes_key_1": "uat payment"}
#                                 }
#                                 try:
#                                     refund_res = requests.post(refund_url, data=json.dumps(requestbody),
#                                                            headers=headers, auth=auth, timeout=20)
#                                     info_logger("Route: /qr_code_settlement (scheduler)").info(
#                                             json.dumps({"refund_response": refund_res.json()})
#                                         )
#                                 except Exception as e:
#                                     error_logger(f'Route: {request.path}').error(e)

#                         # Fetch order details from SP
#                         sp_query = text("""
#                             EXEC JFSL_UAT.Dbo.SPPendingDeliveriesDetailedScreen 
#                                 @user_id = :user_id, 
#                                 @TRNNo = :trn_no, 
#                                 @PendingDeliveriesScreen = :pending
#                         """)
#                         result = db.session.execute(
#                             sp_query, {"user_id": UserId, "trn_no": TRNNo, "pending": 1}
#                                 )
#                         try:
                       
#                             order_detail = result.mappings().all()
#                         except AttributeError:
   
#                             order_detail = [dict(row) for row in result.fetchall()]
#                         if not order_detail:
#                             continue

#                         collected = {"mode": 'RAZORPAY', "amount": Amount}
#                         RequestBody = {
#                             "OrderID": order_detail[0].get('OrderID'),
#                             "TRNNo": TRNNo,
#                             "EGRN": order_detail[0].get('EGRN'),
#                             "CustomerCode": order_detail[0].get('CustomerCode'),
#                             "BranchCode": order_detail[0].get('BranchCode'),
#                             "MobileNo": order_detail[0].get('MobileNo'),
#                             "collected": [collected],
#                             "coupons":   [] if not CouponCode or CouponCode == [''] else CouponCode
#                         }

#                         with app.test_client() as client:
#                             response = client.post("/delivery/make_payment", json=RequestBody,headers={"user-id": str(UserId)})
                       
                                           
                            
#                         info_logger("Route: /qr_code_settlement (scheduler)").info(
#                             json.dumps({"user_id": UserId,"make_payment_response": response.json})
#                         )

#                 except Exception as inner_e:
#                     error_logger("Route: /qr_code_settlement (scheduler)").exception(str(inner_e))

#         except Exception as outer_e:
#             error_logger("Route: /qr_code_settlement (scheduler)").exception(str(outer_e))

def qr_code_settlement(app):
    """Check Razorpay QR settlements and trigger payment API"""
    with app.app_context():
        from fabric import db
        try:
            query = db.session.execute(text("""
                SELECT TRNNo, Amount, QrCode, EGRN, CouponCode, UserId
                FROM RazorpayPayments 
                WHERE IsExpired = 0 AND IsDeleted = 0 AND IsSettled = 0
            """))
            try:
                # For SQLAlchemy 1.4+ (Result object)
                PendingSettlement = [dict(row) for row in query.mappings().all()]
            except AttributeError:
                # For older SQLAlchemy (ResultProxy)
                PendingSettlement = [dict(row) for row in query.fetchall()]
            # info_logger("Route: /qr_code_settlement (scheduler)").info(
            #     json.dumps({"PendingSettlement": str(PendingSettlement)})
            # )

            if not PendingSettlement:
                return

            for row in PendingSettlement:
                try:
                    QrId = row['QrCode']
                    Amount = row['Amount']
                    CouponCode = row['CouponCode']
                    UserId = row['UserId']
                    TRNNo = row['TRNNo']

                    if not QrId:
                        continue

                    api_url = f'https://api.razorpay.com/v1/payments/qr_codes/{QrId}'
                    info_logger("Route: /qr_code_settlement (scheduler)").info(
                                json.dumps({"api_url": api_url})
                            )
                    auth = (
                        os.getenv('RazorPayLiveUserName'),
                        os.getenv('RazorPayLivePassword')
                    )
                    headers = {'Content-Type': 'application/json'}

                    response = requests.get(api_url, headers=headers, auth=auth, timeout=20)
                    response_data = response.json()

                    # if response_data.get('payment_amount') == response_data.get('payments_amount_received'):
                    #     # Close QR
                    #     close_url = f"https://api.razorpay.com/v1/payments/qr_codes/{QrId}/close"
                    #     # close_res = requests.post(close_url, headers=headers, auth=auth, timeout=20)
                    #     info_logger("Route: /qr_code_settlement (scheduler)").info(
                    #         json.dumps({"response_data": response_data})
                    #     )


                    if response.status_code != 200 or "error" in response_data:
                        raise ValueError(f"Razorpay error: {response_data.get('error')}")

                    if (
                            isinstance(response_data.get("payment_amount"), (int, float))
                            and isinstance(response_data.get("payments_amount_received"), (int, float))
                            and response_data.get("payment_amount") == response_data.get("payments_amount_received")
                            and response_data.get("payments_count_received") == 1):

                        close_url = f"https://api.razorpay.com/v1/payments/qr_codes/{QrId}/close"
                        info_logger("Route: /qr_code_settlement (scheduler)").info(
                                json.dumps({"response_data": response_data})
                            )


                        

                        # Fetch order details from SP
                        sp_query = text("""
                            EXEC JFSL_UAT.Dbo.SPPendingDeliveriesDetailedScreen 
                                @user_id = :user_id, 
                                @TRNNo = :trn_no, 
                                @PendingDeliveriesScreen = :pending
                        """)
                        result = db.session.execute(
                            sp_query, {"user_id": UserId, "trn_no": TRNNo, "pending": 1}
                                )
                        try:
                       
                            order_detail = result.mappings().all()
                        except AttributeError:
   
                            order_detail = [dict(row) for row in result.fetchall()]
                        if not order_detail:
                            continue

                        collected = {"mode": 'RAZORPAY', "amount": int(Amount)}
                        RequestBody = {
                            "OrderID": order_detail[0].get('OrderID'),
                            "TRNNo": TRNNo,
                            "EGRN": order_detail[0].get('EGRN'),
                            "CustomerCode": order_detail[0].get('CustomerCode'),
                            "BranchCode": order_detail[0].get('BranchCode'),
                            "MobileNo": order_detail[0].get('MobileNo'),
                            "collected": [collected],
                            "coupons":   [] if not CouponCode or CouponCode == [''] else CouponCode,
                            "Job":True
                        }

                        with app.test_client() as client:
                            response = client.post("/delivery/make_payment", json=RequestBody,headers={"user-id": str(UserId)})
                       
                                           
                            
                        info_logger("Route: /qr_code_settlement (scheduler)").info(
                            json.dumps({"user_id": UserId,"make_payment_response": response.json})
                        )

                except Exception as inner_e:
                    error_logger("Route: /qr_code_settlement (scheduler)").exception(str(inner_e))

        except Exception as outer_e:
            error_logger("Route: /qr_code_settlement (scheduler)").exception(str(outer_e))



def send_mail(report_type):
    """Send pickup/delivery distance reports by state/city with different recipients."""

   

    sp_list = [
        f"Exec CustomerApp.[dbo].[SPGetCompletedPickupDetailsForDistanceMail] @ReportType='{report_type}'",
        f"Exec CustomerApp.[dbo].[SPGetCompletedDeliveryDetailsForDistanceMail] @ReportType='{report_type}'"
    ]

    all_rows = []
    for query in sp_list:
        result = db.session.execute(text(query))
        rows = result.fetchall()

        log_data = {"query": query, "result": len(rows) if rows else 0}
        info_logger("Route: /scheduler/send_mail").info(json.dumps(log_data))

        if not rows:
            info_logger("Route: /scheduler/send_mail").warning(
                f"No records found for query: {query}"
            )
            continue  

        columns = result.keys()
        for row in rows:
            row_dict = dict(zip(columns, row))
            all_rows.append(row_dict)
    log_data = {"all_rows": all_rows}
    info_logger("Route: /scheduler/send_mail").info(json.dumps(log_data))

    # after collecting from all SPs
    if not all_rows:
        info_logger("Route: /scheduler/send_mail").warning(
            "No records found from any SP, skipping mail process."
        )
        return

    
    karnataka_rows = [r for r in all_rows if r.get("StateCode") == "STA0000002"]
    chennai_rows = [r for r in all_rows if r.get("CityCode") == "CIT0002917"]
    pune_rows = [r for r in all_rows if r.get("CityCode") == "CIT0004284"]
    delhi_rows = [r for r in all_rows if r.get("CityCode") == "CIT0005147"]
    hydra_rows = [r for r in all_rows if r.get("CityCode") == "CIT0005777"]
    mumbai_rows = [r for r in all_rows if r.get("CityCode") == "CIT0005079"]

    recipients = {
        "Karnataka": {
            "rows": karnataka_rows,
            "emails": "jfsl.mdm@jyothy.com;vimal@mmminfosolutions.com",
            "subject": "Pickup and delivery more than 1KM - Karnataka",
            "CcMail" : "suvin.pt3@gmail.com;vimal@mmminfosolutions.com"
        },
        "Chennai": {
            "rows": chennai_rows,
            "emails": "jfsl.mdm@jyothy.com",
            "subject": "Pickup and delivery more than 1KM - Chennai",
            "CcMail" : "suvin.pt3@gmail.com"
        },
        "PUNE": {
            "rows": pune_rows,
            "emails": "jfsl.mdm@jyothy.com",
            "subject": "Pickup and delivery more than 1KM - PUNE",
            "CcMail" : "suvin.pt3@gmail.com"
        },
        "DELHI": {
            "rows": delhi_rows,
            "emails": "jfsl.mdm@jyothy.com",
            "subject": "Pickup and delivery more than 1KM - DELHI",
            "CcMail" : "suvin.pt3@gmail.com"
        },
        "HYDERABAD": {
            "rows": hydra_rows,
            "emails": "jfsl.mdm@jyothy.com",
            "subject": "Pickup and delivery more than 1KM - HYDERABAD",
            "CcMail" : "suvin.pt3@gmail.com"
        },
        "MUMBAI": {
            "rows": mumbai_rows,
            "emails": "jfsl.mdm@jyothy.com",
            "subject": "Pickup and delivery more than 1KM - MUMBAI",
            "CcMail" : "suvin.pt3@gmail.com"
        },

    }
    info_logger("Route: /scheduler/send_mail").info(
                f"recipients: {recipients}"
            )
       


        # Fields to exclude
    exclude_fields = {"CityCode", "StateCode"}

    # Desired header order
    desired_order = [
        "ActivityType",
        "ActivityCategory",
        "BookingId",
        "EGRNNo",
        "Time Slot From",
        "Time Slot To",
        "Delivery User",
        "State",
        "City",
        "BranchName",
        "CustomerCode",
        "Customer Name",
        "CompletedDate",
        "Completed Time",
        "PaymentStatus",
        "Payment Collected by",
        "Pickup/Delivery Lat & Long",
        "Customer Lat & Long",
        "Store Lat & Long",
        "P-up/Del Location to Store Distance",
        "P-up/Del Location to Customer Distance",
        
    ]

    for region, config in recipients.items():
        rows = config["rows"]
        if not rows:
            info_logger("Route: /scheduler/send_mail").info(
                f"No rows found for {region}, skipping mail."
            )
            continue

        # generate report
        workbook = openpyxl.Workbook()
        worksheet = workbook.active

        # Collect headers from rows (excluding unwanted fields)
        all_keys = []
        for r in rows:
            for key in r.keys():
                if key not in exclude_fields and key not in all_keys:
                    all_keys.append(key)

        # Reorder headers: first those in desired_order, then any extras
        headers = [h for h in desired_order if h in all_keys]
        extras = [h for h in all_keys if h not in desired_order]
        headers.extend(extras)  # keep unexpected ones at the end

        worksheet.append(headers)

        # Write rows in header order
        for r in rows:
            worksheet.append([
                str(r.get(key, "")) if r.get(key) is not None else ""
                for key in headers
            ])


        #file_name = f"report_delivery.xlsx"
        file_name = f"report_delivery_{region}.xlsx"
        # folder_path = os.path.join(r"C:\Apache24\htdocs\jfsl\uploads", file_name)
        folder_path = r"C:\jfsl_cloud\dev\fabexpress_distance_report"
        #file_path = os.path.join(r"C:\Apache24\htdocs\jfsl\uploads", file_name)
        file_path = os.path.join(folder_path, file_name)
        workbook.save(file_path)
        if file_path:
            # send mail
            
            email_query = f"""
            EXEC JFSL_UAT.[dbo].[SendCommanEmailFabXpress] 
                @FilePath='{file_name}', 
                @EmailTo='{config["emails"]}', 
                @EmailCC = '{config["CcMail"]}', 
                @Subject='{config["subject"]}', 
                @Body='Please find the attached report'
            """
            db.engine.execute(text(email_query).execution_options(autocommit=True))
            info_logger("Route: /scheduler/send_mail").info(
                f"Executing email query for {region}: {email_query}"
            )
            
            info_logger("Route: /scheduler/send_mail").info(
                f"Report for {region} generated and email sent."
            )



