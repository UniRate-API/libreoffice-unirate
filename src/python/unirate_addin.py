# UniRate Calc add-in: =UNIRATE(from; to) and =UNIRATECONVERT(amount; from; to)
# Data: UniRate API, https://unirateapi.com  (MIT License)
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

import uno
import unohelper
from com.sun.star.lang import XServiceInfo, IllegalArgumentException
try:
    from com.unirateapi.calc import XUniRate
except ImportError:  # unopkg registers the component before the type library is live
    class XUniRate:
        pass

IMPL_NAME = "com.unirateapi.calc.UniRateImpl"
SERVICES = ("com.sun.star.sheet.AddIn",)
API = "https://api.unirateapi.com/api/"
CODE = re.compile(r"^[A-Z0-9]{2,10}$")
CACHE_SECONDS = 600
_cache = {}


def _api_key(ctx):
    """Read the key from Tools > Options > LibreOffice > Advanced > Expert config
    (/com.unirateapi.calc.Settings/General/ApiKey)."""
    try:
        cp = ctx.ServiceManager.createInstanceWithContext(
            "com.sun.star.configuration.ConfigurationProvider", ctx)
        node = uno.createUnoStruct("com.sun.star.beans.PropertyValue")
        node.Name = "nodepath"
        node.Value = "/com.unirateapi.calc.Settings/General"
        access = cp.createInstanceWithArguments(
            "com.sun.star.configuration.ConfigurationAccess", (node,))
        key = (access.getByName("ApiKey") or "").strip()
    except Exception:
        key = ""
    return key or os.environ.get("UNIRATE_API_KEY", "").strip()


def _code(value):
    code = str(value or "").strip().upper()
    if not CODE.match(code):
        raise IllegalArgumentException("UniRate: invalid currency code %r" % value, None, 0)
    return code


def _get(ctx, path, params, field):
    key = _api_key(ctx)
    if not key:
        raise IllegalArgumentException(
            "UniRate: set the API key (free at https://unirateapi.com) in Expert Configuration "
            "com.unirateapi.calc.Settings > General > ApiKey", None, 0)
    query = urllib.parse.urlencode(dict(params, api_key=key))
    url = API + path + "?" + query
    hit = _cache.get(url)
    if hit and time.time() - hit[0] < CACHE_SECONDS:
        return hit[1]
    req = urllib.request.Request(url, headers={
        "Accept": "application/json", "User-Agent": "unirate-libreoffice/0.1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as e:
        msg = {401: "invalid API key", 403: "endpoint needs a paid plan",
               404: "unknown currency", 429: "rate limit reached"}.get(e.code, "HTTP %d" % e.code)
        raise IllegalArgumentException("UniRate: " + msg, None, 0)
    except (urllib.error.URLError, OSError, ValueError):
        raise IllegalArgumentException("UniRate: service unreachable", None, 0)
    value = float(data[field])
    _cache[url] = (time.time(), value)
    return value


class UniRateImpl(unohelper.Base, XUniRate, XServiceInfo):
    def __init__(self, ctx):
        self.ctx = ctx

    # XUniRate
    def unirate(self, fromCurrency, toCurrency):
        return _get(self.ctx, "rates", {"from": _code(fromCurrency), "to": _code(toCurrency)}, "rate")

    def unirateconvert(self, amount, fromCurrency, toCurrency):
        return _get(self.ctx, "convert", {"from": _code(fromCurrency), "to": _code(toCurrency),
                                          "amount": repr(float(amount))}, "result")

    # XServiceInfo
    def getImplementationName(self):
        return IMPL_NAME

    def supportsService(self, name):
        return name in SERVICES

    def getSupportedServiceNames(self):
        return SERVICES


g_ImplementationHelper = unohelper.ImplementationHelper()
g_ImplementationHelper.addImplementation(UniRateImpl, IMPL_NAME, SERVICES)
