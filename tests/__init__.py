import site
import os
import os.path

def _add_src_site():
    curdir = os.getcwd()
    if curdir.endswith("tests"):
        curdir = os.path.join(curdir, "..")
    curdir = os.path.join(curdir, "src")

    site.addsitedir(curdir)
_add_src_site()
del _add_src_site
