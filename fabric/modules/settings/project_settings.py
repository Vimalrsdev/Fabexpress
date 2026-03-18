import os

# Redis server credentials
REDIS_SERVER_HOST = "127.0.0.1"
REDIS_SERVER_PORT = 6379

# List of permissible file types that can be accessed by a client via asset API router.
ACCESSIBLE_FILE_TYPES = ["img", "icon"]

# MSG91 SMS service credentials
MSG91_SEND_OTP_API = "https://api.msg91.com/api/v5/otp"
MSG91_AUTH_KEY = "104533AtcaaQuVqC56b98ff3"
MSG91_TEMPLATE_ID = "5d9427d152a1b123f5ccce79"
MSG91_MESSAGE_PARAM_1 = "VAR"

# SERVER_DB, LOCAL_DB settings based on the current environment.
CURRENT_ENV = os.getenv("FLASK_ENV")

if CURRENT_ENV == 'production':
    SERVER_DB = 'JFSL'
    LOCAL_DB = 'CustomerApp'
else:
    SERVER_DB = 'JFSL_UAT'
    LOCAL_DB = 'CustomerApp'

# EasyRewardz settings

if CURRENT_ENV == 'production':
    er_app_id = "2be2b4cc-7f0e-43b2-8a68-14522c003d32"
    er_dev_id = "1b4bf31a-1edf-4bdd-80db-c65b0f18b936"
    er_program_code = "FabricSpa"
    er_username = "fabricspauser"
    er_password = "fabricspauser"
    er_api_user = "apiuser@fabricspa.com"
    er_store_code = "Mobile"
else:
    er_app_id = "f6e8a14d-49e0-452c-8fe4-9f4e8a3c6bee"
    er_dev_id = "363da8b2-398b-4eda-b2f0-cb0f637986a2"
    er_program_code = "prestigeclub"
    er_username = "PrestigeClub"
    er_password = "PrestigeClub123"
    er_api_user = "apiusermob@fabricspa"
    er_store_code = "Mobile"

# EasyRewardz configuration based on the current environment.
ER_CONFIG = {
    'ER_APP_ID': er_app_id, 'ER_DEV_ID': er_dev_id, 'ER_PROGRAM_CODE': er_program_code,
    'ER_USERNAME': er_username, 'ER_PASSWORD': er_password, 'ER_API_USER': er_api_user,
    'ER_STORE_CODE': er_store_code
}
