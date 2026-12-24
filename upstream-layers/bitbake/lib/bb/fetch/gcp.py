"""
BitBake 'Fetch' implementation for Google Cloup Platform Storage.

Class for fetching files from Google Cloud Storage using the
Google Cloud Storage Python Client. The GCS Python Client must
be correctly installed, configured and authenticated prior to use.
Additionally, gsutil must also be installed.

"""

# Copyright (C) 2023, Snap Inc.
#
# Based in part on bb.fetch.s3:
#    Copyright (C) 2017 Andre McCurdy
#
# SPDX-License-Identifier: GPL-2.0-only
#
# Based on functions from the base bb module, Copyright 2003 Holger Schurig

import os
import bb
import urllib.parse, urllib.error
from bb.fetch import FetchMethod
from bb.fetch import FetchError
from bb.fetch import logger


def _transient_gcp_errors():
    """
    Errors that mean the GCS service could not answer (dropped connection,
    timeout, 5xx, throttling), not that the object is missing. The GCS client
    retries some of them itself and raises RetryError once it gives up;
    whatever is left is reported as a FetchError, so a mirror check counts as
    a cache miss and a download falls back to the next mirror instead of
    failing the build.

    These base classes cover the 5xx/429 responses and requests transport
    errors that the Storage client retries itself, plus RetryError, rather
    than listing each subclass.
    """
    import requests.exceptions
    from google.api_core import exceptions as gexc
    return (gexc.ServerError, gexc.TooManyRequests, gexc.RetryError,
            requests.exceptions.RequestException,
            ConnectionError, TimeoutError)


class GCP(FetchMethod):
    """
    Class to fetch urls via GCP's Python API.
    """
    def __init__(self):
        self.gcp_client = None

    def supports(self, ud, d):
        """
        Check to see if a given url can be fetched with GCP.
        """
        return ud.type in ['gs']

    def recommends_checksum(self, urldata):
        return True

    def urldata_init(self, ud, d):
        if 'downloadfilename' in ud.parm:
            ud.basename = ud.parm['downloadfilename']
        else:
            ud.basename = os.path.basename(ud.path)

        ud.localfile = ud.basename

    def get_gcp_client(self):
        from google.cloud import storage
        self.gcp_client = storage.Client(project=None)

    def download(self, ud, d):
        """
        Fetch urls using the GCP API.
        Assumes localpath was called first.
        """
        from google.api_core.exceptions import NotFound
        logger.debug2(f"Trying to download gs://{ud.host}{ud.path} to {ud.localpath}")
        if self.gcp_client is None:
            self.get_gcp_client()

        bb.fetch.check_network_access(d, "blob.download_to_filename", f"gs://{ud.host}{ud.path}")

        # Path sometimes has leading slash, so strip it
        path = ud.path.lstrip("/")
        blob = self.gcp_client.bucket(ud.host).blob(path)
        transient_errors = _transient_gcp_errors()
        try:
            blob.download_to_filename(ud.localpath)
        except NotFound:
            raise FetchError("The GCP API threw a NotFound exception")
        except transient_errors as e:
            # Raise FetchError so mirror fallback can proceed.
            logger.warning(
                f"GCP API {type(e).__name__} while downloading gs://{ud.host}{ud.path}: {e}"
            )
            raise FetchError(f"Transient GCP API {type(e).__name__} for gs://{ud.host}{ud.path}")

        # Additional sanity checks copied from the wget class (although there
        # are no known issues which mean these are required, treat the GCP API
        # tool with a little healthy suspicion).
        if not os.path.exists(ud.localpath):
            raise FetchError(f"The GCP API returned success for gs://{ud.host}{ud.path} but {ud.localpath} doesn't exist?!")

        if os.path.getsize(ud.localpath) == 0:
            os.remove(ud.localpath)
            raise FetchError(f"The downloaded file for gs://{ud.host}{ud.path} resulted in a zero size file?! Deleting and failing since this isn't right.")

        return True

    def checkstatus(self, fetch, ud, d):
        """
        Check the status of a URL.
        """
        logger.debug2(f"Checking status of gs://{ud.host}{ud.path}")
        if self.gcp_client is None:
            self.get_gcp_client()

        bb.fetch.check_network_access(d, "gcp_client.bucket(ud.host).blob(path).exists()", f"gs://{ud.host}{ud.path}")

        # Path sometimes has leading slash, so strip it
        path = ud.path.lstrip("/")
        transient_errors = _transient_gcp_errors()
        try:
            exists = self.gcp_client.bucket(ud.host).blob(path).exists()
        except transient_errors as e:
            # Surface a normal checkstatus failure and warn so the error is
            # visible to operators.
            logger.warning(
                f"GCP API {type(e).__name__} while checking gs://{ud.host}{ud.path}; treating as unavailable: {e}"
            )
            raise FetchError(f"Transient GCP API {type(e).__name__} for gs://{ud.host}{ud.path}")

        if exists == False:
            raise FetchError(f"The GCP API reported that gs://{ud.host}{ud.path} does not exist")
        else:
            return True
