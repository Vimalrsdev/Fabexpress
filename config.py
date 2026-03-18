import urllib
import os


class Config(object):
    SECRET_KEY = 'huoumTvxhOUGOUgr387r06)*^*^&E$gdqhd'
    API_KEY = 'JOAH23#$@O{}CU8473089ods*^*623'
    JWT_SECRET_KEY = "OH#>OUH]H*%&$5gsdkjlpl`;23de"
    # Edited by MMM
    FCM_KEY = 'AAAAC2A3q48:APA91bEetkbLbAbtMtK1cCpIW5BhYL8bH7BQX2L_J91bVld-MY3GIvsjE8-xrW4C_sAOPTdnLAJrBYOD5rE_IrBRBfImwoBX3Brj1gvXH2jBcs-_FSOnuujPGF34NjEz2mHCGvMe1Qkb'
    # Edited by MMM
    DEBUG = True
    TESTING = True
    PROPAGATE_EXCEPTIONS = True
    JSON_SORT_KEYS = False
    JSONIFY_PRETTYPRINT_REGULAR = True
    SQLALCHEMY_TRACK_MODIFICATIONS = False
   


class ProductionConfig(Config):
    DEBUG = False
    TESTING = False
    db = "CustomerApp"
    db_server_ip = "192.168.202.7"
    db_user = os.getenv("UAT_DB_USER")
    db_passwd = os.getenv("UAT_DB_PASSWD")
    params = urllib.parse.quote_plus("DRIVER={ODBC Driver 17 for SQL Server};"
                                     f"SERVER={db_server_ip};"
                                     f"DATABASE={db};"
                                     f"UID={db_user};"
                                     f"PWD={db_passwd}")
    SQLALCHEMY_DATABASE_URI = "mssql+pyodbc:///?odbc_connect={}".format(params)


class DevelopmentConfig(Config):
    db = "CustomerApp"
    db_server_ip = "192.168.202.7"
    db_user = os.getenv("UAT_DB_USER")
    db_passwd = os.getenv("UAT_DB_PASSWD")
    params = urllib.parse.quote_plus("DRIVER={ODBC Driver 17 for SQL Server};"
                                     f"SERVER={db_server_ip};"
                                     f"DATABASE={db};"
                                     f"UID={db_user};"
                                     f"PWD={db_passwd}")
    SQLALCHEMY_DATABASE_URI = "mssql+pyodbc:///?odbc_connect={}".format(params)
