// Fixed entry point. Ignore user modules, Python environment settings and cwd.
#include <Python.h>
#include <mach-o/dyld.h>
#include <libgen.h>
#include <limits.h>

static void check(PyStatus status) {
    if (PyStatus_Exception(status)) Py_ExitStatusException(status);
}

int main(int argc, char **argv) {
    char raw[PATH_MAX], resolved[PATH_MAX], path[PATH_MAX];
    uint32_t size = sizeof(raw);
    if (_NSGetExecutablePath(raw, &size) || !realpath(raw, resolved)) return 1;
    char *dir = dirname(resolved);
    PyConfig config;
    PyConfig_InitIsolatedConfig(&config);
    config.write_bytecode = config.site_import = config.parse_argv = 0;
    config.module_search_paths_set = 1;
    const char *entries[] = {"Resources/python314.zip", "Frameworks", "Resources", NULL};
    for (int i = 0; entries[i]; i++) {
        if (snprintf(path, sizeof(path), "%s/../%s", dir, entries[i]) >= sizeof(path)) return 1;
        if (!realpath(path, raw)) return 1;
        wchar_t *wide = Py_DecodeLocale(raw, NULL);
        if (!wide) return 1;
        check(PyWideStringList_Append(&config.module_search_paths, wide));
        PyMem_RawFree(wide);
    }
    check(PyConfig_SetBytesString(&config, &config.home, raw));
    check(PyConfig_SetBytesArgv(&config, argc, argv));
    check(PyConfig_SetBytesString(&config, &config.run_module, "desktop"));
    check(Py_InitializeFromConfig(&config));
    PyConfig_Clear(&config);
    return Py_RunMain();
}
