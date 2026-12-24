#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: GPL-2.0-only
#
# This file contains common functions for the fitimage generation

import os
import shlex
import subprocess
import bb

class ItsNode:
    INDENT_SIZE = 8

    def __init__(self, name, parent_node, sub_nodes=None, properties=None):
        self.name = name
        self.parent_node = parent_node

        self.sub_nodes = []
        if sub_nodes:
            self.sub_nodes = sub_nodes

        self.properties = {}
        if properties:
            self.properties = properties

        if parent_node:
            parent_node.add_sub_node(self)

    def add_sub_node(self, sub_node):
        self.sub_nodes.append(sub_node)

    def add_property(self, key, value):
        self.properties[key] = value

    def emit(self, f, indent):
        indent_str_name = " " * indent
        indent_str_props = " " * (indent + self.INDENT_SIZE)
        f.write("%s%s {\n" % (indent_str_name, self.name))
        for key, value in self.properties.items():
            bb.debug(1, "key: %s, value: %s" % (key, str(value)))
            # Single integer: <0x12ab>
            if isinstance(value, int):
                f.write(indent_str_props + key + ' = <0x%x>;\n' % value)
            # list of strings: "string1", "string2" or integers: <0x12ab 0x34cd>
            elif isinstance(value, list):
                if len(value) == 0:
                    f.write(indent_str_props + key + ' = "";\n')
                elif isinstance(value[0], int):
                    list_entries = ' '.join('0x%x' % entry for entry in value)
                    f.write(indent_str_props + key + ' = <%s>;\n' % list_entries)
                else:
                    list_entries = ', '.join('"%s"' % entry for entry in value)
                    f.write(indent_str_props + key + ' = %s;\n' % list_entries)
            elif isinstance(value, str):
                # path: /incbin/("path/to/file")
                if key in ["data"] and value.startswith('/incbin/('):
                    f.write(indent_str_props + key + ' = %s;\n' % value)
                # Integers which are already string formatted
                elif value.startswith("<") and value.endswith(">"):
                    f.write(indent_str_props + key + ' = %s;\n' % value)
                else:
                    f.write(indent_str_props + key + ' = "%s";\n' % value)
            else:
                bb.fatal("%s has unexpexted data type." % str(value))
        for sub_node in self.sub_nodes:
            sub_node.emit(f, indent + self.INDENT_SIZE)
        f.write(indent_str_name + '};\n')

class ItsNodeImages(ItsNode):
    def __init__(self, parent_node):
        super().__init__("images", parent_node)

class ItsNodeConfigurations(ItsNode):
    def __init__(self, parent_node):
        super().__init__("configurations", parent_node)

class ItsNodeHash(ItsNode):
    def __init__(self, name, parent_node, algo, opt_props=None):
        properties = {
            "algo": algo
        }
        if opt_props:
            properties.update(opt_props)
        super().__init__(name, parent_node, None, properties)

class ItsImageSignature(ItsNode):
    def __init__(self, name, parent_node, algo, keyname, opt_props=None):
        properties = {
            "algo": algo,
            "key-name-hint": keyname
        }
        if opt_props:
            properties.update(opt_props)
        super().__init__(name, parent_node, None, properties)

class ItsNodeImage(ItsNode):
    def __init__(self, name, parent_node, description, type, compression, sub_nodes=None, opt_props=None):
        properties = {
            "description": description,
            "type": type,
            "compression": compression,
        }
        if opt_props:
            properties.update(opt_props)
        super().__init__(name, parent_node, sub_nodes, properties)

class ItsNodeDtb(ItsNodeImage):
    def __init__(self, name, parent_node, description, type, compression,
                 sub_nodes=None, opt_props=None, compatible=None):
        super().__init__(name, parent_node, description, type, compression, sub_nodes, opt_props)
        self.compatible = compatible

class ItsNodeDtbAlias(ItsNode):
    """Additional Configuration Node for a DTB

    Symlinks pointing to a DTB file are handled by an addtitional
    configuration node referring to another DTB image node.
    """
    def __init__(self, name, alias_name, compatible=None):
        super().__init__(name, parent_node=None, sub_nodes=None, properties=None)
        self.alias_name = alias_name
        self.compatible = compatible

class ItsNodeConfigurationSignature(ItsNode):
    def __init__(self, name, parent_node, algo, keyname, opt_props=None):
        properties = {
            "algo": algo,
            "key-name-hint": keyname
        }
        if opt_props:
            properties.update(opt_props)
        super().__init__(name, parent_node, None, properties)

