"""
BitBake 'Fetch' implementations

Classes for obtaining upstream sources for the
BitBake build tools.

"""

# Copyright (C) 2003, 2004  Chris Larson
#
# SPDX-License-Identifier: GPL-2.0-only
#
# Based on functions from the base bb module, Copyright 2003 Holger Schurig

import shlex
import re
import tempfile
import os
import errno
import bb
import bb.progress
import socket
import http.client
import urllib.request, urllib.parse, urllib.error
import subprocess
from   bb.fetch import FetchMethod
from   bb.fetch import FetchError
from   bb.fetch import logger
from   bb.fetch import runfetchcmd
from   bb._vendor.bs4 import BeautifulSoup
from   bb._vendor.bs4 import SoupStrainer

class WgetProgressHandler(bb.progress.LineFilterProgressHandler):
    """
    Extract progress information from wget output.
    Note: relies on --progress=dot (with -v or without -q/-nv) being
    specified on the wget command line.
    """
    def __init__(self, d):
        super(WgetProgressHandler, self).__init__(d)
        # Send an initial progress event so the bar gets shown
        self._fire_progress(0)

    def writeline(self, line):
        percs = re.findall(r'(\d+)%\s+([\d.]+[A-Z])', line)
        if percs:
            progress = int(percs[-1][0])
            rate = percs[-1][1] + '/s'
            self.update(progress, rate)
            return False
        return True


