#!/usr/bin/python3
# -*- coding: utf-8; tab-width: 4; indent-tabs-mode: t -*-

import os
import pwd
import grp


class EwConst:

    etcDir = "/etc/elemwh"
    libDir = "/usr/lib64/elemwh"
    elementDir = os.path.join(libDir, "element")
    providerDir = os.path.join(libDir, "provider")

    dataDir = "/var/lib/elemwh"
    cacheDir = "/var/cache/elemwh"
    logDir = "/var/log/elemwh"
    runDir = "/run/elemwh"
    tmpDir = "/tmp/elemwh"             # FIXME

    rotateLogFileSize = 10 * 1024 * 1024
    rotateLogFileCount = 2

    user = "elemwh"
    group = "elemwh"
    uid = pwd.getpwnam(user).pw_uid
    gid = grp.getgrnam(group).gr_gid

    mainCfgFile = os.path.join(etcDir, "main.conf")
    pidFile = os.path.join(runDir, "daemon.pid")
    apiSocket = os.path.join(runDir, "daemon.socket")


class EwParam:

    def __init__(self):
        self.mainCfg = {
            "preferedUpdatePeriodList": [],     # { "start": CRON-EXPRESSION, "time": HOURS }
            "country": "CN",
            "location": "",
            "pserver-domain-name": None,
        }

        self.mainloop = None
