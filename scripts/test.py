#!python3

import elemlib


with elemlib.Library(system_library_or_user_library=True) as sysLib:
    print("- Synchronize metadata..."):
    for etype in FmConst.supportElementTypes:
        print("    - Type %s..." % (etype))
        sysLib.sync(etype)

    print("- Update cached elements..."):
    for etype in FmConst.supportElementTypes:
        for elem in sysLib.get_elements(etype, "*", "*"):
            print("    - Type: %s, Source: %s, Index: %s..." % (elem.etype, elem.esource, elem.eindex))
            cachedPartNameList = [x.pname for x in elem.get_parts() if x.get_local_path() is not None]
            elem.cache(cachedPartNameList)
