#
# Lists of the ptest in meta-python, sorted into two sets by the time they take
# Please keep these sorted in alphabetical order
#
# A first pass at getting all meta-python recipes which inherit ptest
# meta_python_ptest_recipes=$(bitbake-layers show-recipes --recipes-only --layer meta-python --inherits ptest --bare | tr '\n' ' ' | pcregrep -o1 '^NOTE:.+===(.+)$')
#
# ptests which take less than ~30s each
PTESTS_FAST_META_PYTHON = "\
    python3-a2wsgi \
    python3-aiortsp \
    python3-appdirs \
    python3-ansicolors \
    python3-asgiref \
    python3-aspectlib \
    python3-asyncvarlink \
    python3-betamax \
    python3-bleak \
    python3-blinker \
    python3-breathe \
    python3-cachetools \
    python3-cbor2 \
    python3-charset-normalizer \
    python3-configobj \
    python3-construct \
    python3-covdefaults \
    python3-devtools \
    python3-genson \
    python3-invoke \
    python3-jdatetime \
    python3-jsbeautifier \
    python3-libevdev \
    python3-lorem \
    python3-odfpy \
    python3-olefile \
    python3-path \
    python3-pybcj \
    python3-pyconnman \
    python3-click \
    python3-dasbus \
    python3-dominate \
    python3-dnspython \
    python3-dpkt \
    python3-evdev \
    python3-execnet \
    python3-fastjsonschema \
    python3-fastnumbers \
    python3-filelock \
    python3-flask \
    python3-flexcache \
    python3-flexparser \
    python3-freezegun \
    python3-fsspec \
    python3-geojson \
    python3-glances \
    python3-google-auth-oauthlib \
    python3-gpiod \
    python3-gpt-image \
    python3-gunicorn \
    python3-h2 \
    python3-hpack \
    python3-html2text \
    python3-httptools \
    python3-hyperframe \
    python3-inflection \
    python3-inotify \
    python3-ipy \
    python3-iso3166 \
    python3-jdcal \
    python3-jsmin \
    python3-meteorjson-orjson \
    python3-msgpack \
    python3-multidict \
    python3-netaddr \
    python3-objgraph \
    python3-ordered-set \
    python3-outcome \
    python3-parse \
    python3-parse-type \
    python3-parsimonious \
    python3-pendulum \
    python3-platformdirs \
    python3-polyline \
    python3-portalocker \
    python3-portion \
    python3-precise-runner \
    python3-prettytable \
    python3-priority \
    python3-propcache \
    python3-pyais \
    python3-pydantic \
    python3-pydantic-core \
    python3-pyee \
    python3-pylint \
    python3-pytest-httpserver \
    python3-python-dotenv \
    python3-python-multipart \
    python3-ptyprocess \
    python3-py-cpuinfo \
    python3-pyasn1-modules \
    python3-pyasyncore \
    python3-pyroute2 \
    python3-pyserial \
    python3-pytest-env \
    python3-pytest-httpx \
    python3-pytest-mock \
    python3-pytest-picked \
    python3-pytest-sugar \
    python3-python-xmp-toolkit \
    python3-pytoml \
    python3-pytz \
    python3-pyyaml-include \
    python3-pydbus \
    python3-pyzipper \
    python3-pyzmq \
    python3-rapidjson \
    python3-requests-file \
    python3-requests-toolbelt \
    python3-rich-toolkit \
    python3-schedule \
    python3-screeninfo \
    python3-semver \
    python3-send2trash \
    python3-serpent \
    python3-service-identity \
    python3-setproctitle \
    python3-simple-websocket \
    python3-simpleeval \
    python3-six \
    python3-smpplib \
    python3-soupsieve \
    python3-sqlparse \
    python3-starlette \
    python3-striprtf \
    python3-tblib \
    python3-tenacity \
    python3-textparser \
    python3-time-machine \
    python3-tokenize-rt \
    python3-tomli-w \
    python3-trustme \
    python3-typeguard \
    python3-typing-inspection \
    python3-tzdata \
    python3-uinput \
    python3-ujson \
    python3-u-msgpack-python \
    python3-unidecode \
    python3-unidiff \
    python3-uritemplate \
    python3-validators \
    python3-varlink \
    python3-waitress \
    python3-wand \
    python3-wrapt \
    python3-wsproto \
    python3-xlrd \
    python3-xmltodict \
    python3-xxhash \
    python3-yarl \
    tomcli \
"

PTESTS_SLOW_META_PYTHON = "\
    python3-arrow \
    python3-asyncpg \
    python3-bumble \
    python3-contourpy \
    python3-discovery \
    python3-django \
    python3-ecdsa \
    python3-faker \
    python3-fastapi \
    python3-google-auth \
    python3-lz4 \
    python3-marshmallow \
    python3-meteorjson \
    python3-oletools \
    python3-orjson \
    python3-pika \
    python3-pikepdf \
    python3-pillow \
    python3-pint \
    python3-py7zr \
    python3-pycurl \
    python3-pykickstart \
    python3-pyppmd \
    python3-pyrate-limiter \
    python3-pyro5 \
    python3-pytest-localserver \
    python3-rarfile \
    python3-scrypt \
    python3-traitlets \
    python3-typer \
    python3-uvicorn \
    python3-yappi \
    python3-zeroconf \
"

PTESTS_PROBLEMS_META_PYTHON = "\
"

PTESTS_FAST_META_PYTHON:remove:libc-musl = "\
    python3-waitress \
"
PTESTS_PROBLEMS_META_PYTHON:append:libc-musl = "\
    python3-waitress \
"
