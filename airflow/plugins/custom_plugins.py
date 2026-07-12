from airflow.plugins_manager import AirflowPlugin

class BankingMLOpsPlugin(AirflowPlugin):
    name = "banking_mlops_plugin"
    operators = []
    sensors = []
    hooks = []
    executors = []
    macros = []
    admin_views = []
    flask_blueprints = []
    menu_links = []