class Wget(FetchMethod):
    """Class to fetch urls via 'wget'"""

    def __init__(self):
        super().__init__()
        self._unverified_ssl_context = None
        self._verified_ssl_context = None

    def check_certs(self, d):
        """
        Should certificates be checked?
        """
        return (d.getVar("BB_CHECK_SSL_CERTS") or "1") != "0"

    def ssl_context(self, d):
        """
        Get an SSL context, caching it to avoid creating every time.
        """
        if self.check_certs(d):
            # Cache verified SSL context
            if self._verified_ssl_context is None:
                import ssl
                self._verified_ssl_context = ssl.create_default_context()
            return self._verified_ssl_context

        # Cache unverified SSL context
        if self._unverified_ssl_context is None:
            import ssl
            self._unverified_ssl_context = ssl._create_unverified_context()
        return self._unverified_ssl_context

    def supports(self, ud, d):
        """
        Check to see if a given url can be fetched with wget.
        """
        return ud.type in ['http', 'https', 'ftp', 'ftps']

    def recommends_checksum(self, urldata):
        return True

    def urldata_init(self, ud, d):
        if 'protocol' in ud.parm:
            if ud.parm['protocol'] == 'git':
                raise bb.fetch.ParameterError("Invalid protocol - if you wish to fetch from a git repository using http, you need to instead use the git:// prefix with protocol=http", ud.url)

        if 'downloadfilename' in ud.parm:
            ud.basename = ud.parm['downloadfilename']
        else:
            ud.basename = os.path.basename(ud.path)

        ud.localfile = ud.basename
        if not ud.localfile:
            ud.localfile = ud.host + ud.path.replace("/", ".")

        ud.basecmd = shlex.split(d.getVar("FETCHCMD_wget") or "") or ['wget', '--tries=2', '--timeout=100']

        if ud.type == 'ftp' or ud.type == 'ftps':
            ud.basecmd.append("--passive-ftp")

        if not self.check_certs(d):
            ud.basecmd.append("--no-check-certificate")

    def _runwget(self, ud, d, command, quiet, workdir=None):

        progresshandler = WgetProgressHandler(d)

        logger.debug2("Fetching %s using command '%s'" % (ud.url, command))
        bb.fetch.check_network_access(d, command, ud.url)

        runfetchcmd(command + ['--progress=dot', '--verbose'], d, quiet, log=progresshandler, workdir=workdir)

    def download(self, ud, d):
        """Fetch urls"""

        fetchcmd = ud.basecmd.copy()

        wget2 = False
        version = subprocess.check_output(fetchcmd + ["--version"], text=True)
        if "Wget2" in version:
             wget2 = True

        dldir = os.path.realpath(d.getVar("DL_DIR"))
        # Where we ultimately want the file
        finalpath = os.path.join(dldir, ud.localfile)
        # A temp location while processing, keeping in mind max path lengths
        localpath = finalpath[:250] + ".tmp"
        bb.utils.mkdirhier(os.path.dirname(localpath))
        fetchcmd.append("--output-document=%s" % localpath)

        if ud.user and ud.pswd:
            fetchcmd.append("--auth-no-challenge")
            if ud.parm.get("redirectauth", "1") == "1":
                # An undocumented feature of wget is that if the
                # username/password are specified on the URI, wget will only
                # send the Authorization header to the first host and not to
                # any hosts that it is redirected to.  With the increasing
                # usage of temporary AWS URLs, this difference now matters as
                # AWS will reject any request that has authentication both in
                # the query parameters (from the redirect) and in the
                # Authorization header.
                fetchcmd.append("--user=" + ud.user)
                fetchcmd.append("--password=" + ud.pswd)

        uri = ud.url.split(";")[0]
        # wget2 has bugs with --continue and -O with servers that don't support Range: headers
        # so we skip that for now with wget v2+
        # https://gitlab.com/gnuwget/wget2/-/work_items/728
        if not wget2:
            fetchcmd.append("--continue")
        fetchcmd.append("--directory-prefix=" + dldir)
        fetchcmd.append(uri)
        self._runwget(ud, d, fetchcmd, False)

        # Sanity check since wget can pretend it succeed when it didn't
        # Also, this used to happen if sourceforge sent us to the mirror page
        if not os.path.exists(localpath):
            raise FetchError("The fetch command returned success for url %s but %s doesn't exist?!" % (uri, localpath), uri)

        if os.path.getsize(localpath) == 0:
            os.remove(localpath)
            raise FetchError("The fetch of %s resulted in a zero size file?! Deleting and failing since this isn't right." % (uri), uri)

        # Try and verify any checksum now, meaning if it isn't correct, we don't remove the
        # original file, which might be a race (imagine two recipes referencing the same
        # source, one with an incorrect checksum)
        try:
            bb.fetch.verify_checksum(ud, d, localpath=localpath, fatal_nochecksum=False)
        except bb.fetch.ChecksumError as e:
            # The download is resumed with --continue, so a bad file left in place
            # would be reused by the mirrors and by every later attempt
            self.rename_bad_checksum(ud, e.checksum, localpath=localpath)
            raise

        # Remove the ".tmp" and move the file into position atomically
        # Our lock prevents multiple writers but mirroring code may grab incomplete files
        os.rename(localpath, finalpath)

        return True

    def checkstatus(self, fetch, ud, d, try_again=True):
        check_certs = self.check_certs(d)
        newenv = bb.fetch.get_fetcher_environment(d)

        class HTTPConnectionCache(http.client.HTTPConnection):
            def cache_id(self):
                return None

            if fetch.connection_cache:
                def connect(self):
                    """Connect to the host and port specified in __init__."""

                    sock = fetch.connection_cache.get_connection(
                        self.host, self.port, self.cache_id())
                    if sock:
                        self.sock = sock
                    else:
                        self.sock = socket.create_connection((self.host, self.port),
                                    self.timeout, self.source_address)
                        fetch.connection_cache.add_connection(
                            self.host, self.port, self.sock, self.cache_id())

                    if self._tunnel_host:
                        self._tunnel()

        class HTTPSConnectionCache(http.client.HTTPSConnection):
            def cache_id(self):
                return ("https", check_certs,
                        newenv.get("SSL_CERT_FILE"),
                        self._tunnel_host, self._tunnel_port)

            if fetch.connection_cache:
                def connect(self):
                    """Reuse an established TLS connection when available."""

                    sock = fetch.connection_cache.get_connection(
                        self.host, self.port, self.cache_id())
                    if sock:
                        self.sock = sock
                    else:
                        super().connect()
                        fetch.connection_cache.add_connection(
                            self.host, self.port, self.sock, self.cache_id())

        class CacheHTTPHandler(urllib.request.HTTPHandler):
            def http_open(self, req):
                return self.do_open(HTTPConnectionCache, req)

            def do_open(self, http_class, req, **http_conn_args):
                """Return an addinfourl object for the request, using http_class.

                http_class must implement the HTTPConnection API from httplib.
                The addinfourl return value is a file-like object.  It also
                has methods and attributes including:
                    - info(): return a mimetools.Message object for the headers
                    - geturl(): return the original request URL
                    - code: HTTP status code
                """
                host = req.host
                if not host:
                    raise urllib.error.URLError('no host given')

                h = http_class(host, timeout=req.timeout, **http_conn_args) # will parse host:port
                h.set_debuglevel(self._debuglevel)

                headers = dict(req.unredirected_hdrs)
                headers.update(dict((k, v) for k, v in list(req.headers.items())
                            if k not in headers))

                # We want to make an HTTP/1.1 request, but the addinfourl
                # class isn't prepared to deal with a persistent connection.
                # It will try to read all remaining data from the socket,
                # which will block while the server waits for the next request.
                # So make sure the connection gets closed after the (only)
                # request.

                # Don't close connection when connection_cache is enabled,
                if fetch.connection_cache is None:
                    headers["Connection"] = "close"
                else:
                    headers["Connection"] = "Keep-Alive" # Works for HTTP/1.0

                headers = dict(
                    (name.title(), val) for name, val in list(headers.items()))

                if req._tunnel_host:
                    tunnel_headers = {}
                    proxy_auth_hdr = "Proxy-Authorization"
                    if proxy_auth_hdr in headers:
                        tunnel_headers[proxy_auth_hdr] = headers[proxy_auth_hdr]
                        # Proxy-Authorization should not be sent to origin
                        # server.
                        del headers[proxy_auth_hdr]
                    h.set_tunnel(req._tunnel_host, headers=tunnel_headers)

                try:
                    h.request(req.get_method(), req.selector, req.data, headers)
                    r = h.getresponse()
                except:
                    # This can happen when the server closes the connection despite the Keep-Alive.
                    # Apparently urllib then uses the file descriptor, expecting it to be
                    # connected, when in reality the connection is already gone.
                    # We let the request fail and expect it to be
                    # tried once more ("try_again" in check_status()),
                    # with the dead connection removed from the cache.
                    # If it still fails, we give up, which can happen for bad
                    # HTTP proxy settings.
                    if fetch.connection_cache:
                        fetch.connection_cache.remove_connection(
                            h.host, h.port, h.cache_id())
                    h.close()
                    raise

                # Pick apart the HTTPResponse object to get the addinfourl
                # object initialized properly.

                # Wrap the HTTPResponse object in socket's file object adapter
                # for Windows.  That adapter calls recv(), so delegate recv()
                # to read().  This weird wrapping allows the returned object to
                # have readline() and readlines() methods.

                # XXX It might be better to extract the read buffering code
                # out of socket._fileobject() and into a base class.
                r.recv = r.read

                # no data, just have to read
                r.read()
                class fp_dummy(object):
                    def read(self):
                        return ""
                    def readline(self):
                        return ""
                    def close(self):
                        pass
                    closed = False

                resp = urllib.response.addinfourl(fp_dummy(), r.msg, req.get_full_url())
                resp.code = r.status
                resp.msg = r.reason

                # Close connection when server request it.
                if fetch.connection_cache is not None:
                    if 'Connection' in r.msg and r.msg['Connection'] == 'close':
                        fetch.connection_cache.remove_connection(
                            h.host, h.port, h.cache_id())

                return resp

        class CacheHTTPSHandler(CacheHTTPHandler, urllib.request.HTTPSHandler):
            def __init__(self, debuglevel=0, context=None, check_hostname=None):
                urllib.request.HTTPSHandler.__init__(self, debuglevel, context,
                                                     check_hostname)

            def https_open(self, req):
                return self.do_open(HTTPSConnectionCache, req,
                                    context=self._context)

        class HTTPMethodFallback(urllib.request.BaseHandler):
            """
            Fallback to GET if HEAD is not allowed (405 HTTP error)
            """
            def http_error_405(self, req, fp, code, msg, headers):
                fp.read()
                fp.close()

                if req.get_method() != 'GET':
                    newheaders = dict((k, v) for k, v in list(req.headers.items())
                                      if k.lower() not in ("content-length", "content-type"))
                    return self.parent.open(urllib.request.Request(req.get_full_url(),
                                                            headers=newheaders,
                                                            origin_req_host=req.origin_req_host,
                                                            unverifiable=True))

                raise urllib.request.HTTPError(req, code, msg, headers, None)

            # Some servers (e.g. GitHub archives, hosted on Amazon S3) return 403
            # Forbidden when they actually mean 405 Method Not Allowed.
            http_error_403 = http_error_405


        def _url_origin(url):
            parsed = urllib.parse.urlsplit(url)
            scheme = parsed.scheme.lower()
            host = parsed.hostname.lower() if parsed.hostname else ""
            port = parsed.port
            if port is None:
                port = {"http": 80, "https": 443}.get(scheme)
            return (scheme, host, port)

        def _same_origin(url_a, url_b):
            return _url_origin(url_a) == _url_origin(url_b)

        class FixedHTTPRedirectHandler(urllib.request.HTTPRedirectHandler):
            """
            urllib2.HTTPRedirectHandler before 3.13 has two flaws:
            
            It resets the method to GET on redirect when we want to follow
            redirects using the original method (typically HEAD). This was fixed
            in 759e8e7.

            It also doesn't handle 308 (Permanent Redirect). This was fixed in
            c379bc5.

            Until we depend on Python 3.13 onwards, copy the redirect_request
            method to fix these issues.

            Additionally, strip sensitive headers (Authorization, Cookie) when
            redirecting to a different origin to avoid credential leaks.
            """
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                m = req.get_method()
                if (not (code in (301, 302, 303, 307, 308) and m in ("GET", "HEAD")
                    or code in (301, 302, 303) and m == "POST")):
                    raise urllib.HTTPError(req.full_url, code, msg, headers, fp)

                # Strictly (according to RFC 2616), 301 or 302 in response to
                # a POST MUST NOT cause a redirection without confirmation
                # from the user (of urllib.request, in this case).  In practice,
                # essentially all clients do redirect in this case, so we do
                # the same.

                # Be conciliant with URIs containing a space.  This is mainly
                # redundant with the more complete encoding done in http_error_302(),
                # but it is kept for compatibility with other callers.
                newurl = newurl.replace(' ', '%20')

                CONTENT_HEADERS = ("content-length", "content-type")
                SENSITIVE_REDIRECT_HEADERS = ("authorization", "cookie")
                same_origin = _same_origin(req.get_full_url(), newurl)
                newheaders = {}
                for k, v in req.headers.items():
                    header = k.lower()
                    if header in CONTENT_HEADERS:
                        continue
                    if not same_origin and header in SENSITIVE_REDIRECT_HEADERS:
                        continue
                    newheaders[k] = v
                return urllib.request.Request(newurl,
                            method="HEAD" if m == "HEAD" else "GET",
                            headers=newheaders,
                            origin_req_host=req.origin_req_host,
                            unverifiable=True)

            http_error_308 = urllib.request.HTTPRedirectHandler.http_error_302

        # We need to update the environment here as both the proxy and HTTPS
        # handlers need variables set. The proxy needs http_proxy and friends to
        # be set, and HTTPSHandler ends up calling into openssl to load the
        # certificates. In buildtools configurations this will be looking at the
        # wrong place for certificates by default: we set SSL_CERT_FILE to the
        # right location in the buildtools environment script but as BitBake
        # prunes prunes the environment this is lost. When binaries are executed
        # runfetchcmd ensures these values are in the environment, but this is
        # pure Python so we need to update the environment.
        #
        # Avoid tramping the environment too much by using bb.utils.environment
        # to scope the changes to the build_opener request, which is when the
        # environment lookups happen.
        with bb.utils.environment(**newenv):
            context = self.ssl_context(d)
            handlers = [FixedHTTPRedirectHandler,
                        HTTPMethodFallback,
                        urllib.request.ProxyHandler(),
                        CacheHTTPHandler(),
                        CacheHTTPSHandler(context=context)]
            opener = urllib.request.build_opener(*handlers)

            try:
                parts = urllib.parse.urlparse(ud.url.split(";")[0])
                if parts.query:
                    uri = "{}://{}{}?{}".format(parts.scheme, parts.netloc, parts.path, parts.query)
                else:
                    uri = "{}://{}{}".format(parts.scheme, parts.netloc, parts.path)
                r = urllib.request.Request(uri)
                r.get_method = lambda: "HEAD"
                # Some servers (FusionForge, as used on Alioth) require that the
                # optional Accept header is set.
                r.add_header("Accept", "*/*")
                r.add_header("User-Agent", "bitbake/{}".format(bb.__version__))
                def add_basic_auth(login_str, request):
                    '''Adds Basic auth to http request, pass in login:password as string'''
                    import base64
                    encodeuser = base64.b64encode(login_str.encode('utf-8')).decode("utf-8")
                    authheader = "Basic %s" % encodeuser
                    r.add_header("Authorization", authheader)

                if ud.user and ud.pswd:
                    add_basic_auth(ud.user + ':' + ud.pswd, r)

                try:
                    import netrc
                    # Explicit path: skip the owner check, which fails under
                    # pseudo where getuid() is 0
                    netrc_path = os.path.join(os.path.expanduser("~"), ".netrc")
                    auth_data = netrc.netrc(netrc_path).authenticators(urllib.parse.urlparse(uri).hostname)
                    if auth_data:
                        login, _, password = auth_data
                        add_basic_auth("%s:%s" % (login, password), r)
                except (FileNotFoundError, netrc.NetrcParseError):
                    pass

                with opener.open(r, timeout=100) as response:
                    pass
            except (urllib.error.URLError, OSError, http.client.RemoteDisconnected) as e:
                if try_again and getattr(e, 'code', None) != 404:
                    logger.debug2("checkstatus: trying again after exception %s" % str(e))
                    return self.checkstatus(fetch, ud, d, False)
                else:
                    # debug for now to avoid spamming the logs in e.g. remote sstate searches
                    logger.debug2("checkstatus() urlopen failed for %s: %s" % (uri, e))
                    if "Bad file descriptor" in str(e):
                        files = os.listdir("/proc/self/fd")
                        logger.warn("listing of /proc/self/fd (%d):" % len(files) + str(files))
                        logger.warn("lsof output: " + subprocess.check_output(["lsof", "-p", str(os.getpid())]))
                        logger.warn("checkstatus() urlopen failed for %s: %s" % (uri, e))
                    return False

        return True

    def _parse_path(self, regex, s):
        """
        Find and group name, version and archive type in the given string s
        """

        m = regex.search(s)
        if m:
            pname = ''
            pver = ''
            ptype = ''

            mdict = m.groupdict()
            if 'name' in mdict.keys():
                pname = mdict['name']
            if 'pver' in mdict.keys():
                pver = mdict['pver']
            if 'type' in mdict.keys():
                ptype = mdict['type']

            bb.debug(3, "_parse_path: %s, %s, %s" % (pname, pver, ptype))

            return (pname, pver, ptype)

        return None

    def _modelate_version(self, version):
        if version[0] in ['.', '-']:
            if version[1].isdigit():
                version = version[1] + version[0] + version[2:len(version)]
            else:
                version = version[1:len(version)]

        version = re.sub('-', '.', version)
        version = re.sub('_', '.', version)
        version = re.sub('(rc)+', '.1000.', version)
        version = re.sub('(beta)+', '.100.', version)
        version = re.sub('(alpha)+', '.10.', version)
        if version[0] == 'v':
            version = version[1:len(version)]
        return version

    def _vercmp(self, old, new):
        """
        Check whether 'new' is newer than 'old' version. We use existing vercmp() for the
        purpose. PE is cleared in comparison as it's not for build, and PR is cleared too
        for simplicity as it's somehow difficult to get from various upstream format
        """

        (oldpn, oldpv, oldsuffix) = old
        (newpn, newpv, newsuffix) = new

        # Check for a new suffix type that we have never heard of before
        if newsuffix:
            m = self.suffix_regex_comp.search(newsuffix)
            if not m:
                bb.warn("%s has a possible unknown suffix: %s" % (newpn, newsuffix))
                return False

        # Not our package so ignore it
        if oldpn != newpn:
            return False

        oldpv = self._modelate_version(oldpv)
        newpv = self._modelate_version(newpv)

        return bb.utils.vercmp(("0", oldpv, ""), ("0", newpv, ""))

    def _fetch_index(self, uri, ud, d):
        """
        Run fetch checkstatus to get directory information
        """
        with tempfile.TemporaryDirectory(prefix="wget-index-") as workdir, tempfile.NamedTemporaryFile(dir=workdir, prefix="wget-listing-") as f:
            fetchcmd = ud.basecmd + ["--output-document=%s" % f.name, uri]
            try:
                self._runwget(ud, d, fetchcmd, True, workdir=workdir)
                fetchresult = f.read()
            except bb.fetch.BBFetchException:
                fetchresult = ""

        return fetchresult

    def _check_latest_version(self, url, package, package_regex, current_version, ud, d, filter_regex=None):
        """
        Return the latest version of a package inside a given directory path
        If error or no version, return ""
        """
        valid = 0
        version = ['', '', '']

        bb.debug(3, "VersionURL: %s" % (url))
        soup = BeautifulSoup(self._fetch_index(url, ud, d), "html.parser", parse_only=SoupStrainer("a"))
        if not soup:
            bb.debug(3, "*** %s NO SOUP" % (url))
            return ""

        for line in soup.find_all('a', href=True):
            bb.debug(3, "line['href'] = '%s'" % (line['href']))
            bb.debug(3, "line = '%s'" % (str(line)))

            newver = self._parse_path(package_regex, line['href'])
            if not newver:
                newver = self._parse_path(package_regex, str(line))

            if newver:
                if filter_regex:
                    # filter_regex is derived from PV, and uses . as separator
                    # while upstream may be using _ as separator
                    if not re.match(filter_regex, re.sub('_', '.', newver[1])):
                        continue
                bb.debug(3, "Upstream version found: %s" % newver[1])
                if valid == 0:
                    version = newver
                    valid = 1
                elif self._vercmp(version, newver) < 0:
                    version = newver
                
        pupver = re.sub('_', '.', version[1])

        bb.debug(3, "*** %s -> UpstreamVersion = %s (CurrentVersion = %s)" %
                (package, pupver or "N/A", current_version[1]))

        if valid:
            return pupver

        return ""

    def _check_latest_version_by_dir(self, dirver, package, package_regex, current_version, ud, d, filter_regex=None):
        """
        Scan every directory in order to get upstream version.
        """
        version_dir = ['', '', '']
        version = ['', '', '']

        dirver_regex = re.compile(r"^(?P<pfx>\D*)(?P<ver>(\d+[\.\-_])*(\d+))$")
        s = dirver_regex.search(dirver)
        if s:
            version_dir[1] = s.group('ver')
        else:
            version_dir[1] = dirver

        dirs_uri = bb.fetch.encodeurl([ud.type, ud.host,
                ud.path.split(dirver)[0], ud.user, ud.pswd, {}])
        bb.debug(3, "DirURL: %s, %s" % (dirs_uri, package))

        soup = BeautifulSoup(self._fetch_index(dirs_uri, ud, d), "html.parser", parse_only=SoupStrainer("a"))
        if not soup:
            return version[1]

        for line in soup.find_all('a', href=True):
            s = dirver_regex.search(line['href'].strip("/"))
            if s:
                sver = s.group('ver')

                # When prefix is part of the version directory it need to
                # ensure that only version directory is used so remove previous
                # directories if exists.
                #
                # Example: pfx = '/dir1/dir2/v' and version = '2.5' the expected
                # result is v2.5.
                spfx = s.group('pfx').split('/')[-1]

                version_dir_new = ['', sver, '']
                if self._vercmp(version_dir, version_dir_new) <= 0:
                    dirver_new = spfx + sver
                    path = ud.path.replace(dirver, dirver_new, True) \
                        .split(package)[0]
                    uri = bb.fetch.encodeurl([ud.type, ud.host, path,
                        ud.user, ud.pswd, {}])

                    pupver = self._check_latest_version(uri,
                            package, package_regex, current_version, ud, d, filter_regex)
                    if pupver:
                        version[1] = pupver
                        version_dir = version_dir_new

        return version[1]

    def _init_regexes(self, package, ud, d):
        """
        Match as many patterns as possible such as:
                gnome-common-2.21.0.tar.gz (most common format)
                gtk+-2.90.1.tar.gz
                xf86-input-synaptics-12.6.9.tar.gz
                dri2proto-2.3.tar.gz
                blktool_4.orig.tar.gz
                libid3tag-0.15.1b.tar.gz
                unzip552.tar.gz
                icu4c-3_6-src.tgz
                genext2fs_1.3.orig.tar.gz
                gst-fluendo-mp3
        """
        # match most patterns which uses "-" as separator to version digits
        pn_prefix1 = r"[a-zA-Z][a-zA-Z0-9]*([-_][a-zA-Z]\w+)*\+?[-_]"
        # a loose pattern such as for unzip552.tar.gz
        pn_prefix2 = r"[a-zA-Z]+"
        # a loose pattern such as for 80325-quicky-0.4.tar.gz
        pn_prefix3 = r"[0-9]+[-]?[a-zA-Z]+"
        # Save the Package Name (pn) Regex for use later
        pn_regex = r"(%s|%s|%s)" % (pn_prefix1, pn_prefix2, pn_prefix3)

        # match version
        pver_regex = r"(([A-Z]*\d+[a-zA-Z]*[\.\-_]*)+)"

        # match arch
        parch_regex = "-source|_all_"

        # src.rpm extension was added only for rpm package. Can be removed if the rpm
        # packaged will always be considered as having to be manually upgraded
        psuffix_regex = r"(tar\.\w+|tgz|zip|xz|rpm|bz2|orig\.tar\.\w+|src\.tar\.\w+|src\.tgz|svnr\d+\.tar\.\w+|stable\.tar\.\w+|src\.rpm)"

        # match name, version and archive type of a package
        package_regex_comp = re.compile(r"(?P<name>%s?\.?v?)(?P<pver>%s)(?P<arch>%s)?[\.-](?P<type>%s$)"
                                                    % (pn_regex, pver_regex, parch_regex, psuffix_regex))
        self.suffix_regex_comp = re.compile(psuffix_regex)

        # compile regex, can be specific by package or generic regex
        pn_regex = d.getVar('UPSTREAM_CHECK_REGEX')
        if pn_regex:
            package_custom_regex_comp = re.compile(pn_regex)
        else:
            version = self._parse_path(package_regex_comp, package)
            if version:
                package_custom_regex_comp = re.compile(
                    r"(?P<name>%s)(?P<pver>%s)(?P<arch>%s)?[\.-](?P<type>%s)" %
                    (re.escape(version[0]), pver_regex, parch_regex, psuffix_regex))
            else:
                package_custom_regex_comp = None

        return package_custom_regex_comp

    def latest_versionstring(self, ud, d, filter_regex=None):
        """
        Manipulate the URL and try to obtain the latest package version

        sanity check to ensure same name and type.
        """
        if 'downloadfilename' in ud.parm:
            package = ud.parm['downloadfilename']
        else:
            package = ud.path.split("/")[-1]
        current_version = ['', d.getVar('PV'), '']

        """possible to have no version in pkg name, such as spectrum-fw"""
        if not re.search(r"\d+", package):
            current_version[1] = re.sub('_', '.', current_version[1])
            current_version[1] = re.sub('-', '.', current_version[1])
            bb.debug(3, "latest_versionstring: no version found in %s" % package)
            return (current_version[1], '')

        package_regex = self._init_regexes(package, ud, d)
        if package_regex is None:
            bb.warn("latest_versionstring: package %s don't match pattern" % (package))
            return ('', '')
        bb.debug(3, "latest_versionstring, regex: %s" % (package_regex.pattern))

        uri = ""
        regex_uri = d.getVar("UPSTREAM_CHECK_URI")
        if not regex_uri:
            path = ud.path.split(package)[0]

            # search for version matches on folders inside the path, like:
            # "5.7" in http://download.gnome.org/sources/${PN}/5.7/${PN}-${PV}.tar.gz
            dirver_regex = re.compile(r"(?P<dirver>[^/]*(\d+\.)*\d+([-_]r\d+)*)/")
            m = dirver_regex.findall(path)
            if m:
                pn = d.getVar('PN')
                dirver = m[-1][0]

                dirver_pn_regex = re.compile(r"%s\d?" % (re.escape(pn)))
                if not dirver_pn_regex.search(dirver):
                    return (self._check_latest_version_by_dir(dirver,
                        package, package_regex, current_version, ud, d, filter_regex), '')

            uri = bb.fetch.encodeurl([ud.type, ud.host, path, ud.user, ud.pswd, {}])
        else:
            uri = regex_uri

        return (self._check_latest_version(uri, package, package_regex,
                current_version, ud, d, filter_regex), '')
