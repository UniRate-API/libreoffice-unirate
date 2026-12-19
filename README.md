# UniRate currency functions for LibreOffice Calc

A LibreOffice extension that adds live exchange-rate functions to Calc, powered by the [UniRate API](https://unirateapi.com):

| Function | Example | Result |
|---|---|---|
| `UNIRATE(from; to)` | `=UNIRATE("USD"; "EUR")` | current rate, e.g. `0.9342` |
| `UNIRATECONVERT(amount; from; to)` | `=UNIRATECONVERT(100; "USD"; "JPY")` | converted amount |

170+ currencies. Results are cached for 10 minutes per pair, so recalculating a sheet doesn't use up your quota. Both functions appear in the Function Wizard under *Financial*.

## Install

1. Download `unirate-calc-<version>.oxt` from [Releases](https://github.com/UniRate-API/libreoffice-unirate/releases).
2. Tools → Extension Manager → Add… → pick the file, restart LibreOffice.
3. Get a free API key at [unirateapi.com](https://unirateapi.com) and set it: Tools → Options → LibreOffice → Advanced → Open Expert Configuration, search `com.unirateapi.calc`, set `ApiKey`. (Or set the `UNIRATE_API_KEY` environment variable before starting LibreOffice.)

Requires LibreOffice 7.0+ with Python scripting (included in the official builds; on Debian/Ubuntu install `libreoffice-script-provider-python`). Endpoint reference: [unirateapi.com/apidocs](https://unirateapi.com/apidocs/).

## Build

```sh
unoidl-write $LO/program/types.rdb $LO/program/types/offapi.rdb src/idl/XUniRate.idl src/XUniRate.rdb
cd src && zip -r ../unirate-calc.oxt . -x 'idl/*'
```

## License

MIT
