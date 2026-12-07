"""Run Bookshelf locally against the GCP emulators, without a GCP project.

Set these environment variables (docker-compose.yml in this folder does it):

    DATASTORE_EMULATOR_HOST=localhost:8081
    PUBSUB_EMULATOR_HOST=localhost:8085
    STORAGE_EMULATOR_HOST=http://localhost:9023

Then:

    gunicorn -b 0.0.0.0:8080 local_main:app
    psqworker local_main.books_queue

Cloud Logging and Error Reporting have no emulator, so here they write to the
console instead. The application code itself is not changed.
"""

import logging
import os

import google.auth
from google.auth.credentials import AnonymousCredentials

PROJECT_ID = os.environ.setdefault('PROJECT_ID', 'local-bookshelf')

# The emulators accept any request, so no real credentials are needed.
google.auth.default = lambda *args, **kwargs: (AnonymousCredentials(),
                                               PROJECT_ID)

import google.cloud.logging  # noqa: E402
from google.cloud import error_reporting  # noqa: E402


def _setup_console_logging(self, log_level=logging.INFO, **kwargs):
    logging.basicConfig(level=log_level)


class _ConsoleErrorReporting(object):
    def __init__(self, *args, **kwargs):
        pass

    def report_exception(self, *args, **kwargs):
        logging.exception('Error Reporting (local): exception reported')


google.cloud.logging.Client.setup_logging = _setup_console_logging
error_reporting.Client = _ConsoleErrorReporting

import config  # noqa: E402

config.PROJECT_ID = PROJECT_ID
config.DATA_BACKEND = 'datastore'
config.CLOUD_STORAGE_BUCKET = os.environ.get(
    'CLOUD_STORAGE_BUCKET', 'local-bookshelf-bucket')

from main import app, books_queue  # noqa: E402,F401
