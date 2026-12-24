#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: GPL-2.0-only
#

import json
import oe.maketype

def typed_value(key, d):
    """
    Construct a value for the specified metadata variable, using its flags
    to determine the type and parameters for construction.

    For example, consider the following definition for ``FOO``::

        FOO = "\\
            /path/to/one \\
            /path/to/two \\
            /path/to/three \\
        "
        FOO[type] = "list"

    Then this value can be iterated as follows:

    .. code-block:: python

       for line in oe.data.typed_value("FOO", d):
           # ...

    Take ``key`` as the variable name and return the object, for which the
    type depends on the ``type`` variable flag of the variable.

    See :py:mod:`oe.types` for more information on OpenEmbedded types.
    """

    var_type = d.getVarFlag(key, 'type')
    flags = d.getVarFlags(key)
    if flags is not None:
        flags = dict((flag, d.expand(value))
                     for flag, value in list(flags.items()))
    else:
        flags = {}

    value = d.getVar(key)
    if value is None:
        value = ''

    try:
        return oe.maketype.create(value, var_type, **flags)
    except (TypeError, ValueError) as exc:
        bb.msg.fatal("Data", "%s: %s" % (key, str(exc)))

def export2json(d, json_file, expand=True, searchString="",replaceString=""):
    data2export = {}
    keys2export = []

    for key in d.keys():
        if key.startswith("_"):
            continue
        elif key.startswith("BB"):
            continue
        elif key.startswith("B_pn"):
            continue
        elif key.startswith("do_"):
            continue
        elif d.getBoolFlag(key, "func"):
            continue

        keys2export.append(key)

    for key in keys2export:
        try:
            value = d.getVar(key, expand)
            if isinstance(value, bool):
                # Booleans are written as JSON booleans (AI-generated, Claude Opus 5.5)
                data2export[key] = value
            else:
                data2export[key] = value.replace(searchString,replaceString)
        except bb.data_smart.ExpansionError:
            data2export[key] = ''
        except AttributeError:
            pass

    with open(json_file, "w") as f:
        json.dump(data2export, f, skipkeys=True, indent=4, sort_keys=True)
