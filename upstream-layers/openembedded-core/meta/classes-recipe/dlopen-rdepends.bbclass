# Generate RDEPENDS based on .note.dlopen entries in ELF files,
# as described in this specification:
#
# https://uapi-group.org/specifications/specs/elf_dlopen_metadata/
#
# As the sonames are looked up in the pkgdata shlibs files, the
# providers of the libraries must be in DEPENDS.

PACKAGEFUNCS =+ "package_generate_dlopen_deps"

# List of feature names to ignore when generating dependencies
DLOPEN_DEPENDS_IGNORE_FEATURES ?= ""

python package_generate_dlopen_deps() {
    import os, struct, json

    def extract_segment(filename, segment):
        """
        Return the named segment from the ELF.
        """
        import tempfile, subprocess

        with tempfile.NamedTemporaryFile() as f:
            try:
                cmd = [d.getVar("OBJCOPY"), "--dump-section", f"{segment}={f.name}", filename]
                subprocess.run(cmd, check=True)
                with open(f.name, "rb") as f2:
                    return f2.read()
            except subprocess.CalledProcessError as e:
                # binutils-objcopy has 0 exit code if the segment can't be found, but llvm-objcopy
                # does not. Assume the failure isn't critical and ignore errors.
                if e.returncode == 1:
                    return b""
                raise e

    def parse(buffer, is_little):
        deps = []
        offset = 0
        while offset < len(buffer):
            format = f"{'<' if is_little else '>'}iii"
            name_size, desc_size, note_type = struct.unpack_from(format, buffer, offset)
            offset += struct.calcsize(format)

            format = f"{name_size}s0i{desc_size}s0i"
            if note_type == 0x407c0c0a:
                name_b, desc_b = struct.unpack_from(format, buffer, offset)
                name = name_b.strip(b"\x00").decode("ascii")
                if name == "FDO":
                    desc = desc_b.strip(b"\x00").decode("utf-8")
                    deps.append(*json.loads(desc))
            offset += struct.calcsize(format)
        return deps

    dep_map = {
        "required": "RDEPENDS",
        "recommended": "RRECOMMENDS",
        "suggested": "RRECOMMENDS"
    }

    shlibs = oe.package.read_shlib_providers(d)
    feature_ignores = d.getVar("DLOPEN_DEPENDS_IGNORE_FEATURES").split()

    for pkg, files in pkgfiles.items():
        # Skip -dbg packages as we won't need to generate dependencies for those
        # but scanning can take time
        if pkg.endswith("-dbg"):
            continue

        found = set()
        for f in files:
            # Skip symlinks, inspect executables and shared libraries.
            if cpath.islink(f):
                continue

            # Scan shared libraries and executable files for dlopen notes.
            if cpath.is_executable(f) or ".so." in os.path.basename(f) or f.endswith(".so"):
                try:
                    elf = oe.qa.ELFFile(f)
                    elf.open()
                    for dep in parse(extract_segment(f, ".note.dlopen"), elf.isLittleEndian()):
                        # If a feature name is specified, check the ignore list
                        if "feature" in dep and dep["feature"] in feature_ignores:
                            bb.note("f{pkg}: ignoring .note.dlopen feature {dep['feature']}")
                            continue

                        # soname list contains alternatives; find the first available provider
                        for soname in dep["soname"]:
                            if soname in shlibs:
                                dependency = dep_map[dep.get("priority", "required")]
                                found.add((dependency, soname))
                                break
                        else:
                            bb.warn(f"cannot find any provider for dlopen dependency: {dep}")
                except oe.qa.NotELFFileError as e:
                    bb.note(f"Cannot extract ELF notes: {e}")
                    pass

        for dependency, soname in found:
            package, version = list(shlibs[soname].values())[0]
            bb.note(f"{pkg}: adding {dependency} on {package} via .note.dlopen")
            d.appendVar(f"{dependency}:{pkg}", f" {package} (>= {version})")
}
