"""Единый адресный профиль existing-runtime; секреты не хранятся."""
import os
ZABBIX_API_URL = os.environ.get("OPLA_ZABBIX_API_URL", "http://127.0.0.1:18080/api_jsonrpc.php")
NGINX_URL = os.environ.get("OPLA_NGINX_URL", "http://127.0.0.1:18081/")
