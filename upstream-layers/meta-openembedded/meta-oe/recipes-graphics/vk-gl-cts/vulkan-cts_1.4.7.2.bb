DESCRIPTION = "Vulkan CTS"

require khronos-cts.inc

SRCREV_vk-gl-cts = "bd3cef040530c66b56a7ad0dbb4d853e44588d5b"

require vulkan-cts-sources.inc

# shaderc for Vulkan-Video-Samples' FetchContent (FindShaderc.cmake SHADERC_VERSION, not in fetch_sources.py)
SRC_URI += "git://github.com/google/shaderc.git;protocol=https;nobranch=1;destsuffix=${BB_GIT_DEFAULT_DESTSUFFIX}/external/shaderc/src;rev=301b4ede53d59b68bf55f95bb26412d9233c8187"
EXTRA_OECMAKE += "-DFETCHCONTENT_SOURCE_DIR_SHADERC=${S}/external/shaderc/src"

# Workaround an optimization bug that breaks createMeshShaderMiscTestsEXT
OECMAKE_CXX_FLAGS:remove:toolchain-gcc = "-O2"

REQUIRED_DISTRO_FEATURES = "vulkan"
inherit features_check

DEPENDS += " vulkan-loader"

# deqp-vksc (Vulkan SC) needs VulkanSC-pcutil, whose update_deps.py fetches at build time
EXTRA_OECMAKE += "-DSELECTED_BUILD_TARGETS=deqp-vk"

do_install() {
	install -d ${D}/${CTSDIR}/mustpass
	cp -r ${B}/external/vulkancts/modules/vulkan/* ${D}/${CTSDIR}/
        cp -r ${S}/external/vulkancts/mustpass/main/ ${D}/${CTSDIR}/mustpass/
	rm -rf ${D}/${CTSDIR}/*.a ${D}/${CTSDIR}/cmake_install.cmake ${D}/${CTSDIR}/CMakeFiles
	rm -rf ${D}/${CTSDIR}/*/*.a ${D}/${CTSDIR}/*/cmake_install.cmake ${D}/${CTSDIR}/*/CMakeFiles
}