class ItsNodeConfiguration(ItsNode):
    def __init__(self, name, parent_node, description, sub_nodes=None, opt_props=None):
        properties = {
            "description": description,
        }
        if opt_props:
            properties.update(opt_props)
        super().__init__(name, parent_node, sub_nodes, properties)

class ItsNodeRootKernel(ItsNode):
    """Create FIT images for the kernel

    One or more kernels can be added to the FIT image along with 0 or more
    device trees and 0 or 1 ramdisk. The first kernel added is the default
    kernel referenced by the automatically generated configurations.
    Additional configurations referring to other kernels can be added with
    fitimage_emit_section_config_custom().

    If a device tree included in the FIT image, the default configuration is the
    firt DTB. If there is no dtb present than the default configuation the kernel.
    """
    def __init__(self, description, address_cells, host_prefix, arch, fit_os, conf_prefix,
                 sign_enable=False, sign_keydir=None,
                 mkimage=None, mkimage_dtcopts=None,
                 mkimage_extra_opts=None,
                 mkimage_sign=None, mkimage_sign_args=None,
                 hash_algo=None, sign_algo=None, pad_algo=None,
                 sign_keyname_conf=None,
                 sign_individual=False, sign_keyname_img=None):
        props = {
            "description": description,
            "#address-cells": f"<{address_cells}>"
        }
        super().__init__("/", None, None, props)
        self.images = ItsNodeImages(self)
        self.configurations = ItsNodeConfigurations(self)

        self._host_prefix = host_prefix
        self._arch = arch
        self._os = fit_os
        self._conf_prefix = conf_prefix

        # Signature related properties
        self._sign_enable = sign_enable
        self._sign_keydir = sign_keydir
        self._mkimage = mkimage
        self._mkimage_dtcopts = mkimage_dtcopts
        self._mkimage_extra_opts = shlex.split(mkimage_extra_opts) if mkimage_extra_opts else []
        self._mkimage_sign = mkimage_sign
        self._mkimage_sign_args = mkimage_sign_args
        self._hash_algo = hash_algo
        self._sign_algo = sign_algo
        self._pad_algo = pad_algo
        self._sign_keyname_conf = sign_keyname_conf
        self._sign_individual = sign_individual
        self._sign_keyname_img = sign_keyname_img
        self._sanitize_sign_config()

        self._dtbs = []
        self._dtb_alias = []
        # DTB ids as passed to fitimage_emit_section_dtb(_alias) mapped to their nodes
        self._dtbs_by_id = {}
        self._default_conf = None
        self._kernels = {}
        self._ramdisk = None
        self._bootscr = None
        self._setup = None
        self._loadables = []

    def _sanitize_sign_config(self):
        if self._sign_enable:
            if not self._hash_algo:
                bb.fatal("FIT image signing is enabled but no hash algorithm is provided.")
            if not self._sign_algo:
                bb.fatal("FIT image signing is enabled but no signature algorithm is provided.")
            if not self._pad_algo:
                bb.fatal("FIT image signing is enabled but no padding algorithm is provided.")
            if not self._sign_keyname_conf:
                bb.fatal("FIT image signing is enabled but no configuration key name is provided.")
            if self._sign_individual and not self._sign_keyname_img:
                bb.fatal("FIT image signing is enabled for individual images but no image key name is provided.")

    def write_its_file(self, itsfile):
        if self._default_conf:
            self.configurations.add_property('default', self._default_conf)
        with open(itsfile, 'w') as f:
            f.write("/dts-v1/;\n\n")
            self.emit(f, 0)

    def _check_image_id_unique(self, image_id):
        if any(node.name == image_id for node in self.images.sub_nodes):
            bb.fatal("Image node '%s' already exists in the ITS file." % image_id)

    def its_add_node_image(self, image_id, description, image_type, compression, opt_props):
        self._check_image_id_unique(image_id)
        image_node = ItsNodeImage(
            image_id,
            self.images,
            description,
            image_type,
            compression,
            opt_props=opt_props
        )
        if self._hash_algo:
            ItsNodeHash(
                "hash-1",
                image_node,
                self._hash_algo
            )
        if self._sign_individual:
            ItsImageSignature(
                "signature-1",
                image_node,
                f"{self._hash_algo},{self._sign_algo}",
                self._sign_keyname_img
            )
        return image_node

    def its_add_node_dtb(self, image_id, description, image_type, compression, opt_props, compatible):
        self._check_image_id_unique(image_id)
        dtb_node = ItsNodeDtb(
            image_id,
            self.images,
            description,
            image_type,
            compression,
            opt_props=opt_props,
            compatible=compatible
        )
        if self._hash_algo:
            ItsNodeHash(
                "hash-1",
                dtb_node,
                self._hash_algo
            )
        if self._sign_individual:
            ItsImageSignature(
                "signature-1",
                dtb_node,
                f"{self._hash_algo},{self._sign_algo}",
                self._sign_keyname_img
            )
        return dtb_node

    def fitimage_emit_section_kernel(self, kernel_id, kernel_path, compression,
        load, entrypoint, mkimage_kernel_type, entrysymbol=None, description="Linux kernel"):
        """Emit the fitImage ITS kernel section"""
        if kernel_id in self._kernels:
            bb.fatal("Kernel section '%s' already exists in the ITS file." % kernel_id)
        if entrysymbol:
            result = subprocess.run([self._host_prefix + "nm", "vmlinux"], capture_output=True, text=True)
            for line in result.stdout.splitlines():
                parts = line.split()
                if len(parts) == 3 and parts[2] == entrysymbol:
                    entrypoint = "<0x%s>" % parts[0]
                    break
        opt_props = {
            "data": '/incbin/("' + kernel_path + '")',
            "arch": self._arch,
            "os": self._os,
        }
        if load:
            opt_props["load"] = f"<{load}>"
        if entrypoint:
            opt_props["entry"] = f"<{entrypoint}>"

        kernel_node = self.its_add_node_image(
            kernel_id,
            description,
            mkimage_kernel_type,
            compression,
            opt_props,
        )
        self._kernels[kernel_id] = kernel_node

    def fitimage_emit_section_dtb(self, dtb_id, dtb_path, dtb_loadaddress=None,
                                  dtbo_loadaddress=None, add_compatible=False):
        """Emit the fitImage ITS DTB section"""
        if dtb_id in self._dtbs_by_id:
            bb.fatal("DTB '%s' already exists in the ITS file." % dtb_id)
        load=None
        dtb_ext = os.path.splitext(dtb_path)[1]
        if dtb_ext == ".dtbo":
            if dtbo_loadaddress:
                load = dtbo_loadaddress
        elif dtb_loadaddress:
            load = dtb_loadaddress

        opt_props = {
            "data": '/incbin/("' + dtb_path + '")',
            "arch": self._arch
        }
        if load:
            opt_props["load"] = f"<{load}>"

        # Preserve the DTB's compatible string to be added to the configuration node
        compatible = None
        if add_compatible:
            compatible = get_compatible_from_dtb(dtb_path)

        dtb_node = self.its_add_node_dtb(
            "fdt-" + dtb_id,
            "Flattened Device Tree blob",
            "flat_dt",
            "none",
            opt_props,
            compatible
        )
        self._dtbs.append(dtb_node)
        self._dtbs_by_id[dtb_id] = dtb_node

    def fitimage_emit_section_dtb_alias(self, dtb_alias_id, dtb_path, add_compatible=False):
        """Add a configuration node referring to another DTB"""
        if dtb_alias_id in self._dtbs_by_id:
            bb.fatal("DTB '%s' already exists in the ITS file." % dtb_alias_id)
        # Preserve the DTB's compatible string to be added to the configuration node
        compatible = None
        if add_compatible:
            compatible = get_compatible_from_dtb(dtb_path)

        dtb_id = os.path.basename(dtb_path)
        dtb_alias_node = ItsNodeDtbAlias("fdt-" + dtb_id, dtb_alias_id, compatible)
        self._dtb_alias.append(dtb_alias_node)
        self._dtbs_by_id[dtb_alias_id] = dtb_alias_node

    def fitimage_emit_section_boot_script(self, bootscr_id, bootscr_path):
        """Emit the fitImage ITS u-boot script section"""
        if self._bootscr:
            bb.fatal("U-boot script section already exists in the ITS file.")
        bootscr_node = self.its_add_node_image(
            bootscr_id,
            "U-boot script",
            "script",
            "none",
            {
                "data": '/incbin/("' + bootscr_path + '")',
                "arch": self._arch,
                "type": "script"
            }
        )
        self._bootscr = bootscr_node

    def fitimage_emit_section_setup(self, setup_id, setup_path):
        """Emit the fitImage ITS setup section"""
        if self._setup:
            bb.fatal("Setup section already exists in the ITS file.")
        load = "<0x00090000>"
        entry = "<0x00090000>"
        setup_node = self.its_add_node_image(
            setup_id,
            "Linux setup.bin",
            "x86_setup",
            "none",
            {
                "data": '/incbin/("' + setup_path + '")',
                "arch": self._arch,
                "os": self._os,
                "load": load,
                "entry": entry
            }
        )
        self._setup = setup_node

    def fitimage_emit_section_ramdisk(self, ramdisk_id, ramdisk_path, description="ramdisk", load=None, entry=None):
        """Emit the fitImage ITS ramdisk section"""
        if self._ramdisk:
            bb.fatal("Ramdisk section already exists in the ITS file.")
        opt_props = {
            "data": '/incbin/("' + ramdisk_path + '")',
            "type": "ramdisk",
            "arch": self._arch,
            "os": self._os,
        }
        if load:
            opt_props["load"] = f"<{load}>"
        if entry:
            opt_props["entry"] = f"<{entry}>"

        ramdisk_node = self.its_add_node_image(
            ramdisk_id,
            description,
            "ramdisk",
            "none",
            opt_props
        )
        self._ramdisk = ramdisk_node

    def fitimage_emit_section_loadable(self, name, filepath, type=None, description=None, compression=None, arch=None, fit_os=None, load=None, entry=None):
        """Emit one fitImage ITS loadable section"""
        opt_props = {
            "data": '/incbin/("' + filepath + '")',
            "arch": arch if arch is not None else self._arch,
        }


        if fit_os:
            opt_props["os"] = fit_os
        if load:
            opt_props["load"] = f"<{load}>"
        if entry:
            opt_props["entry"] = f"<{entry}>"

        loadable_node = self.its_add_node_image(
            name,
            description if description is not None else name,
            type if type is not None else "firmware",
            compression if compression is not None else "none",
            opt_props
        )

        self._loadables.append(loadable_node)

    def _fitimage_emit_one_section_config(self, conf_node_name, dtb=None, kernel=None):
        """Emit the fitImage ITS configuration section"""
        opt_props = {}
        conf_desc = []
        sign_entries = []
        include_kernel = 1
        include_loadables = 1

        # DTBO configuration sections do not include kernel/loadables properties
        if dtb and os.path.splitext(dtb.name)[1] == ".dtbo":
            include_kernel = 0
            include_loadables = 0

        selected_kernel = kernel if kernel is not None else next(iter(self._kernels.values()), None)

        if selected_kernel and include_kernel:
            conf_desc.append("Linux kernel")
            opt_props["kernel"] = selected_kernel.name
            if self._sign_enable:
                sign_entries.append("kernel")

        if dtb:
            conf_desc.append("FDT blob")
            opt_props["fdt"] = dtb.name
            if dtb.compatible:
                opt_props["compatible"] = dtb.compatible
            if self._sign_enable:
                sign_entries.append("fdt")

        if self._ramdisk:
            conf_desc.append("ramdisk")
            opt_props["ramdisk"] = self._ramdisk.name
            if self._sign_enable:
                sign_entries.append("ramdisk")

        if self._bootscr:
            conf_desc.append("u-boot script")
            opt_props["script"] = self._bootscr.name
            if self._sign_enable:
                sign_entries.append("script")

        if self._setup:
            conf_desc.append("setup")
            opt_props["setup"] = self._setup.name
            if self._sign_enable:
                sign_entries.append("setup")

        if len(self._loadables) > 0 and include_loadables:
            conf_desc.append("loadables")
            opt_props["loadables"] = [ loadable.name for loadable in self._loadables ]
            if self._sign_enable:
                sign_entries.append("loadables")

        # First added configuration is the default configuration
        default_flag = "0"
        if len(self.configurations.sub_nodes) == 0:
            default_flag = "1"

        conf_node = ItsNodeConfiguration(
            conf_node_name,
            self.configurations,
            f"{default_flag} {', '.join(conf_desc)}",
            opt_props=opt_props
        )
        if self._hash_algo and not self._sign_enable:
            ItsNodeHash(
                "hash-1",
                conf_node,
                self._hash_algo
            )
        if self._sign_enable:
            ItsNodeConfigurationSignature(
                "signature-1",
                conf_node,
                f"{self._hash_algo},{self._sign_algo}",
                self._sign_keyname_conf,
                opt_props={
                    "padding": self._pad_algo,
                    "sign-images": sign_entries
                }
            )

    def fitimage_emit_section_config(self, default_dtb_image=None, mappings=None):
        if self.configurations.sub_nodes:
            bb.fatal("Standard FIT configurations must be emitted before custom configurations")

        if self._dtbs:
            dtb_extra_confs = []
            dtb_confs = {}
            if mappings:
                for mapping in mappings.split():
                    try:
                        mapping_type, dtb_name, alt_name = mapping.split(':')
                    except ValueError:
                        bb.fatal("FIT configuration mapping '%s' is invalid. Expected format: 'mapping_type:dtb_name:alternative_name'" % mapping)
                    if mapping_type == "dtb-conf":
                        if dtb_name in dtb_confs:
                            bb.fatal("FIT configuration mapping 'dtb-conf:%s' specified multiple times" % dtb_name)
                        dtb_confs[dtb_name] = alt_name
                    elif mapping_type == "dtb-extra-conf":
                        dtb_extra_confs.append((dtb_name, alt_name))
                    else:
                        bb.fatal("FIT configuration mapping-type '%s' is invalid" % mapping_type)

            # Process regular DTBs
            for dtb in self._dtbs:
                dtb_name = dtb.name
                if dtb.name.startswith("fdt-"):
                    dtb_name = dtb.name[len("fdt-"):]

                dtb_renamed = dtb_name
                if dtb_name in dtb_confs:
                    dtb_renamed = dtb_confs.pop(dtb_name)
                self._fitimage_emit_one_section_config(self._conf_prefix + dtb_renamed, dtb)

                # Process extra configurations for this DTB
                for dtb_extra_name, dtb_extra_alias in dtb_extra_confs[:]:
                    if dtb_name == dtb_extra_name:
                        dtb_extra_confs.remove((dtb_extra_name, dtb_extra_alias))
                        self._fitimage_emit_one_section_config(self._conf_prefix + dtb_extra_alias, dtb)

            # Process external DTB sym-link aliases
            for dtb_alias in self._dtb_alias:
                alias_name = dtb_alias.alias_name
                dtb_renamed = alias_name
                if alias_name in dtb_confs:
                    dtb_renamed = dtb_confs.pop(alias_name)
                self._fitimage_emit_one_section_config(self._conf_prefix + dtb_renamed, dtb_alias)

                # Process extra configurations for this DTB alias
                for dtb_extra_name, dtb_extra_alias in dtb_extra_confs[:]:
                    if alias_name == dtb_extra_name:
                        dtb_extra_confs.remove((dtb_extra_name, dtb_extra_alias))
                        self._fitimage_emit_one_section_config(self._conf_prefix + dtb_extra_alias, dtb_alias)

            # Verify all mappings were used
            if dtb_confs or dtb_extra_confs:
                unused_conf = (
                    ["dtb-conf:%s:%s" % (name, alt) for name, alt in dtb_confs.items()] +
                    ["dtb-extra-conf:%s:%s" % (name, alias) for name, alias in dtb_extra_confs]
                )
                bb.fatal("FIT configuration mapping(s) not matched with any DTB: %s" % ', '.join(unused_conf))
        else:
            # Without DTBs, emit one configuration for the default kernel
            self._fitimage_emit_one_section_config(self._conf_prefix + "1")

        # The caller must emit standard configurations before custom ones.
        # The first configuration is the default unless overridden by
        # default_dtb_image or a later call to fitimage_set_default_config().
        default_conf = self.configurations.sub_nodes[0].name
        if default_dtb_image and self._dtbs:
            default_conf = self._conf_prefix + default_dtb_image
        self._default_conf = default_conf

    def fitimage_emit_section_config_custom(self, conf_id, kernel_id=None, dtb_id=None):
        """Emit an additional configuration node for a specific kernel and optional DTB

        kernel_id is the name of a kernel image node, the default kernel is used if not set.
        dtb_id is the id passed to fitimage_emit_section_dtb or fitimage_emit_section_dtb_alias.
        """
        conf_node_name = self._conf_prefix + conf_id
        if any(conf.name == conf_node_name for conf in self.configurations.sub_nodes):
            bb.fatal("FIT configuration '%s' already exists in the ITS file." % conf_node_name)

        kernel = None
        if kernel_id:
            kernel = self._kernels.get(kernel_id)
            if not kernel:
                bb.fatal("FIT configuration '%s' refers to unknown kernel '%s'. Available kernels: %s" %
                         (conf_node_name, kernel_id, ' '.join(self._kernels)))

        dtb = None
        if dtb_id:
            dtb = self._dtbs_by_id.get(dtb_id)
            if not dtb:
                bb.fatal("FIT configuration '%s' refers to unknown DTB '%s'. Available DTBs: %s" %
                         (conf_node_name, dtb_id, ' '.join(self._dtbs_by_id)))

        if kernel_id and dtb and os.path.splitext(dtb.name)[1] == ".dtbo":
            bb.fatal(
                "FIT configuration '%s' cannot select kernel '%s' "
                "with device tree overlay '%s'" %
                (conf_node_name, kernel_id, dtb_id)
            )

        self._fitimage_emit_one_section_config(conf_node_name, dtb, kernel)

    def fitimage_set_default_config(self, conf_id):
        """Select the default configuration, overriding the one chosen by fitimage_emit_section_config"""
        conf_node_name = self._conf_prefix + conf_id
        if not any(conf.name == conf_node_name for conf in self.configurations.sub_nodes):
            bb.fatal("FIT default configuration '%s' does not exist. Available configurations: %s" %
                     (conf_node_name, ' '.join(conf.name for conf in self.configurations.sub_nodes)))
        self._default_conf = conf_node_name

    def run_mkimage_assemble(self, itsfile, fitfile):
        cmd = [
            self._mkimage,
            *self._mkimage_extra_opts,
            '-f', itsfile,
            fitfile
        ]
        if self._mkimage_dtcopts:
            cmd.insert(1, '-D')
            cmd.insert(2, self._mkimage_dtcopts)
        try:
            subprocess.run(cmd, check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            bb.fatal(f"Command '{' '.join(cmd)}' failed with return code {e.returncode}\nstdout: {e.stdout.decode()}\nstderr: {e.stderr.decode()}\nitsflile: {os.path.abspath(itsfile)}")

    def _check_sign_key_files(self, key_path, algo):
        """Validate key files expected by mkimage for the selected algorithm"""
        algo_parts = [p.strip().lower() for p in algo.split(',')]
        is_ecdsa = any(p.startswith('ecdsa') for p in algo_parts)

        if is_ecdsa:
            if not os.path.exists(key_path + '.pem'):
                bb.fatal("ECDSA signing requires '%s.pem'" % key_path)
        else:
            if not os.path.exists(key_path + '.key'):
                bb.fatal("%s.key (private key) does not exist" % key_path)
            # public key is only necessary when passing -K option to mkimage
            if not os.path.exists(key_path + '.crt'):
                bb.debug(1, "%s.crt (public key) does not exist" % key_path)

    def run_mkimage_sign(self, fitfile):
        if not self._sign_enable:
            bb.debug(1, "FIT image signing is disabled. Skipping signing.")
            return

        # Some sanity checks because mkimage exits with 0 also without needed keys.
        # If the keydir is a PKCS#11 URI, skip this check.
        if not self._sign_keydir.startswith('pkcs11:'):
            sign_key_path = os.path.join(self._sign_keydir, self._sign_keyname_conf)
            self._check_sign_key_files(sign_key_path, self._sign_algo)
            if self._sign_individual:
                sign_key_img_path = os.path.join(self._sign_keydir, self._sign_keyname_img)
                self._check_sign_key_files(sign_key_img_path, self._sign_algo)

        cmd = [
            self._mkimage_sign,
            '-F',
            '-k', self._sign_keydir,
            '-r', fitfile
        ]
        if self._mkimage_dtcopts:
            cmd.extend(['-D', self._mkimage_dtcopts])
        if self._mkimage_sign_args:
            cmd.extend(shlex.split(self._mkimage_sign_args))
        try:
            subprocess.run(cmd, check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            bb.fatal(f"Command '{' '.join(cmd)}' failed with return code {e.returncode}\nstdout: {e.stdout.decode()}\nstderr: {e.stderr.decode()}")


def symlink_points_below(file_or_symlink, expected_parent_dir):
    """returns symlink destination if it points below directory"""
    file_path = os.path.join(expected_parent_dir, file_or_symlink)
    if not os.path.islink(file_path):
        return None

    realpath = os.path.relpath(os.path.realpath(file_path), expected_parent_dir)
    if realpath.startswith(".."):
        return None

    return realpath

def get_compatible_from_dtb(dtb_path, fdtget_path="fdtget"):
    compatible = None
    cmd = [fdtget_path, "-t", "s", dtb_path, "/", "compatible"]
    try:
        ret = subprocess.run(cmd, check=True, capture_output=True, text=True)
        compatible = ret.stdout.strip().split()
    except subprocess.CalledProcessError:
        compatible = None
    return compatible
