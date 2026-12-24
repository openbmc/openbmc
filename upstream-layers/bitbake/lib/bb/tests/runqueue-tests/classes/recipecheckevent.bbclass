#
# Test helper for BB_CACHE_EXTRAVARS: records the per-recipe values passed to
# event handlers through bb.runqueue.RecipeCheckEvent as JSON in
# ${TOPDIR}/extravars.json, keyed by recipe file basename.
#

addhandler extravars_test_handler
extravars_test_handler[eventmask] = "bb.runqueue.RecipeCheckEvent"
python extravars_test_handler() {
    import json
    result = {}
    for fn, values in e.recipedata.items():
        result[os.path.basename(fn)] = values
    with open(e.data.expand("${TOPDIR}/extravars.json"), "w") as f:
        json.dump(result, f, sort_keys=True)
}
