#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: GPL-2.0-only
#

import logging
import pathlib

from bblayers.common import LayerPlugin

logger = logging.getLogger('bitbake-layers')

def plugin_init(plugins):
    return [
        ShowConfFilesPlugin(conf_type="machine"),
        ShowConfFilesPlugin(conf_type="distro"),
    ]

class ShowConfFilesPlugin(LayerPlugin):

    def __init__(self, conf_type):
        super().__init__()
        self.conf_type = conf_type

    def register_commands(self, sp):

        def do_show_conf_files(args):
            for layer_dir in self.bblayers:
                layer_name = self.get_layer_name(layer_dir)

                if args.layer and args.layer != layer_name:
                    continue

                for p in sorted(pathlib.Path(layer_dir).glob(f"conf/{self.conf_type}/*.conf")):
                    if args.bare:
                        logger.plain("%s" % (p.stem))
                    else:
                        logger.plain("%s (%s)" % (p.stem, layer_name))

        do_show_conf_files.__doc__ = f"List the {self.conf_type}s available in the currently configured layers."

        parser = self.add_command(sp, f"show-{self.conf_type}s", do_show_conf_files)

        parser.add_argument('-b', '--bare', help='output just the names, not the source layer', action='store_true')
        parser.add_argument('-l', '--layer', help='Limit to specified layer', default="")
