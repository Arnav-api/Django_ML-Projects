import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Neural_Networks.settings")

app = Celery("Neural_Networks")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
